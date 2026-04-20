import pygame
import os
from . import utils

# Default folder to browse
FOLDER = utils.project_path("sample_images")

# ── DS ClipNote colour palette ──────────────────────────────────────────────
COL_TOP_BG     = (255, 255, 255)
COL_BG         = (14,  14,  28)
COL_TAB_ACTIVE = (255, 140,   0)
COL_TAB_BORDER = (200, 100,   0)
COL_ROW_ODD    = (30,  30,  55)
COL_ROW_EVEN   = (22,  22,  44)
COL_ROW_SEL    = (255, 140,   0)
COL_TEXT       = (220, 220, 220)
COL_TEXT_SEL   = (20,  20,  20)
COL_BORDER     = (0,   0,   0)
COL_FOLDER_LBL = (100, 130, 220)
COL_SCROLLBAR  = (50,  50,  80)
COL_HINT       = (110, 110, 155)

# ── Panel geometry ───────────────────────────────────────────────────────────
TOP  = pygame.Rect(100,   0, 800, 450)
BOT  = pygame.Rect(100, 500, 800, 500)

TAB_H      = 42
FOLDER_H   = 30
ROW_H      = 54
LIST_TOP   = BOT.top  + TAB_H + FOLDER_H + 4
LIST_BOT   = BOT.bottom - 4
VISIBLE_ROWS = (LIST_BOT - LIST_TOP) // ROW_H

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff", ".webp"}


