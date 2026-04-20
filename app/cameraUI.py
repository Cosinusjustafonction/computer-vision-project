"""
cameraUI.py  —  DSi Camera-style launcher for Barcode Scanner and Document Scanner.

Bottom-screen layout mirrors the DSi Camera app:
  ┌──────────────────────────────────────────────┐
  │  [📷 Scanner]  [SD Card]          (tab bar)  │
  ├──────────────────────────────────────────────┤
  │   ┌──────────────┐   ┌──────────────┐        │
  │   │  [QR icon]   │   │  [Doc icon]  │        │
  │   │   Barcode    │   │   Document   │        │
  │   │  QR / Code   │   │  Scan & OCR  │        │
  │   └──────────────┘   └──────────────┘        │
  ├──────────────────────────────────────────────┤
  │  [Exit]                       [Info]         │
  └──────────────────────────────────────────────┘

Top screen shows scan result / document preview.
"""

import pygame
import numpy as np
import cv2
import os
from . import utils

# ── DSi Camera palette ────────────────────────────────────────────────────────
DSI_BG       = (210, 210, 215)   # light silver background
DSI_DARK     = ( 30,  30,  38)   # near-black bar
DSI_TAB_ACT  = ( 65, 182, 178)   # active tab  (teal)
DSI_TAB_IN   = ( 80,  80,  90)   # inactive tab text
DSI_BTN_BG   = (255, 255, 255)   # button face
DSI_BTN_BDR  = (150, 150, 160)   # button border
DSI_BTN_SEL  = (220, 245, 244)   # button selected fill (light teal)
DSI_BTN_HBDR = ( 65, 182, 178)   # button selected border
DSI_FOOT_BG  = ( 90,  90, 100)   # footer bar
DSI_WHITE    = (255, 255, 255)
DSI_BLACK    = (  0,   0,   0)
DSI_GRAY     = (140, 140, 150)
DSI_GREEN    = ( 60, 180,  80)
DSI_RED      = (200,  40,  40)
DSI_RESULT   = ( 20,  20,  28)   # result text bg

# ── Layout ────────────────────────────────────────────────────────────────────
TOP   = pygame.Rect(100,   0, 800, 450)
BOT   = pygame.Rect(100, 500, 800, 500)

TAB_H  = 52
FOOT_H = 54
WORK_Y = TAB_H
WORK_H = BOT.height - TAB_H - FOOT_H   # ≈ 394

# Two large mode buttons
BTN_PAD = 28
BTN_W   = (BOT.width - BTN_PAD * 3) // 2
BTN_H   = min(WORK_H - BTN_PAD * 2, 220)
BTN_Y   = WORK_Y + (WORK_H - BTN_H) // 2

MODE_HOME    = "HOME"
MODE_BARCODE = "BARCODE"
MODE_DOC     = "DOC"
MODE_ADJUST  = "ADJUST"

# ── DS-style colours for the adjust screen ────────────────────────────────────
LAVENDER     = (180, 160, 220)
LAVENDER_LT  = (210, 195, 245)
LAVENDER_DK  = (140, 120, 185)

# ── Helper ────────────────────────────────────────────────────────────────────

def _txt(surf, font, text, color, cx, cy):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(center=(cx, cy)))

def _txt_left(surf, font, text, color, x, cy):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(midleft=(x, cy)))

# ── Pixel-art icon drawers ────────────────────────────────────────────────────

