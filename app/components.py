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
        pygame.draw.rect(surface, "white", top_rect)
        pygame.draw.rect(surface, (230, 230, 230), bot_rect)
        return

    selected_index = int(round(carousel_position)) % len(apps)
    sel_app = apps[selected_index]

    # --- top screen ---
    pygame.draw.rect(surface, "white", top_rect)

    # Title on top screen
    title_box = pygame.Rect(top_rect.left + 100, top_rect.top + 40, top_rect.width - 200, 70)
    pygame.draw.rect(surface, "white", title_box, border_radius=10)
    pygame.draw.rect(surface, (60, 60, 60), title_box, 3, border_radius=10)

    app_title = sel_app["name"]
    title_font = pygame.font.SysFont("arial", 36)
    title_text = title_font.render(app_title, True, "black")
    title_text_rect = title_text.get_rect(center=title_box.center)
    surface.blit(title_text, title_text_rect)

    # Large icon on top screen
    top_icon_rect = sel_app["icon_big"].get_rect(center=(top_rect.centerx, top_rect.centery + 30))
    # Make icon even larger for top screen
    huge_icon = pygame.transform.smoothscale(sel_app["icon_big"], (200, 200))
    huge_rect = huge_icon.get_rect(center=(top_rect.centerx, top_rect.centery + 40))

    # Optional glow behind huge icon
    glow_surf = pygame.Surface((240, 240), pygame.SRCALPHA)
    pygame.draw.circle(glow_surf, (200, 200, 200, 100), (120, 120), 120)
    surface.blit(glow_surf, glow_surf.get_rect(center=huge_rect.center))
    surface.blit(huge_icon, huge_rect)


    # --- bottom screen background ---
    pygame.draw.rect(surface, (230, 230, 230), bot_rect)

    # --- icon carousel ---
    carousel_top = bot_rect.centery - SEL_SIZE // 2
    viewport = pygame.Rect(bot_rect.left, bot_rect.top, bot_rect.width, bot_rect.height)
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

    # START frame (pink surround)
    frame = pygame.Rect(
        sel_box.left - START_PAD,
        sel_box.top - START_PAD,
        sel_box.width + START_PAD * 2,
        sel_box.height + START_PAD * 2 + START_LABEL_H,
    )
    pygame.draw.rect(surface, (255, 20, 147), frame, border_radius=14)
    pygame.draw.rect(surface, (200, 0, 100), frame, 4, border_radius=14)

    # inner white icon box
    pygame.draw.rect(surface, "white", sel_box, border_radius=10)
    pygame.draw.rect(surface, (255, 20, 147), sel_box, 4, border_radius=10)

    sel_app = apps[selected_index]
    sel_img_rect = sel_app["icon_big"].get_rect(center=sel_box.center)
    surface.blit(sel_app["icon_big"], sel_img_rect)

    # START text
    start_font = pygame.font.SysFont("arial", 26, bold=True)
    start_text = start_font.render("START", True, "white")
    start_rect = start_text.get_rect(
        center=(frame.centerx, frame.bottom - START_LABEL_H // 2)
    )
    surface.blit(start_text, start_rect)

    surface.set_clip(old_clip)