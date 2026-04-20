"""
app_notebook.py  —  Notebook viewer in Flipnote Hatena / web portal aesthetic.

Visual identity:
  - Dark navy (#0C0E24 / #10123A) background
  - Hatena-style star/logo motifs in gold and green
  - Scrolling "feed" of notebook cells on the top screen
  - Bottom screen: controls + coloured star rating row (like Hatena stars)
  - Pixel art decorations, scrolling ticker at bottom
"""

import pygame
import math
from base_app import BaseApp
from font_manager import render as frender
from constants import DSI_W, DSI_H, COL_WHITE, COL_BLACK

# Flipnote Hatena palette
HT_BG         = ( 12,  14,  36)   # deep navy
HT_PANEL      = ( 18,  22,  55)   # slightly lighter panel
HT_BORDER     = ( 40,  50, 110)   # navy border
HT_GOLD       = (255, 210,  40)   # Hatena gold star
HT_STAR_GRN   = ( 80, 210,  90)   # green star
HT_STAR_RED   = (210,  60,  60)   # red star
HT_STAR_BLUE  = ( 80, 160, 240)   # blue star
HT_ACCENT     = (109, 130, 255)   # lavender-blue accent
HT_ACCENT2    = (109,  26,  42)   # wine red
HT_BRIGHT     = (220, 230, 255)
HT_DIM        = ( 80,  90, 140)
HT_NOTE_BG    = ( 20,  24,  62)   # cell background
HT_CODE_BG    = ( 14,  16,  40)   # code cell background
HT_TICK_BG    = (  8,  10,  28)   # ticker background

# Fake notebook cells content
NOTEBOOK_CELLS = [
    ("md",   "# License Plate Deblurring"),
    ("md",   "Wiener filter deconvolution"),
    ("code", "import cv2, numpy as np"),
    ("code", "psf = make_motion_psf(15,30)"),
    ("out",  "PSF shape: (51, 51)"),
    ("md",   "## Dataset"),
    ("code", "dataset = PlateDataset(300)"),
    ("out",  "Loaded 300 plates"),
    ("code", "wiener_deconvolve(blur, psf)"),
    ("out",  "PSNR: 28.4 dB  SSIM: 0.84"),
    ("md",   "## Results"),
    ("out",  "[Image: before/after grid]"),
]

STAR_COLORS = [HT_GOLD, HT_STAR_GRN, HT_STAR_RED, HT_STAR_BLUE,
               HT_GOLD, HT_ACCENT]


