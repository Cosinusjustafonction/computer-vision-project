"""
constants.py  —  Shared layout and colour constants for the DSi shell
"""

# ─────────────────────────────────────────────────────────────────────────────
# Native DS screen dimensions (never change these)
# ─────────────────────────────────────────────────────────────────────────────
DSI_W = 256
DSI_H = 192

# Display scale:  1.0 = native pixel, 2.0 = doubled, etc.
SCREEN_SCALE = 2.0
DISP_W = int(DSI_W * SCREEN_SCALE)   # 512
DISP_H = int(DSI_H * SCREEN_SCALE)   # 384

# ─────────────────────────────────────────────────────────────────────────────
# Window / shell geometry
# ─────────────────────────────────────────────────────────────────────────────
SHELL_PAD_X   = 64    # pixels of shell left/right of screen
SHELL_PAD_TOP = 80    # above top screen
SHELL_PAD_BOT = 90    # below bottom screen
HINGE_H       = 32    # height of the hinge bar between screens
BEZEL         = 12    # inner bezel around each screen

WIN_W = DISP_W + SHELL_PAD_X * 2          # 640
WIN_H = (DISP_H * 2
         + HINGE_H
         + SHELL_PAD_TOP + SHELL_PAD_BOT)  # ~960

FPS = 60

# ─────────────────────────────────────────────────────────────────────────────
# Screen rects in window coords  (where the glass lives)
# ─────────────────────────────────────────────────────────────────────────────
TOP_SCREEN_X = SHELL_PAD_X
TOP_SCREEN_Y = SHELL_PAD_TOP
TOP_SCREEN_RECT = (TOP_SCREEN_X, TOP_SCREEN_Y, DISP_W, DISP_H)  # x,y,w,h

BOT_SCREEN_X = SHELL_PAD_X
BOT_SCREEN_Y = SHELL_PAD_TOP + DISP_H + HINGE_H
BOT_SCREEN_RECT = (BOT_SCREEN_X, BOT_SCREEN_Y, DISP_W, DISP_H)

# ─────────────────────────────────────────────────────────────────────────────
# Colour palette
# ─────────────────────────────────────────────────────────────────────────────
COL_WIN_BG     = (18,  12,  18)   # near-black outer window

# Shell colours — wine red DSi XL
COL_SHELL      = (109, 26,  42)   # #6D1A2A  main body
COL_SHELL_DARK = ( 75, 15,  28)   # deeper shadow/recess areas
COL_SHELL_MID  = (130, 40,  58)   # highlight edge
COL_SHELL_SHAD = ( 50,  8,  18)   # deepest shadow

# Screen glass / bezels
COL_BEZEL      = ( 18, 12,  18)   # near black inner bezel
COL_SCREEN_OFF = (  5,  5,   8)   # screen when "off"

# Button colours
COL_BTN_ABXY   = (200, 200, 210)  # silver-white face buttons
COL_BTN_DPAD   = ( 28, 22,  35)   # dark rubber d-pad
COL_BTN_SMALL  = (155, 130, 140)  # start/select
COL_SPEAKER    = ( 60, 20,  30)   # speaker grille holes (darker wine)

# Camera dot
COL_CAMERA     = ( 20, 20,  24)
COL_CAMERA_LENS= ( 40, 60,  80)   # bluish lens tint

# Hinge
COL_HINGE      = ( 85, 18,  32)
COL_HINGE_SCREW= ( 55,  8,  18)

# Text / UI (used by apps)
COL_WHITE      = (255, 255, 255)
COL_OFF_WHITE  = (230, 220, 225)
COL_ACCENT     = (109, 26,  42)   # same as shell, for accents
COL_ACCENT_LT  = (210,  80, 110)  # lighter wine red accent
COL_GREY_LIGHT = (210, 210, 215)
COL_GREY_MID   = (140, 130, 135)
COL_GREY_DARK  = ( 50,  45,  52)
COL_BLACK      = (  0,   0,   0)
COL_DSI_BLUE   = ( 50, 130, 200)  # DSi system-menu blue
COL_DSI_CYAN   = ( 80, 210, 225)
