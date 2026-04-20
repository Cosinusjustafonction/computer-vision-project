"""
app_deblur.py  —  Plate Deblurring app in DSi Camera aesthetic.

Visual identity:
  - Dark teal / charcoal background (#1A2E30 / #0E1C1E)
  - Camera viewfinder frame with corner brackets
  - Shutter button, exposure bar, lens UI elements
  - Before/after split view framed as two "camera shots"
  - Shutter animation flash on deblur
"""

import pygame
import math
from base_app import BaseApp
from font_manager import render as frender
from constants import DSI_W, DSI_H, COL_WHITE, COL_BLACK

# DSi Camera palette
CAM_BG        = ( 14,  28,  30)   # dark teal body
CAM_PANEL     = ( 22,  42,  46)   # slightly lighter panel
CAM_BORDER    = ( 40,  80,  85)   # teal border
CAM_ACCENT    = ( 60, 200, 180)   # bright teal accent
CAM_ACCENT2   = (109,  26,  42)   # wine red accent
CAM_BRIGHT    = (200, 240, 235)
CAM_DIM       = ( 60,  90,  92)
CAM_GREY      = (100, 120, 122)
CAM_FLASH     = (255, 255, 255)
CAM_EXP_BG    = ( 30,  55,  58)
CAM_EXP_FILL  = ( 80, 200, 185)
CAM_BTN       = ( 30,  55,  58)
CAM_BTN_PRESS = (109,  26,  42)


