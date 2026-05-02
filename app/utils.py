import tkinter as tk
from tkinter import filedialog
from pathlib import Path

# Eagerly create hidden Tk root BEFORE SDL/Pygame touches the display.
# On macOS, Tk and SDL both claim the Cocoa NSApplication; if SDL wins
# first (via pygame.init()), Tk's TkpGetColor crashes with SIGABRT.
try:
    _tk_root = tk.Tk()
    _tk_root.withdraw()
except tk.TclError:
    _tk_root = None

import cv2
import numpy as np
import pygame
import os


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def project_path(*parts):
    return str(PROJECT_ROOT.joinpath(*parts))


def open_file_dialog(**kwargs):
    path = filedialog.askopenfilename(**kwargs)
    return path

def save_file_dialog(**kwargs):
    path = filedialog.asksaveasfilename(**kwargs)
    return path

def load_image(path, size=None):
    if not os.path.exists(path):
        return None
    img = cv2.imread(path)
    if img is None:
        return None
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    if size:
        img = cv2.resize(img, size)
    return img

def cv2_to_pygame(cv2_img):
    return pygame.surfarray.make_surface(cv2_img.swapaxes(0, 1))

def apply_kernel(img, kernel):
    return cv2.filter2D(img, -1, kernel)

def apply_glitch(img):
    img = img.copy()
    shift = 10
    img[:, shift:, 0] = img[:, :-shift, 0] # Shift Red channel
    img[:, :-shift, 2] = img[:, shift:, 2] # Shift Blue channel
    return img

def apply_pixelate(img, blocks=10):
    h, w = img.shape[:2]
    small = cv2.resize(img, (blocks, blocks), interpolation=cv2.INTER_LINEAR)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

def apply_pencil_sketch(img):
    gray, color = cv2.pencilSketch(img, sigma_s=60, sigma_r=0.07, shade_factor=0.05)
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)

def apply_warm(img):
    # Simple warm filter: increase R, decrease B
    img = img.astype(np.float32)
    img[:,:,0] += 20  # R
    img[:,:,2] -= 20  # B
    return np.clip(img, 0, 255).astype(np.uint8)

def apply_cool(img):
    img = img.astype(np.float32)
    img[:,:,0] -= 20  # R
    img[:,:,2] += 20  # B
    return np.clip(img, 0, 255).astype(np.uint8)

def apply_sepia(img):
    kernel = np.array([[0.393, 0.769, 0.189],
                       [0.349, 0.686, 0.168],
                       [0.272, 0.534, 0.131]])
    return cv2.transform(img, kernel)

def apply_blur(img, ksize=5):
    return cv2.GaussianBlur(img, (ksize, ksize), 0)

def apply_edge_detection(img):
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    return cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
