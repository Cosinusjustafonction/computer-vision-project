"""
transitions.py  —  DS-style screen transitions: fade-to-black and horizontal wipe.
"""

import pygame
from constants import WIN_W, WIN_H

TRANSITION_SPEED = 3.0   # seconds to complete one full transition (in + out)


class Transition:
    """
    Manages a two-phase transition:
      Phase 1 (0 → 0.5):  screen darkens / wipe comes in
      Phase 2 (0.5 → 1):  screen brightens / wipe leaves

    Call start(mode) to begin, update(dt) each frame, draw(surface) to render.
    at_midpoint() returns True once on the frame t crosses 0.5.
    done() returns True when t >= 1.0.
    """

    def __init__(self):
        self._t    = 1.0      # 1.0 = idle / done
        self._mode = "fade"
        self._mid_fired = False

        # Pre-create an overlay surface
        self._overlay = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)

    def start(self, mode: str = "fade"):
        """mode: 'fade' | 'wipe_right' | 'wipe_left'"""
        self._mode = mode
        self._t    = 0.0
        self._mid_fired = False

    def update(self, dt: float):
        if self._t < 1.0:
            self._t = min(1.0, self._t + dt * TRANSITION_SPEED)

    def at_midpoint(self) -> bool:
        """True on the single frame where t first reaches or passes 0.5."""
        if not self._mid_fired and self._t >= 0.5:
            self._mid_fired = True
            return True
        return False

    def done(self) -> bool:
        return self._t >= 1.0

    def draw(self, surface: pygame.Surface):
        if self._t >= 1.0:
            return

        t = self._t
        # alpha peak at t=0.5 (fully opaque), zero at t=0 and t=1
        alpha = int(255 * (1.0 - abs(t * 2 - 1.0)))

        if self._mode == "fade":
            self._overlay.fill((0, 0, 0, alpha))
            surface.blit(self._overlay, (0, 0))

        elif self._mode in ("wipe_right", "wipe_left"):
            # A black bar sweeps across the screen
            # t 0→0.5: bar grows from one edge to full width
            # t 0.5→1: bar shrinks to the other edge
            if t <= 0.5:
                progress = t / 0.5        # 0 → 1
            else:
                progress = (1.0 - t) / 0.5   # 1 → 0

            bar_w = int(WIN_W * progress)

            if self._mode == "wipe_right":
                rect = pygame.Rect(WIN_W - bar_w, 0, bar_w, WIN_H)
            else:
                rect = pygame.Rect(0, 0, bar_w, WIN_H)

            pygame.draw.rect(surface, (0, 0, 0), rect)
