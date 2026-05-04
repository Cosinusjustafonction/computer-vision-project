"""
licenseUI.py  —  License Plate Deblurring screen, DSi Camera aesthetic.

Layout
------
TOP (100,0,800,450)  : side-by-side preview — blurred on left, restored on right
BOT (100,500,800,500): controls — load / PSF mode / sliders / deblur / save
"""

import pygame
import numpy as np
import cv2
import os
from . import utils
import threading
from skimage.restoration import denoise_tv_chambolle
from skimage.metrics import structural_similarity as _ssim

# Lazy easyocr reader (loaded once on first use to avoid startup delay)
_ocr_reader   = None
_ocr_loading  = False

def _get_ocr_reader():
    global _ocr_reader, _ocr_loading
    if _ocr_reader is not None:
        return _ocr_reader
    if _ocr_loading:
        return None
    try:
        import easyocr
        _ocr_reader  = easyocr.Reader(['en'], gpu=False, verbose=False)
    except Exception:
        _ocr_reader = None
    return _ocr_reader

# ── DSi palette (matches cameraUI) ────────────────────────────────────────────
DSI_BG       = (210, 210, 215)
DSI_DARK     = ( 30,  30,  38)
DSI_TAB_ACT  = ( 65, 182, 178)
DSI_TAB_IN   = ( 80,  80,  90)
DSI_BTN_BG   = (255, 255, 255)
DSI_BTN_BDR  = (150, 150, 160)
DSI_BTN_SEL  = (220, 245, 244)
DSI_BTN_HBDR = ( 65, 182, 178)
DSI_FOOT_BG  = ( 90,  90, 100)
DSI_WHITE    = (255, 255, 255)
DSI_BLACK    = (  0,   0,   0)
DSI_GRAY     = (140, 140, 150)
DSI_GREEN    = ( 60, 180,  80)
DSI_RED      = (200,  40,  40)
DSI_ORANGE   = (220, 140,  30)
DSI_RESULT   = ( 20,  20,  28)

# ── Layout ────────────────────────────────────────────────────────────────────
TOP    = pygame.Rect(100,   0, 800, 450)
BOT    = pygame.Rect(100, 500, 800, 500)
TAB_H  = 52
FOOT_H = 54


def _txt(surf, font, text, color, cx, cy):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(center=(cx, cy)))

def _txt_left(surf, font, text, color, x, cy):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(midleft=(x, cy)))


# ── Core deblurring math (extracted from the notebook) ───────────────────────

def _make_motion_psf(length: int, angle: float, kernel_size=None):
    if kernel_size is None:
        kernel_size = length if length % 2 == 1 else length + 1
    psf = np.zeros((kernel_size, kernel_size), dtype=np.float64)
    cx = cy = kernel_size // 2
    rad = np.deg2rad(-angle)
    dx, dy = np.cos(rad), np.sin(rad)
    half = (length - 1) / 2.0
    for i in range(length):
        t = i - half
        x = int(round(cx + t * dx))
        y = int(round(cy + t * dy))
        if 0 <= x < kernel_size and 0 <= y < kernel_size:
            psf[y, x] = 1.0
    total = psf.sum()
    return psf / total if total > 0 else psf


