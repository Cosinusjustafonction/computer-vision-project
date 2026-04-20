"""
app_document.py  —  Document Scanner app in DSi System Settings aesthetic.

Visual identity:
  - Clean white/grey panel layout, blue DSi-system font
  - Tab bar at top of bottom screen (like System Settings categories)
  - Progress/loading bar styled like DSi firmware update bar
  - Minimal, functional, official-hardware feel
"""

import pygame
import math
from base_app import BaseApp
from font_manager import render as frender
from constants import DSI_W, DSI_H, COL_WHITE, COL_BLACK

# System Settings palette
SS_BG        = (235, 238, 245)   # light grey page
SS_PANEL     = (255, 255, 255)   # white card panel
SS_BORDER    = (180, 185, 200)   # panel border
SS_HEADER    = ( 68, 120, 195)   # DSi blue header
SS_HEADER_TXT= (255, 255, 255)
SS_TAB       = (200, 210, 230)   # inactive tab
SS_TAB_ACT   = (255, 255, 255)   # active tab
SS_TAB_TXT   = ( 50,  80, 140)
SS_BLUE_TXT  = ( 50, 100, 180)
SS_GREY_TXT  = (100, 110, 130)
SS_DARK_TXT  = ( 30,  35,  50)
SS_PROG_BG   = (200, 215, 240)
SS_PROG_FILL = ( 60, 140, 220)
SS_PROG_SHAD = ( 40, 100, 175)
SS_ICON_GRN  = ( 60, 180,  80)

TABS = ["Scan", "Adjust", "Save", "About"]


