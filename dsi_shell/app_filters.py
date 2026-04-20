"""
app_filters.py  —  Flipnote-style Filter application.
"""

import pygame
import numpy as np
import cv2
import os
from tkinter import filedialog
import tkinter as tk
from base_app import BaseApp
from font_manager import render as frender
from constants import DSI_W, DSI_H, COL_WHITE, COL_BLACK

# Colors from the Flipnote reference
FN_ORANGE = (255, 100, 30)
FN_ORANGE_DARK = (200, 70, 20)
FN_BG_WHITE = (255, 255, 255)
FN_GRID_BLUE = (230, 240, 250)
FN_YELLOW = (255, 240, 50)
FN_YELLOW_DARK = (180, 160, 20)
FN_BUTTON_BORDER = (120, 110, 100)
FN_TEXT_ORANGE = (230, 80, 10)

# Screen Modes
MODE_MAIN = "MAIN"
MODE_KERNEL = "KERNEL"
MODE_STACK = "STACK"

class FiltersApp(BaseApp):
    def __init__(self):
        self.mode = MODE_MAIN
        self.image_original = None
        self.image_display = None
        self.image_path = "testimage/annie-spratt-mucCaCLFowY-unsplash.jpg"
        self._load_initial_image()
        
        # Kernel settings
        self.kernel_size = 3
        self.kernel_values = np.zeros((3, 3), dtype=np.float32)
        self.kernel_values[1, 1] = 1.0  # Identity by default
        
        # Stack effects
        self.effect_stack = []
        self.available_effects = ["Glitch", "Pixelate", "Sketch", "Warm", "Cool", "Sepia"]
        
        self.hamburger_open = False
        self.loaded_filters = ["1977", "Clarendon", "Gingham", "Moon"]
        
        self.scroll_pos = 0
        
        # For preview grid
        self._wobble = 0.0
        self._anim_t = 0.0

    def _load_initial_image(self):
        if os.path.exists(self.image_path):
            img = cv2.imread(self.image_path)
            if img is not None:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                # Resize to fit in the top screen frame while keeping aspect ratio roughly
                self.image_original = cv2.resize(img, (220, 140))
                self.image_display = self.image_original.copy()

    def update(self, dt: float):
        self._anim_t += dt
        self._wobble = np.sin(self._anim_t * 5.0) * 2.0

    def handle_key(self, event: pygame.event.Event):
        # Allow normal quit via shell
        pass

    def handle_mouse(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            if self.mode == MODE_MAIN:
                self._handle_main_click(x, y)
            elif self.mode == MODE_KERNEL:
                self._handle_kernel_click(x, y)
            elif self.mode == MODE_STACK:
                self._handle_stack_click(x, y)

    def _handle_main_click(self, x, y):
        # check hamburger menu top right (coords adjusted for top screen offset)
        # Note: mouse coords from BaseApp might be screen specific or global? 
        # Usually handle_mouse gets bot screen coords if it's the touchscreen.
        # But if we want top screen interactions, we have to offset it if handled globally 
        # Typically the DSi shell only sends bot screen touches! 
        # So we'll map top screen UI into bot screen or handle global coords properly.
        # Let's assume all bottom screen clicks:
        
        # Bottom screen bounds: 0 to 256 wide, 0 to 192 high.
        # "Exit" top left 
        if 0 < x < 50 and 0 < y < 25:
             # handle exit to home screen (might need transition request, handled by main)
             pass
        
        # Icon 1: Search Image
        if 5 < x < 85 and 35 < y < 95:
            self._open_file_dialog()

        # Icon 2: Custom Kernel (Paint position)
        if 90 < x < 165 and 95 < y < 165:
            self.mode = MODE_KERNEL

        # Icon 3: Stack Effects (Erase position)
        if 170 < x < 245 and 95 < y < 165:
            self.mode = MODE_STACK
            
        # Hamburger menu button (Top right of Bottom Screen for now)
        if 210 < x < 256 and 35 < y < 65:
            self.hamburger_open = not self.hamburger_open
        else:
            if self.hamburger_open:
                # check if clicked on a filter in menu
                if 160 < x < 250 and 65 < y < 165:
                    idx = (y - 65) // 25
                    if idx < len(self.loaded_filters):
                        print(f"Applied {self.loaded_filters[idx]}") # Placeholder
                self.hamburger_open = False

    def _handle_kernel_click(self, x, y):
        # Back
        if 5 < x < 60 and 165 < y < 192:
            self.mode = MODE_MAIN
            
        # Size toggle
        if 180 < x < 240 and 20 < y < 40:
            self.kernel_size = 5 if self.kernel_size == 3 else 3
            self.kernel_values = np.zeros((self.kernel_size, self.kernel_size), dtype=np.float32)
            self.kernel_values[self.kernel_size//2, self.kernel_size//2] = 1.0
            self._apply_custom_kernel()

        # Grid cells
        if 80 < x < 160 and 60 < y < 140:
            grid_x = (x - 80) // (80 // self.kernel_size)
            grid_y = (y - 60) // (80 // self.kernel_size)
            if 0 <= grid_x < self.kernel_size and 0 <= grid_y < self.kernel_size:
                # Cycle values: 0 -> 0.5 -> 1 -> -1 -> -0.5 -> 0...
                self.kernel_values[grid_y, grid_x] += 0.5
                if self.kernel_values[grid_y, grid_x] > 1.5:
                    self.kernel_values[grid_y, grid_x] = -1.0
                self._apply_custom_kernel()
                
        # Apply button test
        if 180 < x < 240 and 60 < y < 90:
            self._apply_custom_kernel()

    def _apply_custom_kernel(self):
        if self.image_original is not None:
            self.image_display = cv2.filter2D(self.image_original, -1, self.kernel_values)

    def _handle_stack_click(self, x, y):
        # Back
        if 5 < x < 60 and 165 < y < 192:
            self.mode = MODE_MAIN
            
        # Select effect to add
        for i, eff in enumerate(self.available_effects):
            if 10 < x < 100 and 30 + i*20 < y < 45 + i*20:
                self.effect_stack.append(eff)
                self._apply_stack()
        
        # Clear stack
        if 120 < x < 200 and 165 < y < 192:
            self.effect_stack = []
            if self.image_original is not None:
                self.image_display = self.image_original.copy()

    def _apply_stack(self):
        if self.image_original is None: return
        tmp = self.image_original.copy()
        
        # Import dynamically here to avoid circular imports or missing modules
        import utils
        
        for eff in self.effect_stack:
            if eff == "Sepia":
                tmp = utils.apply_sepia(tmp)
            elif eff == "Warm":
                tmp = utils.apply_warm(tmp)
            elif eff == "Cool":
                tmp = utils.apply_cool(tmp)
            elif eff == "Pixelate":
                tmp = utils.apply_pixelate(tmp, blocks=20)
            elif eff == "Glitch":
                tmp = utils.apply_glitch(tmp)
            elif eff == "Sketch":
                tmp = utils.apply_pencil_sketch(tmp)
                
        self.image_display = tmp

    def _open_file_dialog(self):
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename()
        root.destroy()
        if path:
            self.image_path = path
            img = cv2.imread(path)
            if img is not None:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                self.image_original = cv2.resize(img, (220, 140))
                self.image_display = self.image_original.copy()
                self.effect_stack = []
                self.kernel_values = np.zeros((3, 3), dtype=np.float32)
                self.kernel_values[1, 1] = 1.0

    def draw(self, top: pygame.Surface, bot: pygame.Surface):
        self._draw_top(top)
        self._draw_bot(bot)

    def _draw_top(self, surf: pygame.Surface):
        surf.fill(FN_BG_WHITE)
        
        # Grid Pattern
        for x in range(0, DSI_W, 10):
            pygame.draw.line(surf, FN_GRID_BLUE, (x, 0), (x, DSI_H))
        for y in range(0, DSI_H, 10):
            pygame.draw.line(surf, FN_GRID_BLUE, (0, y), (DSI_W, y))
            
        # Draw frame boundary
        frame = pygame.Rect(18, 18, 220, 140)
        pygame.draw.rect(surf, (200, 200, 205), frame.inflate(4, 4), border_radius=4)
        
        # Display image
        if self.image_display is not None:
            img_surf = pygame.surfarray.make_surface(self.image_display.swapaxes(0, 1))
            surf.blit(img_surf, frame.topleft)
        else:
            pygame.draw.rect(surf, (240, 240, 240), frame)
            msg = frender("No Image Loaded", 8, FN_TEXT_ORANGE)
            surf.blit(msg, msg.get_rect(center=frame.center))

    def _draw_bot(self, surf: pygame.Surface):
        surf.fill(FN_BG_WHITE)
        # Background grid
        for x in range(0, DSI_W, 10):
            pygame.draw.line(surf, FN_GRID_BLUE, (x, 0), (x, DSI_H))
        for y in range(0, DSI_H, 10):
            pygame.draw.line(surf, FN_GRID_BLUE, (0, y), (DSI_W, y))

        if self.mode == MODE_MAIN:
            self._draw_main_bot(surf)
        elif self.mode == MODE_KERNEL:
            self._draw_kernel_bot(surf)
        elif self.mode == MODE_STACK:
            self._draw_stack_bot(surf)

    def _draw_main_bot(self, surf: pygame.Surface):
        # Top bar
        pygame.draw.rect(surf, FN_ORANGE, (0, 0, DSI_W, 25))
        exit_btn = frender("Exit", 8, COL_WHITE)
        surf.blit(exit_btn, (10, 5))
        send_btn = frender("Send", 8, COL_WHITE)
        surf.blit(send_btn, (DSI_W - 50, 5))
        
        # 1. Search Image
        btn1 = pygame.Rect(5, 35, 80, 50)
        pygame.draw.rect(surf, FN_YELLOW, btn1)
        pygame.draw.rect(surf, COL_BLACK, btn1, 2)
        txt = frender("Search", 8, COL_BLACK)
        surf.blit(txt, (btn1.centerx - 25, btn1.centery - 4))
        
        # Top right Hamburger area
        ham_rect = pygame.Rect(DSI_W - 35, 35, 30, 25)
        pygame.draw.rect(surf, FN_ORANGE, ham_rect, border_radius=4)
        for i in range(3):
            pygame.draw.line(surf, COL_WHITE, (ham_rect.x+5, ham_rect.y+6+i*6), (ham_rect.right-5, ham_rect.y+6+i*6), 2)

        # 2. Paint -> Custom Kernel
        paint_len = pygame.Rect(90, 95, 75, 70)
        pygame.draw.rect(surf, FN_ORANGE, paint_len)
        pygame.draw.rect(surf, FN_ORANGE_DARK, paint_len, 2)
        lbl = frender("Kernel", 7, COL_WHITE)
        surf.blit(lbl, (paint_len.x+10, paint_len.y+10))
        
        # 3. Erase -> Stack Effects
        erase_btn = pygame.Rect(170, 95, 75, 70)
        pygame.draw.rect(surf, FN_ORANGE, erase_btn)
        pygame.draw.rect(surf, FN_ORANGE_DARK, erase_btn, 2)
        lbl = frender("Stack", 7, COL_WHITE)
        surf.blit(lbl, (erase_btn.x+10, erase_btn.y+10))
        
        # Hamburger dropdown display
        if self.hamburger_open:
            menu_rect = pygame.Rect(DSI_W - 100, 65, 95, 100)
            pygame.draw.rect(surf, COL_WHITE, menu_rect)
            pygame.draw.rect(surf, FN_ORANGE, menu_rect, 2)
            pygame.draw.rect(surf, FN_ORANGE, (menu_rect.x, menu_rect.y, menu_rect.w, 15))
            txt = frender("Loaded Filters", 4, COL_WHITE)
            surf.blit(txt, (menu_rect.x+5, menu_rect.y+5))
            for i, f in enumerate(self.loaded_filters):
                r = pygame.Rect(menu_rect.x, menu_rect.y + 15 + i*25, menu_rect.w, 25)
                pygame.draw.rect(surf, FN_BUTTON_BORDER, r, 1)
                txt = frender(f, 6, COL_BLACK)
                surf.blit(txt, (r.x + 5, r.y + 10))

        # Bottom bar
        pygame.draw.rect(surf, FN_ORANGE, (0, 170, DSI_W, 22))
        back_btn = frender("Back", 8, COL_WHITE)
        surf.blit(back_btn, (10, 175))
        save_btn = frender("Save", 8, COL_WHITE)
        surf.blit(save_btn, (DSI_W - 50, 175))

    def _draw_kernel_bot(self, surf: pygame.Surface):
        pygame.draw.rect(surf, FN_ORANGE, (0, 0, DSI_W, 20))
        t = frender("CUSTOM KERNEL", 8, COL_WHITE)
        surf.blit(t, (DSI_W//2 - 60, 5))
        
        # Size toggle
        sz_btn = pygame.Rect(180, 25, 60, 20)
        pygame.draw.rect(surf, FN_YELLOW, sz_btn, border_radius=4)
        pygame.draw.rect(surf, COL_BLACK, sz_btn, 2, border_radius=4)
        txt = frender(f"{self.kernel_size}x{self.kernel_size}", 6, COL_BLACK)
        surf.blit(txt, (sz_btn.x+5, sz_btn.y+5))
        
        # Grid
        grid_rect = pygame.Rect(80, 60, 80, 80)
        pygame.draw.rect(surf, FN_BG_WHITE, grid_rect)
        cell_size = 80 // self.kernel_size
        for r in range(self.kernel_size):
            for c in range(self.kernel_size):
                cell = pygame.Rect(grid_rect.x + c*cell_size, grid_rect.y + r*cell_size, cell_size, cell_size)
                pygame.draw.rect(surf, COL_BLACK, cell, 1)
                val = self.kernel_values[r, c]
                vtxt = frender(f"{val:.1f}", 5, FN_TEXT_ORANGE)
                surf.blit(vtxt, (cell.x+2, cell.y+cell_size//2-2))

        # Bottom
        pygame.draw.rect(surf, FN_ORANGE, (0, 170, DSI_W, 22))
        bt = frender("BACK", 8, COL_WHITE)
        surf.blit(bt, (15, 175))

    def _draw_stack_bot(self, surf: pygame.Surface):
        pygame.draw.rect(surf, FN_ORANGE, (0, 0, DSI_W, 20))
        t = frender("EFFECT STACK", 8, COL_WHITE)
        surf.blit(t, (DSI_W//2 - 60, 5))
        
        # Available list
        for i, eff in enumerate(self.available_effects):
            r = pygame.Rect(10, 30 + i*20, 90, 15)
            pygame.draw.rect(surf, FN_YELLOW, r)
            pygame.draw.rect(surf, COL_BLACK, r, 1)
            txt = frender(eff, 6, COL_BLACK)
            surf.blit(txt, (r.x+5, r.y+3))
            
        # Display Stack
        surf.blit(frender("Current Stack:", 6, FN_TEXT_ORANGE), (120, 30))
        for i, eff in enumerate(self.effect_stack[-8:]):
            txt = frender(eff, 5, COL_BLACK)
            surf.blit(txt, (120, 45 + i*12))

        # Clear
        clr = pygame.Rect(120, 165, 80, 20)
        pygame.draw.rect(surf, FN_ORANGE, clr)
        c = frender("CLEAR", 8, COL_WHITE)
        surf.blit(c, (130, 170))

        # Bottom
        pygame.draw.rect(surf, FN_ORANGE, (0, 170, 60, 22))
        bt = frender("BACK", 8, COL_WHITE)
        surf.blit(bt, (10, 175))
