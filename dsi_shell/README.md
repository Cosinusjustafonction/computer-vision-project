# Nintendo DSi XL Emulator Shell

Wine-red DSi XL hardware shell simulated in Pygame with 5 app screens.

## Setup

1. Install Pygame if not already present:
   ```
   pip install pygame
   ```

2. (Optional but recommended) Download the **Press Start 2P** pixel font:
   - https://fonts.google.com/specimen/Press+Start+2P
   - Place `PressStart2P-Regular.ttf` in `assets/fonts/`
   - Without it the shell falls back to a system monospace font

## Running

```
cd dsi_shell
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| Arrow keys | Navigate icons / sliders |
| Enter | Open selected app / confirm |
| Escape | Return to home screen |
| Space | App-specific (toggle, play/pause) |
| Mouse click | Touch-screen interaction |

## File layout

```
dsi_shell/
  main.py            Entry point, state machine, event router
  constants.py       Shared layout + colour palette
  shell_renderer.py  DSi XL hardware shell drawing
  transitions.py     Fade-to-black and horizontal-wipe transitions
  base_app.py        Abstract base class for all screens
  font_manager.py    Press Start 2P font loader (with fallback)
  home_screen.py     DSi Menu — icon grid + animated top screen
  app_barcode.py     Barcode Scanner — Flipnote Studio aesthetic
  app_document.py    Document Scanner — DSi System Settings aesthetic
  app_filters.py     Instagram Filters — PictoChat aesthetic
  app_deblur.py      Plate Deblurring — DSi Camera aesthetic
  app_notebook.py    Notebook — Flipnote Hatena aesthetic
  assets/
    fonts/           Drop PressStart2P-Regular.ttf here
```

## App aesthetics

| App | Style | Key colours |
|-----|-------|-------------|
| Barcode Scanner | Flipnote Studio | Black canvas, red/white |
| Document Scanner | DSi System Settings | White/grey panels, blue |
| Instagram Filters | PictoChat | Bright white, bubble UI |
| Plate Deblurring | DSi Camera | Dark teal, viewfinder |
| Notebook | Flipnote Hatena | Dark navy, gold stars |
