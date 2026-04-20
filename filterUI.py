import pygame
import numpy as np
import cv2
import os
import tkinter as tk
from tkinter import filedialog
import utils

# ── Palette ─────────────────────────────────────────────────────────────────
OR       = (255, 122,   0)   # Primary orange
OR_D     = (194,  92,   0)   # Dark / shadow orange
OR_L     = (255, 214, 153)   # Light milky orange (grid, inactive tabs)
CREAM    = (255, 245, 230)   # Background paper
YELLOW   = (255, 230,   0)   # Active / selected tool
BLACK    = (  0,   0,   0)
WHITE    = (255, 255, 255)
HOVER_BL = (  0,   0,   0)   # hover border goes black

# ── Layout constants ─────────────────────────────────────────────────────────
TOP  = pygame.Rect(100,   0, 800, 450)
BOT  = pygame.Rect(100, 500, 800, 500)

ROW1_H   = 56    # "Exit … Send" bar height
ROW2_H   = 0     # tab row removed
FOOT_H   = 52    # "Back … Save" footer height
FILM_H   = 56    # filmstrip strip height

# The workspace sits between ROW2 and the filmstrip
WORK_Y   = ROW1_H + ROW2_H               # 100
WORK_H   = BOT.height - WORK_Y - FILM_H - FOOT_H   # ≈ 338

# Three equal tool buttons
BTN_PAD  = 18
BTN_W    = (BOT.width - BTN_PAD * 4) // 3   # ≈ 248
BTN_H    = min(WORK_H - BTN_PAD * 2, 220)

