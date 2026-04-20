"""
shell_renderer.py  —  Draws the physical DSi XL wine-red shell around the screens.
Scales the two 256×192 screen surfaces to the display size and blits them.
"""

import pygame
import math
from constants import (
    WIN_W, WIN_H,
    DISP_W, DISP_H, DSI_W, DSI_H,
    SHELL_PAD_X, SHELL_PAD_TOP, SHELL_PAD_BOT, HINGE_H, BEZEL,
    TOP_SCREEN_X, TOP_SCREEN_Y,
    BOT_SCREEN_X, BOT_SCREEN_Y,
    COL_SHELL, COL_SHELL_DARK, COL_SHELL_MID, COL_SHELL_SHAD,
    COL_BEZEL, COL_SCREEN_OFF,
    COL_BTN_ABXY, COL_BTN_DPAD, COL_BTN_SMALL,
    COL_SPEAKER, COL_CAMERA, COL_CAMERA_LENS,
    COL_HINGE, COL_HINGE_SCREW,
    COL_WIN_BG,
)


class ShellRenderer:
    """Renders the DSi XL hardware shell into the window surface."""

    # Pre-compute rects that don't change each frame
    def __init__(self):
        # Outer body: top half (above hinge) and bottom half
        top_half_h = SHELL_PAD_TOP + DISP_H + HINGE_H // 2
        bot_half_y = top_half_h
        bot_half_h = WIN_H - bot_half_y

        self._top_body = pygame.Rect(0, 0, WIN_W, top_half_h)
        self._bot_body = pygame.Rect(0, bot_half_y, WIN_W, bot_half_h)

        # Hinge bar
        hinge_y = SHELL_PAD_TOP + DISP_H
        self._hinge = pygame.Rect(SHELL_PAD_X + 30, hinge_y, DISP_W - 60, HINGE_H)

        # Screen rects (in window coords)
        self._top_rect = pygame.Rect(TOP_SCREEN_X, TOP_SCREEN_Y, DISP_W, DISP_H)
        self._bot_rect = pygame.Rect(BOT_SCREEN_X, BOT_SCREEN_Y, DISP_W, DISP_H)

        # Bezel rects (slightly larger than screen)
        self._top_bezel = self._top_rect.inflate(BEZEL * 2, BEZEL * 2)
        self._bot_bezel = self._bot_rect.inflate(BEZEL * 2, BEZEL * 2)

        # Shoulder buttons
        self._L_btn = pygame.Rect(0, 8, 52, 18)
        self._R_btn = pygame.Rect(WIN_W - 52, 8, 52, 18)

        # ABXY buttons layout (bottom half)
        cx = WIN_W - SHELL_PAD_X + 12
        cy = BOT_SCREEN_Y + DISP_H // 2 - 10
        r  = 10
        self._btns = {
            "A": (cx + 24, cy),
            "B": (cx,      cy + 24),
            "X": (cx,      cy - 24),
            "Y": (cx - 24, cy),
        }
        self._btn_r = r

        # D-pad centre
        dp_cx = SHELL_PAD_X - 28
        dp_cy = BOT_SCREEN_Y + DISP_H // 2
        self._dpad_cx = dp_cx
        self._dpad_cy = dp_cy

        # Start / Select
        mid_x = WIN_W // 2
        btn_y = BOT_SCREEN_Y + DISP_H + 22
        self._start_rect  = pygame.Rect(mid_x + 14, btn_y, 42, 12)
        self._select_rect = pygame.Rect(mid_x - 56, btn_y, 42, 12)

        # Camera dot (top of top half)
        self._cam_pos = (WIN_W // 2, 14)

        # Speaker grille dots (sides of top half)
        self._speaker_L = [(SHELL_PAD_X - 18 + i*7, TOP_SCREEN_Y + 30 + j*7)
                           for i in range(4) for j in range(6)]
        self._speaker_R = [(TOP_SCREEN_X + DISP_W + 8 + i*7, TOP_SCREEN_Y + 30 + j*7)
                           for i in range(4) for j in range(6)]

        # Power LED pos
        self._power_led = (WIN_W - 20, WIN_H - 30)

        # Scaled screen surface (reused each frame)
        self._top_disp = pygame.Surface((DISP_W, DISP_H))
        self._bot_disp = pygame.Surface((DISP_W, DISP_H))

    # ── public API ──────────────────────────────────────────────────────────

    def draw(self, window: pygame.Surface,
             top_surf: pygame.Surface, bot_surf: pygame.Surface):
        """Draw the full DSi shell + scaled screen contents into *window*."""
        self._draw_body(window)
        self._draw_hinge(window)
        self._draw_bezels(window)
        self._draw_screens(window, top_surf, bot_surf)
        self._draw_buttons(window)
        self._draw_camera(window)
        self._draw_speakers(window)
        self._draw_power_led(window)

    def window_to_bot(self, pos):
        """Convert a window-space (x,y) click to bot-screen native coords.
        Returns (None, None) if the point is outside the bottom screen."""
        x, y = pos
        r = self._bot_rect
        if r.collidepoint(x, y):
            nx = int((x - r.left) * DSI_W / DISP_W)
            ny = int((y - r.top)  * DSI_H / DISP_H)
            return nx, ny
        return None, None

    # ── private helpers ─────────────────────────────────────────────────────

    def _draw_body(self, win):
        # Rounded rect for top half
        pygame.draw.rect(win, COL_SHELL,      self._top_body, border_radius=18)
        pygame.draw.rect(win, COL_SHELL_DARK, self._top_body, 3, border_radius=18)
        # Edge highlight
        hl = self._top_body.inflate(-6, -6)
        pygame.draw.rect(win, COL_SHELL_MID, hl, 1, border_radius=15)

        # Bottom half body
        pygame.draw.rect(win, COL_SHELL,      self._bot_body, border_radius=18)
        pygame.draw.rect(win, COL_SHELL_DARK, self._bot_body, 3, border_radius=18)
        hl2 = self._bot_body.inflate(-6, -6)
        pygame.draw.rect(win, COL_SHELL_MID, hl2, 1, border_radius=15)

    def _draw_hinge(self, win):
        # Hinge barrel
        pygame.draw.rect(win, COL_HINGE, self._hinge, border_radius=6)
        pygame.draw.rect(win, COL_SHELL_SHAD, self._hinge, 2, border_radius=6)
        # Screw dots
        for ox in (10, self._hinge.width - 10):
            sc = (self._hinge.left + ox, self._hinge.centery)
            pygame.draw.circle(win, COL_HINGE_SCREW, sc, 4)
            pygame.draw.circle(win, COL_SHELL_MID,   sc, 2)
        # Hinge shadow lines
        pygame.draw.line(win, COL_SHELL_SHAD,
                         (self._hinge.left,  self._hinge.top),
                         (self._hinge.right, self._hinge.top), 2)
        pygame.draw.line(win, COL_SHELL_MID,
                         (self._hinge.left,  self._hinge.bottom - 1),
                         (self._hinge.right, self._hinge.bottom - 1), 1)

    def _draw_bezels(self, win):
        # Black bezel + subtle inner shadow
        for rect in (self._top_bezel, self._bot_bezel):
            pygame.draw.rect(win, COL_BEZEL, rect, border_radius=6)
            pygame.draw.rect(win, (30, 20, 25), rect, 2, border_radius=6)
            # inner glow/shadow
            inner = rect.inflate(-4, -4)
            pygame.draw.rect(win, (8, 4, 6), inner, 2, border_radius=4)

    def _draw_screens(self, win, top_surf, bot_surf):
        # Scale native surfaces to display size
        pygame.transform.scale(top_surf, (DISP_W, DISP_H), self._top_disp)
        pygame.transform.scale(bot_surf, (DISP_W, DISP_H), self._bot_disp)
        win.blit(self._top_disp, self._top_rect.topleft)
        win.blit(self._bot_disp, self._bot_rect.topleft)
        # Subtle scanline shimmer (every other row, alpha=20)
        for surf_rect in (self._top_rect, self._bot_rect):
            for row in range(0, surf_rect.height, 4):
                pygame.draw.line(win, (0, 0, 0),
                                 (surf_rect.left,  surf_rect.top + row),
                                 (surf_rect.right, surf_rect.top + row), 1)

    def _draw_buttons(self, win):
        # Shoulder L / R buttons
        for btn_rect in (self._L_btn, self._R_btn):
            pygame.draw.rect(win, COL_SHELL_DARK, btn_rect, border_radius=5)
            pygame.draw.rect(win, COL_SHELL_MID,  btn_rect, 1, border_radius=5)
        # Label L
        _draw_tiny_text(win, "L", self._L_btn.center, (180, 160, 165))
        _draw_tiny_text(win, "R", self._R_btn.center, (180, 160, 165))

        # ABXY face buttons
        labels = {"A": (220, 80,  80),
                  "B": (80,  180, 80),
                  "X": (80,  120, 220),
                  "Y": (220, 180, 80)}
        for name, pos in self._btns.items():
            pygame.draw.circle(win, COL_BTN_ABXY, pos, self._btn_r)
            pygame.draw.circle(win, (80, 60, 65),  pos, self._btn_r, 1)
            _draw_tiny_text(win, name, pos, labels[name])

        # D-pad (cross shape)
        cx, cy = self._dpad_cx, self._dpad_cy
        arm_w, arm_l = 10, 22
        for rect in [
            pygame.Rect(cx - arm_l, cy - arm_w//2, arm_l*2, arm_w),  # horizontal
            pygame.Rect(cx - arm_w//2, cy - arm_l, arm_w, arm_l*2),  # vertical
        ]:
            pygame.draw.rect(win, COL_BTN_DPAD,  rect, border_radius=3)
            pygame.draw.rect(win, (50, 40, 45), rect, 1, border_radius=3)
        # Centre nub
        pygame.draw.circle(win, (40, 30, 35), (cx, cy), 8)

        # Start / Select small oval buttons
        for rect, label in [(self._start_rect, "START"),
                            (self._select_rect, "SELECT")]:
            pygame.draw.ellipse(win, COL_BTN_SMALL, rect)
            pygame.draw.ellipse(win, (90, 70, 78), rect, 1)
            _draw_tiny_text(win, label, rect.center, (40, 30, 35))

    def _draw_camera(self, win):
        cx, cy = self._cam_pos
        pygame.draw.circle(win, COL_CAMERA,      (cx, cy), 7)
        pygame.draw.circle(win, COL_CAMERA_LENS, (cx, cy), 4)
        pygame.draw.circle(win, (160, 200, 220), (cx-1, cy-1), 1)  # lens glint

    def _draw_speakers(self, win):
        for dot in self._speaker_L + self._speaker_R:
            pygame.draw.circle(win, COL_SPEAKER, dot, 2)

    def _draw_power_led(self, win):
        # Blinking green power LED (uses ticks for blink)
        px, py = self._power_led
        on = (pygame.time.get_ticks() // 1200) % 2 == 0
        col = (60, 200, 80) if on else (20, 60, 25)
        pygame.draw.circle(win, col, (px, py), 4)
        pygame.draw.circle(win, (10, 10, 10), (px, py), 4, 1)


# ── Tiny pixel-style text helper (no external font needed) ──────────────────
_sys_font = None

def _draw_tiny_text(surf, text, center, color):
    global _sys_font
    if _sys_font is None:
        _sys_font = pygame.font.SysFont(None, 13)
    img = _sys_font.render(text, False, color)
    r   = img.get_rect(center=center)
    surf.blit(img, r)
