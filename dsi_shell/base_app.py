"""
base_app.py  —  Abstract base class for every screen / app.
All screens render into two 256×192 pygame.Surface objects.
"""

import pygame
from constants import DSI_W, DSI_H


class BaseApp:
    """
    Override draw(), update(), handle_key(), handle_mouse(), handle_motion()
    as needed.  All draw() implementations receive:
        top_surf  (256×192 pygame.Surface)  —  top DS screen
        bot_surf  (256×192 pygame.Surface)  —  bottom DS screen (touch)
    """

    def update(self, dt: float):
        pass

    def draw(self, top_surf: pygame.Surface, bot_surf: pygame.Surface):
        top_surf.fill((0, 0, 0))
        bot_surf.fill((0, 0, 0))

    def handle_key(self, event: pygame.event.Event):
        pass

    def handle_mouse(self, event: pygame.event.Event):
        pass

    def handle_motion(self, event: pygame.event.Event):
        pass

    def icon_at(self, x: int, y: int):
        """Return icon index under (x,y) in native bot-screen coords, or None."""
        return None

    # ── Helpers available to all subclasses ──────────────────────────────────

    @staticmethod
    def fill_gradient(surf: pygame.Surface,
                      top_color, bottom_color):
        """Fill surface with a vertical gradient."""
        h = surf.get_height()
        for y in range(h):
            t = y / max(h - 1, 1)
            r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
            g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
            b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (surf.get_width(), y))