class DocumentScannerScreen:
    """Stateful DS-ClipNote-style file browser for Document Scanner."""

    def __init__(self, folder=FOLDER):
        self.folder   = folder
        self.files    = []
        self.selected = 0
        self.scroll   = 0
        self._preview_cache: dict = {}
        self._fonts_ready = False
        self.refresh_files()

    # ── helpers ─────────────────────────────────────────────────────────────

    def _init_fonts(self):
        if not self._fonts_ready:
            self._ft  = pygame.font.SysFont("arial", 28, bold=True)   # title
            self._fb  = pygame.font.SysFont("arial", 20)               # body
            self._fs  = pygame.font.SysFont("arial", 15)               # small
            self._fonts_ready = True

    def refresh_files(self):
        try:
            all_files = os.listdir(self.folder)
        except FileNotFoundError:
            all_files = []
        self.files    = sorted(f for f in all_files
                               if os.path.splitext(f)[1].lower() in IMAGE_EXTS)
        self.selected = 0
        self.scroll   = 0

    def _load_preview(self, filename, target_size):
        key = (filename, target_size)
        if key in self._preview_cache:
            return self._preview_cache[key]
        path = os.path.join(self.folder, filename)
        img  = None
        try:
            raw = pygame.image.load(path).convert()
            iw, ih = raw.get_size()
            tw, th = target_size
            scale  = min(tw / iw, th / ih)
            img    = pygame.transform.smoothscale(raw,
                         (int(iw * scale), int(ih * scale)))
        except Exception:
            pass
        self._preview_cache[key] = img
        return img

    def _clamp_scroll(self):
        max_scroll    = max(0, len(self.files) - VISIBLE_ROWS)
        self.scroll   = max(0, min(self.scroll, max_scroll))

    # ── event handling ───────────────────────────────────────────────────────

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN:
                if self.selected < len(self.files) - 1:
                    self.selected += 1
                    if self.selected >= self.scroll + VISIBLE_ROWS:
                        self.scroll += 1
            elif event.key == pygame.K_UP:
                if self.selected > 0:
                    self.selected -= 1
                    if self.selected < self.scroll:
                        self.scroll -= 1

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if event.button in (4, 5):                         # scroll wheel
                self.scroll += -1 if event.button == 4 else 1
                self._clamp_scroll()
            elif event.button == 1 and LIST_TOP <= my <= LIST_BOT:
                if BOT.left <= mx <= BOT.right:
                    idx = (my - LIST_TOP) // ROW_H + self.scroll
                    if 0 <= idx < len(self.files):
                        self.selected = idx
                        self._clamp_scroll()

    # ── drawing ──────────────────────────────────────────────────────────────

    def draw(self, surface):
        self._init_fonts()

        # ── TOP PANEL: image preview ─────────────────────────────────────────
        pygame.draw.rect(surface, COL_TOP_BG, TOP)
        pygame.draw.rect(surface, COL_BORDER,  TOP, 3)

        if self.files:
            sel_file = self.files[self.selected]
            preview  = self._load_preview(sel_file, (720, 400))
            if preview:
                pr = preview.get_rect(center=TOP.center)
                surface.blit(preview, pr)
            else:
                ph = pygame.Rect(0, 0, 300, 200)
                ph.center = TOP.center
                pygame.draw.rect(surface, (200, 200, 200), ph)
                lbl = self._fb.render("Cannot preview", True, (120, 120, 120))
                surface.blit(lbl, lbl.get_rect(center=ph.center))
        else:
            lbl = self._ft.render("No images in folder", True, (160, 160, 160))
            surface.blit(lbl, lbl.get_rect(center=TOP.center))

        # ESC / back hint
        hint = self._fs.render("ESC  ←  back to menu", True, COL_HINT)
        surface.blit(hint, (TOP.right - hint.get_width() - 10, 8))

        # ── BOTTOM PANEL: file browser ───────────────────────────────────────
        pygame.draw.rect(surface, COL_BG,     BOT)
        pygame.draw.rect(surface, COL_BORDER, BOT, 3)

        # Tab
        tab = pygame.Rect(BOT.left + 6, BOT.top + 5, 150, TAB_H - 6)
        pygame.draw.rect(surface, COL_TAB_ACTIVE, tab, border_radius=7)
        pygame.draw.rect(surface, COL_TAB_BORDER, tab, 2, border_radius=7)
        tab_lbl = self._fb.render("My Files", True, (20, 20, 20))
        surface.blit(tab_lbl, tab_lbl.get_rect(center=tab.center))

        # File count inside tab bar
        cnt = self._fs.render(f"{len(self.files)} image(s)", True, COL_HINT)
        surface.blit(cnt, (BOT.right - cnt.get_width() - 14,
                            BOT.top + (TAB_H - cnt.get_height()) // 2))

        # Folder path bar
        fb = pygame.Rect(BOT.left + 6, BOT.top + TAB_H + 2,
                         BOT.width - 12, FOLDER_H - 2)
        pygame.draw.rect(surface, (24, 24, 52), fb, border_radius=5)
        pygame.draw.rect(surface, (60, 60, 100), fb, 1, border_radius=5)
        fl = self._fs.render(f"  {self.folder}", True, COL_FOLDER_LBL)
        surface.blit(fl, fl.get_rect(midleft=(fb.left + 8, fb.centery)))

        # ── File list (clipped) ──────────────────────────────────────────────
        clip_area = pygame.Rect(BOT.left, LIST_TOP, BOT.width, LIST_BOT - LIST_TOP)
        old_clip  = surface.get_clip()
        surface.set_clip(clip_area)

        for i in range(VISIBLE_ROWS + 1):
            idx = self.scroll + i
            if idx >= len(self.files):
                break
            y        = LIST_TOP + i * ROW_H
            row_rect = pygame.Rect(BOT.left + 6, y + 2,
                                   BOT.width - 22, ROW_H - 4)

            if idx == self.selected:
                pygame.draw.rect(surface, COL_ROW_SEL, row_rect, border_radius=7)
                txt_col = COL_TEXT_SEL
            else:
                bg_col  = COL_ROW_ODD if idx % 2 == 0 else COL_ROW_EVEN
                pygame.draw.rect(surface, bg_col, row_rect, border_radius=7)
                txt_col = COL_TEXT

            # Thumbnail
            th_size  = ROW_H - 10
            th_rect  = pygame.Rect(row_rect.left + 5, row_rect.top + 5,
                                   th_size, th_size)
            pygame.draw.rect(surface, (55, 55, 85), th_rect, border_radius=4)
            thumb = self._load_preview(self.files[idx], (th_size, th_size))
            if thumb:
                surface.blit(thumb, thumb.get_rect(center=th_rect.center))

            # File name
            fname = self._fb.render(self.files[idx], True, txt_col)
            surface.blit(fname, (row_rect.left + th_size + 14,
                                  row_rect.top + 8))

            # Extension tag
            ext = os.path.splitext(self.files[idx])[1].upper()
            ext_tag_col = (50, 50, 140) if idx == self.selected else COL_FOLDER_LBL
            ext_lbl = self._fs.render(ext, True, ext_tag_col)
            surface.blit(ext_lbl, (row_rect.left + th_size + 14,
                                    row_rect.top + 31))

        surface.set_clip(old_clip)

        # Scrollbar
        if len(self.files) > VISIBLE_ROWS:
            sb_x  = BOT.right - 14
            sb_h  = LIST_BOT - LIST_TOP
            bar_h = max(30, sb_h * VISIBLE_ROWS // len(self.files))
            ms    = max(1, len(self.files) - VISIBLE_ROWS)
            bar_y = LIST_TOP + (sb_h - bar_h) * self.scroll // ms
            pygame.draw.rect(surface, COL_SCROLLBAR,
                             pygame.Rect(sb_x, LIST_TOP, 8, sb_h), border_radius=4)
            pygame.draw.rect(surface, COL_TAB_ACTIVE,
                             pygame.Rect(sb_x, bar_y, 8, bar_h), border_radius=4)


# Backward-compat shim so mainpage.py can still call the function form
def draw_document_scanner_screen(surface):
    """Kept for backward compatibility – use DocumentScannerScreen instead."""
    pygame.draw.rect(surface, COL_TOP_BG, TOP)
    pygame.draw.rect(surface, COL_BG,     BOT)
    pygame.draw.rect(surface, COL_BORDER, TOP, 3)
    pygame.draw.rect(surface, COL_BORDER, BOT, 3)