class DeblurApp(BaseApp):

    def __init__(self):
        self._k_value    = 0.5       # Wiener K slider  0..1
        self._angle      = 0.5       # blur angle       0..1
        self._length     = 0.3       # blur length      0..1
        self._processing = False
        self._progress   = 0.0
        self._done       = False
        self._flash_t    = 0.0       # shutter flash  (counts down)
        self._anim_t     = 0.0
        self._show_before= True      # toggle before/after on top

    # ── BaseApp overrides ────────────────────────────────────────────────────

    def update(self, dt: float):
        self._anim_t += dt
        if self._flash_t > 0:
            self._flash_t = max(0.0, self._flash_t - dt * 4)
        if self._processing:
            self._progress = min(1.0, self._progress + dt * 0.5)
            if self._progress >= 1.0:
                self._processing = False
                self._done       = True
                self._flash_t    = 1.0

    def handle_key(self, event: pygame.event.Event):
        if event.key == pygame.K_RETURN:
            self._start_deblur()
        elif event.key == pygame.K_SPACE:
            self._show_before = not self._show_before
        elif event.key == pygame.K_UP:
            self._k_value = min(1.0, self._k_value + 0.05)
        elif event.key == pygame.K_DOWN:
            self._k_value = max(0.0, self._k_value - 0.05)

    def handle_mouse(self, event: pygame.event.Event):
        x, y = event.pos
        # Shutter button
        if _SHUTTER_BTN.collidepoint(x, y):
            self._start_deblur()
        # K slider
        if _K_SLIDER_RECT.collidepoint(x, y):
            self._k_value = (x - _K_SLIDER_RECT.left) / _K_SLIDER_RECT.width
        # Angle slider
        if _ANG_SLIDER_RECT.collidepoint(x, y):
            self._angle = (x - _ANG_SLIDER_RECT.left) / _ANG_SLIDER_RECT.width
        # Toggle before/after
        if _TOGGLE_BTN.collidepoint(x, y):
            self._show_before = not self._show_before

    def draw(self, top: pygame.Surface, bot: pygame.Surface):
        self._draw_top(top)
        self._draw_bot(bot)

    def _start_deblur(self):
        if not self._processing:
            self._processing = True
            self._done       = False
            self._progress   = 0.0

    # ── Top screen: viewfinder / before-after ─────────────────────────────

    def _draw_top(self, surf: pygame.Surface):
        surf.fill(CAM_BG)

        # Gradient background
        self.fill_gradient(surf, (14, 28, 30), (8, 18, 20))

        # ── Status bar ────────────────────────────────────────────────────────
        pygame.draw.rect(surf, CAM_PANEL, pygame.Rect(0, 0, DSI_W, 14))
        mode_lbl = frender("WIENER DEBLUR", 6, CAM_ACCENT)
        surf.blit(mode_lbl, (4, 3))
        k_lbl = frender(f"K={self._k_value:.2f}", 6, CAM_DIM)
        surf.blit(k_lbl, (DSI_W - k_lbl.get_width() - 4, 3))

        # ── Before/After split framed as camera shots ─────────────────────────
        if self._done:
            # Before shot (left)
            bef = pygame.Rect(6, 18, DSI_W//2 - 10, DSI_H - 34)
            self._draw_camera_shot(surf, bef, "BEFORE", blurred=True)
            # After shot (right)
            aft = pygame.Rect(DSI_W//2 + 4, 18, DSI_W//2 - 10, DSI_H - 34)
            self._draw_camera_shot(surf, aft, "AFTER",  blurred=False)
        else:
            # Full-width viewfinder
            vf = pygame.Rect(8, 18, DSI_W - 16, DSI_H - 34)
            self._draw_viewfinder(surf, vf)

        # ── Bottom status strip ───────────────────────────────────────────────
        pygame.draw.rect(surf, CAM_PANEL, pygame.Rect(0, DSI_H - 14, DSI_W, 14))
        if self._processing:
            pb_w = int((DSI_W - 20) * self._progress)
            pygame.draw.rect(surf, CAM_EXP_BG,
                             pygame.Rect(10, DSI_H - 10, DSI_W - 20, 6),
                             border_radius=3)
            if pb_w > 0:
                pygame.draw.rect(surf, CAM_EXP_FILL,
                                 pygame.Rect(10, DSI_H - 10, pb_w, 6),
                                 border_radius=3)
            pct = frender(f"{int(self._progress*100)}%", 5, CAM_BRIGHT)
            surf.blit(pct, pct.get_rect(centerx=DSI_W//2, centery=DSI_H - 7))
        else:
            msg = "SPACE=Toggle" if self._done else "ENTER=Deblur"
            hint = frender(msg, 5, CAM_DIM)
            surf.blit(hint, hint.get_rect(centerx=DSI_W//2, centery=DSI_H - 7))

        # Shutter flash overlay
        if self._flash_t > 0:
            alpha = int(255 * self._flash_t)
            fl = pygame.Surface((DSI_W, DSI_H), pygame.SRCALPHA)
            fl.fill((255, 255, 255, alpha))
            surf.blit(fl, (0, 0))

    def _draw_viewfinder(self, surf, vf):
        pygame.draw.rect(surf, CAM_PANEL,  vf, border_radius=4)
        pygame.draw.rect(surf, CAM_BORDER, vf, 1, border_radius=4)
        # Blur simulation (horizontal smear lines)
        for dy in range(0, vf.height, 6):
            x0 = vf.left + 4
            x1 = vf.right - 4
            alpha = 90 + int(40 * math.sin(self._anim_t + dy * 0.3))
            shade = (40 + dy, 55 + dy//2, 58 + dy//2)
            pygame.draw.line(surf, shade, (x0, vf.top + dy), (x1, vf.top + dy))
        # Corner brackets
        _camera_bracket(surf, vf.left,  vf.top,    CAM_ACCENT)
        _camera_bracket(surf, vf.right, vf.top,    CAM_ACCENT, flip_x=True)
        _camera_bracket(surf, vf.right, vf.bottom, CAM_ACCENT, flip_x=True, flip_y=True)
        _camera_bracket(surf, vf.left,  vf.bottom, CAM_ACCENT, flip_y=True)

        # Centre crosshair
        cx, cy = vf.centerx, vf.centery
        for dx, dy in [(-8, 0),(8, 0),(0, -8),(0, 8)]:
            pygame.draw.line(surf, CAM_ACCENT,
                             (cx + dx//2, cy + dy//2), (cx + dx, cy + dy), 1)
        if not self._done:
            lbl = frender("LOAD PLATE", 6, CAM_DIM)
            surf.blit(lbl, lbl.get_rect(center=(cx, cy + 16)))

    def _draw_camera_shot(self, surf, rect, label, blurred):
        """Draw a framed 'photo' rectangle."""
        # Film frame border
        pygame.draw.rect(surf, (5, 5, 5), rect.inflate(4, 4), border_radius=5)
        pygame.draw.rect(surf, CAM_PANEL, rect, border_radius=3)
        # Content
        inner = rect.inflate(-4, -4)
        for dy in range(0, inner.height, 4):
            shade = (30 + dy//2, 40 + dy//2, 42 + dy//2)
            pygame.draw.line(surf, shade,
                             (inner.left, inner.top + dy), (inner.right, inner.top + dy))
        if blurred:
            # Horizontal smear
            for dy in range(0, inner.height, 2):
                blur_col = (50, 70, 72)
                length   = inner.width - 10
                pygame.draw.line(surf, blur_col,
                                 (inner.left + 5, inner.top + dy),
                                 (inner.left + 5 + length, inner.top + dy))
        # Plate-like rectangle
        plate_r = pygame.Rect(rect.left + 6, rect.centery - 6, rect.width - 12, 12)
        pygame.draw.rect(surf, (220, 200, 60) if not blurred else (120, 110, 40),
                         plate_r, border_radius=2)
        pygame.draw.rect(surf, (0, 0, 0), plate_r, 1, border_radius=2)
        # Label
        lb = frender(label, 5, CAM_ACCENT)
        surf.blit(lb, lb.get_rect(centerx=rect.centerx, bottom=rect.bottom - 2))
        # Corner brackets
        pygame.draw.rect(surf, CAM_ACCENT, rect, 1, border_radius=3)

    # ── Bottom screen: controls ───────────────────────────────────────────────

    def _draw_bot(self, surf: pygame.Surface):
        surf.fill(CAM_BG)
        self.fill_gradient(surf, (14, 28, 30), (8, 16, 18))

        # Panel background
        pygame.draw.rect(surf, CAM_PANEL,
                         pygame.Rect(0, 0, DSI_W, DSI_H), border_radius=0)

        # ── Shutter button ────────────────────────────────────────────────────
        is_pressing = self._processing
        btn_col = CAM_BTN_PRESS if is_pressing else CAM_BTN
        pygame.draw.circle(surf, btn_col,
                            _SHUTTER_BTN.center, _SHUTTER_BTN.width//2)
        pygame.draw.circle(surf, CAM_ACCENT,
                            _SHUTTER_BTN.center, _SHUTTER_BTN.width//2, 2)
        # Inner circle
        pygame.draw.circle(surf, CAM_ACCENT,
                            _SHUTTER_BTN.center, _SHUTTER_BTN.width//2 - 6, 1)
        slbl = frender("DEBLUR", 5, CAM_BRIGHT)
        surf.blit(slbl, slbl.get_rect(center=_SHUTTER_BTN.center))

        # ── K slider ─────────────────────────────────────────────────────────
        _draw_cam_slider(surf, _K_SLIDER_RECT,   self._k_value,
                         "K value", CAM_EXP_FILL)

        # ── Angle slider ──────────────────────────────────────────────────────
        _draw_cam_slider(surf, _ANG_SLIDER_RECT, self._angle,
                         "Angle",   CAM_ACCENT2)

        # ── Before/After toggle button ───────────────────────────────────────
        tc = CAM_ACCENT if self._done else CAM_DIM
        pygame.draw.rect(surf, CAM_BTN, _TOGGLE_BTN, border_radius=4)
        pygame.draw.rect(surf, tc,      _TOGGLE_BTN, 1, border_radius=4)
        tlbl = frender("B/A", 6, tc)
        surf.blit(tlbl, tlbl.get_rect(center=_TOGGLE_BTN.center))

        # ── Exposure bar (decorative) ─────────────────────────────────────────
        exp_val = 0.5 + 0.2 * math.sin(self._anim_t * 0.8)
        exp_rect = pygame.Rect(4, DSI_H - 14, DSI_W - 8, 6)
        pygame.draw.rect(surf, CAM_EXP_BG, exp_rect, border_radius=3)
        fw = int(exp_rect.width * exp_val)
        pygame.draw.rect(surf, CAM_EXP_FILL,
                         pygame.Rect(exp_rect.left, exp_rect.top, fw, exp_rect.height),
                         border_radius=3)
        pygame.draw.rect(surf, CAM_BORDER, exp_rect, 1, border_radius=3)
        exp_lbl = frender("EXP", 5, CAM_DIM)
        surf.blit(exp_lbl, (4, DSI_H - 24))

        # ESC hint
        esc = frender("ESC=HOME", 5, CAM_DIM)
        surf.blit(esc, (DSI_W - esc.get_width() - 2, 2))


# ── Layout rects (native 256×192 coords) ─────────────────────────────────────
_SHUTTER_BTN   = pygame.Rect(DSI_W - 52, DSI_H//2 - 26, 48, 48)
_K_SLIDER_RECT = pygame.Rect(8, 18, DSI_W - 70, 8)
_ANG_SLIDER_RECT=pygame.Rect(8, 50, DSI_W - 70, 8)
_TOGGLE_BTN    = pygame.Rect(8, 76, 55, 18)


# ── Drawing helpers ───────────────────────────────────────────────────────────

def _camera_bracket(surf, x, y, color, flip_x=False, flip_y=False, size=10, w=2):
    dx = -size if flip_x else size
    dy = -size if flip_y else size
    pygame.draw.line(surf, color, (x, y), (x + dx, y), w)
    pygame.draw.line(surf, color, (x, y), (x, y + dy), w)


def _draw_cam_slider(surf, rect, value, label, fill_col):
    lbl = frender(label, 5, CAM_DIM)
    surf.blit(lbl, (rect.left, rect.top - 10))
    pygame.draw.rect(surf, CAM_EXP_BG, rect, border_radius=3)
    fw = int(rect.width * value)
    if fw > 0:
        pygame.draw.rect(surf, fill_col,
                         pygame.Rect(rect.left, rect.top, fw, rect.height),
                         border_radius=3)
    pygame.draw.rect(surf, CAM_BORDER, rect, 1, border_radius=3)
    # Thumb knob
    kx = rect.left + fw
    pygame.draw.circle(surf, fill_col, (kx, rect.centery), 5)
    pygame.draw.circle(surf, CAM_PANEL, (kx, rect.centery), 3)
    val_lbl = frender(f"{int(value*100)}", 5, fill_col)
    surf.blit(val_lbl, (rect.right + 2, rect.top - 2))