class DocumentApp(BaseApp):

    def __init__(self):
        self._tab         = 0         # active tab index
        self._progress    = 0.0       # 0..1 progress bar
        self._scanning    = False
        self._anim_t      = 0.0
        self._done        = False
        self._preview_off = 0         # scroll offset for top image preview
        self._status_msgs = [
            "Load an image to begin.",
            "Use touchscreen to select file.",
        ]

    # ── BaseApp overrides ────────────────────────────────────────────────────

    def update(self, dt: float):
        self._anim_t += dt
        if self._scanning:
            self._progress = min(1.0, self._progress + dt * 0.35)
            if self._progress >= 1.0:
                self._scanning = False
                self._done     = True
                self._progress = 1.0
                self._status_msgs = ["Scan complete.", "Document detected."]

    def handle_key(self, event: pygame.event.Event):
        if event.key == pygame.K_RIGHT:
            self._tab = (self._tab + 1) % len(TABS)
        elif event.key == pygame.K_LEFT:
            self._tab = (self._tab - 1) % len(TABS)
        elif event.key == pygame.K_RETURN:
            if not self._scanning and self._tab == 0:
                self._scanning    = True
                self._done        = False
                self._progress    = 0.0
                self._status_msgs = ["Scanning document...", "Please wait."]

    def handle_mouse(self, event: pygame.event.Event):
        x, y = event.pos
        # Tab taps at y < 28
        if y < 28:
            tab_w = DSI_W // len(TABS)
            self._tab = min(x // tab_w, len(TABS) - 1)
        # Scan button
        if _SCAN_BTN.collidepoint(x, y):
            if not self._scanning:
                self._scanning = True
                self._done     = False
                self._progress = 0.0

    def draw(self, top: pygame.Surface, bot: pygame.Surface):
        self._draw_top(top)
        self._draw_bot(bot)

    # ── Top screen: document preview area ───────────────────────────────────

    def _draw_top(self, surf: pygame.Surface):
        surf.fill(SS_BG)

        # DSi-style blue header bar
        pygame.draw.rect(surf, SS_HEADER, pygame.Rect(0, 0, DSI_W, 18))
        lbl = frender("Document Scanner", 7, SS_HEADER_TXT)
        surf.blit(lbl, lbl.get_rect(centerx=DSI_W//2, centery=9))

        # Document preview panel
        panel = pygame.Rect(10, 24, DSI_W - 20, DSI_H - 52)
        pygame.draw.rect(surf, SS_PANEL,  panel, border_radius=4)
        pygame.draw.rect(surf, SS_BORDER, panel, 1, border_radius=4)

        if self._done:
            # Paper icon with check
            cx, cy = panel.centerx, panel.centery
            paper = pygame.Rect(cx - 18, cy - 24, 36, 46)
            pygame.draw.rect(surf, SS_BG,  paper, border_radius=2)
            pygame.draw.rect(surf, SS_BORDER, paper, 1, border_radius=2)
            # Fold corner
            pygame.draw.polygon(surf, SS_BORDER, [
                (paper.right - 8, paper.top),
                (paper.right, paper.top + 8),
                (paper.right - 8, paper.top + 8),
            ])
            # Text lines on paper
            for li in range(3):
                lx = paper.left + 4
                ly = paper.top + 14 + li * 8
                pygame.draw.line(surf, SS_BORDER, (lx, ly), (paper.right - 4, ly), 1)
            # Green check
            ok = frender("OK", 8, SS_ICON_GRN)
            surf.blit(ok, ok.get_rect(center=(cx, cy + 20)))
        else:
            # Dashed placeholder
            for i, text in enumerate(["No image loaded.", "Press ENTER to scan."]):
                t = frender(text, 6, SS_GREY_TXT)
                surf.blit(t, t.get_rect(centerx=panel.centerx,
                                         centery=panel.centery - 10 + i * 14))

        # Status bar at bottom
        pygame.draw.rect(surf, SS_HEADER, pygame.Rect(0, DSI_H - 24, DSI_W, 24))
        _draw_status_line(surf, self._status_msgs[0], 7, SS_HEADER_TXT,
                          DSI_H - 18, DSI_W)

    # ── Bottom screen: settings tabs + controls ──────────────────────────────

    def _draw_bot(self, surf: pygame.Surface):
        surf.fill(SS_BG)

        # ── Tab bar ─────────────────────────────────────────────────────────
        tab_w = DSI_W // len(TABS)
        for i, name in enumerate(TABS):
            tx   = i * tab_w
            trec = pygame.Rect(tx, 0, tab_w - 1, 22)
            col  = SS_TAB_ACT if i == self._tab else SS_TAB
            pygame.draw.rect(surf, col, trec, border_radius=3)
            pygame.draw.rect(surf, SS_BORDER, trec, 1, border_radius=3)
            # Underline on active
            if i == self._tab:
                pygame.draw.line(surf, SS_HEADER, (tx+1, 21), (tx + tab_w - 3, 21), 2)
            t = frender(name, 6, SS_TAB_TXT if i != self._tab else SS_HEADER)
            surf.blit(t, t.get_rect(centerx=tx + tab_w//2, centery=11))

        # ── Tab content ──────────────────────────────────────────────────────
        content_y = 26
        if self._tab == 0:   self._draw_tab_scan(surf, content_y)
        elif self._tab == 1: self._draw_tab_adjust(surf, content_y)
        elif self._tab == 2: self._draw_tab_save(surf, content_y)
        else:                self._draw_tab_about(surf, content_y)

        # ── ESC hint ─────────────────────────────────────────────────────────
        esc = frender("ESC=HOME  </>=Tab", 5, SS_GREY_TXT)
        surf.blit(esc, (2, DSI_H - 8))

    def _draw_tab_scan(self, surf, y0):
        # Scan button
        btn_col = (200, 50, 50) if self._scanning else SS_HEADER
        pygame.draw.rect(surf, btn_col, _SCAN_BTN, border_radius=5)
        lbl = frender("SCAN" if not self._scanning else "...", 8, COL_WHITE)
        surf.blit(lbl, lbl.get_rect(center=_SCAN_BTN.center))

        # Progress bar
        pb_rect = pygame.Rect(8, y0 + 46, DSI_W - 16, 10)
        pygame.draw.rect(surf, SS_PROG_BG,  pb_rect, border_radius=5)
        fill_w = int(pb_rect.width * self._progress)
        if fill_w > 0:
            fill_rect = pygame.Rect(pb_rect.left, pb_rect.top, fill_w, pb_rect.height)
            pygame.draw.rect(surf, SS_PROG_FILL, fill_rect, border_radius=5)
            # Shine stripe
            shine = pygame.Rect(fill_rect.left + 2, fill_rect.top + 1,
                                max(0, fill_rect.width - 4), 3)
            if shine.width > 0:
                pygame.draw.rect(surf, (140, 200, 255), shine, border_radius=2)
        pygame.draw.rect(surf, SS_BORDER, pb_rect, 1, border_radius=5)

        # Percentage
        pct = frender(f"{int(self._progress*100)}%", 6, SS_BLUE_TXT)
        surf.blit(pct, pct.get_rect(right=DSI_W - 8, top=pb_rect.bottom + 2))

        # Status message line
        sm = frender(self._status_msgs[-1], 5, SS_GREY_TXT)
        surf.blit(sm, (8, pb_rect.bottom + 14))

    def _draw_tab_adjust(self, surf, y0):
        items = [("Brightness", 0.6), ("Contrast",   0.7), ("Threshold",  0.5)]
        for i, (label, val) in enumerate(items):
            iy = y0 + i * 30 + 4
            t  = frender(label, 6, SS_DARK_TXT)
            surf.blit(t, (6, iy))
            bar  = pygame.Rect(90, iy + 1, DSI_W - 100, 8)
            pygame.draw.rect(surf, SS_PROG_BG,  bar, border_radius=4)
            fw = int(bar.width * val)
            if fw > 0:
                pygame.draw.rect(surf, SS_PROG_FILL,
                                 pygame.Rect(bar.left, bar.top, fw, bar.height),
                                 border_radius=4)
            pygame.draw.rect(surf, SS_BORDER, bar, 1, border_radius=4)
            vl = frender(f"{int(val*100)}", 5, SS_BLUE_TXT)
            surf.blit(vl, (DSI_W - 18, iy))

    def _draw_tab_save(self, surf, y0):
        formats = ["PNG", "PDF", "JPG"]
        row_h = 22
        for i, fmt in enumerate(formats):
            ry = y0 + i * row_h
            cell = pygame.Rect(10, ry, DSI_W - 20, row_h - 2)
            pygame.draw.rect(surf, SS_PANEL,  cell, border_radius=3)
            pygame.draw.rect(surf, SS_BORDER, cell, 1, border_radius=3)
            # File icon
            pygame.draw.rect(surf, SS_HEADER,
                             pygame.Rect(cell.left + 4, cell.top + 3, 10, 14),
                             border_radius=1)
            t = frender(fmt, 6, COL_WHITE)
            surf.blit(t, t.get_rect(center=(cell.left + 9, cell.centery)))
            # Format label
            fl = frender(f"Save as {fmt}", 6, SS_DARK_TXT)
            surf.blit(fl, (cell.left + 20, cell.centery - 4))

    def _draw_tab_about(self, surf, y0):
        lines = [
            ("VERSION", "1.0.0"),
            ("ENGINE",  "OpenCV"),
            ("MODE",    "4-point"),
            ("ALGO",    "Otsu+Warp"),
        ]
        for i, (k, v) in enumerate(lines):
            iy = y0 + i * 19
            kt = frender(k + ":", 5, SS_GREY_TXT)
            vt = frender(v, 5, SS_BLUE_TXT)
            surf.blit(kt, (6, iy))
            surf.blit(vt, (DSI_W - vt.get_width() - 6, iy))


# ── Layout ──────────────────────────────────────────────────────────────────
_SCAN_BTN = pygame.Rect(DSI_W//2 - 36, 30, 72, 26)


def _draw_status_line(surf, text, size, color, cy, surf_w):
    img = frender(text, size, color)
    surf.blit(img, img.get_rect(centerx=surf_w//2, centery=cy))
