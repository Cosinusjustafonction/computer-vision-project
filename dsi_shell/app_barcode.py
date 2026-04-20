"""
app_barcode.py  —  Barcode Scanner app in Flipnote Studio aesthetic.

Visual identity:
  - Black canvas everywhere
  - Red (#D42020) and white (#FFFFFF) as the only accent colours
  - Chunky pixel font, hand-drawn-feel UI borders
  - Flipnote-style playback / timeline bar at the bottom of the bottom screen
  - Scan animation: a red horizontal line sweeps the viewfinder
"""

import pygame
import math
from base_app import BaseApp
from font_manager import render as frender
from constants import DSI_W, DSI_H, COL_BLACK, COL_WHITE

# Flipnote palette
FN_BG      = (  5,   5,   5)   # near-black canvas
FN_RED     = (212,  32,  32)   # Flipnote red
FN_FRAME   = (200, 200, 200)   # frame border
FN_BTN     = ( 30,  30,  30)   # button background
FN_BTN_SEL = (100,   0,   0)   # selected button
FN_DIM     = ( 80,  80,  80)   # dimmed text

# Timeline / playback bar
TL_H     = 20
TL_Y     = DSI_H - TL_H
# Frames (pretend we have 8 scan "frames")
NUM_FRAMES = 8