class NotebookApp(BaseApp):

    def __init__(self):
        self._scroll    = 0       # cell scroll index
        self._selected  = 0       # selected cell in list
        self._anim_t    = 0.0
        self._stars     = [3, 2, 4, 1, 3, 2]   # star counts per colour
        self._ticker_x  = DSI_W   # scrolling ticker position
        self._ticker_msg = (
            "  ★ Flipnote Hatena  "
            "★ Notebook Viewer v1.0  "
            "★ All Kernels Preserved  "
            "★ PSNR 28.4 dB  "
            "★ DSi Shell  "
        )
        self._particles = [_Star() for _ in range(18)]
        self._cursor_vis = True
        self._blink_t   = 0.0

    # ── BaseApp overrides ────────────────────────────────────────────────────

    def update(self, dt: float):
        self._anim_t += dt
        self._blink_t += dt
        if self._blink_t > 0.5:
            self._cursor_vis = not self._cursor_vis
            self._blink_t    = 0.0
        self._ticker_x -= 60 * dt
        if self._ticker_x < -len(self._ticker_msg) * 6:
            self._ticker_x = DSI_W
        for s in self._particles:
            s.update(dt)

    def handle_key(self, event: pygame.event.Event):
        n = len(NOTEBOOK_CELLS)
        if event.key == pygame.K_DOWN:
            self._selected = min(n - 1, self._selected + 1)
            if self._selected >= self._scroll + _VISIBLE_CELLS:
                self._scroll += 1
        elif event.key == pygame.K_UP:
            self._selected = max(0, self._selected - 1)
            if self._selected < self._scroll:
                self._scroll -= 1
        elif event.key == pygame.K_RETURN:
            # Add a gold star to selected cell's star count
            idx = self._selected % len(self._stars)
            self._stars[idx] = min(9, self._stars[idx] + 1)

    def handle_mouse(self, event: pygame.event.Event):
        x, y = event.pos
        # Star buttons on bot screen
        for i, (sx, sy) in enumerate(_star_button_positions()):
            if sx <= x <= sx + 16 and sy <= y <= sy + 16:
                self._stars[i] = min(9, self._stars[i] + 1)
        # Cell list on top screen (if click relayed)
        cell_area_y = 16
        cell_h = _CELL_H
        idx = (y - cell_area_y) // cell_h + self._scroll
        if 0 <= idx < len(NOTEBOOK_CELLS):
            self._selected = idx

    def draw(self, top: pygame.Surface, bot: pygame.Surface):
        self._draw_top(top)
        self._draw_bot(bot)

    # ── Top screen: notebook feed ───────────────────────────────────────────

    def _draw_top(self, surf: pygame.Surface):
        surf.fill(HT_BG)

        # Starfield background
        for s in self._particles:
            s.draw(surf)

        # ── Header bar ──────────────────────────────────────────────────────
        pygame.draw.rect(surf, HT_PANEL, pygame.Rect(0, 0, DSI_W, 14))
        _hatena_logo(surf, 4, 2, 10)
        hdr = frender("Notebook Viewer", 6, HT_BRIGHT)
        surf.blit(hdr, (18, 3))
        # Hatena star badge
        badge = frender(f"★{sum(self._stars)}", 6, HT_GOLD)
        surf.blit(badge, (DSI_W - badge.get_width() - 2, 3))

        # ── Cell list ────────────────────────────────────────────────────────
        cell_y = 16
        for i in range(_VISIBLE_CELLS):
            ci = i + self._scroll
            if ci >= len(NOTEBOOK_CELLS):
                break
            kind, text = NOTEBOOK_CELLS[ci]
            selected = (ci == self._selected)
            cy = cell_y + i * _CELL_H
            _draw_cell(surf, 2, cy, DSI_W - 4, _CELL_H - 2, kind, text,
                       selected, self._cursor_vis, self._anim_t)

        # ── Scrollbar ───────────────────────────────────────────────────────
        n = len(NOTEBOOK_CELLS)
        if n > _VISIBLE_CELLS:
            sb_h  = DSI_H - 16 - _TICKER_H
            bar_h = max(8, sb_h * _VISIBLE_CELLS // n)
            bar_y = 16 + (sb_h - bar_h) * self._scroll // max(1, n - _VISIBLE_CELLS)
            pygame.draw.rect(surf, HT_BORDER,
                             pygame.Rect(DSI_W - 4, 16, 3, sb_h), border_radius=1)
            pygame.draw.rect(surf, HT_ACCENT,
                             pygame.Rect(DSI_W - 4, 16 + bar_y, 3, bar_h), border_radius=1)

        # ── Ticker strip ────────────────────────────────────────────────────
        tick_rect = pygame.Rect(0, DSI_H - _TICKER_H, DSI_W, _TICKER_H)
        pygame.draw.rect(surf, HT_TICK_BG, tick_rect)
        pygame.draw.line(surf, HT_BORDER, (0, tick_rect.top), (DSI_W, tick_rect.top))
        tick_img = frender(self._ticker_msg, 6, HT_GOLD)
        surf.blit(tick_img, (int(self._ticker_x), tick_rect.top + 2))

    # ── Bottom screen: controls + star rating ─────────────────────────────

    def _draw_bot(self, surf: pygame.Surface):
        surf.fill(HT_BG)

        # Stars background shimmer
        for s in self._particles:
            s.draw(surf)

        # Panel
        pygame.draw.rect(surf, HT_PANEL,
                         pygame.Rect(0, 0, DSI_W, DSI_H), border_radius=0)

        # ── Section: Hatena Stars ────────────────────────────────────────────
        pygame.draw.rect(surf, HT_BG,    pygame.Rect(4, 4, DSI_W - 8, 56), border_radius=5)
        pygame.draw.rect(surf, HT_BORDER,pygame.Rect(4, 4, DSI_W - 8, 56), 1, border_radius=5)
        cap = frender("Hatena Stars", 6, HT_BRIGHT)
        surf.blit(cap, (8, 6))

        for i, (sx, sy) in enumerate(_star_button_positions()):
            star_col = STAR_COLORS[i % len(STAR_COLORS)]
            _draw_star(surf, sx + 8, sy + 8, 7, star_col)
            cnt = frender(str(self._stars[i % len(self._stars)]), 5, star_col)
            surf.blit(cnt, (sx + 2, sy + 18))

        # ── Navigation hint ───────────────────────────────────────────────────
        pygame.draw.rect(surf, HT_BG, pygame.Rect(4, 62, DSI_W-8, 38), border_radius=5)
        pygame.draw.rect(surf, HT_BORDER, pygame.Rect(4, 62, DSI_W-8, 38), 1, border_radius=5)
        hints = [
            "UP/DOWN  Scroll cells",
            "ENTER    Add gold star",
            "ESC      Home",
        ]
        for hi, ht in enumerate(hints):
            t = frender(ht, 5, HT_DIM)
            surf.blit(t, (8, 64 + hi * 11))

        # ── Cell counter ─────────────────────────────────────────────────────
        cc = frender(f"Cell {self._selected+1}/{len(NOTEBOOK_CELLS)}", 5, HT_ACCENT)
        surf.blit(cc, (DSI_W - cc.get_width() - 4, DSI_H - 12))

        # Hatena logo motif
        _hatena_logo(surf, DSI_W//2 - 5, DSI_H - 28, 12)


# ── Layout constants ──────────────────────────────────────────────────────────
_CELL_H       = 18
_TICKER_H     = 12
_VISIBLE_CELLS= (DSI_H - 16 - _TICKER_H) // _CELL_H


def _star_button_positions():
    n  = len(STAR_COLORS)
    w  = (DSI_W - 12) // n
    return [(6 + i * w, 20) for i in range(n)]


# ── Drawing helpers ───────────────────────────────────────────────────────────

def _draw_cell(surf, x, y, w, h, kind, text, selected, cursor_vis, t):
    """Render a single notebook cell row."""
    if kind == "md":
        bg = HT_PANEL if not selected else (30, 35, 80)
        tc = HT_BRIGHT
        pf = "#"
    elif kind == "code":
        bg = HT_CODE_BG if not selected else (25, 28, 65)
        tc = HT_STAR_GRN
        pf = ">"
    else:  # output
        bg = (10, 12, 30) if not selected else (20, 22, 55)
        tc = HT_DIM
        pf = " "

    pygame.draw.rect(surf, bg, pygame.Rect(x, y, w, h), border_radius=2)
    if selected:
        pygame.draw.rect(surf, HT_ACCENT, pygame.Rect(x, y, w, h), 1, border_radius=2)

    # Prefix glyph
    pf_img = frender(pf, 6, HT_ACCENT if selected else HT_BORDER)
    surf.blit(pf_img, (x + 2, y + (h - pf_img.get_height())//2))

    # Truncated text
    max_chars = (w - 16) // 6
    display   = text[:max_chars]
    if selected and cursor_vis:
        display += "|"
    t_img = frender(display, 5, tc)
    surf.blit(t_img, (x + 10, y + (h - t_img.get_height())//2))


def _hatena_logo(surf, x, y, size):
    """Draw a simplified Hatena '?' mark as pixel art."""
    col = HT_GOLD
    # Circle top
    pygame.draw.circle(surf, col, (x + size//2, y + size//3), size//3, 2)
    # Stem
    pygame.draw.line(surf, col, (x + size//2, y + size//3 * 2),
                     (x + size//2, y + size - 4), 2)
    # Dot
    pygame.draw.circle(surf, col, (x + size//2, y + size - 2), 2)


def _draw_star(surf, cx, cy, r, color):
    """Draw a 5-pointed star centred at (cx, cy) with radius r."""
    import math as _m
    pts = []
    for i in range(10):
        angle  = _m.pi / 2 + _m.pi * i / 5
        radius = r if i % 2 == 0 else r * 0.45
        pts.append((cx + _m.cos(angle) * radius,
                    cy - _m.sin(angle) * radius))
    pygame.draw.polygon(surf, color, pts)


class _Star:
    """Tiny twinkling star particle for the navy background."""
    def __init__(self):
        import random
        self._rng = random.Random()
        self._reset()

    def _reset(self):
        import random as r
        self.x     = r.randint(0, DSI_W)
        self.y     = r.randint(0, DSI_H)
        self.phase = r.random() * math.tau
        self.speed = r.uniform(0.5, 2.5)
        self.r     = r.randint(1, 2)
        self.col   = r.choice([HT_GOLD, HT_STAR_BLUE, HT_BRIGHT, HT_ACCENT])

    def update(self, dt):
        self.phase += dt * self.speed

    def draw(self, surf: pygame.Surface):
        alpha = int(60 + 60 * math.sin(self.phase))
        s = pygame.Surface((self.r*2, self.r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.col, alpha), (self.r, self.r), self.r)
        surf.blit(s, (int(self.x - self.r), int(self.y - self.r)))
