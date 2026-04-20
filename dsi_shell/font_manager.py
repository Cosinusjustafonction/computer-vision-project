"""
font_manager.py  —  Loads Press Start 2P TTF (or falls back to a system font).

Place PressStart2P-Regular.ttf in  dsi_shell/assets/fonts/
Downloads: https://fonts.google.com/specimen/Press+Start+2P
"""

import pygame
import os

_FONT_PATH = os.path.join(os.path.dirname(__file__), "assets", "fonts",
                           "PressStart2P-Regular.ttf")
_cache: dict = {}


def get_font(size: int) -> pygame.font.Font:
    """Return a Press Start 2P font at *size* (falls back to system mono)."""
    if size not in _cache:
        if os.path.isfile(_FONT_PATH):
            _cache[size] = pygame.font.Font(_FONT_PATH, size)
        else:
            # Fallback: Courier / monospace system font
            _cache[size] = pygame.font.SysFont("Courier", size, bold=True)
    return _cache[size]


def render(text: str, size: int, color,
           antialias: bool = False) -> pygame.Surface:
    return get_font(size).render(text, antialias, color)
