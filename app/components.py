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


def _draw_gradient_bg(surface, rect, top_col, bot_col):
    """Draws a vertical gradient background."""
    grad = pygame.Surface((1, rect.height))
    r1, g1, b1 = top_col
    r2, g2, b2 = bot_col
    for y in range(rect.height):
        alpha = y / rect.height
        r = int(r1 + (r2 - r1) * alpha)
        g = int(g1 + (g2 - g1) * alpha)
        b = int(b1 + (b2 - b1) * alpha)
        grad.set_at((0, y), (r, g, b))
    grad = pygame.transform.scale(grad, (rect.width, rect.height))
    surface.blit(grad, rect.topleft)


def draw_home_scren(surface, apps, carousel_position, top_rect=None, bot_rect=None):

    if top_rect is None:
        top_rect = pygame.Rect(100, 0, 800, 450)
    if bot_rect is None:
        bot_rect = pygame.Rect(100, 500, 800, 500)

    if not apps:
        return

    selected_index = int(round(carousel_position)) % len(apps)
    sel_app = apps[selected_index]

    # --- TOP SCREEN ---
    # Draw gradient background for top screen
    _draw_gradient_bg(surface, top_rect, (240, 245, 250), (200, 215, 230))
    pygame.draw.rect(surface, (150, 160, 170), top_rect, 2)

    # Title box on top screen
    title_box = pygame.Rect(top_rect.left + 150, top_rect.top + 40, top_rect.width - 300, 60)
    # Drop shadow
    pygame.draw.rect(surface, (180, 190, 200), title_box.move(2, 4), border_radius=12)
    # Main box
    pygame.draw.rect(surface, (255, 255, 255), title_box, border_radius=12)
    pygame.draw.rect(surface, (120, 130, 140), title_box, 3, border_radius=12)

    title_font = pygame.font.SysFont("arial", 32, bold=True)
    title_text = title_font.render(sel_app["name"], True, (40, 50, 60))
    title_text_rect = title_text.get_rect(center=title_box.center)
    surface.blit(title_text, title_text_rect)

    # Animated big icon on top screen
    # Adding a slight bobbing effect
    bob_offset = math.sin(pygame.time.get_ticks() / 300.0) * 8
    big_icon_box = pygame.Rect(0, 0, SEL_SIZE + 40, SEL_SIZE + 40)
    big_icon_box.center = (top_rect.centerx, top_rect.centery + 30 + bob_offset)

    # Glow/Shadow under the big icon
    glow_surf = pygame.Surface((big_icon_box.width + 40, big_icon_box.height + 40), pygame.SRCALPHA)
    pygame.draw.circle(glow_surf, (150, 160, 170, 100), glow_surf.get_rect().center, big_icon_box.width // 2)
    surface.blit(glow_surf, glow_surf.get_rect(center=big_icon_box.center).move(0, 10))

    # Scale icon up slightly for the top screen
    big_img = pygame.transform.smoothscale(sel_app["icon_big"], (SEL_SIZE, SEL_SIZE))
    big_img_rect = big_img.get_rect(center=big_icon_box.center)
    surface.blit(big_img, big_img_rect)

    # --- BOTTOM SCREEN ---
    # Draw gradient background for bottom screen
    _draw_gradient_bg(surface, bot_rect, (230, 235, 240), (210, 215, 220))
    pygame.draw.rect(surface, (150, 160, 170), bot_rect, 2)

    # Carousel area
    carousel_center_y = bot_rect.centery
    viewport = pygame.Rect(bot_rect.left, bot_rect.top, bot_rect.width, bot_rect.height)
    center_x = viewport.centerx

    old_clip = surface.get_clip()
    surface.set_clip(viewport)

    base = math.floor(carousel_position)
    for i in range(base - 4, base + 5):
        is_selected = (i == int(round(carousel_position)))
        app = apps[i % len(apps)]
        x = center_x + (i - carousel_position) * STEP

        if is_selected:
            # Highlighted icon on the bottom screen
            sel_box = pygame.Rect(0, 0, ICON_SIZE + 20, ICON_SIZE + 20)
            sel_box.center = (round(x), carousel_center_y)

            # Start Frame
            frame = pygame.Rect(
                sel_box.left - START_PAD,
                sel_box.top - START_PAD,
                sel_box.width + START_PAD * 2,
                sel_box.height + START_PAD * 2 + START_LABEL_H,
            )
            pygame.draw.rect(surface, (100, 180, 255), frame.move(2, 4), border_radius=14) # Shadow
            pygame.draw.rect(surface, (10, 150, 255), frame, border_radius=14)
            pygame.draw.rect(surface, (0, 100, 200), frame, 3, border_radius=14)

            # Icon Box
            pygame.draw.rect(surface, (255, 255, 255), sel_box, border_radius=12)
            pygame.draw.rect(surface, (0, 120, 220), sel_box, 3, border_radius=12)

            img_rect = app["icon_small"].get_rect(center=sel_box.center)
            surface.blit(app["icon_small"], img_rect)

            # START text
            start_font = pygame.font.SysFont("arial", 22, bold=True)
            start_text = start_font.render("START", True, (255, 255, 255))
            start_rect = start_text.get_rect(
                center=(frame.centerx, frame.bottom - START_LABEL_H // 2)
            )
            surface.blit(start_text, start_rect)
        else:
            # Unselected icon
            box = pygame.Rect(0, 0, ICON_SIZE, ICON_SIZE)
            box.center = (round(x), carousel_center_y)

            # Shadow
            pygame.draw.rect(surface, (180, 185, 190), box.move(2, 4), border_radius=10)

            # Icon Box
            pygame.draw.rect(surface, (245, 245, 250), box, border_radius=10)
            pygame.draw.rect(surface, (160, 160, 170), box, 2, border_radius=10)

            # Scale down the image for non-selected
            small_img = pygame.transform.smoothscale(app["icon_small"], (ICON_IMG - 10, ICON_IMG - 10))
            img_rect = small_img.get_rect(center=box.center)
            surface.blit(small_img, img_rect)

    surface.set_clip(old_clip)