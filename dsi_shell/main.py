"""
main.py  —  Nintendo DSi XL Emulator Shell
Entry point. Owns the Pygame window, state machine, and event routing.

States: HOME | BARCODE | DOCUMENT | FILTERS | DEBLUR | NOTEBOOK
"""

import pygame
import sys
import os

# Allow sibling-directory imports when run directly
sys.path.insert(0, os.path.dirname(__file__))

from constants import (
    WIN_W, WIN_H, FPS,
    DSI_W, DSI_H,
    COL_WIN_BG, COL_SHELL,
)
from shell_renderer import ShellRenderer
from transitions import Transition
from home_screen import HomeScreen
from app_barcode import BarcodeApp
from app_document import DocumentApp
from app_filters import FiltersApp
from app_deblur import DeblurApp
from app_notebook import NotebookApp

# ─────────────────────────────────────────────────────────────────────────────
# State identifiers
# ─────────────────────────────────────────────────────────────────────────────
STATE_HOME     = "HOME"
STATE_BARCODE  = "BARCODE"
STATE_DOCUMENT = "DOCUMENT"
STATE_FILTERS  = "FILTERS"
STATE_DEBLUR   = "DEBLUR"
STATE_NOTEBOOK = "NOTEBOOK"


def main():
    pygame.init()
    pygame.display.set_caption("Nintendo DSi XL — Wine Red")

    window = pygame.display.set_mode((WIN_W, WIN_H))
    clock  = pygame.time.Clock()

    # Two off-screen surfaces that represent the two DS screens (native res)
    top_surf = pygame.Surface((DSI_W, DSI_H))
    bot_surf = pygame.Surface((DSI_W, DSI_H))

    # Sub-systems
    shell      = ShellRenderer()
    transition = Transition()

    # Screens / apps
    home        = HomeScreen()
    barcode_app = BarcodeApp()
    document_app= DocumentApp()
    filters_app = FiltersApp()
    deblur_app  = DeblurApp()
    notebook_app= NotebookApp()

    # Map state → app object
    APP_MAP = {
        STATE_HOME    : home,
        STATE_BARCODE : barcode_app,
        STATE_DOCUMENT: document_app,
        STATE_FILTERS : filters_app,
        STATE_DEBLUR  : deblur_app,
        STATE_NOTEBOOK: notebook_app,
    }

    # Home screen icon → target state (order matches icon grid)
    ICON_STATES = [
        STATE_BARCODE,
        STATE_DOCUMENT,
        STATE_FILTERS,
        STATE_DEBLUR,
        STATE_NOTEBOOK,
    ]

    state          = STATE_HOME
    pending_state  = None   # state we are transitioning INTO
    transitioning  = False

    def request_transition(new_state: str):
        nonlocal pending_state, transitioning
        pending_state = new_state
        transitioning = True
        transition.start("fade")     # or "wipe"

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and state != STATE_HOME:
                    request_transition(STATE_HOME)
                else:
                    APP_MAP[state].handle_key(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Translate window click → bot-screen local coords
                bx, by = shell.window_to_bot(event.pos)
                if bx is not None:
                    fake = pygame.event.Event(
                        pygame.MOUSEBUTTONDOWN,
                        {"pos": (bx, by), "button": event.button}
                    )
                    # Home screen handles icon taps
                    if state == STATE_HOME:
                        icon_idx = home.icon_at(bx, by)
                        if icon_idx is not None and icon_idx < len(ICON_STATES):
                            request_transition(ICON_STATES[icon_idx])
                    else:
                        APP_MAP[state].handle_mouse(fake)

            elif event.type == pygame.MOUSEMOTION:
                bx, by = shell.window_to_bot(event.pos)
                if bx is not None:
                    APP_MAP[state].handle_motion(
                        pygame.event.Event(pygame.MOUSEMOTION,
                                           {"pos": (bx, by), "buttons": event.buttons})
                    )

        # ── Update ────────────────────────────────────────────────────────────
        APP_MAP[state].update(dt)
        transition.update(dt)

        if transitioning:
            if transition.at_midpoint():
                # Swap state at the darkest frame
                state = pending_state
                pending_state = None
            if transition.done():
                transitioning = False

        # ── Render ────────────────────────────────────────────────────────────
        # Ask current app to fill top and bottom screen surfaces
        APP_MAP[state].draw(top_surf, bot_surf)

        # Draw window background
        window.fill(COL_WIN_BG)

        # Draw the physical DSi shell, then blit scaled screen surfaces
        shell.draw(window, top_surf, bot_surf)

        # Overlay transition effect
        if transitioning:
            transition.draw(window)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
