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

    if not apps:
        return

    selected_index = int(round(carousel_position)) % len(apps)
    sel_app = apps[selected_index]

    # --- top screen background ---
    pygame.draw.rect(surface, "white", top_rect)

    # Draw selected icon and app details on top screen (DSi Style)
    top_center_x = top_rect.centerx
    top_center_y = top_rect.centery

    # Title "Nintendo DSi"
    dsi_font = pygame.font.SysFont("arial", 28, bold=True)
    dsi_text = dsi_font.render("Nintendo DSi", True, (150, 150, 150))
    dsi_rect = dsi_text.get_rect(center=(top_center_x, top_rect.top + 50))
    surface.blit(dsi_text, dsi_rect)

    # App Icon centered
    icon_rect = sel_app["icon_big"].get_rect(center=(top_center_x, top_center_y - 20))
    pygame.draw.rect(surface, "white", icon_rect.inflate(20, 20), border_radius=10)
    pygame.draw.rect(surface, (200, 200, 200), icon_rect.inflate(20, 20), 2, border_radius=10)
    surface.blit(sel_app["icon_big"], icon_rect)

    # App Title below icon
    top_title_font = pygame.font.SysFont("arial", 32)
    top_title_text = top_title_font.render(sel_app["name"], True, "black")
    top_title_rect = top_title_text.get_rect(center=(top_center_x, icon_rect.bottom + 40))
    surface.blit(top_title_text, top_title_rect)

    # Publisher text
    pub_font = pygame.font.SysFont("arial", 20)
    pub_text = pub_font.render("Nintendo", True, (100, 100, 100))
    pub_rect = pub_text.get_rect(center=(top_center_x, top_title_rect.bottom + 20))
    surface.blit(pub_text, pub_rect)

    # --- bottom screen checkered background ---
    bg_surface = pygame.Surface((bot_rect.width, bot_rect.height))
    bg_surface.fill((240, 240, 240))

    grid_size = 20
    for x in range(0, bot_rect.width, grid_size):
        for y in range(0, bot_rect.height, grid_size):
            if (x // grid_size + y // grid_size) % 2 == 0:
                pygame.draw.rect(bg_surface, (225, 225, 225), (x, y, grid_size, grid_size))

    surface.blit(bg_surface, bot_rect.topleft)

    # --- title / reading box ---
    title_box = pygame.Rect(bot_rect.left + 100, bot_rect.top + 40, bot_rect.width - 200, 70)
    pygame.draw.rect(surface, "white", title_box, border_radius=10)
    pygame.draw.rect(surface, (180, 180, 180), title_box, 3, border_radius=10)

    app_title = apps[selected_index]["name"]
    title_font = pygame.font.SysFont("arial", 36)
    title_text = title_font.render(app_title, True, "black")
    title_text_rect = title_text.get_rect(center=title_box.center)
    surface.blit(title_text, title_text_rect)

    # --- triangle pointer ---
    cx = title_box.centerx
    py = title_box.bottom
    pygame.draw.polygon(surface, "white",
                        [(cx - 14, py - 1), (cx + 14, py - 1), (cx, py + 18)])
    pygame.draw.lines(surface, (180, 180, 180), False,
                      [(cx - 14, py - 1), (cx, py + 18), (cx + 14, py - 1)], 3)

    # --- icon carousel ---
    carousel_top = bot_rect.top + 250
    viewport = pygame.Rect(bot_rect.left, carousel_top - 30, bot_rect.width, SEL_SIZE + START_PAD * 2 + START_LABEL_H + 30)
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
        pygame.draw.rect(surface, "white", box, border_radius=10)
        pygame.draw.rect(surface, (80, 80, 80), box, 2, border_radius=10)
        img_rect = app["icon_small"].get_rect(center=box.center)
        surface.blit(app["icon_small"], img_rect)

    # --- selected icon with START overlay ---
    sel_x = center_x + (int(round(carousel_position)) - carousel_position) * STEP
    sel_box = pygame.Rect(0, 0, SEL_SIZE, SEL_SIZE)
    sel_box.center = (round(sel_x), icon_center_y)

    # START frame (pink surround, matched to DSi style)
    frame = pygame.Rect(
        sel_box.left - START_PAD,
        sel_box.top - START_PAD,
        sel_box.width + START_PAD * 2,
        sel_box.height + START_PAD * 2 + START_LABEL_H,
    )
    pygame.draw.rect(surface, "white", frame, border_radius=14)
    pygame.draw.rect(surface, (200, 200, 200), frame, 3, border_radius=14)

    # inner white icon box
    pygame.draw.rect(surface, "white", sel_box, border_radius=10)
    pygame.draw.rect(surface, (150, 150, 150), sel_box, 2, border_radius=10)

    sel_img_rect = sel_app["icon_big"].get_rect(center=sel_box.center)
    surface.blit(sel_app["icon_big"], sel_img_rect)

    # START text - white text on grey background rounded box at bottom
    start_box_rect = pygame.Rect(
        frame.left + 10,
        frame.bottom - START_LABEL_H + 5,
        frame.width - 20,
        START_LABEL_H - 10
    )
    pygame.draw.rect(surface, (150, 150, 150), start_box_rect, border_radius=8)

    start_font = pygame.font.SysFont("arial", 20, bold=True)
    start_text = start_font.render("START", True, "white")
    start_rect = start_text.get_rect(center=start_box_rect.center)
    surface.blit(start_text, start_rect)

    surface.set_clip(old_clip)