class BarcodeApp(BaseApp):

    def __init__(self):
        self._scan_t      = 0.0      # drives scan line position
        self._scanning    = False
        self._frame       = 0        # fake playback frame
        self._play        = False
        self._result_text = ""
        self._result_t    = 0.0
        self._anim_t      = 0.0

        # Sketch-effect noise lines for the border (pre-computed)
        import random
        rng = random.Random(42)
        self._sketch_pts = [
            (rng.randint(-2, 2), rng.randint(-2, 2)) for _ in range(200)
        ]

    # ── BaseApp overrides ────────────────────────────────────────────────────

    def update(self, dt: float):
        self._anim_t += dt
        if self._scanning:
            self._scan_t = (self._scan_t + dt * 0.8) % 1.0
        if self._play:
            self._frame = int(self._anim_t * 6) % NUM_FRAMES

    def handle_key(self, event: pygame.event.Event):
        if event.key == pygame.K_RETURN:
            self._scanning = not self._scanning
            if self._scanning:
                self._result_text = ""
            else:
                self._result_text = "CODE: CV-2025-SCAN"
                self._result_t    = 3.0
        elif event.key == pygame.K_SPACE:
            self._play = not self._play

    def handle_mouse(self, event: pygame.event.Event):
        # Play/pause tap on timeline bar
        x, y = event.pos
        if TL_Y <= y <= DSI_H:
            self._play = not self._play
        # Scan button tap
        elif _SCAN_BTN.collidepoint(x, y):
            self._scanning = not self._scanning

    def draw(self, top: pygame.Surface, bot: pygame.Surface):
        self._draw_top(top)
        self._draw_bot(bot)
        if self._result_t > 0:
            self._result_t -= 1 / 60

    # ── Top screen: viewfinder ───────────────────────────────────────────────

    def _draw_top(self, surf: pygame.Surface):
        surf.fill(FN_BG)

        # Title bar
        pygame.draw.rect(surf, FN_RED, pygame.Rect(0, 0, DSI_W, 16))
        title = frender("BARCODE SCANNER", 6, COL_WHITE)
        surf.blit(title, title.get_rect(centerx=DSI_W//2, centery=8))

        # Viewfinder frame with sketch-feel border
        vf = pygame.Rect(20, 22, DSI_W - 40, DSI_H - 48)
        pygame.draw.rect(surf, FN_BG,   vf)
        _sketch_rect(surf, vf, FN_FRAME, self._sketch_pts)

        # Corner brackets
        _corner_bracket(surf, vf.left,  vf.top,    FN_RED, 1)
        _corner_bracket(surf, vf.right, vf.top,    FN_RED, 2)
        _corner_bracket(surf, vf.right, vf.bottom, FN_RED, 3)
        _corner_bracket(surf, vf.left,  vf.bottom, FN_RED, 4)

        # Animated scanning line
        if self._scanning:
            scan_y = vf.top + int(vf.height * self._scan_t)
            pygame.draw.line(surf, FN_RED, (vf.left + 2, scan_y), (vf.right - 2, scan_y), 2)
            # Glow
            glow_surf = pygame.Surface((vf.width, 6), pygame.SRCALPHA)
            glow_surf.fill((212, 32, 32, 50))
            surf.blit(glow_surf, (vf.left, scan_y - 3))

            # "SCANNING" text pulse
            if int(self._anim_t * 3) % 2 == 0:
                sc = frender("SCANNING...", 6, FN_RED)
                surf.blit(sc, sc.get_rect(centerx=DSI_W//2, bottom=vf.bottom - 2))
        else:
            idle = frender("PRESS ENTER", 6, FN_DIM)
            surf.blit(idle, idle.get_rect(center=vf.center))

        # Result flash
        if self._result_t > 0 and self._result_text:
            res = frender(self._result_text, 6, FN_RED)
            surf.blit(res, res.get_rect(centerx=DSI_W//2, bottom=DSI_H - 4))

    # ── Bottom screen: controls + Flipnote timeline ──────────────────────────

    def _draw_bot(self, surf: pygame.Surface):
        surf.fill(FN_BG)

        # ── Control area ──────────────────────────────────────────────────────
        # Big SCAN button
        btn_col = FN_RED if self._scanning else FN_BTN
        pygame.draw.rect(surf, btn_col, _SCAN_BTN, border_radius=4)
        _sketch_rect(surf, _SCAN_BTN, FN_FRAME if not self._scanning else COL_WHITE,
                     self._sketch_pts)
        scan_lbl = frender("SCAN" if not self._scanning else "STOP", 7,
                            COL_WHITE)
        surf.blit(scan_lbl, scan_lbl.get_rect(center=_SCAN_BTN.center))

        # Info panel
        ip = pygame.Rect(DSI_W//2 + 4, 8, DSI_W//2 - 8, TL_Y - 14)
        pygame.draw.rect(surf, (15, 15, 15), ip, border_radius=3)
        pygame.draw.rect(surf, FN_DIM, ip, 1, border_radius=3)
        lines = ["MODE: LIVE", "TYPE: AUTO", "ZOOM: 1.0x", "FPS:  60"]
        for li, line in enumerate(lines):
            t = frender(line, 5, FN_DIM)
            surf.blit(t, (ip.left + 3, ip.top + 3 + li * 10))

        # ESC hint
        esc = frender("ESC=HOME", 5, FN_DIM)
        surf.blit(esc, (DSI_W - esc.get_width() - 2, 2))

        # ── Flipnote timeline bar ─────────────────────────────────────────────
        tl_rect = pygame.Rect(0, TL_Y, DSI_W, TL_H)
        pygame.draw.rect(surf, (20, 0, 0), tl_rect)
        pygame.draw.line(surf, FN_RED, (0, TL_Y), (DSI_W, TL_Y), 1)

        # Track cells
        cell_w = (DSI_W - 30) // NUM_FRAMES
        for f in range(NUM_FRAMES):
            fx = 4 + f * cell_w
            fy = TL_Y + 4
            crect = pygame.Rect(fx, fy, cell_w - 2, TL_H - 8)
            col = FN_RED if f == self._frame else (40, 10, 10)
            pygame.draw.rect(surf, col, crect, border_radius=2)

        # Play / pause button
        pp_x = DSI_W - 24
        pp_y = TL_Y + TL_H // 2
        if self._play:
            # Pause (two bars)
            pygame.draw.rect(surf, COL_WHITE, pygame.Rect(pp_x - 5, pp_y - 5, 3, 10))
            pygame.draw.rect(surf, COL_WHITE, pygame.Rect(pp_x,     pp_y - 5, 3, 10))
        else:
            # Play triangle
            pts = [(pp_x - 5, pp_y - 6), (pp_x - 5, pp_y + 6), (pp_x + 6, pp_y)]
            pygame.draw.polygon(surf, COL_WHITE, pts)


# ── Layout constants for bottom screen ───────────────────────────────────────
_SCAN_BTN = pygame.Rect(6, 8, DSI_W//2 - 10, TL_Y - 14)


# ── Drawing helpers ───────────────────────────────────────────────────────────

def _sketch_rect(surf, rect, color, noise_pts, width=1):
    """Draw a rect with slight noise offset for a hand-drawn feel."""
    pts_cycle = iter(noise_pts)
    def offset():
        try:   return next(pts_cycle)
        except StopIteration: return (0, 0)

    sides = [
        (rect.topleft,     rect.topright),
        (rect.topright,    rect.bottomright),
        (rect.bottomright, rect.bottomleft),
        (rect.bottomleft,  rect.topleft),
    ]
    for (x1, y1), (x2, y2) in sides:
        ox1, oy1 = offset()
        ox2, oy2 = offset()
        pygame.draw.line(surf, color,
                         (x1 + ox1, y1 + oy1),
                         (x2 + ox2, y2 + oy2), width)


def _corner_bracket(surf, x, y, color, quadrant, size=8, width=2):
    """Draw an L-shaped corner bracket.  quadrant 1=TL 2=TR 3=BR 4=BL"""
    dx = size if quadrant in (2, 3) else -size
    dy = size if quadrant in (3, 4) else -size
    pygame.draw.line(surf, color, (x, y), (x + dx, y), width)
    pygame.draw.line(surf, color, (x, y), (x, y + dy), width)