def _psf_to_otf(psf, shape):
    h, w = shape
    ph, pw = psf.shape
    padded = np.zeros((h, w), dtype=np.float64)
    # Pad the PSF using constant zero-padding. (The image data is padded using reflect mode in _wiener_channel)
    psf_padded = np.pad(psf, (((h - ph) // 2, (h - ph) - (h - ph) // 2),
                              ((w - pw) // 2, (w - pw) - (w - pw) // 2)),
                        mode='constant')
    psf_shifted = np.fft.ifftshift(psf_padded)
    return np.fft.fft2(psf_shifted)


def _wiener_channel(channel, psf, K):
    psf_n = psf / psf.sum()

    # Apply symmetric padding before FFT to prevent boundary ringing
    pad_h, pad_w = channel.shape[0] // 2, channel.shape[1] // 2
    channel_padded = np.pad(channel.astype(np.float64),
                            ((pad_h, pad_h), (pad_w, pad_w)),
                            mode='reflect')

    # Compute OTF for the padded shape
    H_padded = _psf_to_otf(psf_n, channel_padded.shape)

    Y     = np.fft.fft2(channel_padded)
    H_c   = np.conj(H_padded)
    W     = H_c / (np.abs(H_padded) ** 2 + K)

    restored_padded = np.real(np.fft.ifft2(W * Y))

    # Crop back to original shape
    restored = restored_padded[pad_h:-pad_h, pad_w:-pad_w]
    return np.clip(restored, 0, 1).astype(np.float32)


def _tv_denoise(channel, weight=0.08):
    """Total Variation denoising — removes ringing artifacts from Wiener."""
    return denoise_tv_chambolle(
        channel.astype(np.float64), weight=weight
    ).astype(np.float32)


def _laplacian_var(channel):
    """Laplacian variance — classic sharpness metric."""
    u8 = (np.clip(channel, 0, 1) * 255).astype(np.uint8)
    return cv2.Laplacian(u8, cv2.CV_64F).var()


def _quality_score(restored, original):
    """SSIM-based score: rewards structural preservation + mild sharpness gain.

    Returns 0 if SSIM < 0.5 (catastrophic artifacts detected).
    """
    ssim_val = _ssim(restored, original, data_range=1.0)
    if ssim_val < 0.5:
        return 0.0
    lap_r = _laplacian_var(restored)
    lap_o = _laplacian_var(original)
    # Sharpness gain, capped to prevent ringing from dominating
    gain = (lap_r - lap_o) / (lap_o + 1e-6)
    gain = max(0.0, min(gain, 0.5))
    return ssim_val * (1.0 + gain)


def _best_K_wiener(channel, psf, candidates=(3e-2, 5e-2, 0.08, 0.1, 0.15, 0.2)):
    """Try K values, pick the one with best SSIM-based quality after TV denoising."""
    best_K = candidates[len(candidates) // 2]
    best_q = -1.0
    for K in candidates:
        out = _wiener_channel(channel, psf, K)
        out = _tv_denoise(out, weight=0.10)
        q   = _quality_score(out, channel)
        if q > best_q:
            best_q = q
            best_K = K
    return best_K


def _enhance_simple(channel_f32):
    """Simple enhancement fallback: CLAHE + mild unsharp."""
    u8 = (np.clip(channel_f32, 0, 1) * 255).astype(np.uint8)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(u8).astype(np.float32) / 255.0
    blurred = cv2.GaussianBlur(enhanced, (3, 3), 0)
    return np.clip(enhanced + 0.5 * (enhanced - blurred), 0, 1)


def _unsharp(channel_f32, strength=1.2, ksize=3):
    """Unsharp-mask to enhance fine details post-deconvolution."""
    blurred = cv2.GaussianBlur(channel_f32, (ksize, ksize), 0)
    return np.clip(channel_f32 + strength * (channel_f32 - blurred), 0, 1)


def _log_spectrum(img):
    F    = np.fft.fftshift(np.fft.fft2(img.astype(np.float64)))
    spec = np.log1p(np.abs(F))
    m    = spec.max()
    return (spec / m).astype(np.float32) if m > 0 else spec.astype(np.float32)


def _radon_var(spectrum, angle_deg):
    h, w   = spectrum.shape
    cx, cy = w // 2, h // 2
    M      = cv2.getRotationMatrix2D((cx, cy), angle_deg, 1.0)
    rot    = cv2.warpAffine(spectrum, M, (w, h), borderValue=0)
    return rot.sum(axis=0).var()


def _estimate_angle_fft(gray):
    """
    Estimate dominant motion-blur angle from the FFT spectrum.
    Returns angle in degrees [0, 180).
    """
    h, w = gray.shape
    SCALE = 400 / max(h, w)
    small = cv2.resize(gray, (int(w * SCALE), int(h * SCALE)))
    sh, sw = small.shape

    spec   = _log_spectrum(small)
    masked = spec.copy()
    cy2, cx2 = sh // 2, sw // 2
    masked[cy2-6:cy2+7, :] = 0
    masked[:, cx2-6:cx2+7] = 0

    angles    = np.arange(0, 180, 1.0)
    variances = np.array([_radon_var(masked, a) for a in angles])
    best_perp = angles[np.argmax(variances)]
    return float((best_perp + 90) % 180)


def _estimate_psf_auto(gray):
    """
    Estimate blur length and angle by grid-searching over candidate lengths.
    Uses Wiener + TV denoising with SSIM-based quality scoring.
    Max length capped at 25 px to avoid catastrophic over-estimation.
    """
    angle = _estimate_angle_fft(gray)

    best_L   = 11
    best_q   = -1.0
    # Coarse search (capped at 25)
    for L in range(5, 26, 4):
        psf = _make_motion_psf(L, angle)
        K   = _best_K_wiener(gray, psf, candidates=(3e-2, 5e-2, 0.1, 0.15))
        out = _wiener_channel(gray, psf, K)
        out = _tv_denoise(out, weight=0.10)
        q   = _quality_score(out, gray)
        if q > best_q:
            best_q = q
            best_L = L
    # Fine search around best
    for L in range(max(3, best_L - 3), min(26, best_L + 4)):
        psf = _make_motion_psf(L, angle)
        K   = _best_K_wiener(gray, psf, candidates=(3e-2, 5e-2, 0.1))
        out = _wiener_channel(gray, psf, K)
        out = _tv_denoise(out, weight=0.10)
        q   = _quality_score(out, gray)
        if q > best_q:
            best_q = q
            best_L = L

    return best_L, angle


def _detect_plate_bbox(img_u8_gray):
    """
    Find the most likely license plate rectangle in a grayscale uint8 image.
    Returns (x, y, w, h) in image coordinates, or None.
    """
    h, w = img_u8_gray.shape

    # 1. Enhance contrast
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    eq    = clahe.apply(img_u8_gray)

    # 2. Bilateral + Canny
    bil   = cv2.bilateralFilter(eq, 9, 30, 30)
    edges = cv2.Canny(bil, 30, 120)

    # 3. Close gaps
    k      = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 5))
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, k)

    # 4. Find contours — look for rectangles with plate-like aspect ratio
    cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    candidates = []
    min_area = w * h * 0.01   # at least 1 % of image
    for cnt in cnts:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue
        x0, y0, bw, bh = cv2.boundingRect(cnt)
        aspect = bw / max(bh, 1)
        # Typical plate aspect: 2 – 6 wide, not too tall
        if 1.5 <= aspect <= 7.0 and bh < h * 0.4:
            # Solidity check — plate region should be mostly filled
            hull_area = cv2.contourArea(cv2.convexHull(cnt))
            solidity  = area / max(hull_area, 1)
            if solidity > 0.4:
                candidates.append((area, x0, y0, bw, bh))

    if not candidates:
        # Fallback: just crop the centre-bottom third (common plate position)
        return (w // 6, int(h * 0.55), w * 2 // 3, int(h * 0.35))

    candidates.sort(reverse=True)  # largest first
    _, x0, y0, bw, bh = candidates[0]
    # Pad slightly
    pad = 6
    x0 = max(0, x0 - pad);  y0 = max(0, y0 - pad)
    bw = min(w - x0, bw + pad * 2);  bh = min(h - y0, bh + pad * 2)
    return (x0, y0, bw, bh)


def _run_plate_ocr(img_u8_gray, bbox):
    """
    Crop to bbox, upscale, and run easyocr.
    Returns cleaned text string.
    """
    reader = _get_ocr_reader()
    if reader is None:
        return ""
    x, y, bw, bh = bbox
    crop = img_u8_gray[y:y+bh, x:x+bw]
    if crop.size == 0:
        return ""
    # Upscale crop for better OCR accuracy
    scale  = max(1, int(120 / max(bh, 1)))
    big    = cv2.resize(crop, (bw * scale, bh * scale),
                        interpolation=cv2.INTER_CUBIC)
    # Sharpen
    kernel = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]])
    big    = cv2.filter2D(big, -1, kernel)
    # Threshold for clean text
    _, thresh = cv2.threshold(big, 0, 255,
                              cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    try:
        results = reader.readtext(thresh,
                                  allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789- ',
                                  detail=1)
        # Keep results with confidence > 0.2, join
        texts = [r[1].upper() for r in results if r[2] > 0.2]
        return '  '.join(texts).strip()
    except Exception:
        return ""




def _psnr(ref, test):
    mse = np.mean((ref.astype(np.float64) - test.astype(np.float64)) ** 2)
    return 100.0 if mse < 1e-14 else float(10 * np.log10(1.0 / mse))

class _Slider:
    """Minimal horizontal slider."""

    def __init__(self, rect, vmin, vmax, value, label, is_float=False, log=False):
        self.rect     = rect
        self.vmin     = vmin
        self.vmax     = vmax
        self.value    = value
        self.label    = label
        self.is_float = is_float
        self.log      = log   # log-scale (for K)
        self.dragging = False

    def _norm(self):
        if self.log:
            lo, hi = np.log10(self.vmin), np.log10(self.vmax)
            return (np.log10(self.value) - lo) / (hi - lo)
        return (self.value - self.vmin) / (self.vmax - self.vmin)

    def _from_norm(self, n):
        n = float(np.clip(n, 0, 1))
        if self.log:
            lo, hi = np.log10(self.vmin), np.log10(self.vmax)
            return 10 ** (lo + n * (hi - lo))
        v = self.vmin + n * (self.vmax - self.vmin)
        return v if self.is_float else int(round(v))

    def draw(self, surf, font, enabled=True):
        r   = self.rect
        col = DSI_TAB_ACT if enabled else DSI_GRAY
        # Track
        pygame.draw.rect(surf, (60, 60, 80), (r.x, r.centery-3, r.w, 6), border_radius=3)
        # Fill
        fill_w = int(r.w * self._norm())
        pygame.draw.rect(surf, col, (r.x, r.centery-3, fill_w, 6), border_radius=3)
        # Thumb
        tx = r.x + fill_w
        pygame.draw.circle(surf, col, (tx, r.centery), 9)
        pygame.draw.circle(surf, DSI_WHITE, (tx, r.centery), 5)
        # Label + value
        val_str = (f"{self.value:.2e}" if self.log
                   else (f"{self.value:.3f}" if self.is_float
                         else str(int(self.value))))
        s = font.render(f"{self.label}: {val_str}", True,
                        col if enabled else DSI_GRAY)
        surf.blit(s, (r.x, r.y - 18))

    def handle_event(self, event, enabled=True):
        if not enabled:
            return False
        r = self.rect
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            ex, ey = event.pos[0] - BOT.left, event.pos[1] - BOT.top
            if r.collidepoint(ex, ey):
                self.dragging = True
                self._set_from_x(ex)
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            ex = event.pos[0] - BOT.left
            self._set_from_x(ex)
            return True
        return False

    def _set_from_x(self, ex):
        n = (ex - self.rect.x) / self.rect.w
        self.value = self._from_norm(n)


# ── Main UI class ─────────────────────────────────────────────────────────────

class LicenseUI:
    """License plate deblurring screen (Wiener filter, frequency-domain)."""

    def __init__(self):
        self._ready       = False
        self.image_orig   = None   # float32 gray [0,1]
        self.image_rgb    = None   # uint8 RGB original (for display)
        self.restored     = None   # float32 gray [0,1]
        self.psf          = None   # 2-D float64
        self.est_L        = 15
        self.est_angle    = 0.0
        self.status       = "Load an image to begin."
        self.save_status  = ""
        self.auto_mode    = True   # True = auto-detect PSF
        self.hover        = None
        self._is_color    = False        # OCR state
        self.ocr_text     = ""     # recognised plate text
        self.plate_bbox   = None   # (x,y,w,h) in restored-image coords
        self.ocr_status   = ""     # "Reading…" / "Done" / error
        # Sliders (positions relative to BOT)
        self._sl_L     = _Slider(pygame.Rect(30, 175, 360, 20),
                                 2, 60, 15, "Length (px)")
        self._sl_ang   = _Slider(pygame.Rect(30, 230, 360, 20),
                                 0, 179, 0, "Angle (deg)")
        self._sl_K     = _Slider(pygame.Rect(30, 295, 360, 20),
                                 1e-3, 1.0, 5e-2, "K (reg.)",
                                 is_float=True, log=True)

    # ── fonts ─────────────────────────────────────────────────────────────────

    def _init_fonts(self):
        if self._ready:
            return
        self._fT = pygame.font.SysFont("courier", 20, bold=True)
        self._fB = pygame.font.SysFont("courier", 14, bold=True)
        self._fS = pygame.font.SysFont("courier", 11)
        self._ready = True

    # ── image I/O ─────────────────────────────────────────────────────────────

    def _open_dialog(self):
        p = utils.open_file_dialog(
            title="Open blurred image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.tiff")])
        if not p:
            return None
        return cv2.imread(p)

    def load_image(self):
        img_bgr = self._open_dialog()
        if img_bgr is None:
            self.status = "No image selected."
            return
        self._is_color    = (img_bgr.ndim == 3 and img_bgr.shape[2] == 3
                             and not np.all(img_bgr[:,:,0] == img_bgr[:,:,1]))
        self.image_rgb    = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        gray              = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        self.image_orig   = gray.astype(np.float32) / 255.0
        self.restored     = None
        self.psf          = None
        self.save_status  = ""
        self.status       = f"Loaded  {gray.shape[1]}×{gray.shape[0]}"

        if self.auto_mode:
            self._run_auto_estimate()

    def _run_auto_estimate(self):
        if self.image_orig is None:
            return
        self.status = "Estimating PSF…"
        L, ang = _estimate_psf_auto(self.image_orig)
        self.est_L         = L
        self.est_angle     = ang
        self._sl_L.value   = L
        self._sl_ang.value = int(round(ang))
        self.status = f"PSF estimated: L={L} px  θ={ang:.0f}°"

    def deblur(self):
        if self.image_orig is None:
            self.status = "Load an image first."
            return
        if self.auto_mode:
            L   = self.est_L
            ang = self.est_angle
        else:
            L   = int(self._sl_L.value)
            ang = float(self._sl_ang.value)
        K   = float(self._sl_K.value)
        psf = _make_motion_psf(L, ang)
        self.psf = psf

        self.status = "Deblurring…"

        if self._is_color:
            img_u8  = (np.clip(self.image_rgb, 0, 255)).astype(np.uint8)
            ycrcb   = cv2.cvtColor(img_u8, cv2.COLOR_RGB2YCrCb).astype(np.float32)
            Y       = ycrcb[:, :, 0] / 255.0

            if self.auto_mode:
                best_K = _best_K_wiener(Y, psf)
                K      = best_K
                self._sl_K.value = K

            # Wiener + TV pipeline
            Y_rest = _wiener_channel(Y, psf, K)
            Y_rest = _tv_denoise(Y_rest, weight=0.10)

            # SSIM-guided blending: prevent catastrophic artifacts
            ssim_val = _ssim(Y_rest, Y, data_range=1.0)
            if ssim_val < 0.45:
                # Catastrophic — fall back entirely
                Y_rest = _enhance_simple(Y)
                self.status = "Deconv failed → using enhancement"
            elif ssim_val < 0.75:
                # Partial — blend restored with original
                alpha  = (ssim_val - 0.45) / 0.30   # 0 at 0.45, 1 at 0.75
                Y_rest = alpha * Y_rest + (1.0 - alpha) * Y
                Y_rest = _unsharp(Y_rest.astype(np.float32), strength=0.4)
            else:
                Y_rest = _unsharp(Y_rest, strength=0.3)

            ycrcb[:, :, 0] = np.clip(Y_rest * 255.0, 0, 255)
            restored_rgb = cv2.cvtColor(ycrcb.astype(np.uint8), cv2.COLOR_YCrCb2RGB)
            self.restored = restored_rgb.astype(np.float32) / 255.0
        else:
            ch = self.image_orig
            if self.auto_mode:
                best_K = _best_K_wiener(ch, psf)
                K      = best_K
                self._sl_K.value = K
            out = _wiener_channel(ch, psf, K)
            out = _tv_denoise(out, weight=0.10)

            # SSIM-guided blending
            ssim_val = _ssim(out, ch, data_range=1.0)
            if ssim_val < 0.45:
                out = _enhance_simple(ch)
                self.status = "Deconv failed → using enhancement"
            elif ssim_val < 0.75:
                alpha = (ssim_val - 0.45) / 0.30
                out   = alpha * out + (1.0 - alpha) * ch
                out   = _unsharp(out.astype(np.float32), strength=0.4)
            else:
                out = _unsharp(out, strength=0.3)
            self.restored = out

        self.status = f"Done  L={L} θ={ang:.0f}°  K={K:.1e}  SSIM={ssim_val:.2f}"
        self.save_status = ""
        # Reset OCR when a new deblur is done
        self.ocr_text   = ""
        self.plate_bbox = None
        self.ocr_status = "Press 'Read Plate' to run OCR"

    def run_ocr(self):
        """Detect the plate region and run OCR on the restored image."""
        if self.restored is None:
            self.ocr_status = "Deblur first."
            return
        if getattr(self, '_ocr_busy', False):
            return
        self._ocr_busy  = True
        self.ocr_status = "Loading OCR engine…"
        self.ocr_text   = ""
        self.plate_bbox = None

        # Snapshot restored image for the thread
        restored_snap = self.restored.copy()

        def _worker():
            try:
                if restored_snap.ndim == 3:
                    gray_u8 = cv2.cvtColor(
                        (np.clip(restored_snap, 0, 1) * 255).astype(np.uint8),
                        cv2.COLOR_RGB2GRAY)
                else:
                    gray_u8 = (np.clip(restored_snap, 0, 1) * 255).astype(np.uint8)

                bbox = _detect_plate_bbox(gray_u8)
                self.plate_bbox = bbox
                self.ocr_status = "Reading plate…"

                text = _run_plate_ocr(gray_u8, bbox)
                self.ocr_text   = text if text else "(not readable)"
                self.ocr_status = (f"Plate: {self.ocr_text}"
                                   if text else "Could not read plate")
            except Exception as e:
                self.ocr_status = f"OCR error: {e}"
            finally:
                self._ocr_busy = False

        threading.Thread(target=_worker, daemon=True).start()

    def save_result(self):
        if self.restored is None:
            self.save_status = "Deblur first."
            return
        p = utils.save_file_dialog(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("All", "*.*")],
            initialfile="deblurred_plate.png",
            title="Save deblurred image")
        if not p:
            self.save_status = "Save cancelled."
            return
        u8 = (np.clip(self.restored, 0, 1) * 255).astype(np.uint8)
        if u8.ndim == 3:
            cv2.imwrite(p, cv2.cvtColor(u8, cv2.COLOR_RGB2BGR))
        else:
            cv2.imwrite(p, u8)
        self.save_status = f"Saved: {os.path.basename(p)}"

    # ── button rects (relative to BOT) ───────────────────────────────────────

    def _back_rect(self):
        return pygame.Rect(16, BOT.height - FOOT_H + 8, 110, FOOT_H - 16)

    def _load_rect(self):
        return pygame.Rect(16, TAB_H + 14, 120, 34)

    def _auto_rect(self):
        return pygame.Rect(16, TAB_H + 62, 120, 28)

    def _manual_rect(self):
        return pygame.Rect(148, TAB_H + 62, 120, 28)

    def _deblur_rect(self):
        return pygame.Rect(30, 330, 150, 36)

    def _save_rect(self):
        return pygame.Rect(195, 330, 130, 36)

    def _ocr_rect(self):
        return pygame.Rect(340, 330, 150, 36)

    # ── events ────────────────────────────────────────────────────────────────

    def handle_event(self, event):
        # Sliders (manual mode only)
        manual = not self.auto_mode
        for sl in (self._sl_L, self._sl_ang, self._sl_K):
            if sl == self._sl_K or sl == self._sl_L or sl == self._sl_ang:
                en = manual if sl != self._sl_K else True
                sl.handle_event(event, enabled=en)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            bx = event.pos[0] - BOT.left
            by = event.pos[1] - BOT.top

            if self._back_rect().collidepoint(bx, by):
                return "back"
            if self._load_rect().collidepoint(bx, by):
                self.load_image()
            elif self._auto_rect().collidepoint(bx, by):
                if not self.auto_mode:
                    self.auto_mode = True
                    if self.image_orig is not None:
                        self._run_auto_estimate()
            elif self._manual_rect().collidepoint(bx, by):
                self.auto_mode = False
            elif self._deblur_rect().collidepoint(bx, by):
                self.deblur()
            elif self._save_rect().collidepoint(bx, by):
                self.save_result()
            elif self._ocr_rect().collidepoint(bx, by):
                self.run_ocr()

        elif event.type == pygame.MOUSEMOTION:
            bx = event.pos[0] - BOT.left
            by = event.pos[1] - BOT.top
            self.hover = None
            for name, r in [("back",   self._back_rect()),
                             ("load",   self._load_rect()),
                             ("auto",   self._auto_rect()),
                             ("manual", self._manual_rect()),
                             ("deblur", self._deblur_rect()),
                             ("save",   self._save_rect()),
                             ("ocr",    self._ocr_rect())]:
                if r.collidepoint(bx, by):
                    self.hover = name
                    break

        return None

    # ── drawing ───────────────────────────────────────────────────────────────

    def draw(self, surface):
        self._init_fonts()
        self._draw_top(surface)
        bs = pygame.Surface((BOT.width, BOT.height))
        bs.fill(DSI_BG)
        self._draw_bot(bs)
        surface.blit(bs, BOT.topleft)
        pygame.draw.rect(surface, DSI_BLACK, BOT, 4)

    def _img_surface(self, arr, max_w, max_h):
        """Convert float [0,1] gray or RGB array to a pygame Surface."""
        u8 = (np.clip(arr, 0, 1) * 255).astype(np.uint8)
        h0 = u8.shape[0]; w0 = u8.shape[1]
        scale = min(max_w / w0, max_h / h0, 1.0)
        nw, nh = max(1, int(w0 * scale)), max(1, int(h0 * scale))
        u8s = cv2.resize(u8, (nw, nh))
        if u8s.ndim == 2:
            u8s = cv2.cvtColor(u8s, cv2.COLOR_GRAY2RGB)
        return pygame.surfarray.make_surface(u8s.swapaxes(0, 1))

    def _draw_top(self, surface):
        ts = pygame.Surface((TOP.width, TOP.height))
        ts.fill((15, 15, 25))

        half_w = TOP.width // 2 - 4

        # Left panel — original
        lp = pygame.Rect(4, 4, half_w, TOP.height - 8)
        pygame.draw.rect(ts, (30, 30, 45), lp, border_radius=6)
        if self.image_orig is not None:
            surf = self._img_surface(self.image_orig, lp.width - 8, lp.height - 28)
            ts.blit(surf, surf.get_rect(centerx=lp.centerx, centery=lp.centery - 10))
        lbl = self._fS.render("BLURRED INPUT", True, DSI_GRAY)
        ts.blit(lbl, lbl.get_rect(centerx=lp.centerx, bottom=lp.bottom - 4))

        # Right panel — restored
        rp = pygame.Rect(half_w + 8, 4, half_w, TOP.height - 8)
        pygame.draw.rect(ts, (30, 30, 45), rp, border_radius=6)
        border_col = DSI_TAB_ACT if self.restored is not None else (60, 60, 80)
        pygame.draw.rect(ts, border_col, rp, 2, border_radius=6)
        if self.restored is not None:
            rest_surf = self._img_surface(self.restored, rp.width - 8, rp.height - 28)
            img_rect  = rest_surf.get_rect(centerx=rp.centerx, centery=rp.centery - 10)
            ts.blit(rest_surf, img_rect)

            # ── Overlay: plate detection rectangle + OCR text ────────────────
            if self.plate_bbox is not None:
                # Scale bbox from original-image coords to display coords
                img_h = self.restored.shape[0]
                img_w = self.restored.shape[1] if self.restored.ndim > 1 else self.restored.shape[1]
                disp_w, disp_h = rest_surf.get_size()
                sx = disp_w / img_w
                sy = disp_h / img_h
                bx0 = int(self.plate_bbox[0] * sx) + img_rect.left
                by0 = int(self.plate_bbox[1] * sy) + img_rect.top
                bw2 = int(self.plate_bbox[2] * sx)
                bh2 = int(self.plate_bbox[3] * sy)
                # Green rect
                pygame.draw.rect(ts, DSI_GREEN,
                                 pygame.Rect(bx0, by0, bw2, bh2), 3, border_radius=3)
                # Corner accents
                L_acc = 12
                for cx_a, cy_a, dx, dy in [
                    (bx0,      by0,      1, 1),
                    (bx0+bw2,  by0,     -1, 1),
                    (bx0,      by0+bh2,  1,-1),
                    (bx0+bw2,  by0+bh2, -1,-1),
                ]:
                    pygame.draw.line(ts, DSI_WHITE,
                                     (cx_a, cy_a), (cx_a + dx*L_acc, cy_a), 3)
                    pygame.draw.line(ts, DSI_WHITE,
                                     (cx_a, cy_a), (cx_a, cy_a + dy*L_acc), 3)

                # Text badge below rectangle
                if self.ocr_text and self.ocr_text != "(not readable)":
                    badge_txt = self._fB.render(self.ocr_text, True, DSI_WHITE)
                    bw_t = badge_txt.get_width() + 12
                    bh_t = badge_txt.get_height() + 6
                    badge_x = max(rp.left + 4, bx0)
                    badge_y = min(by0 + bh2 + 4, rp.bottom - bh_t - 4)
                    pygame.draw.rect(ts, (0, 0, 0, 180),
                                     pygame.Rect(badge_x, badge_y, bw_t, bh_t),
                                     border_radius=4)
                    pygame.draw.rect(ts, DSI_GREEN,
                                     pygame.Rect(badge_x, badge_y, bw_t, bh_t),
                                     2, border_radius=4)
                    ts.blit(badge_txt, (badge_x + 6, badge_y + 3))

        elif self.image_orig is not None:
            hint = self._fS.render("Press DEBLUR →", True, DSI_GRAY)
            ts.blit(hint, hint.get_rect(center=rp.center))
        lbl = self._fS.render("WIENER RESTORED", True,
                              DSI_TAB_ACT if self.restored is not None else DSI_GRAY)
        ts.blit(lbl, lbl.get_rect(centerx=rp.centerx, bottom=rp.bottom - 4))

        # PSF visualisation (bottom-right corner)
        if self.psf is not None:
            psf_sz = 64
            pnorm  = self.psf / self.psf.max()
            psf_big = cv2.resize(pnorm.astype(np.float32),
                                 (psf_sz, psf_sz), interpolation=cv2.INTER_NEAREST)
            psf_u8  = (psf_big * 255).astype(np.uint8)
            psf_rgb = cv2.applyColorMap(psf_u8, cv2.COLORMAP_HOT)
            psf_surf = pygame.surfarray.make_surface(
                cv2.cvtColor(psf_rgb, cv2.COLOR_BGR2RGB).swapaxes(0, 1))
            ts.blit(psf_surf, (rp.right - psf_sz - 2, rp.bottom - psf_sz - 2))
            pl = self._fS.render("PSF", True, DSI_WHITE)
            ts.blit(pl, (rp.right - psf_sz - 2, rp.bottom - psf_sz - 14))

        surface.blit(ts, TOP.topleft)
        pygame.draw.rect(surface, DSI_BLACK, TOP, 4)

    def _draw_bot(self, surf):
        # ── Tab bar ──
        pygame.draw.rect(surf, DSI_DARK, (0, 0, BOT.width, TAB_H))
        pygame.draw.line(surf, DSI_TAB_ACT, (0, TAB_H), (BOT.width, TAB_H), 2)
        tw = BOT.width // 2 - 10
        tab_r = pygame.Rect(10, 6, tw, TAB_H - 12)
        pygame.draw.rect(surf, DSI_TAB_ACT, tab_r, border_radius=6)
        _txt(surf, self._fB, "Plate Deblur", DSI_DARK, tab_r.centerx, tab_r.centery)
        # Status right of tab bar
        st = self._fS.render(self.status[:55], True, DSI_TAB_ACT)
        surf.blit(st, st.get_rect(midright=(BOT.width - 10, TAB_H // 2)))

        # ── Load button ──
        self._draw_btn(surf, self._load_rect(), "Load Image", "load",
                       accent=True)

        # ── PSF mode toggle ──
        ay = TAB_H + 58
        ml = self._fS.render("PSF:", True, DSI_DARK)
        surf.blit(ml, ml.get_rect(midleft=(16, ay + 14)))
        self._draw_btn(surf, self._auto_rect(), "Auto",   "auto",
                       active=self.auto_mode)
        self._draw_btn(surf, self._manual_rect(), "Manual", "manual",
                       active=not self.auto_mode)

        # ── Sliders ──
        manual = not self.auto_mode
        self._sl_L.draw(surf, self._fS, enabled=manual)
        self._sl_ang.draw(surf, self._fS, enabled=manual)
        self._sl_K.draw(surf, self._fS, enabled=True)

        # Auto-detect info text
        if self.auto_mode and self.image_orig is not None:
            info = self._fS.render(
                f"Auto: L={self.est_L} px  θ={self.est_angle:.0f}°", True, DSI_TAB_ACT)
            surf.blit(info, (30, 163))

        # ── Action buttons ──
        self._draw_btn(surf, self._deblur_rect(), "Deblur", "deblur", accent=True)
        can_save = self.restored is not None
        self._draw_btn(surf, self._save_rect(), "Save", "save",
                       accent=can_save, enabled=can_save)
        can_ocr = self.restored is not None
        self._draw_btn(surf, self._ocr_rect(), "Read Plate", "ocr",
                       accent=can_ocr, enabled=can_ocr)

        # Save status
        if self.save_status:
            ss = self._fS.render(self.save_status, True, DSI_GREEN)
            surf.blit(ss, (30, 376))

        # ── OCR result panel ──
        if self.ocr_status or self.ocr_text:
            ocr_panel = pygame.Rect(30, 378, BOT.width - 60, 70)
            pygame.draw.rect(surf, (20, 20, 35), ocr_panel, border_radius=6)
            pygame.draw.rect(surf, DSI_TAB_ACT, ocr_panel, 2, border_radius=6)
            # Status line
            st_lbl = self._fS.render(self.ocr_status[:70], True, DSI_GRAY)
            surf.blit(st_lbl, (ocr_panel.x + 8, ocr_panel.y + 6))
            # Main recognised text — larger, teal
            if self.ocr_text:
                txt_s = self._fB.render(self.ocr_text[:40], True, DSI_TAB_ACT)
                surf.blit(txt_s, (ocr_panel.x + 8, ocr_panel.y + 26))
            elif not self.save_status:
                pass

        # ── Footer ──
        fy = BOT.height - FOOT_H
        pygame.draw.rect(surf, DSI_DARK, (0, fy, BOT.width, FOOT_H))
        pygame.draw.line(surf, DSI_TAB_ACT, (0, fy), (BOT.width, fy), 2)
        br = self._back_rect()
        is_hov = self.hover == "back"
        bc  = DSI_TAB_ACT if is_hov else (60, 60, 72)
        bbd = DSI_WHITE   if is_hov else DSI_GRAY
        pygame.draw.rect(surf, bc,  br, border_radius=8)
        pygame.draw.rect(surf, bbd, br, 2, border_radius=8)
        _txt(surf, self._fB, "Back", DSI_WHITE, br.centerx, br.centery)

        # Help hint
        hint = self._fS.render("ESC / Back to return", True, DSI_GRAY)
        surf.blit(hint, hint.get_rect(midright=(BOT.width - 10, fy + FOOT_H // 2)))

    def _draw_btn(self, surf, r, label, key,
                  active=False, accent=False, enabled=True):
        is_hov = self.hover == key
        if not enabled:
            bg  = (50, 50, 60)
            bdr = DSI_GRAY
            col = DSI_GRAY
        elif is_hov or active:
            bg  = DSI_TAB_ACT if (accent or active) else DSI_BTN_SEL
            bdr = DSI_WHITE
            col = DSI_DARK if (accent or active) else DSI_TAB_ACT
        else:
            bg  = (60, 60, 72) if accent else DSI_BTN_BG
            bdr = DSI_GRAY
            col = DSI_WHITE if accent else DSI_DARK
        pygame.draw.rect(surf, bg,  r, border_radius=7)
        pygame.draw.rect(surf, bdr, r, 2, border_radius=7)
        _txt(surf, self._fS, label, col, r.centerx, r.centery)
