"""
home_screen.py  —  DSi Menu home screen.

Top screen: animated wave background + clock + "Now Playing" selection title.
Bottom screen: 2×3 grid of app icons (pixel-art style), selection highlight.
"""

import pygame
import math
import time
from base_app import BaseApp
from font_manager import render as frender
from constants import DSI_W, DSI_H, COL_SHELL, COL_ACCENT_LT, COL_WHITE, COL_BLACK

# ── App icon definitions ──────────────────────────────────────────────────────
ICONS = [
    {"name": "BARCODE",   "label": "Barcode",  "icon_color": (200,  50,  50), "bg": ( 10,  10,  10)},
    {"name": "DOCUMENT",  "label": "Document", "icon_color": ( 50, 130, 210), "bg": (230, 235, 245)},
    {"name": "FILTERS",   "label": "Filters",  "icon_color": (240, 180,  60), "bg": (255, 255, 255)},
    {"name": "DEBLUR",    "label": "Deblur",   "icon_color": ( 50, 160, 155), "bg": ( 18,  28,  38)},
    {"name": "NOTEBOOK",  "label": "Notebook", "icon_color": (110, 130, 220), "bg": ( 10,  12,  30)},
]

GRID_COLS   = 3
ICON_W      = 68
ICON_H      = 62
ICON_PAD_X  = 6
ICON_PAD_Y  = 8
GRID_OFF_X  = (DSI_W - (GRID_COLS * (ICON_W + ICON_PAD_X) - ICON_PAD_X)) // 2
GRID_OFF_Y  = 14