def _draw_qr_icon(surf, cx, cy, sz):
    """3×3 QR corner squares icon."""
    s = sz // 6
    for (gx, gy) in [(0,0),(4,0),(0,4)]:
        r = pygame.Rect(cx - sz//2 + gx*s, cy - sz//2 + gy*s, 2*s, 2*s)
        pygame.draw.rect(surf, DSI_DARK, r)
        pygame.draw.rect(surf, DSI_BTN_BG, r.inflate(-s//2, -s//2))
    # center dots
    for (gx, gy) in [(2,2),(3,2),(2,3),(4,4),(3,4),(4,3)]:
        dr = pygame.Rect(cx - sz//2 + gx*s, cy - sz//2 + gy*s, s, s)
        pygame.draw.rect(surf, DSI_DARK, dr)

def _draw_doc_icon(surf, cx, cy, sz):
    """Document with folded top-right corner."""
    w, h = int(sz*0.65), int(sz*0.8)
    fold = sz//6
    x0, y0 = cx - w//2, cy - h//2
    pts = [(x0, y0), (x0+w-fold, y0), (x0+w, y0+fold),
           (x0+w, y0+h), (x0, y0+h)]
    pygame.draw.polygon(surf, DSI_BTN_BG, pts)
    pygame.draw.polygon(surf, DSI_DARK,   pts, 2)
    pygame.draw.polygon(surf, DSI_BTN_BDR,
                        [(x0+w-fold, y0),(x0+w, y0+fold),(x0+w-fold, y0+fold)], 0)
    pygame.draw.polygon(surf, DSI_DARK,
                        [(x0+w-fold, y0),(x0+w, y0+fold),(x0+w-fold, y0+fold)], 1)
    # lines
    for i in range(3):
        lx1, lx2 = x0+6, x0+w-8
        ly = y0 + fold + 10 + i*10
        pygame.draw.line(surf, DSI_GRAY, (lx1,ly), (lx2,ly), 2)

# ── Main class ────────────────────────────────────────────────────────────────

class CameraUI:
    def __init__(self):
        self.mode         = MODE_HOME
        self.hover        = None
        self._ready       = False

        # shared image (loaded via dialog)
        self.image_orig   = None   # numpy RGB
        self.image_disp   = None   # numpy RGB (annotated)

        # barcode results
        self.scan_results = []     # list of strings
        self.scan_error   = ""

        # document results
        self.doc_result   = None   # numpy RGB (scanned doc)
        self.doc_error    = ""
        self.save_status  = ""     # feedback shown after save

        # manual-adjust state
        self._adj_quad    = None   # 4×2 float32 corners (full-res coords)
        self._adj_drag    = -1     # index of corner being dragged (-1 = none)
        self._adj_preview = None   # live warp preview (numpy RGB)

    # ── fonts ────────────────────────────────────────────────────────────────

    def _init_fonts(self):
        if self._ready: return
        self._fT = pygame.font.SysFont("courier", 22, bold=True)
        self._fB = pygame.font.SysFont("courier", 16, bold=True)
        self._fS = pygame.font.SysFont("courier", 12, bold=True)
        self._ready = True

    # ── image loading ─────────────────────────────────────────────────────────

    def _open_dialog(self):
        p = utils.open_file_dialog(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if not p: return None
        img = cv2.imread(p)
        if img is None: return None
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # ── barcode scanning ──────────────────────────────────────────────────────

    @staticmethod
    def _preprocess_variants(img_rgb, gray):
        """Yield image variants that improve barcode detection."""
        yield img_rgb, gray
        # CLAHE contrast boost
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        eq    = clahe.apply(gray)
        yield cv2.cvtColor(eq, cv2.COLOR_GRAY2RGB), eq
        # Sharpened
        kernel  = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharp_g = cv2.filter2D(gray, -1, kernel)
        sharp_c = cv2.filter2D(img_rgb, -1, kernel)
        yield sharp_c, sharp_g
        # Downscale to 1200 px if large (fast & cleaner for pyzbar)
        h, w = gray.shape[:2]
        if max(h, w) > 1200:
            scale = 1200 / max(h, w)
            small_c = cv2.resize(img_rgb, (int(w*scale), int(h*scale)))
            small_g = cv2.resize(gray,    (int(w*scale), int(h*scale)))
            yield small_c, small_g

    def _scan_barcode(self, img_rgb):
        self.scan_results = []
        self.scan_error   = ""
        gray     = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
        annotated = img_rgb.copy()
        found    = []

        # ── pyzbar (handles QR + all 1-D / 2-D barcodes) ─────────────────────
        try:
            from pyzbar.pyzbar import decode as pyz_decode
            for variant_c, variant_g in self._preprocess_variants(img_rgb, gray):
                codes = pyz_decode(variant_c)
                if not codes:
                    codes = pyz_decode(variant_g)
                for c in codes:
                    data = c.data.decode("utf-8", errors="replace")
                    tag  = f"[{c.type}] {data}"
                    if tag not in found:
                        found.append(tag)
                        # Draw polygon on the ORIGINAL image (scale back if needed)
                        h0, w0 = img_rgb.shape[:2]
                        hv, wv = variant_c.shape[:2]
                        sx, sy = w0 / wv, h0 / hv
                        pts_raw = c.polygon
                        if len(pts_raw) >= 4:
                            poly = np.array(
                                [(int(p.x * sx), int(p.y * sy)) for p in pts_raw],
                                np.int32)
                            cv2.polylines(annotated, [poly], True, (0, 220, 60), 3)
                            # Corner dots
                            for pt in poly:
                                cv2.circle(annotated, tuple(pt), 6, (0, 220, 60), -1)
                if found:
                    break   # stop as soon as we find something

            self.scan_results = found
            if not found:
                self.scan_error = "No barcode / QR found"
            self.image_disp = annotated
            return
        except ImportError:
            pass

        # ── Fallback: OpenCV QR detector ──────────────────────────────────────
        detector = cv2.QRCodeDetector()
        for variant_c, variant_g in self._preprocess_variants(img_rgb, gray):
            data, pts, _ = detector.detectAndDecode(variant_g)
            if data:
                tag = f"[QR] {data}"
                if tag not in found:
                    found.append(tag)
                    if pts is not None:
                        h0, w0 = img_rgb.shape[:2]
                        hv, wv = variant_g.shape[:2]
                        sx, sy = w0 / wv, h0 / hv
                        pts_i  = (pts[0] * np.array([sx, sy])).astype(int)
                        cv2.polylines(annotated, [pts_i], True, (0, 220, 60), 3)
                break

        self.scan_results = found
        self.scan_error   = "" if found else "No QR code found"
        self.image_disp   = annotated

    # ── document scanning ─────────────────────────────────────────────────────

    @staticmethod
    def _order_pts(pts):
        """Sort 4 points into TL, TR, BR, BL order."""
        pts = pts.astype(np.float32)
        s    = pts.sum(axis=1)
        diff = np.diff(pts, axis=1).flatten()
        return np.array([
            pts[np.argmin(s)],    # TL  (smallest x+y)
            pts[np.argmin(diff)], # TR  (smallest y-x)
            pts[np.argmax(s)],    # BR  (largest  x+y)
            pts[np.argmax(diff)], # BL  (largest  y-x)
        ], np.float32)

    @staticmethod
    def _is_valid_quad(approx, img_w, img_h, min_frac=0.10, max_frac=0.92):
        """Return True if the 4-point contour looks like a real document quad."""
        if len(approx) != 4:
            return False
        area = cv2.contourArea(approx)
        img_area = img_w * img_h
        if area < img_area * min_frac:
            return False
        # Reject quads that cover almost the entire image (= full frame)
        if area > img_area * max_frac:
            return False
        # Reject if any corner is right on the image border (within 2 %)
        margin_x = img_w * 0.02
        margin_y = img_h * 0.02
        pts = approx.reshape(4, 2).astype(np.float32)
        corners_on_edge = 0
        for pt in pts:
            if (pt[0] <= margin_x or pt[0] >= img_w - margin_x or
                    pt[1] <= margin_y or pt[1] >= img_h - margin_y):
                corners_on_edge += 1
        if corners_on_edge >= 3:
            return False
        # Must be convex
        hull = cv2.convexHull(approx)
        if len(hull) != 4:
            return False
        # Check that no interior angle is too acute (< 40 °) or too obtuse (> 140 °)
        for i in range(4):
            p1 = pts[(i - 1) % 4]
            p2 = pts[i]
            p3 = pts[(i + 1) % 4]
            v1 = p1 - p2;  v2 = p3 - p2
            cos_a = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-9)
            angle = np.degrees(np.arccos(np.clip(cos_a, -1, 1)))
            if angle < 40 or angle > 140:
                return False
        return True

    @staticmethod
    def _quad_score(approx, img_w, img_h):
        """Score a quad: prefer large area AND rectangular angles (close to 90°)."""
        pts = approx.reshape(4, 2).astype(np.float64)
        area = cv2.contourArea(approx)
        area_frac = area / (img_w * img_h)
        # Compute angle deviation from 90° for each corner
        angle_penalty = 0.0
        for i in range(4):
            v1 = pts[(i - 1) % 4] - pts[i]
            v2 = pts[(i + 1) % 4] - pts[i]
            cos_a = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-9)
            angle = np.degrees(np.arccos(np.clip(cos_a, -1, 1)))
            angle_penalty += abs(angle - 90.0)
        # Average angle deviation (0 = perfect rectangle)
        avg_dev = angle_penalty / 4.0
        # Score: area fraction weighted by rectangularity
        # max_dev=50 → 0 score, 0 dev → full score
        rect_score = max(0.0, 1.0 - avg_dev / 50.0)
        return area_frac * rect_score

    def _find_doc_contour(self, gray, h, w, img_rgb=None):
        """
        Multi-strategy search for the document quad.
        Works on a downscaled copy for speed, maps result back to full res.
        """
        SCALE = 800 / max(h, w)
        small = cv2.resize(gray, (int(w * SCALE), int(h * SCALE)))
        sh, sw = small.shape

        best = None
        best_score = 0.0

        def _consider(approx):
            """Evaluate a quad candidate and keep it if it's the best so far."""
            nonlocal best, best_score
            if not self._is_valid_quad(approx, sw, sh, min_frac=0.08, max_frac=0.92):
                return
            sc = self._quad_score(approx, sw, sh)
            if sc > best_score:
                best_score = sc
                best = approx

        def _try_contours(bin_img, close_sizes=(5, 7)):
            for k_size in close_sizes:
                kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (k_size, k_size))
                closed = cv2.morphologyEx(bin_img, cv2.MORPH_CLOSE, kernel)
                cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL,
                                           cv2.CHAIN_APPROX_SIMPLE)
                for cnt in sorted(cnts, key=cv2.contourArea, reverse=True)[:10]:
                    if cv2.contourArea(cnt) < sw * sh * 0.08:
                        break
                    peri = cv2.arcLength(cnt, True)
                    # Try approxPolyDP directly (NO convex hull)
                    for eps in [0.015, 0.02, 0.03, 0.04, 0.06, 0.08]:
                        approx = cv2.approxPolyDP(cnt, eps * peri, True)
                        if len(approx) == 4:
                            _consider(approx)
                            break

        def _try_hough(edge_img):
            """Find 4 dominant lines via Hough and intersect them."""
            lines = cv2.HoughLinesP(edge_img, 1, np.pi / 180, 80,
                                    minLineLength=sw // 6, maxLineGap=20)
            if lines is None or len(lines) < 4:
                return
            # Cluster lines into roughly horizontal and roughly vertical
            h_lines = []
            v_lines = []
            for l in lines:
                x1, y1, x2, y2 = l[0]
                angle = np.degrees(np.arctan2(y2 - y1, x2 - x1)) % 180
                length = np.hypot(x2 - x1, y2 - y1)
                if angle < 35 or angle > 145:
                    h_lines.append((x1, y1, x2, y2, length))
                elif 55 < angle < 125:
                    v_lines.append((x1, y1, x2, y2, length))
            if len(h_lines) < 2 or len(v_lines) < 2:
                return
            # Take top-2 horizontal (by y midpoint) and top-2 vertical (by x midpoint)
            h_lines.sort(key=lambda l: l[4], reverse=True)
            v_lines.sort(key=lambda l: l[4], reverse=True)
            # Pick best pair: one near top, one near bottom for horizontal
            h_by_y = sorted(h_lines[:8], key=lambda l: (l[1] + l[3]) / 2)
            v_by_x = sorted(v_lines[:8], key=lambda l: (l[0] + l[2]) / 2)
            if len(h_by_y) < 2 or len(v_by_x) < 2:
                return
            top_h = h_by_y[0]
            bot_h = h_by_y[-1]
            left_v = v_by_x[0]
            right_v = v_by_x[-1]

            def _line_intersect(l1, l2):
                x1, y1, x2, y2 = l1[:4]
                x3, y3, x4, y4 = l2[:4]
                denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
                if abs(denom) < 1e-6:
                    return None
                t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
                ix = x1 + t * (x2 - x1)
                iy = y1 + t * (y2 - y1)
                # Must be within image bounds (with margin)
                m = max(sw, sh) * 0.1
                if -m < ix < sw + m and -m < iy < sh + m:
                    return [ix, iy]
                return None

            corners = []
            for hl in [top_h, bot_h]:
                for vl in [left_v, right_v]:
                    pt = _line_intersect(hl, vl)
                    if pt is None:
                        return
                    corners.append(pt)
            quad = np.array(corners, dtype=np.float32).reshape(4, 1, 2).astype(np.int32)
            _consider(quad)

        # ── Pre-processing ───────────────────────────────────────────────
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        enhanced = clahe.apply(small)
        blur_s = cv2.GaussianBlur(enhanced, (0, 0), 2)
        sharp  = cv2.addWeighted(enhanced, 1.5, blur_s, -0.5, 0)

        # ── Strategy 1: Canny + contour approx (no convex hull) ──────────
        for blur_k in [3, 5, 9]:
            blurred = cv2.GaussianBlur(sharp, (blur_k, blur_k), 0)
            otsu_val, _ = cv2.threshold(blurred, 0, 255,
                                        cv2.THRESH_BINARY | cv2.THRESH_OTSU)
            for lo_f, hi_f in [(0.3, 1.0), (0.5, 1.0), (0.15, 0.6)]:
                edges = cv2.Canny(blurred, otsu_val * lo_f, otsu_val * hi_f)
                _try_contours(edges, close_sizes=(5, 7, 9))
                _try_hough(edges)

        # ── Strategy 2: Adaptive threshold ───────────────────────────────
        if best is None or best_score < 0.15:
            for block in [15, 25, 41]:
                adapt = cv2.adaptiveThreshold(
                    sharp, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY_INV, block, 4)
                _try_contours(adapt, close_sizes=(5, 7))

        # ── Strategy 3: Paper-whiteness mask (colour) ────────────────────
        if (best is None or best_score < 0.15) and img_rgb is not None:
            small_rgb = cv2.resize(img_rgb, (sw, sh))
            hsv = cv2.cvtColor(small_rgb, cv2.COLOR_RGB2HSV)
            for sat_max, val_min in [(40, 160), (55, 140)]:
                paper_mask = cv2.inRange(hsv,
                                         np.array([0, 0, val_min]),
                                         np.array([180, sat_max, 255]))
                k = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
                paper_mask = cv2.morphologyEx(paper_mask, cv2.MORPH_CLOSE, k,
                                              iterations=2)
                paper_mask = cv2.morphologyEx(paper_mask, cv2.MORPH_OPEN, k)
                _try_contours(paper_mask, close_sizes=(5, 7))

        # ── Strategy 4: Morphological gradient ───────────────────────────
        if best is None or best_score < 0.15:
            grad_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            gradient = cv2.morphologyEx(sharp, cv2.MORPH_GRADIENT, grad_k)
            _, grad_bin = cv2.threshold(gradient, 0, 255,
                                        cv2.THRESH_BINARY | cv2.THRESH_OTSU)
            _try_contours(grad_bin, close_sizes=(5, 7))

        if best is None:
            return None

        # Map back to full-resolution coordinates
        return (best.astype(np.float32) / SCALE).astype(np.int32)

    def _warp_and_enhance(self, img_rgb, contour):
        """Perspective-correct and produce a clean scanned appearance."""
        pts     = contour.reshape(4, 2)
        ordered = self._order_pts(pts)

        wA = np.linalg.norm(ordered[2] - ordered[3])
        wB = np.linalg.norm(ordered[1] - ordered[0])
        hA = np.linalg.norm(ordered[1] - ordered[2])
        hB = np.linalg.norm(ordered[0] - ordered[3])
        dw = max(int(max(wA, wB)), 1)
        dh = max(int(max(hA, hB)), 1)

        dst = np.array([[0, 0], [dw - 1, 0],
                        [dw - 1, dh - 1], [0, dh - 1]], np.float32)
        M      = cv2.getPerspectiveTransform(ordered, dst)
        warped = cv2.warpPerspective(img_rgb, M, (dw, dh))
        wgray  = cv2.cvtColor(warped, cv2.COLOR_RGB2GRAY)

        # ── Clean "scan" look ────────────────────────────────────────────────
        small_side = min(dw, dh)

        # 1. Denoise — bilateral preserves text edges while killing noise
        d = min(9, max(5, small_side // 300))
        denoised = cv2.bilateralFilter(wgray, d, sigmaColor=25, sigmaSpace=25)

        # 2. Estimate and remove background illumination using a large Gaussian
        #    This flattens shadows / uneven lighting without losing detail
        bg_k = max(51, (small_side // 8) | 1)
        bg   = cv2.GaussianBlur(denoised, (bg_k, bg_k), 0).astype(np.float32)
        normed = np.clip(denoised.astype(np.float32) / (bg + 1e-5) * 220, 0, 255)
        normed = normed.astype(np.uint8)

        # 3. Gentle CLAHE for even contrast
        tile  = max(8, small_side // 100)
        clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(tile, tile))
        enhanced = clahe.apply(normed)

        # 4. Sharpen lightly — unsharp mask keeps text crisp
        blur    = cv2.GaussianBlur(enhanced, (0, 0), 2.0)
        sharp   = cv2.addWeighted(enhanced, 1.4, blur, -0.4, 0)

        # 5. Final stretch to full 0-255 range
        mn, mx = sharp.min(), sharp.max()
        if mx > mn:
            sharp = ((sharp.astype(np.float32) - mn) / (mx - mn) * 255).astype(np.uint8)

        return cv2.cvtColor(sharp, cv2.COLOR_GRAY2RGB)

    def _scan_document(self, img_rgb):
        self.doc_error  = ""
        self.doc_result = None
        h, w = img_rgb.shape[:2]
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

        doc_contour = self._find_doc_contour(gray, h, w, img_rgb=img_rgb)
        annotated   = img_rgb.copy()

        if doc_contour is not None:
            # Draw a clean green quad over the detected document
            cv2.drawContours(annotated, [doc_contour], -1, (0, 220, 60), 3)
            # Draw corner circles for clarity
            for pt in doc_contour.reshape(4, 2):
                cv2.circle(annotated, tuple(pt.astype(int)), 8, (0, 220, 60), -1)
            try:
                self.doc_result = self._warp_and_enhance(img_rgb, doc_contour)
            except Exception as e:
                self.doc_error = f"Warp error: {e}"
        else:
            # ── Fallback: crop to the tightest bounding box of the largest contour
            blur  = cv2.GaussianBlur(gray, (5, 5), 0)
            _, thresh = cv2.threshold(blur, 0, 255,
                                      cv2.THRESH_BINARY | cv2.THRESH_OTSU)
            cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
            if cnts:
                best = max(cnts, key=cv2.contourArea)
                x, y, bw, bh = cv2.boundingRect(best)
                if bw * bh > w * h * 0.08:
                    fb_pts = np.array(
                        [[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]],
                        np.float32)
                    fb_cnt = fb_pts.reshape(-1, 1, 2).astype(np.int32)
                    cv2.rectangle(annotated, (x, y), (x + bw, y + bh),
                                  (255, 165, 0), 3)
                    try:
                        self.doc_result = self._warp_and_enhance(img_rgb, fb_cnt)
                        self.doc_error  = "Approx. border used"
                    except Exception:
                        self.doc_error = "Could not warp document"
                else:
                    self.doc_error = "No document edge detected"
            else:
                self.doc_error = "No document edge detected"

        self.image_disp = annotated

    # ── events ────────────────────────────────────────────────────────────────

    def handle_event(self, event):
        # ── Manual-adjust mode gets its own event path ────────────────────
        if self.mode == MODE_ADJUST:
            self._handle_adjust_event(event)
            return

        if event.type == pygame.MOUSEMOTION:
            if BOT.collidepoint(*event.pos):
                bx = event.pos[0] - BOT.left
                by = event.pos[1] - BOT.top
                self.hover = None
                self._do_hover(bx, by)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if BOT.collidepoint(*event.pos):
                bx = event.pos[0] - BOT.left
                by = event.pos[1] - BOT.top
                self._do_click(bx, by)

    def _btn_rects(self):
        r0 = pygame.Rect(BTN_PAD,            BTN_Y, BTN_W, BTN_H)
        r1 = pygame.Rect(BTN_PAD*2 + BTN_W, BTN_Y, BTN_W, BTN_H)
        return r0, r1

    def _exit_rect(self):
        return pygame.Rect(16, BOT.height - FOOT_H + 8, 110, FOOT_H - 16)

    def _save_rect(self):
        """Save button — only visible in DOC mode, left of Scan Again."""
        return pygame.Rect(BOT.width - 328, BOT.height - FOOT_H + 8, 158, FOOT_H - 16)

    def _adjust_rect(self):
        """Adjust edges button — doc mode, between Back and Save."""
        return pygame.Rect(136, BOT.height - FOOT_H + 8, 148, FOOT_H - 16)

    def _save_document(self):
        """Open a save-file dialog and write the scanned image."""
        if self.doc_result is None:
            self.save_status = "Nothing to save"
            return
        path = utils.save_file_dialog(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"),
                       ("JPEG image", "*.jpg"),
                       ("All files",  "*.*")],
            initialfile="scanned_document.png",
            title="Save scanned document")
        if not path:
            self.save_status = "Save cancelled"
            return
        try:
            bgr = cv2.cvtColor(self.doc_result, cv2.COLOR_RGB2BGR)
            cv2.imwrite(path, bgr)
            # Just show the filename, not the full path
            import os as _os
            self.save_status = f"Saved: {_os.path.basename(path)}"
        except Exception as e:
            self.save_status = f"Error: {e}"

    def _do_hover(self, x, y):
        if self.mode == MODE_HOME:
            for i, r in enumerate(self._btn_rects()):
                if r.collidepoint(x, y):
                    self.hover = ("btn", i); return
        if self._exit_rect().collidepoint(x, y):
            self.hover = "exit"
        elif self.mode == MODE_DOC and self._save_rect().collidepoint(x, y):
            self.hover = "save"
        elif self.mode == MODE_DOC and self._adjust_rect().collidepoint(x, y):
            self.hover = "adjust"
        else:
            self.hover = None

    def _do_click(self, x, y):
        if self._exit_rect().collidepoint(x, y):
            self.mode = MODE_HOME
            self.scan_results = []; self.scan_error = ""
            self.doc_result   = None; self.doc_error = ""
            self.image_orig   = None; self.image_disp = None
            return

        if self.mode == MODE_HOME:
            r0, r1 = self._btn_rects()
            if r0.collidepoint(x, y):
                self.mode = MODE_BARCODE
                img = self._open_dialog()
                if img is not None:
                    self.image_orig = img
                    self._scan_barcode(img)
                else:
                    self.mode = MODE_HOME
            elif r1.collidepoint(x, y):
                self.mode = MODE_DOC
                img = self._open_dialog()
                if img is not None:
                    self.image_orig = img
                    self._scan_document(img)
                else:
                    self.mode = MODE_HOME
        elif self.mode in (MODE_BARCODE, MODE_DOC):
            # Save button (doc mode only)
            if self.mode == MODE_DOC and self._save_rect().collidepoint(x, y):
                self._save_document()
                return
            # Adjust edges button (doc mode only)
            if self.mode == MODE_DOC and self._adjust_rect().collidepoint(x, y):
                self._enter_adjust_mode()
                return
            # "Scan Again" area — right side of footer
            again = pygame.Rect(BOT.width - 160, BOT.height - FOOT_H + 8,
                                148, FOOT_H - 16)
            if again.collidepoint(x, y):
                self.save_status = ""
                img = self._open_dialog()
                if img is not None:
                    self.image_orig = img
                    if self.mode == MODE_BARCODE:
                        self._scan_barcode(img)
                    else:
                        self._scan_document(img)

    # ── draw entry ────────────────────────────────────────────────────────────

    def draw(self, surface):
        self._init_fonts()
        if self.mode == MODE_ADJUST:
            self._draw_adjust_top(surface)
            bs = pygame.Surface((BOT.width, BOT.height))
            bs.fill(DSI_BG)
            self._draw_adjust_bot(bs)
            surface.blit(bs, BOT.topleft)
            pygame.draw.rect(surface, DSI_BLACK, BOT, 4)
            return
        self._draw_top(surface)
        bs = pygame.Surface((BOT.width, BOT.height))
        bs.fill(DSI_BG)
        if self.mode == MODE_HOME:
            self._draw_home(bs)
        elif self.mode == MODE_BARCODE:
            self._draw_result_screen(bs, barcode=True)
        else:
            self._draw_result_screen(bs, barcode=False)
        surface.blit(bs, BOT.topleft)
        pygame.draw.rect(surface, DSI_BLACK, BOT, 4)

    # ── top screen ────────────────────────────────────────────────────────────

    def _draw_top(self, surface):
        ts = pygame.Surface((TOP.width, TOP.height))
        ts.fill((20, 20, 28))   # dark viewfinder

        if self.mode == MODE_HOME:
            # Decorative viewfinder cross
            cx, cy = TOP.width//2, TOP.height//2
            pygame.draw.line(ts, DSI_TAB_ACT, (cx,cy-80),(cx,cy+80), 2)
            pygame.draw.line(ts, DSI_TAB_ACT, (cx-80,cy),(cx+80,cy), 2)
            for ox,oy,dx,dy in [(-90,-90,20,0),(-90,-90,0,20),
                                  (90,-90,-20,0),(90,-90,0,20),
                                  (-90,90,20,0),(-90,90,0,-20),
                                  (90,90,-20,0),(90,90,0,-20)]:
                pygame.draw.line(ts, DSI_TAB_ACT,
                    (cx+ox,cy+oy),(cx+ox+dx,cy+oy+dy), 3)
            _txt(ts, self._fT, "DSi Scanner", DSI_TAB_ACT, TOP.width//2, 50)
            _txt(ts, self._fS, "Choose a mode below", DSI_GRAY, TOP.width//2, 80)

        elif self.image_disp is not None:
            # Show annotated image
            img = self.image_disp
            ih, iw = img.shape[:2]
            scale = min((TOP.width-20)/iw, (TOP.height-20)/ih)
            nw, nh = int(iw*scale), int(ih*scale)
            disp = cv2.resize(img, (nw, nh))
            surf = pygame.surfarray.make_surface(disp.swapaxes(0,1))
            ts.blit(surf, surf.get_rect(center=(TOP.width//2, TOP.height//2)))

            if self.mode == MODE_BARCODE:
                # Overlay success/fail badge top-left
                if self.scan_results:
                    pygame.draw.rect(ts, DSI_GREEN, (8, 8, 120, 28))
                    _txt(ts, self._fS, "DECODED", DSI_WHITE, 68, 22)
                elif self.scan_error:
                    pygame.draw.rect(ts, DSI_RED, (8, 8, 120, 28))
                    _txt(ts, self._fS, "NO CODE", DSI_WHITE, 68, 22)

        elif self.image_orig is None and self.mode != MODE_HOME:
            _txt(ts, self._fS, "No image loaded", DSI_GRAY, TOP.width//2, TOP.height//2)

        surface.blit(ts, TOP.topleft)
        pygame.draw.rect(surface, DSI_BLACK, TOP, 4)

    # ── home bottom screen ────────────────────────────────────────────────────

    def _draw_home(self, surf):
        self._draw_tab_bar(surf, active=0)

        r0, r1 = self._btn_rects()

        for i, (r, title, sub, draw_icon) in enumerate([
            (r0, "Barcode", "QR / Code",  _draw_qr_icon),
            (r1, "Document","Scan & Warp", _draw_doc_icon),
        ]):
            hov  = self.hover == ("btn", i)
            bg   = DSI_BTN_SEL  if hov else DSI_BTN_BG
            bdr  = DSI_BTN_HBDR if hov else DSI_BTN_BDR
            bdrw = 3            if hov else 2
            pygame.draw.rect(surf, bg,  r, border_radius=12)
            pygame.draw.rect(surf, bdr, r, bdrw, border_radius=12)

            icon_y = r.y + r.h // 3
            draw_icon(surf, r.centerx, icon_y, 80)

            _txt(surf, self._fB, title, DSI_DARK,   r.centerx, r.y + r.h*63//100)
            _txt(surf, self._fS, sub,   DSI_TAB_ACT, r.centerx, r.y + r.h*80//100)

        self._draw_footer(surf, right_label=None)

    # ── result / scan bottom screen ───────────────────────────────────────────

    def _draw_result_screen(self, surf, barcode):
        tab_idx = 0 if barcode else 1
        self._draw_tab_bar(surf, active=tab_idx)

        content_y = TAB_H + 10
        content_h = BOT.height - TAB_H - FOOT_H - 10

        if barcode:
            self._draw_barcode_results(surf, content_y, content_h)
        else:
            self._draw_doc_results(surf, content_y, content_h)

        self._draw_footer(surf, right_label="Scan Again",
                          show_save=not barcode)

    def _draw_barcode_results(self, surf, y0, avail_h):
        # Result panel
        panel = pygame.Rect(14, y0, BOT.width - 28, avail_h - 8)
        pygame.draw.rect(surf, DSI_RESULT, panel, border_radius=10)
        pygame.draw.rect(surf, DSI_TAB_ACT, panel, 2, border_radius=10)

        if self.scan_error and not self.scan_results:
            _txt(surf, self._fB, self.scan_error, DSI_RED,
                 panel.centerx, panel.centery)
            _txt(surf, self._fS, "Try another image", DSI_GRAY,
                 panel.centerx, panel.centery + 28)
            return

        ty = panel.y + 16
        for line in self.scan_results[:8]:
            # Wrap long lines
            max_w = panel.width - 20
            words  = line
            rendered = self._fS.render(words, True, DSI_TAB_ACT)
            if rendered.get_width() <= max_w:
                surf.blit(rendered, (panel.x+10, ty))
                ty += 22
            else:
                # hard-truncate with ellipsis
                for chunk_len in range(len(words), 0, -1):
                    t = self._fS.render(words[:chunk_len]+"…", True, DSI_TAB_ACT)
                    if t.get_width() <= max_w:
                        surf.blit(t, (panel.x+10, ty)); ty += 22; break
            if ty > panel.bottom - 20:
                break

    def _draw_doc_results(self, surf, y0, avail_h):
        # Show small document preview if available
        pw = (BOT.width - 28) // 2 - 4
        ph = avail_h - 8

        # Left: annotated original
        lp = pygame.Rect(14, y0, pw, ph)
        pygame.draw.rect(surf, DSI_RESULT, lp, border_radius=10)
        pygame.draw.rect(surf, DSI_GRAY,   lp, 2, border_radius=10)
        if self.image_disp is not None:
            sc = min((pw-8)/self.image_disp.shape[1],
                     (ph-8)/self.image_disp.shape[0])
            nw, nh = int(self.image_disp.shape[1]*sc), int(self.image_disp.shape[0]*sc)
            t = cv2.resize(self.image_disp, (nw,nh))
            ts = pygame.surfarray.make_surface(t.swapaxes(0,1))
            surf.blit(ts, ts.get_rect(center=lp.center))
        _txt(surf, self._fS, "Original", DSI_GRAY, lp.centerx, lp.bottom-12)

        # Right: scanned / warped doc
        rp = pygame.Rect(14+pw+8, y0, pw, ph)
        pygame.draw.rect(surf, DSI_RESULT, rp, border_radius=10)
        pygame.draw.rect(surf, DSI_TAB_ACT, rp, 2, border_radius=10)
        if self.doc_result is not None:
            sc = min((pw-8)/self.doc_result.shape[1],
                     (ph-8)/self.doc_result.shape[0])
            nw, nh = int(self.doc_result.shape[1]*sc), int(self.doc_result.shape[0]*sc)
            t = cv2.resize(self.doc_result, (nw,nh))
            ts = pygame.surfarray.make_surface(t.swapaxes(0,1))
            surf.blit(ts, ts.get_rect(center=rp.center))
        elif self.doc_error:
            _txt(surf, self._fS, self.doc_error, DSI_RED, rp.centerx, rp.centery)
        _txt(surf, self._fS, "Scanned", DSI_TAB_ACT, rp.centerx, rp.bottom-12)

    # ── shared chrome ─────────────────────────────────────────────────────────

    def _draw_tab_bar(self, surf, active=0):
        """DSi-style tab bar: dark strip, active tab teal pill."""
        pygame.draw.rect(surf, DSI_DARK, (0, 0, BOT.width, TAB_H))
        pygame.draw.line(surf, DSI_TAB_ACT, (0, TAB_H), (BOT.width, TAB_H), 2)

        labels = ["📷 Scanner", "SD Card"]
        tw = (BOT.width - 30) // 2

        for i, lbl in enumerate(labels):
            r = pygame.Rect(10 + i*(tw+10), 6, tw, TAB_H - 12)
            if i == active:
                pygame.draw.rect(surf, DSI_TAB_ACT, r, border_radius=6)
                _txt(surf, self._fB, lbl, DSI_DARK, r.centerx, r.centery)
            else:
                pygame.draw.rect(surf, (50, 50, 60), r, border_radius=6)
                _txt(surf, self._fB, lbl, DSI_TAB_IN, r.centerx, r.centery)

    def _draw_footer(self, surf, right_label, show_save=False):
        y0 = BOT.height - FOOT_H
        pygame.draw.rect(surf, DSI_DARK, (0, y0, BOT.width, FOOT_H))
        pygame.draw.line(surf, DSI_TAB_ACT, (0, y0), (BOT.width, y0), 2)

        # Exit / Back (left)
        ex = self._exit_rect()
        is_exit = self.hover == "exit"
        bg  = DSI_TAB_ACT if is_exit else (60, 60, 72)
        bdr = DSI_WHITE   if is_exit else DSI_GRAY
        pygame.draw.rect(surf, bg,  ex, border_radius=8)
        pygame.draw.rect(surf, bdr, ex, 2, border_radius=8)
        label = "Back" if self.mode != MODE_HOME else "Exit"
        _txt(surf, self._fB, label, DSI_WHITE, ex.centerx, ex.centery)

        # Save button (doc mode)
        if show_save:
            sv = self._save_rect()
            can_save   = self.doc_result is not None
            is_hov_sv  = self.hover == "save"
            sv_bg  = DSI_TAB_ACT if is_hov_sv else ((50, 120, 80) if can_save else (50, 50, 60))
            sv_bdr = DSI_WHITE   if is_hov_sv else (DSI_GREEN if can_save else DSI_GRAY)
            pygame.draw.rect(surf, sv_bg,  sv, border_radius=8)
            pygame.draw.rect(surf, sv_bdr, sv, 2, border_radius=8)
            sv_col = DSI_WHITE if can_save else DSI_GRAY
            _txt(surf, self._fS, "💾 Save", sv_col, sv.centerx, sv.centery)

            # Save status message centred above footer
            if self.save_status:
                st = self._fS.render(self.save_status, True, DSI_TAB_ACT)
                surf.blit(st, st.get_rect(centerx=BOT.width // 2,
                                          bottom=y0 - 4))

            # Adjust Edges button
            adj = self._adjust_rect()
            is_hov_adj = self.hover == "adjust"
            adj_bg  = LAVENDER if is_hov_adj else (80, 70, 100)
            adj_bdr = DSI_WHITE if is_hov_adj else LAVENDER_DK
            pygame.draw.rect(surf, adj_bg,  adj, border_radius=8)
            pygame.draw.rect(surf, adj_bdr, adj, 2, border_radius=8)
            _txt(surf, self._fS, "Adjust", DSI_WHITE, adj.centerx, adj.centery)

        # Right action (Scan Again)
        if right_label:
            rx = pygame.Rect(BOT.width - 160, y0 + 8, 148, FOOT_H - 16)
            pygame.draw.rect(surf, (60, 60, 72), rx, border_radius=8)
            pygame.draw.rect(surf, DSI_GRAY,     rx, 2, border_radius=8)
            _txt(surf, self._fS, right_label, DSI_WHITE, rx.centerx, rx.centery)

    # ── Manual edge adjustment mode ───────────────────────────────────────────

    def _enter_adjust_mode(self):
        """Switch to adjust mode. Initialise quad from the detected contour."""
        if self.image_orig is None:
            return
        h, w = self.image_orig.shape[:2]
        gray = cv2.cvtColor(self.image_orig, cv2.COLOR_RGB2GRAY)
        contour = self._find_doc_contour(gray, h, w, img_rgb=self.image_orig)
        if contour is not None:
            pts = contour.reshape(4, 2).astype(np.float32)
        else:
            # Default: 10 % margin rectangle
            mx, my = w * 0.1, h * 0.1
            pts = np.array([[mx, my], [w - mx, my],
                            [w - mx, h - my], [mx, h - my]], np.float32)
        self._adj_quad = self._order_pts(pts)
        self._adj_drag = -1
        self.hover = None
        self.mode  = MODE_ADJUST
        self._adj_update_preview()

    def _adj_update_preview(self):
        """Warp current quad and store preview."""
        if self._adj_quad is None or self.image_orig is None:
            self._adj_preview = None
            return
        try:
            quad_int = self._adj_quad.reshape(4, 1, 2).astype(np.int32)
            self._adj_preview = self._warp_and_enhance(self.image_orig, quad_int)
        except Exception:
            self._adj_preview = None

    def _adj_accept_rect(self):
        """Glossy Accept button rect (relative to BOT)."""
        bw, bh = 200, 48
        return pygame.Rect((BOT.width - bw) // 2,
                           BOT.height - FOOT_H - bh - 16, bw, bh)

    def _adj_cancel_rect(self):
        return pygame.Rect(16, BOT.height - FOOT_H + 8, 110, FOOT_H - 16)

    # ── Coordinate mapping: full-res image <-> BOT display ────────────────────

    def _adj_img_layout(self):
        """Return (img_rect, scale) for the image in the bottom panel."""
        if self.image_orig is None:
            return pygame.Rect(0, 0, 1, 1), 1.0
        ih, iw = self.image_orig.shape[:2]
        pad = 12
        avail_w = BOT.width - pad * 2
        avail_h = BOT.height - FOOT_H - pad * 2 - 70  # room for button
        sc = min(avail_w / iw, avail_h / ih, 1.0)
        nw, nh = int(iw * sc), int(ih * sc)
        x0 = (BOT.width - nw) // 2
        y0 = pad + 4
        return pygame.Rect(x0, y0, nw, nh), sc

    def _adj_fullres_to_bot(self, pt):
        """Convert full-res image point to BOT-surface coords."""
        r, sc = self._adj_img_layout()
        return (r.x + pt[0] * sc, r.y + pt[1] * sc)

    def _adj_bot_to_fullres(self, bx, by):
        """Convert BOT-surface coords to full-res image coords."""
        r, sc = self._adj_img_layout()
        return ((bx - r.x) / sc, (by - r.y) / sc)

    def _handle_adjust_event(self, event):
        CORNER_R = 18  # grab radius in BOT coords

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not BOT.collidepoint(*event.pos):
                return
            bx = event.pos[0] - BOT.left
            by = event.pos[1] - BOT.top

            # Check Accept
            if self._adj_accept_rect().collidepoint(bx, by):
                self._adj_accept()
                return
            # Check Cancel
            if self._adj_cancel_rect().collidepoint(bx, by):
                self.mode = MODE_DOC
                return

            # Toggle model: click corner to select, click again to place
            if self._adj_drag >= 0:
                # A corner is already selected → place it here and deselect
                if self.image_orig is not None:
                    fx, fy = self._adj_bot_to_fullres(bx, by)
                    h, w = self.image_orig.shape[:2]
                    fx = np.clip(fx, 0, w - 1)
                    fy = np.clip(fy, 0, h - 1)
                    self._adj_quad[self._adj_drag] = [fx, fy]
                self._adj_drag = -1
                self._adj_update_preview()
                return

            # No corner selected → try to pick one
            for i in range(4):
                sx, sy = self._adj_fullres_to_bot(self._adj_quad[i])
                if (bx - sx) ** 2 + (by - sy) ** 2 < CORNER_R ** 2:
                    self._adj_drag = i
                    return

        elif event.type == pygame.MOUSEMOTION:
            if self._adj_drag >= 0 and self.image_orig is not None:
                bx = event.pos[0] - BOT.left
                by = event.pos[1] - BOT.top
                fx, fy = self._adj_bot_to_fullres(bx, by)
                h, w = self.image_orig.shape[:2]
                fx = np.clip(fx, 0, w - 1)
                fy = np.clip(fy, 0, h - 1)
                self._adj_quad[self._adj_drag] = [fx, fy]
            # Hover tracking
            if BOT.collidepoint(*event.pos):
                bx = event.pos[0] - BOT.left
                by = event.pos[1] - BOT.top
                if self._adj_accept_rect().collidepoint(bx, by):
                    self.hover = "accept"
                elif self._adj_cancel_rect().collidepoint(bx, by):
                    self.hover = "cancel"
                else:
                    self.hover = None

    def _adj_accept(self):
        """Accept the manually adjusted quad, warp, and go back to DOC."""
        self._adj_update_preview()
        if self._adj_preview is not None:
            self.doc_result = self._adj_preview
            self.doc_error  = ""
            # Rebuild annotated display with the new quad
            annotated = self.image_orig.copy()
            quad_int = self._adj_quad.reshape(4, 1, 2).astype(np.int32)
            cv2.drawContours(annotated, [quad_int], -1, (0, 220, 60), 3)
            for pt in self._adj_quad:
                cv2.circle(annotated, (int(pt[0]), int(pt[1])), 8, (0, 220, 60), -1)
            self.image_disp = annotated
        self.mode = MODE_DOC

    # ── Adjust-mode drawing ───────────────────────────────────────────────────

    def _draw_adjust_top(self, surface):
        """Top screen: live warp preview of the adjusted document."""
        ts = pygame.Surface((TOP.width, TOP.height))
        ts.fill((20, 20, 28))

        if self._adj_preview is not None:
            ih, iw = self._adj_preview.shape[:2]
            sc = min((TOP.width - 20) / iw, (TOP.height - 40) / ih, 1.0)
            nw, nh = int(iw * sc), int(ih * sc)
            disp = cv2.resize(self._adj_preview, (nw, nh))
            surf = pygame.surfarray.make_surface(disp.swapaxes(0, 1))
            ts.blit(surf, surf.get_rect(center=(TOP.width // 2,
                                                TOP.height // 2)))
        else:
            _txt(ts, self._fS, "Drag corners to adjust",
                 DSI_GRAY, TOP.width // 2, TOP.height // 2)

        # Title badge
        badge_w = 240
        pygame.draw.rect(ts, (0, 0, 0), (TOP.width // 2 - badge_w // 2,
                                          TOP.height - 32, badge_w, 24),
                         border_radius=6)
        _txt(ts, self._fS, "PREVIEW", DSI_TAB_ACT,
             TOP.width // 2, TOP.height - 20)

        surface.blit(ts, TOP.topleft)
        pygame.draw.rect(surface, DSI_BLACK, TOP, 4)

    def _draw_adjust_bot(self, surf):
        """Bottom screen: image with draggable quad corners + Accept button."""
        # Draw image
        if self.image_orig is not None:
            r, sc = self._adj_img_layout()
            ih, iw = self.image_orig.shape[:2]
            nw, nh = int(iw * sc), int(ih * sc)
            disp = cv2.resize(self.image_orig, (nw, nh))
            img_surf = pygame.surfarray.make_surface(disp.swapaxes(0, 1))
            surf.blit(img_surf, (r.x, r.y))

            # Draw quad overlay
            if self._adj_quad is not None:
                pts_scr = []
                for pt in self._adj_quad:
                    sx, sy = self._adj_fullres_to_bot(pt)
                    pts_scr.append((int(sx), int(sy)))
                # Semi-transparent fill
                overlay = pygame.Surface((BOT.width, BOT.height), pygame.SRCALPHA)
                pygame.draw.polygon(overlay, (65, 182, 178, 40), pts_scr)
                pygame.draw.polygon(overlay, (65, 182, 178, 200), pts_scr, 3)
                surf.blit(overlay, (0, 0))

                # Draw lines between corners
                for i in range(4):
                    p1 = pts_scr[i]
                    p2 = pts_scr[(i + 1) % 4]
                    pygame.draw.line(surf, DSI_TAB_ACT, p1, p2, 3)

                # Corner handles
                for i, (sx, sy) in enumerate(pts_scr):
                    is_dragging = (i == self._adj_drag)
                    outer_r = 14 if is_dragging else 11
                    inner_r = 8  if is_dragging else 6
                    pygame.draw.circle(surf, DSI_WHITE, (sx, sy), outer_r)
                    pygame.draw.circle(surf, DSI_TAB_ACT, (sx, sy), inner_r)
                    if is_dragging:
                        pygame.draw.circle(surf, DSI_WHITE, (sx, sy), 3)

        # ── Footer bar ────────────────────────────────────────────────────
        y0 = BOT.height - FOOT_H
        pygame.draw.rect(surf, DSI_DARK, (0, y0, BOT.width, FOOT_H))
        pygame.draw.line(surf, LAVENDER, (0, y0), (BOT.width, y0), 2)

        # Cancel button (left)
        cr = self._adj_cancel_rect()
        is_hov_c = self.hover == "cancel"
        c_bg  = LAVENDER_DK if is_hov_c else (60, 60, 72)
        c_bdr = DSI_WHITE if is_hov_c else DSI_GRAY
        pygame.draw.rect(surf, c_bg,  cr, border_radius=8)
        pygame.draw.rect(surf, c_bdr, cr, 2, border_radius=8)
        _txt(surf, self._fB, "Cancel", DSI_WHITE, cr.centerx, cr.centery)

        # ── Glossy lavender "Accept" button ───────────────────────────────
        ar = self._adj_accept_rect()
        is_hov_a = self.hover == "accept"

        # Base rounded rect
        base_col = LAVENDER_LT if is_hov_a else LAVENDER
        pygame.draw.rect(surf, base_col, ar, border_radius=14)

        # Glossy highlight: lighter strip on top half
        gloss_r = pygame.Rect(ar.x + 3, ar.y + 3,
                              ar.width - 6, ar.height // 2 - 2)
        gloss = pygame.Surface((gloss_r.width, gloss_r.height), pygame.SRCALPHA)
        gloss.fill((255, 255, 255, 70 if is_hov_a else 50))
        surf.blit(gloss, gloss_r.topleft)

        # White outline
        pygame.draw.rect(surf, DSI_WHITE, ar, 3, border_radius=14)

        # Inner subtle shadow at bottom
        shadow_r = pygame.Rect(ar.x + 4, ar.y + ar.height // 2,
                               ar.width - 8, ar.height // 2 - 4)
        shadow = pygame.Surface((shadow_r.width, shadow_r.height), pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 25))
        surf.blit(shadow, shadow_r.topleft)

        # Text
        _txt(surf, self._fB, "Accept", DSI_WHITE, ar.centerx, ar.centery)

        # Hint
        _txt(surf, self._fS, "Drag corners to reframe",
             DSI_GRAY, BOT.width // 2, y0 - 8)
