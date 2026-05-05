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
    pygame.draw.rect(surface, (210, 210, 215), top_rect)

    if apps:
        selected_index = int(round(carousel_position)) % len(apps)
        sel_app = apps[selected_index]
        top_center = top_rect.center

        # Draw a placeholder layout resembling DSi top screen app details
        title_font_top = pygame.font.SysFont("arial", 48, bold=True)
        title_text_top = title_font_top.render(sel_app["name"], True, (30, 30, 38))
        surface.blit(title_text_top, title_text_top.get_rect(center=(top_center[0], top_rect.top + 80)))

        # Display the big icon in the center of top screen
        big_img_rect = sel_app["icon_big"].get_rect(center=(top_center[0], top_center[1] + 20))
        # Draw subtle background behind the icon
        pygame.draw.rect(surface, (240, 240, 245), big_img_rect.inflate(40, 40), border_radius=15)
        pygame.draw.rect(surface, (180, 180, 190), big_img_rect.inflate(40, 40), 2, border_radius=15)
        surface.blit(sel_app["icon_big"], big_img_rect)

    # --- bottom screen background ---
    pygame.draw.rect(surface, (240, 240, 245), bot_rect)

    # Draw a grid pattern to mimic DSi empty slots
    grid_size = 45
    for x in range(bot_rect.left, bot_rect.right, grid_size):
        pygame.draw.line(surface, (220, 220, 225), (x, bot_rect.top), (x, bot_rect.bottom))
    for y in range(bot_rect.top, bot_rect.bottom, grid_size):
        pygame.draw.line(surface, (220, 220, 225), (bot_rect.left, y), (bot_rect.right, y))

    if not apps:
        return

    # --- title / reading box ---
    title_box = pygame.Rect(bot_rect.left + 150, bot_rect.top + 40, bot_rect.width - 300, 60)
    pygame.draw.rect(surface, (255, 255, 255), title_box, border_radius=15)
    pygame.draw.rect(surface, (150, 150, 160), title_box, 3, border_radius=15)

    app_title = apps[selected_index]["name"]
    title_font = pygame.font.SysFont("arial", 28, bold=True)
    title_text = title_font.render(app_title, True, (30, 30, 38))
    title_text_rect = title_text.get_rect(center=title_box.center)
    surface.blit(title_text, title_text_rect)

    # --- triangle pointer ---
    cx = title_box.centerx
    py = title_box.bottom
    pygame.draw.polygon(surface, (255, 255, 255),
                        [(cx - 16, py - 2), (cx + 16, py - 2), (cx, py + 18)])
    pygame.draw.lines(surface, (150, 150, 160), False,
                      [(cx - 16, py - 2), (cx, py + 18), (cx + 16, py - 2)], 3)

    # --- icon carousel ---
    carousel_top = bot_rect.top + 220
    viewport = pygame.Rect(bot_rect.left, bot_rect.top + 130, bot_rect.width, bot_rect.height - 130)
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

        # Shadow
        shadow_box = box.copy()
        shadow_box.y += 4
        pygame.draw.rect(surface, (200, 200, 205), shadow_box, border_radius=12)

        pygame.draw.rect(surface, (255, 255, 255), box, border_radius=12)
        pygame.draw.rect(surface, (180, 180, 190), box, 2, border_radius=12)
        img_rect = app["icon_small"].get_rect(center=box.center)
        surface.blit(app["icon_small"], img_rect)

    # --- selected icon with START overlay ---
    sel_x = center_x + (int(round(carousel_position)) - carousel_position) * STEP
    sel_box = pygame.Rect(0, 0, SEL_SIZE, SEL_SIZE)
    sel_box.center = (round(sel_x), icon_center_y)

    # START frame (DSi cyan/teal glow style)
    frame = pygame.Rect(
        sel_box.left - START_PAD,
        sel_box.top - START_PAD,
        sel_box.width + START_PAD * 2,
        sel_box.height + START_PAD * 2 + START_LABEL_H,
    )
    # Glowing highlight background
    pygame.draw.rect(surface, (65, 182, 178), frame, border_radius=16)
    pygame.draw.rect(surface, (220, 245, 244), frame, 3, border_radius=16)

    # inner white icon box
    pygame.draw.rect(surface, (255, 255, 255), sel_box, border_radius=12)
    pygame.draw.rect(surface, (45, 150, 145), sel_box, 3, border_radius=12)

    sel_app = apps[selected_index]
    sel_img_rect = sel_app["icon_big"].get_rect(center=sel_box.center)
    surface.blit(sel_app["icon_big"], sel_img_rect)

    # START text
    start_font = pygame.font.SysFont("arial", 24, bold=True)
    start_text = start_font.render("START", True, (255, 255, 255))
    start_rect = start_text.get_rect(
        center=(frame.centerx, frame.bottom - START_LABEL_H // 2)
    )
    surface.blit(start_text, start_rect)

    surface.set_clip(old_clip)