class HomeScreen(BaseApp):

    def __init__(self):
        self._selected  = 0
        self._wave_t    = 0.0
        self._particles = [_Particle() for _ in range(28)]

    # ── BaseApp overrides ────────────────────────────────────────────────────

    def update(self, dt: float):
        self._wave_t += dt
        for p in self._particles:
            p.update(dt)

    def icon_at(self, x: int, y: int):
        """Return index of the icon under native-coord touch (x, y) in bot screen."""
        for i, (rx, ry) in enumerate(_icon_positions()):
            if rx <= x < rx + ICON_W and ry <= y < ry + ICON_H:
                return i
        return None

    def handle_key(self, event: pygame.event.Event):
        n = len(ICONS)
        if event.key == pygame.K_RIGHT:
            self._selected = (self._selected + 1) % n
        elif event.key == pygame.K_LEFT:
            self._selected = (self._selected - 1) % n
        elif event.key == pygame.K_DOWN:
            self._selected = (self._selected + GRID_COLS) % n
        elif event.key == pygame.K_UP:
            self._selected = (self._selected - GRID_COLS) % n

    def handle_mouse(self, event: pygame.event.Event):
        idx = self.icon_at(*event.pos)
        if idx is not None:
            self._selected = idx

    def draw(self, top: pygame.Surface, bot: pygame.Surface):
        self._draw_top(top)
        self._draw_bot(bot)

    # ── Top screen: animated background + info ───────────────────────────────

    def _draw_top(self, surf: pygame.Surface):
        # Deep gradient sky
        self.fill_gradient(surf, (5, 5, 25), (25, 8, 20))

        # Animated wave ribbons
        t = self._wave_t
        for band, (base_y, amp, freq, col) in enumerate([
            (80,  18, 0.048, (80,  20, 40, 60)),
            (110, 12, 0.060, (109, 26, 42, 80)),
            (140,  8, 0.075, (140, 50, 70, 50)),
        ]):
            pts = []
            for x in range(DSI_W + 1):
                y = base_y + int(amp * math.sin(x * freq + t * 1.4 + band))
                pts.append((x, y))
            pts.append((DSI_W, DSI_H))
            pts.append((0, DSI_H))
            col_solid = col[:3]
            wave_surf = pygame.Surface((DSI_W, DSI_H), pygame.SRCALPHA)
            wave_surf.set_alpha(col[3] if len(col) > 3 else 80)
            pygame.draw.polygon(wave_surf, col_solid + (255,), pts)
            surf.blit(wave_surf, (0, 0))

        # Particle dust
        for p in self._particles:
            p.draw(surf)

        # Clock
        now = time.localtime()
        clock_str = f"{now.tm_hour:02d}:{now.tm_min:02d}"
        date_str  = f"{now.tm_year}/{now.tm_mon:02d}/{now.tm_mday:02d}"
        clock_img = frender(clock_str, 16, COL_WHITE)
        date_img  = frender(date_str,   6, (200, 180, 185))
        surf.blit(clock_img, clock_img.get_rect(centerx=DSI_W//2, top=8))
        surf.blit(date_img,  date_img.get_rect(centerx=DSI_W//2,  top=32))

        # Selected app title
        if 0 <= self._selected < len(ICONS):
            name = ICONS[self._selected]["label"]
            app_img = frender(f"> {name} <", 7, COL_ACCENT_LT)
            surf.blit(app_img, app_img.get_rect(centerx=DSI_W//2, bottom=DSI_H - 6))

        # DSi logo / brand strip at bottom
        brand = frender("DSi", 8, (109, 26, 42))
        surf.blit(brand, (DSI_W - brand.get_width() - 4, DSI_H - brand.get_height() - 4))

    # ── Bottom screen: icon grid ─────────────────────────────────────────────

    def _draw_bot(self, surf: pygame.Surface):
        surf.fill((20, 15, 22))

        # Subtle grid line texture
        for x in range(0, DSI_W, 16):
            pygame.draw.line(surf, (30, 22, 28), (x, 0), (x, DSI_H))
        for y in range(0, DSI_H, 16):
            pygame.draw.line(surf, (30, 22, 28), (0, y), (DSI_W, y))

        # "TOUCH TO START" / control hint at bottom
        hint = frender("ENTER=Open  ESC=Back", 5, (90, 70, 80))
        surf.blit(hint, hint.get_rect(centerx=DSI_W//2, bottom=DSI_H - 2))

        positions = _icon_positions()
        for i, icon in enumerate(ICONS):
            if i >= len(positions):
                break
            ix, iy = positions[i]
            selected = (i == self._selected)
            _draw_icon(surf, ix, iy, ICON_W, ICON_H, icon, selected, self._wave_t + i)

        # Page dots (just 1 page)
        dot_y = DSI_H - 10
        pygame.draw.circle(surf, COL_ACCENT_LT, (DSI_W//2, dot_y), 3)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _icon_positions():
    """Return (x, y) top-left pixel of each icon in native bot-screen coords."""
    positions = []
    for i in range(len(ICONS)):
        col = i % GRID_COLS
        row = i // GRID_COLS
        x = GRID_OFF_X + col * (ICON_W + ICON_PAD_X)
        y = GRID_OFF_Y + row * (ICON_H + ICON_PAD_Y)
        positions.append((x, y))
    return positions


def _draw_icon(surf, x, y, w, h, icon, selected, t):
    """Draw a single app icon at native coords (x, y)."""
    bg  = icon["bg"]
    col = icon["icon_color"]
    label = icon["label"]

    # Shadow
    if selected:
        shadow_rect = pygame.Rect(x + 3, y + 3, w, h)
        pygame.draw.rect(surf, (0, 0, 0), shadow_rect, border_radius=5)

    # Background
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surf, bg, rect, border_radius=5)

    # Selection glow border
    if selected:
        glow_col = (
            min(255, col[0] + 80),
            min(255, col[1] + 80),
            min(255, col[2] + 80),
        )
        pygame.draw.rect(surf, glow_col, rect, 2, border_radius=5)
        # Animated selection shimmer
        shimmer_x = x + int((w - 6) * ((math.sin(t * 3) + 1) / 2)) + 3
        pygame.draw.line(surf, glow_col, (shimmer_x, y + 2), (shimmer_x, y + h - 2))
    else:
        pygame.draw.rect(surf, (col[0]//2, col[1]//2, col[2]//2), rect, 1, border_radius=5)

    # Icon graphic (simple pixel-art shape per app)
    _draw_icon_glyph(surf, x, y, w, h, icon["name"], col)

    # Label
    lbl = frender(label[:6], 5, COL_WHITE if sum(bg) < 200 else COL_BLACK)
    surf.blit(lbl, lbl.get_rect(centerx=x + w//2, bottom=y + h - 2))


def _draw_icon_glyph(surf, x, y, w, h, name, col):
    """Draw a simple pixel-art glyph identifying each app."""
    cx = x + w // 2
    cy = y + h // 2 - 6

    if name == "BARCODE":
        # Barcode stripes
        for i, bw in enumerate([2, 1, 3, 1, 2, 1, 2, 3, 1, 2]):
            bx = cx - 14 + sum([2, 1, 3, 1, 2, 1, 2, 3, 1, 2][:i])
            pygame.draw.rect(surf, col, pygame.Rect(bx, cy - 10, bw, 20))

    elif name == "DOCUMENT":
        # Paper with fold corner
        r = pygame.Rect(cx - 11, cy - 12, 22, 24)
        pygame.draw.rect(surf, col, r, border_radius=2)
        # Fold
        pts = [(cx + 11 - 6, cy - 12), (cx + 11, cy - 12 + 6), (cx + 11 - 6, cy - 12 + 6)]
        pygame.draw.polygon(surf, bg_of(surf, x+w//2, y), pts)
        pygame.draw.polygon(surf, (50, 50, 50), pts, 1)
        # Lines
        for dy in (0, 4, 8):
            pygame.draw.line(surf, (80, 80, 80), (cx - 7, cy - 4 + dy), (cx + 4, cy - 4 + dy))

    elif name == "FILTERS":
        # Camera lens circle
        pygame.draw.circle(surf, col, (cx, cy), 11, 3)
        pygame.draw.circle(surf, col, (cx, cy), 7, 2)
        pygame.draw.circle(surf, col, (cx, cy), 3)

    elif name == "DEBLUR":
        # License plate rectangle
        r = pygame.Rect(cx - 14, cy - 7, 28, 14)
        pygame.draw.rect(surf, col, r, border_radius=2)
        pygame.draw.rect(surf, (0, 0, 0), r, 1, border_radius=2)
        lp = frender("AB12", 5, (0, 0, 0))
        surf.blit(lp, lp.get_rect(center=(cx, cy)))

    elif name == "NOTEBOOK":
        # Open book / notebook
        for dx, flip in [(-2, 1), (2, -1)]:
            pts = [(cx + dx, cy - 10),
                   (cx + dx + flip * 10, cy - 8),
                   (cx + dx + flip * 10, cy + 8),
                   (cx + dx, cy + 10)]
            pygame.draw.polygon(surf, col, pts)
            pygame.draw.polygon(surf, (0, 0, 0), pts, 1)
        pygame.draw.line(surf, (0, 0, 0), (cx, cy - 10), (cx, cy + 10), 2)


def bg_of(surf, x, y):
    """Sample the background colour at (x,y) — used for fold triangle."""
    try:
        return surf.get_at((int(x), int(y)))[:3]
    except Exception:
        return (200, 200, 200)


class _Particle:
    """Simple floating dust particle for animated top screen background."""

    def __init__(self):
        import random
        self._reset(random.random() * DSI_W, random.random() * DSI_H)

    def _reset(self, x=None, y=None):
        import random
        self.x  = x if x is not None else 0.0
        self.y  = y if y is not None else float(DSI_H)
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-18, -6)
        self.life = random.uniform(0.6, 2.5)
        self.age  = 0.0
        self.r    = random.randint(1, 2)
        base = random.choice([(109, 26, 42), (180, 80, 100), (255, 200, 210)])
        self.col = base

    def update(self, dt):
        self.x   += self.vx * dt
        self.y   += self.vy * dt
        self.age += dt
        if self.age > self.life or self.y < -4:
            import random
            self._reset(random.random() * DSI_W)

    def draw(self, surf: pygame.Surface):
        alpha = 1.0 - self.age / max(self.life, 0.001)
        a = int(200 * alpha)
        col = (*self.col, a)
        psurf = pygame.Surface((self.r*2, self.r*2), pygame.SRCALPHA)
        pygame.draw.circle(psurf, col, (self.r, self.r), self.r)
        surf.blit(psurf, (int(self.x - self.r), int(self.y - self.r)))