BTN_RECTS = [
    pygame.Rect(BTN_PAD                        , WORK_Y + (WORK_H - BTN_H)//2, BTN_W, BTN_H),
    pygame.Rect(BTN_PAD*2 + BTN_W              , WORK_Y + (WORK_H - BTN_H)//2, BTN_W, BTN_H),
    pygame.Rect(BTN_PAD*3 + BTN_W*2            , WORK_Y + (WORK_H - BTN_H)//2, BTN_W, BTN_H),
]

# Kernel screen ----------------------------------------------------------------
KG_X, KG_Y, KG_SIZE = 14, WORK_Y + 14, 300

KERNEL_PRESETS = {
    "Identity" : np.array([[0,0,0],[0,1,0],[0,0,0]], dtype=np.float32),
    "Sharpen"  : np.array([[0,-1,0],[-1,5,-1],[0,-1,0]], dtype=np.float32),
    "Box Blur" : np.ones((3,3), dtype=np.float32)/9,
    "Edge"     : np.array([[-1,-1,-1],[-1,8,-1],[-1,-1,-1]], dtype=np.float32),
    "Emboss"   : np.array([[-2,-1,0],[-1,1,1],[0,1,2]], dtype=np.float32),
    "Laplacian": np.array([[0,1,0],[1,-4,1],[0,1,0]], dtype=np.float32),
    "Top Sobel": np.array([[-1,-2,-1],[0,0,0],[1,2,1]], dtype=np.float32),
    "Lft Sobel": np.array([[-1,0,1],[-2,0,2],[-1,0,1]], dtype=np.float32),
    "Unsharp"  : np.array([[0,-1,0],[-1,9,-1],[0,-1,0]], dtype=np.float32) * (1/5),
    "Soft Blur": np.array([[1,2,1],[2,4,2],[1,2,1]], dtype=np.float32)/16,
    "Outline"  : np.array([[-1,-1,-1],[-1,8,-1],[-1,-1,-1]], dtype=np.float32) * 0.5,
    "Ridge"    : np.array([[0,-1,0],[-1,4,-1],[0,-1,0]], dtype=np.float32),
}
KERNEL_PRESET_NAMES = list(KERNEL_PRESETS.keys())

# Stack screen -----------------------------------------------------------------
# Normal (ingredient) effects
NORMAL_EFFS = ["Warm", "Cool", "Sepia", "Blur", "Glitch", "Pixelate", "Sketch", "Edge"]

# Recipes: frozenset of ingredients -> (Special Name, description)
RECIPES = {
    frozenset(["Warm",  "Sepia"])            : ("Vintage",    "Old-photo warmth"),
    frozenset(["Cool",  "Edge"])             : ("Neon",       "Electric outlines"),
    frozenset(["Glitch","Pixelate"])         : ("Cyberpunk",  "Digital decay"),
    frozenset(["Sketch","Sepia"])            : ("Old Sketch", "Aged line art"),
    frozenset(["Blur",  "Warm"])             : ("Dreamy",     "Soft glow"),
    frozenset(["Edge",  "Sketch"])           : ("Comic",      "Ink comic art"),
    frozenset(["Cool",  "Pixelate"])         : ("Vaporwave",  "Retro aesthetic"),
    frozenset(["Glitch","Cool","Pixelate"]) : ("Glitchwave", "Max digital chaos"),
    frozenset(["Warm",  "Cool"])             : ("Balanced",   "Neutral tone"),
    frozenset(["Blur",  "Edge"])             : ("Dream Edge", "Soft + sharp"),
}

# Recipe hint list shown on screen (all 2-ingredient ones + the 3-ingredient one)
RECIPE_HINTS = [
    ("Warm + Sepia",         "Vintage"),
    ("Cool + Edge",          "Neon"),
    ("Glitch + Pixelate",    "Cyberpunk"),
    ("Sketch + Sepia",       "Old Sketch"),
    ("Blur + Warm",          "Dreamy"),
    ("Edge + Sketch",        "Comic"),
    ("Cool + Pixelate",      "Vaporwave"),
    ("Glitch+Cool+Pixelate", "Glitchwave"),
    ("Warm + Cool",          "Balanced"),
    ("Blur + Edge",          "Dream Edge"),
]

# Legacy alias so nothing else breaks
EFF_NAMES = NORMAL_EFFS

MODE_MAIN   = "MAIN"
MODE_KERNEL = "KERNEL"
MODE_STACK  = "STACK"

# ── Drawing helpers ──────────────────────────────────────────────────────────

def _shadow_txt(surf, font, text, color, cx, cy):
    s = font.render(text, False, color)
    surf.blit(s, s.get_rect(center=(cx, cy)))

def _grid_bg(surf, w, h):
    surf.fill(CREAM)
    for x in range(0, w, 20):
        pygame.draw.line(surf, OR_L, (x, 0), (x, h), 1)
    for y in range(0, h, 20):
        pygame.draw.line(surf, OR_L, (0, y), (w, y), 1)

def _tool_btn(surf, rect, label, font_lbl, font_icon, icon_char,
              active=False, hovered=False):
    """Draw one big square tool button exactly like the reference screenshot."""
    # fill
    bg = YELLOW if active else (WHITE if hovered else OR_L)
    pygame.draw.rect(surf, bg, rect)
    # border: thick black when active/hovered, dark-orange otherwise
    bc = BLACK if (active or hovered) else OR_D
    bw = 3      if (active or hovered) else 2
    pygame.draw.rect(surf, bc, rect, bw)

    # large pixel-art icon character centred in upper 60% of button
    icon_surf  = font_icon.render(icon_char, False, BLACK)
    icon_r     = icon_surf.get_rect(center=(rect.centerx, rect.y + rect.h*2//5))
    surf.blit(icon_surf, icon_r)

    # label at bottom
    lbl_surf = font_lbl.render(label, False, BLACK)
    lbl_r    = lbl_surf.get_rect(center=(rect.centerx, rect.bottom - 22))
    # white outline for legibility
    ol = font_lbl.render(label, False, WHITE)
    for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
        surf.blit(ol, (lbl_r.x+dx, lbl_r.y+dy))
    surf.blit(lbl_surf, lbl_r)

def _small_tab(surf, rect, label, font, active=False, hovered=False):
    """Small rectangular tab button (2nd toolbar row)."""
    bg = YELLOW if active else (WHITE if hovered else OR_L)
    pygame.draw.rect(surf, bg, rect)
    bc = BLACK if (active or hovered) else OR_D
    bw = 2     if (active or hovered) else 1
    pygame.draw.rect(surf, bc, rect, bw)
    _shadow_txt(surf, font, label, BLACK if not active else BLACK, *rect.center)

# ── Main class ────────────────────────────────────────────────────────────────

class FilterScreen:
    def __init__(self):
        self.mode         = MODE_MAIN
        self.image_orig   = None
        self.image_disp   = None
        self.kernel_size  = 3
        self.kernel_vals  = self._identity(3)
        self.effect_stack = []
        self.hamburger    = False
        self.hover        = None          # name of hovered element
        self._ready       = False
        self._load_default()

    # ── image helpers ────────────────────────────────────────────────────────

    def _identity(self, n):
        k = np.zeros((n, n), dtype=np.float32)
        k[n//2, n//2] = 1.0
        return k

    def _load_default(self):
        p = os.path.join(os.path.dirname(__file__), "testimage",
                         "annie-spratt-mucCaCLFowY-unsplash.jpg")
        if os.path.exists(p):
            self._load_path(p)

    def _load_path(self, path):
        img = cv2.imread(path)
        if img is None: return
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w = img.shape[:2]
        sc = min(740/w, 380/h)
        self.image_orig = cv2.resize(img, (int(w*sc), int(h*sc)))
        self.image_disp = self.image_orig.copy()
        self.effect_stack = []

    def _open_dialog(self):
        root = tk.Tk(); root.withdraw()
        p = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        root.destroy()
        if p: self._load_path(p)

    def _apply_kernel(self):
        if self.image_orig is not None:
            self.image_disp = cv2.filter2D(self.image_orig, -1, self.kernel_vals)

    def _apply_one(self, img, e):
        """Apply a single named effect to img and return result."""
        if   e == "Sepia":    return utils.apply_sepia(img)
        elif e == "Warm":     return utils.apply_warm(img)
        elif e == "Cool":     return utils.apply_cool(img)
        elif e == "Pixelate": return utils.apply_pixelate(img, 20)
        elif e == "Glitch":   return utils.apply_glitch(img)
        elif e == "Sketch":   return utils.apply_pencil_sketch(img)
        elif e == "Blur":     return utils.apply_blur(img, 9)
        elif e == "Edge":     return utils.apply_edge_detection(img)
        return img

    def _detect_recipe(self):
        """Return (special_name, description) if current stack matches a recipe, else None."""
        key = frozenset(self.effect_stack)
        return RECIPES.get(key, None)

    def _apply_stack(self):
        if self.image_orig is None: return
        t = self.image_orig.copy()
        for e in self.effect_stack:
            t = self._apply_one(t, e)
        self.image_disp = t

    # ── fonts ────────────────────────────────────────────────────────────────

    def _fonts(self):
        if self._ready: return
        fp = os.path.join(os.path.dirname(__file__), "dsi_shell",
                          "assets", "fonts", "PressStart2P-Regular.ttf")
        if os.path.exists(fp):
            self._fT = pygame.font.Font(fp, 22)   # titles in banners
            self._fB = pygame.font.Font(fp, 14)   # body labels
            self._fS = pygame.font.Font(fp, 10)   # small
            self._fI = pygame.font.Font(fp, 48)   # icon char
        else:
            self._fT = pygame.font.SysFont("courier", 26, bold=True)
            self._fB = pygame.font.SysFont("courier", 18, bold=True)
            self._fS = pygame.font.SysFont("courier", 13, bold=True)
            self._fI = pygame.font.SysFont("courier", 52, bold=True)
        self._ready = True

    # ── events ───────────────────────────────────────────────────────────────

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            bx, by = event.pos[0]-BOT.left, event.pos[1]-BOT.top
            self.hover = None
            if BOT.collidepoint(*event.pos):
                self._do_hover(bx, by)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            bx, by = event.pos[0]-BOT.left, event.pos[1]-BOT.top
            if BOT.collidepoint(*event.pos):
                self._do_click(bx, by)

    def _do_hover(self, x, y):
        if self.mode == MODE_MAIN:
            for i, r in enumerate(BTN_RECTS):
                if r.collidepoint(x, y):
                    self.hover = ("btn", i); return
            # hamburger
            hr = pygame.Rect(BOT.width - 130, 4, 120, ROW1_H - 8)
            if hr.collidepoint(x, y): self.hover = "ham"
        elif self.mode in (MODE_KERNEL, MODE_STACK):
            br = pygame.Rect(20, BOT.height - FOOT_H + 6, 110, FOOT_H - 12)
            if br.collidepoint(x, y): self.hover = "back"; return
        if self.mode == MODE_KERNEL:
            for i in range(len(KERNEL_PRESET_NAMES)):
                if self._preset_btn_rect(i).collidepoint(x, y):
                    self.hover = ("kpre", i); return
        if self.mode == MODE_STACK:
            for i in range(len(EFF_NAMES)):
                r = self._eff_rect(i)
                if r.collidepoint(x, y):
                    self.hover = ("eff", i)

    def _do_click(self, x, y):
        if self.hamburger:
            # close on any click
            menu_r = self._ham_menu_rect()
            if menu_r.collidepoint(x, y):
                pass  # future: apply preset
            self.hamburger = False
            return

        if self.mode == MODE_MAIN:
            hr = pygame.Rect(BOT.width - 130, 4, 120, ROW1_H - 8)
            if hr.collidepoint(x, y):
                self.hamburger = True; return

            for i, r in enumerate(BTN_RECTS):
                if r.collidepoint(x, y):
                    if i == 0: self._open_dialog()
                    elif i == 1: self.mode = MODE_KERNEL
                    elif i == 2: self.mode = MODE_STACK
                    return

        elif self.mode == MODE_KERNEL:
            # Back
            if pygame.Rect(20, BOT.height-FOOT_H+6, 110, FOOT_H-12).collidepoint(x,y):
                self.mode = MODE_MAIN; return
            # Size toggle (under grid)
            sz_r = pygame.Rect(KG_X, KG_Y + KG_SIZE + 8, 120, 34)
            if sz_r.collidepoint(x, y):
                n = 5 if self.kernel_size==3 else 3
                self.kernel_size = n
                self.kernel_vals = self._identity(n)
                self._apply_kernel(); return
            # Preset buttons
            for i, name in enumerate(KERNEL_PRESET_NAMES):
                r = self._preset_btn_rect(i)
                if r.collidepoint(x, y):
                    p = KERNEL_PRESETS[name]
                    if p.shape == (self.kernel_size, self.kernel_size):
                        self.kernel_vals = p.copy()
                    else:
                        # resize preset to current kernel_size (pad/crop with identity)
                        base = self._identity(self.kernel_size)
                        mn = min(p.shape[0], self.kernel_size)
                        base[:mn,:mn] = p[:mn,:mn]
                        self.kernel_vals = base
                    self._apply_kernel(); return
            # Cell click
            cw = KG_SIZE // self.kernel_size
            if pygame.Rect(KG_X, KG_Y, KG_SIZE, KG_SIZE).collidepoint(x,y):
                gc = (x - KG_X) // cw
                gr = (y - KG_Y) // cw
                if 0<=gc<self.kernel_size and 0<=gr<self.kernel_size:
                    self.kernel_vals[gr,gc] = round(self.kernel_vals[gr,gc] + 0.5, 1)
                    if self.kernel_vals[gr,gc] > 2.0:
                        self.kernel_vals[gr,gc] = -1.0
                    self._apply_kernel()

        elif self.mode == MODE_STACK:
            if pygame.Rect(20, BOT.height-FOOT_H+6, 110, FOOT_H-12).collidepoint(x,y):
                self.mode = MODE_MAIN; return
            # Clear
            cr = pygame.Rect(BOT.width-150, BOT.height-FOOT_H+6, 130, FOOT_H-12)
            if cr.collidepoint(x,y):
                self.effect_stack = []
                if self.image_orig is not None:
                    self.image_disp = self.image_orig.copy()
                return
            for i in range(len(NORMAL_EFFS)):
                if self._eff_rect(i).collidepoint(x,y):
                    eff = NORMAL_EFFS[i]
                    # Toggle: clicking again removes it
                    if eff in self.effect_stack:
                        self.effect_stack.remove(eff)
                    else:
                        self.effect_stack.append(eff)
                    self._apply_stack(); return

    def _eff_rect(self, i):
        """Screen-space rect for ingredient button i (matches _draw_stack layout)."""
        L_X  = 10
        L_W  = 420
        cols, bpad = 4, 8
        bw = (L_W - bpad*(cols+1)) // cols
        bh = 52
        col = i % cols; row = i // cols
        AREA_Y = WORK_Y + 8
        x = L_X + bpad + col*(bw+bpad)
        y = AREA_Y + bpad + row*(bh+bpad)
        return pygame.Rect(x, y, bw, bh)

    def _ham_menu_rect(self):
        return pygame.Rect(BOT.width-230, ROW1_H+ROW2_H, 220, 170)

    # ── draw ─────────────────────────────────────────────────────────────────

    def draw(self, surface):
        self._fonts()

        # ── TOP SCREEN ──────────────────────────────────────────────────────
        ts = pygame.Surface((TOP.width, TOP.height))
        _grid_bg(ts, TOP.width, TOP.height)

        # white canvas frame centred on top screen
        frame = pygame.Rect(30, 30, TOP.width-60, TOP.height-60)
        pygame.draw.rect(ts, WHITE, frame)
        pygame.draw.rect(ts, BLACK, frame, 3)

        if self.image_disp is not None:
            img_s = pygame.surfarray.make_surface(self.image_disp.swapaxes(0,1))
            pr = img_s.get_rect(center=frame.center)
            ts.blit(img_s, pr.clamp(frame))
        else:
            _shadow_txt(ts, self._fB, "No image  -  tap Search",
                        OR_D, frame.centerx, frame.centery)

        surface.blit(ts, TOP.topleft)
        pygame.draw.rect(surface, BLACK, TOP, 4)

        # ── BOTTOM SCREEN ───────────────────────────────────────────────────
        bs = pygame.Surface((BOT.width, BOT.height))
        _grid_bg(bs, BOT.width, BOT.height)

        if   self.mode == MODE_MAIN:   self._draw_main(bs)
        elif self.mode == MODE_KERNEL: self._draw_kernel(bs)
        elif self.mode == MODE_STACK:  self._draw_stack(bs)

        surface.blit(bs, BOT.topleft)
        pygame.draw.rect(surface, BLACK, BOT, 4)

    # ── bottom-screen draw functions ─────────────────────────────────────────

    def _draw_topbar(self, surf, centre_label=""):
        """Row 1 – solid orange bar with Exit / label / Send and hamburger."""
        pygame.draw.rect(surf, OR, (0, 0, BOT.width, ROW1_H))
        pygame.draw.line(surf, BLACK, (0, ROW1_H), (BOT.width, ROW1_H), 2)

        # Exit  (left)
        ex = pygame.Rect(10, 6, 90, ROW1_H-12)
        pygame.draw.rect(surf, CREAM, ex); pygame.draw.rect(surf, BLACK, ex, 2)
        _shadow_txt(surf, self._fB, "Exit", BLACK, ex.centerx, ex.centery)

        # Send  (right)
        sn = pygame.Rect(BOT.width-100, 6, 90, ROW1_H-12)
        pygame.draw.rect(surf, CREAM, sn); pygame.draw.rect(surf, BLACK, sn, 2)
        _shadow_txt(surf, self._fB, "Send", BLACK, sn.centerx, sn.centery)

        # Hamburger  (right of Send → used only on main screen)
        hr = pygame.Rect(BOT.width-130, 4, 120, ROW1_H-8)
        ham_hover = self.hover == "ham"
        bg = YELLOW if self.hamburger else (OR_L if ham_hover else CREAM)
        pygame.draw.rect(surf, bg, hr)
        bc = BLACK if (self.hamburger or ham_hover) else OR_D
        pygame.draw.rect(surf, bc, hr, 2)
        # three lines icon
        for i in range(3):
            lx1, lx2 = hr.x+10, hr.right-10
            ly = hr.y + 10 + i*9
            pygame.draw.line(surf, BLACK, (lx1,ly), (lx2,ly), 3)

    def _draw_row2(self, surf, mode):
        pass  # tab row removed

    def _draw_footer(self, surf, show_clear=False):
        y0 = BOT.height - FOOT_H
        pygame.draw.rect(surf, OR, (0, y0, BOT.width, FOOT_H))
        pygame.draw.line(surf, BLACK, (0, y0), (BOT.width, y0), 2)

        # Back
        bk = pygame.Rect(20, y0+6, 110, FOOT_H-12)
        is_back = self.hover == "back"
        bg = YELLOW if is_back else CREAM
        pygame.draw.rect(surf, bg, bk)
        pygame.draw.rect(surf, BLACK if is_back else OR_D, bk, 2)
        _shadow_txt(surf, self._fB, "Back", BLACK, bk.centerx, bk.centery)

        # Save
        sv = pygame.Rect(BOT.width-130, y0+6, 110, FOOT_H-12)
        pygame.draw.rect(surf, CREAM, sv); pygame.draw.rect(surf, BLACK, sv, 2)
        _shadow_txt(surf, self._fB, "Save", BLACK, sv.centerx, sv.centery)

        if show_clear:
            cl = pygame.Rect(BOT.width-150, y0+6, 130, FOOT_H-12)
            pygame.draw.rect(surf, OR_L, cl); pygame.draw.rect(surf, OR_D, cl, 2)
            _shadow_txt(surf, self._fS, "Clear", BLACK, cl.centerx, cl.centery)

    # ── MAIN ─────────────────────────────────────────────────────────────────

    def _draw_main(self, surf):
        self._draw_topbar(surf)
        self._draw_row2(surf, MODE_MAIN)

        labels  = ["Search", "Kernel",  "Stack" ]
        icons   = [  "?",     "#",       "x"    ]  # placeholder glyphs

        for i, (lbl, icon) in enumerate(zip(labels, icons)):
            r      = BTN_RECTS[i]
            active = False          # nothing permanently selected on main
            hov    = isinstance(self.hover, tuple) and self.hover == ("btn", i)
            _tool_btn(surf, r, lbl, self._fB, self._fI, icon, active, hov)

        # Filmstrip bar
        fy = BOT.height - FOOT_H - FILM_H
        pygame.draw.rect(surf, OR_L, (0, fy, BOT.width, FILM_H))
        pygame.draw.line(surf, BLACK, (0, fy), (BOT.width, fy), 2)
        # thumbnails
        tw, th, gap = 66, FILM_H-10, 8
        cx = BOT.width//2
        for di in range(-3, 4):
            fx = cx + di*(tw+gap) - tw//2
            fr = pygame.Rect(fx, fy+5, tw, th)
            if not (0 <= fr.x and fr.right <= BOT.width): continue
            is_cen = di == 0
            bc = OR if is_cen else OR_D
            bw = 3 if is_cen else 1
            pygame.draw.rect(surf, WHITE if is_cen else OR_L, fr)
            pygame.draw.rect(surf, bc, fr, bw)
            if is_cen and self.image_disp is not None:
                tb = cv2.resize(self.image_disp, (tw-4, th-4))
                ts = pygame.surfarray.make_surface(tb.swapaxes(0,1))
                surf.blit(ts, (fr.x+2, fr.y+2))

        # Hamburger overlay
        if self.hamburger:
            ov = pygame.Surface((BOT.width, BOT.height), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 100)); surf.blit(ov, (0,0))
            mr = self._ham_menu_rect()
            pygame.draw.rect(surf, CREAM, mr)
            pygame.draw.rect(surf, OR,    mr, 4)
            pygame.draw.rect(surf, BLACK, mr, 1)
            _shadow_txt(surf, self._fS, "Loaded Filters", OR_D,
                        mr.centerx, mr.y+22)
            for i, f in enumerate(["1977", "Clarendon", "Original"]):
                fr = pygame.Rect(mr.x+16, mr.y+44+i*42, mr.w-32, 36)
                pygame.draw.rect(surf, OR_L, fr)
                pygame.draw.rect(surf, OR_D, fr, 2)
                _shadow_txt(surf, self._fB, f, BLACK, fr.centerx, fr.centery)

        self._draw_footer(surf)

    # ── KERNEL ───────────────────────────────────────────────────────────────

    def _preset_btn_rect(self, i):
        """Rect for kernel preset button i (right panel)."""
        px = KG_X + KG_SIZE + 16
        pw = BOT.width - px - 10
        ph = 34
        pad = 6
        return pygame.Rect(px, WORK_Y + 14 + i*(ph+pad), pw, ph)

    def _draw_kernel(self, surf):
        self._draw_topbar(surf)

        # ── editable grid (left) ──────────────────────────────────────────
        cw = KG_SIZE // self.kernel_size
        for row in range(self.kernel_size):
            for col in range(self.kernel_size):
                cell = pygame.Rect(KG_X+col*cw, KG_Y+row*cw, cw, cw)
                v = self.kernel_vals[row, col]
                bg = YELLOW if v > 0 else ((180,200,255) if v < 0 else WHITE)
                pygame.draw.rect(surf, bg, cell)
                pygame.draw.rect(surf, BLACK, cell, 2)
                vl = self._fS.render(f"{v:.1f}", False, BLACK)
                surf.blit(vl, vl.get_rect(center=cell.center))
        pygame.draw.rect(surf, OR, (KG_X, KG_Y, KG_SIZE, KG_SIZE), 3)

        # size toggle under grid
        sz_r = pygame.Rect(KG_X, KG_Y + KG_SIZE + 8, 120, 34)
        pygame.draw.rect(surf, OR_L, sz_r); pygame.draw.rect(surf, OR_D, sz_r, 2)
        _shadow_txt(surf, self._fS, f"Size: {self.kernel_size}x{self.kernel_size}",
                    BLACK, sz_r.centerx, sz_r.centery)

        # ── preset buttons (right) ────────────────────────────────────────
        for i, name in enumerate(KERNEL_PRESET_NAMES):
            r = self._preset_btn_rect(i)
            if r.bottom > BOT.height - FOOT_H - 4:
                break
            active = np.array_equal(self.kernel_vals,
                                    KERNEL_PRESETS[name].reshape(self.kernel_size, self.kernel_size)
                                    ) if KERNEL_PRESETS[name].shape == (self.kernel_size, self.kernel_size) else False
            hov = isinstance(self.hover, tuple) and self.hover == ("kpre", i)
            bg = YELLOW if active else (WHITE if hov else OR_L)
            bc = BLACK  if (active or hov) else OR_D
            pygame.draw.rect(surf, bg, r)
            pygame.draw.rect(surf, bc, r, 2 if not (active or hov) else 3)
            lbl = self._fS.render(name, False, BLACK)
            surf.blit(lbl, lbl.get_rect(midleft=(r.x+8, r.centery)))

        self._draw_footer(surf)

    # ── STACK ────────────────────────────────────────────────────────────────

    def _draw_stack(self, surf):
        self._draw_topbar(surf)
        self._draw_row2(surf, MODE_STACK)

        # ── Layout ──────────────────────────────────────────────────────────
        # Left panel: ingredient buttons  (8 effects, 4-col grid)
        L_W  = 420
        L_X  = 10
        # Right panel: current stack + recipe unlock
        R_X  = L_X + L_W + 12
        R_W  = BOT.width - R_X - 10
        AREA_Y = WORK_Y + 8
        AREA_H = BOT.height - WORK_Y - FOOT_H - 16

        # ── Ingredient buttons (4 columns × 2 rows) ──────────────────────
        cols, bpad = 4, 8
        bw = (L_W - bpad*(cols+1)) // cols
        bh = 52
        for i, eff in enumerate(NORMAL_EFFS):
            col = i % cols; row = i // cols
            r = pygame.Rect(L_X + bpad + col*(bw+bpad),
                            AREA_Y + bpad + row*(bh+bpad), bw, bh)
            in_stack = eff in self.effect_stack
            hov = isinstance(self.hover, tuple) and self.hover == ("eff", i)
            # active (yellow) if already in stack
            bg = YELLOW if in_stack else (WHITE if hov else OR_L)
            pygame.draw.rect(surf, bg, r)
            bc = BLACK if (in_stack or hov) else OR_D
            bwt = 3 if (in_stack or hov) else 2
            pygame.draw.rect(surf, bc, r, bwt)
            lbl = self._fS.render(eff, False, BLACK)
            surf.blit(lbl, lbl.get_rect(center=r.center))

        # ── Recipe hints (below ingredient buttons) ──────────────────────
        hints_y = AREA_Y + bpad + 2*(bh+bpad) + 8
        htitle = self._fS.render("Recipes:", False, OR_D)
        surf.blit(htitle, (L_X + bpad, hints_y))
        hints_y += 20
        for recipe_str, special_name in RECIPE_HINTS:
            # Check if this recipe is matched by current stack
            matched = False
            for k,(sn,_) in RECIPES.items():
                if sn == special_name and k.issubset(set(self.effect_stack)):
                    matched = True; break
            col = (0, 160, 0) if matched else (120, 80, 0)
            line = self._fS.render(f"{recipe_str} -> {special_name}",
                                   False, col)
            surf.blit(line, (L_X + bpad, hints_y))
            hints_y += 18
            if hints_y > AREA_Y + AREA_H - 20:
                break   # don't overflow

        # ── Right panel: current stack + unlock banner ───────────────────
        sp = pygame.Rect(R_X, AREA_Y, R_W, AREA_H)
        pygame.draw.rect(surf, CREAM, sp)
        pygame.draw.rect(surf, OR, sp, 3)
        pygame.draw.rect(surf, BLACK, sp, 1)

        _shadow_txt(surf, self._fS, "Stack", OR_D, sp.centerx, sp.y+14)
        pygame.draw.line(surf, OR_D, (sp.x+8, sp.y+26), (sp.right-8, sp.y+26), 1)

        # list ingredients
        for i, e in enumerate(self.effect_stack):
            lbl = self._fS.render(f"+ {e}", False, BLACK)
            surf.blit(lbl, (sp.x+10, sp.y+34+i*20))
            if sp.y+34+i*20 > sp.bottom - 60:
                break

        # unlock banner at bottom of right panel
        recipe = self._detect_recipe()
        banner_r = pygame.Rect(sp.x+4, sp.bottom-52, sp.w-8, 44)
        if recipe:
            sname, sdesc = recipe
            pygame.draw.rect(surf, YELLOW, banner_r)
            pygame.draw.rect(surf, BLACK, banner_r, 2)
            _shadow_txt(surf, self._fS, f"★ {sname}!", BLACK,
                        banner_r.centerx, banner_r.y+14)
            sub = self._fS.render(sdesc, False, OR_D)
            surf.blit(sub, sub.get_rect(center=(banner_r.centerx, banner_r.y+32)))
        else:
            pygame.draw.rect(surf, OR_L, banner_r)
            pygame.draw.rect(surf, OR_D, banner_r, 1)
            hint = self._fS.render("Combine for specials", False, OR_D)
            surf.blit(hint, hint.get_rect(center=banner_r.center))

        self._draw_footer(surf, show_clear=True)

