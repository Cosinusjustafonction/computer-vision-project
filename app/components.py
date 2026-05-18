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
    pygame.draw.rect(surface, (255, 255, 255), top_rect)

    if not apps:
        return

    selected_index = int(round(carousel_position)) % len(apps)
    app_title = apps[selected_index]["name"]
    sel_app = apps[selected_index]

    # Draw large icon and title on top screen
    top_title_font = pygame.font.SysFont("arial", 40, bold=True)
    top_title_text = top_title_font.render(app_title, True, (100, 100, 100))
    title_rect = top_title_text.get_rect(centerx=top_rect.centerx, top=top_rect.top + 50)
    surface.blit(top_title_text, title_rect)

    big_icon = pygame.transform.smoothscale(sel_app["icon_big"], (250, 250))
    big_icon_rect = big_icon.get_rect(centerx=top_rect.centerx, centery=top_rect.centery + 30)
    pygame.draw.rect(surface, (240, 240, 240), big_icon_rect.inflate(40, 40), border_radius=25)
    pygame.draw.rect(surface, (200, 200, 200), big_icon_rect.inflate(40, 40), 4, border_radius=25)
    surface.blit(big_icon, big_icon_rect)

    # --- bottom screen background ---
    pygame.draw.rect(surface, (255, 255, 255), bot_rect)

    # --- title / reading box ---
    title_box = pygame.Rect(bot_rect.left + 100, bot_rect.top + 40, bot_rect.width - 200, 60)
    pygame.draw.rect(surface, (245, 245, 245), title_box, border_radius=30)
    pygame.draw.rect(surface, (200, 200, 200), title_box, 3, border_radius=30)

    title_font = pygame.font.SysFont("arial", 30, bold=True)
    title_text = title_font.render(app_title, True, (80, 80, 80))
    title_text_rect = title_text.get_rect(center=title_box.center)
    surface.blit(title_text, title_text_rect)

    # --- triangle pointer ---
    cx = title_box.centerx
    py = title_box.bottom
    pygame.draw.polygon(surface, (245, 245, 245),
                        [(cx - 14, py - 1), (cx + 14, py - 1), (cx, py + 18)])
    pygame.draw.lines(surface, (200, 200, 200), False,
                      [(cx - 14, py - 1), (cx, py + 18), (cx + 14, py - 1)], 3)

    # --- icon carousel ---
    carousel_top = bot_rect.top + 250
    viewport = pygame.Rect(bot_rect.left, carousel_top - 40, bot_rect.width, SEL_SIZE + START_PAD * 2 + START_LABEL_H + 40)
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
        pygame.draw.rect(surface, (240, 240, 240), box, border_radius=20)
        pygame.draw.rect(surface, (200, 200, 200), box, 3, border_radius=20)
        img_rect = app["icon_small"].get_rect(center=box.center)
        surface.blit(app["icon_small"], img_rect)

    # --- selected icon with START overlay ---
    sel_x = center_x + (int(round(carousel_position)) - carousel_position) * STEP
    sel_box = pygame.Rect(0, 0, SEL_SIZE, SEL_SIZE)
    sel_box.center = (round(sel_x), icon_center_y)

    # START frame (light grey surround)
    frame = pygame.Rect(
        sel_box.left - START_PAD,
        sel_box.top - START_PAD,
        sel_box.width + START_PAD * 2,
        sel_box.height + START_PAD * 2 + START_LABEL_H,
    )
    pygame.draw.rect(surface, (230, 230, 230), frame, border_radius=25)
    pygame.draw.rect(surface, (180, 180, 180), frame, 4, border_radius=25)

    # inner white icon box
    pygame.draw.rect(surface, (255, 255, 255), sel_box, border_radius=20)
    pygame.draw.rect(surface, (180, 180, 180), sel_box, 4, border_radius=20)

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