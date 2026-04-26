import os
import pygame
import math

APP_SPECS = [
    ("Barcode Scanner", "barcodescanner.png"),
    ("Document Scanner", "documentscanner.png"),
    ("Filters", "filters.png"),
    ("License Plate", "liscenceplate.png"),
]

ICON_SIZE = 130          # side icon box size
ICON_IMG = 110           # image inside side icon
SEL_SIZE = 170           # selected icon box size
SEL_IMG = 140            # image inside selected icon
STEP = 200               # center-to-center distance between icons
CAROUSEL_Y = 780         # top of icon row
START_PAD = 12           # padding around selected icon for START frame
START_LABEL_H = 40       # height reserved for START text below icon


def load_apps(assets_dir="assets"):
    apps = []
    for app_name, file_name in APP_SPECS:
        image_path = os.path.join(assets_dir, file_name)
        try:
            image = pygame.image.load(image_path).convert_alpha()
        except pygame.error:
            image = pygame.Surface((SEL_IMG, SEL_IMG), pygame.SRCALPHA)
            image.fill("gray")
        icon_big = pygame.transform.smoothscale(image, (SEL_IMG, SEL_IMG))
        icon_small = pygame.transform.smoothscale(image, (ICON_IMG, ICON_IMG))
        apps.append({"name": app_name, "icon_big": icon_big, "icon_small": icon_small})
    return apps


def draw_home_scren(surface, apps, carousel_position, top_rect=None, bot_rect=None):

    if top_rect is None:
        top_rect = pygame.Rect(100, 0, 800, 450)
    if bot_rect is None:
        bot_rect = pygame.Rect(100, 500, 800, 500)

    # --- top screen placeholder ---
    pygame.draw.rect(surface, "white", top_rect)

    # --- bottom screen background ---
    pygame.draw.rect(surface, (230, 230, 230), bot_rect)

    if not apps:
        return

    selected_index = int(round(carousel_position)) % len(apps)

    # --- title / reading box (moved to top screen to resemble DSi) ---
    title_box = pygame.Rect(top_rect.left + 150, top_rect.top + 300, top_rect.width - 300, 80)
    pygame.draw.rect(surface, "white", title_box, border_radius=20)
    pygame.draw.rect(surface, (200, 200, 200), title_box, 4, border_radius=20)

    app_title = apps[selected_index]["name"]
    title_font = pygame.font.SysFont("arial", 40, bold=True)
    title_text = title_font.render(app_title, True, (80, 80, 80))
    title_text_rect = title_text.get_rect(center=title_box.center)
    surface.blit(title_text, title_text_rect)

    # --- triangle pointer on top screen ---
    cx = title_box.centerx
    py = title_box.bottom
    pygame.draw.polygon(surface, "white",
                        [(cx - 20, py - 1), (cx + 20, py - 1), (cx, py + 25)])
    pygame.draw.lines(surface, (200, 200, 200), False,
                      [(cx - 20, py - 1), (cx, py + 25), (cx + 20, py - 1)], 4)

    # --- animated app icon on top screen (above the title bubble) ---
    top_icon_y = title_box.top - 120
    bounce_offset = abs(math.sin(pygame.time.get_ticks() * 0.005)) * 15
    top_icon_box = pygame.Rect(0, 0, SEL_SIZE, SEL_SIZE)
    top_icon_box.center = (cx, top_icon_y - bounce_offset)
    top_app = apps[selected_index]
    top_img_rect = top_app["icon_big"].get_rect(center=top_icon_box.center)
    surface.blit(top_app["icon_big"], top_img_rect)

    # --- icon carousel (bottom screen) ---
    carousel_top = bot_rect.top + 150
    viewport = pygame.Rect(bot_rect.left, carousel_top - 50, bot_rect.width, SEL_SIZE + START_PAD * 2 + START_LABEL_H + 50)
    center_x = viewport.centerx
    icon_center_y = carousel_top + ICON_SIZE // 2

    old_clip = surface.get_clip()
    surface.set_clip(viewport)

    base = math.floor(carousel_position)
    for i in range(base - 4, base + 5):
        if i == int(round(carousel_position)):
            continue  # draw selected on top later
        app = apps[i % len(apps)]
        x = center_x + (i - carousel_position) * STEP
        box = pygame.Rect(0, 0, ICON_SIZE, ICON_SIZE)
        box.center = (round(x), icon_center_y)
        pygame.draw.rect(surface, "white", box, border_radius=18)
        pygame.draw.rect(surface, (150, 150, 150), box, 3, border_radius=18)
        img_rect = app["icon_small"].get_rect(center=box.center)
        surface.blit(app["icon_small"], img_rect)

    # --- selected icon with START overlay (bottom screen) ---
    sel_x = center_x + (int(round(carousel_position)) - carousel_position) * STEP
    sel_box = pygame.Rect(0, 0, SEL_SIZE, SEL_SIZE)
    sel_box.center = (round(sel_x), icon_center_y)

    # START frame (light blue outline to mimic DSi)
    frame = pygame.Rect(
        sel_box.left - START_PAD,
        sel_box.top - START_PAD,
        sel_box.width + START_PAD * 2,
        sel_box.height + START_PAD * 2 + START_LABEL_H,
    )
    pygame.draw.rect(surface, (173, 216, 230), frame, border_radius=20)
    pygame.draw.rect(surface, (135, 206, 235), frame, 5, border_radius=20)

    # inner white icon box
    pygame.draw.rect(surface, "white", sel_box, border_radius=18)
    pygame.draw.rect(surface, (135, 206, 235), sel_box, 4, border_radius=18)

    sel_app = apps[selected_index]
    sel_img_rect = sel_app["icon_big"].get_rect(center=sel_box.center)
    surface.blit(sel_app["icon_big"], sel_img_rect)

    # START text
    start_font = pygame.font.SysFont("arial", 28, bold=True)
    start_text = start_font.render("START", True, (255, 255, 255))
    start_rect = start_text.get_rect(
        center=(frame.centerx, frame.bottom - START_LABEL_H // 2)
    )
    surface.blit(start_text, start_rect)

    surface.set_clip(old_clip)