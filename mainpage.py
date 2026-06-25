from app import utils  # must be first – initialises Tk before SDL claims Cocoa
import pygame 
from app.components import draw_home_scren, load_apps
from app.documentscannerUI import DocumentScannerScreen
from app.filterUI import FilterScreen
from app.cameraUI import CameraUI
from app.licenseUI import LicenseUI

pygame.init()

# ── Shell layout constants ──────────────────────────────────────────────────
WIN_W, WIN_H = 1000, 1000
SHELL_OVERFLOW = 60          # body extends this far past each window edge
SHELL_COL      = (240, 240, 240)  # Matte white
SHELL_DARK     = (180, 180, 180)
SHELL_MID      = (250, 250, 250)
SHELL_SHAD     = (150, 150, 150)
BG_COL         = (18, 12, 18)
BEZEL_COL      = (18, 12, 18)
BTN_ABXY       = (200, 200, 210)
BTN_DPAD       = (28, 22, 35)
BTN_SMALL      = (180, 180, 180)
HINGE_COL      = (220, 220, 220)

# Screen areas (where content goes)
TOP_RECT = pygame.Rect(100, 50, 800, 430)
BOT_RECT = pygame.Rect(100, 520, 800, 450)
HINGE_RECT = pygame.Rect(60, 480, 880, 40)


def clamp(value, lo=0.0, hi=1.0):
    return max(lo, min(hi, value))


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_quad(t):
    t = clamp(t)
    if t < 0.5:
        return 2.0 * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 2) / 2.0


def get_shell_layout(open_amount=1.0):
    open_amount = clamp(open_amount)
    body_x = -SHELL_OVERFLOW
    body_w = WIN_W + SHELL_OVERFLOW * 2

    # Keep the lid locked to the hinge and let it lift upward as it opens.
    lid_t = ease_in_out_quad(open_amount)
    hinge_pivot_y = HINGE_RECT.top + 10

    top_full_h = 490
    top_closed_h = 240
    top_h = int(top_closed_h + (top_full_h - top_closed_h) * lid_t)
    top_y = hinge_pivot_y - top_h

    top_body = pygame.Rect(body_x, top_y, body_w, top_h)
    bot_body = pygame.Rect(body_x, 480, body_w, WIN_H - 480)

    top_screen_h = max(8, int(10 + 420 * lid_t))
    top_screen_w = int(540 + 260 * lid_t)
    top_screen_x = (WIN_W - top_screen_w) // 2
    top_screen_bottom = hinge_pivot_y - 22
    top_screen_y = top_screen_bottom - top_screen_h
    top_rect = pygame.Rect(top_screen_x, top_screen_y, top_screen_w, top_screen_h)

    bot_rect = BOT_RECT.copy()
    return {
        "top_body": top_body,
        "bot_body": bot_body,
        "top_rect": top_rect,
        "bot_rect": bot_rect,
    }


def draw_shell(surface, open_amount=1.0):
    """Draw the DSi XL shell body, bezels, half-visible buttons, and screen glow."""
    layout = get_shell_layout(open_amount)
    top_body = layout["top_body"]
    bot_body = layout["bot_body"]
    top_rect = layout["top_rect"]
    bot_rect = layout["bot_rect"]

    pygame.draw.rect(surface, SHELL_COL, top_body, border_radius=22)
    pygame.draw.rect(surface, SHELL_DARK, top_body, 3, border_radius=22)
    hl = top_body.inflate(-8, -8)
    pygame.draw.rect(surface, SHELL_MID, hl, 1, border_radius=18)

    pygame.draw.rect(surface, SHELL_COL, bot_body, border_radius=22)
    pygame.draw.rect(surface, SHELL_DARK, bot_body, 3, border_radius=22)
    hl2 = bot_body.inflate(-8, -8)
    pygame.draw.rect(surface, SHELL_MID, hl2, 1, border_radius=18)

    # ── Hinge ──
    pygame.draw.rect(surface, HINGE_COL, HINGE_RECT, border_radius=8)
    pygame.draw.rect(surface, SHELL_SHAD, HINGE_RECT, 2, border_radius=8)
    for ox in (18, HINGE_RECT.width - 18):
        sc = (HINGE_RECT.left + ox, HINGE_RECT.centery)
        pygame.draw.circle(surface, SHELL_SHAD, sc, 5)
        pygame.draw.circle(surface, SHELL_MID, sc, 3)

    # ── Bezels ──
    for rect in (top_rect, bot_rect):
        bezel = rect.inflate(20, 20)
        pygame.draw.rect(surface, BEZEL_COL, bezel, border_radius=8)
        pygame.draw.rect(surface, (30, 20, 25), bezel, 2, border_radius=8)
        inner = bezel.inflate(-6, -6)
        pygame.draw.rect(surface, (8, 4, 6), inner, 2, border_radius=6)

    # ── Half-visible D-pad (left edge) ──
    dp_cx, dp_cy = -18, bot_rect.centery
    arm_w, arm_l = 14, 30
    for rect in [
        pygame.Rect(dp_cx - arm_l, dp_cy - arm_w // 2, arm_l * 2, arm_w),
        pygame.Rect(dp_cx - arm_w // 2, dp_cy - arm_l, arm_w, arm_l * 2),
    ]:
        pygame.draw.rect(surface, BTN_DPAD, rect, border_radius=4)
        pygame.draw.rect(surface, (50, 40, 45), rect, 1, border_radius=4)
    pygame.draw.circle(surface, (40, 30, 35), (dp_cx, dp_cy), 10)

    # ── Half-visible ABXY (right edge) ──
    cx, cy = WIN_W + 18, bot_rect.centery
    r = 13
    for pos in [(cx + 28, cy), (cx, cy + 28), (cx, cy - 28), (cx - 28, cy)]:
        pygame.draw.circle(surface, BTN_ABXY, pos, r)
        pygame.draw.circle(surface, (80, 60, 65), pos, r, 1)

    # ── Shoulder buttons (partially clipped at top) ──
    l_btn = pygame.Rect(-30, 12, 70, 22)
    r_btn = pygame.Rect(WIN_W - 40, 12, 70, 22)
    for btn in (l_btn, r_btn):
        pygame.draw.rect(surface, SHELL_DARK, btn, border_radius=6)
        pygame.draw.rect(surface, SHELL_MID, btn, 1, border_radius=6)

    # ── Start / Select ──
    mid_x = WIN_W // 2
    btn_y = bot_rect.bottom + 16
    for rect, label in [
        (pygame.Rect(mid_x + 20, btn_y, 56, 14), "START"),
        (pygame.Rect(mid_x - 76, btn_y, 56, 14), "SELECT"),
    ]:
        pygame.draw.ellipse(surface, BTN_SMALL, rect)
        pygame.draw.ellipse(surface, (90, 70, 78), rect, 1)

    # ── Camera dot ──
    pygame.draw.circle(surface, (20, 20, 24), (WIN_W // 2, 20), 8)
    pygame.draw.circle(surface, (40, 60, 80), (WIN_W // 2, 20), 5)
    pygame.draw.circle(surface, (160, 200, 220), (WIN_W // 2 - 1, 19), 2)

    # ── Power LED ──
    on = (pygame.time.get_ticks() // 1200) % 2 == 0
    col = (60, 200, 80) if on else (20, 60, 25)
    pygame.draw.circle(surface, col, (WIN_W - 22, WIN_H - 24), 5)
    pygame.draw.circle(surface, (10, 10, 10), (WIN_W - 22, WIN_H - 24), 5, 1)


def draw_screen_glow(surface):
    """Draw subtle coloured glow around each screen area."""
    for rect in (TOP_RECT, BOT_RECT):
        # Sample a region from what's already drawn
        try:
            sample = surface.subsurface(rect.inflate(-100, -100))
            avg = pygame.transform.average_color(sample)
        except (ValueError, pygame.error):
            avg = (80, 80, 120)
        r, g, b = int(avg[0] * 0.5), int(avg[1] * 0.5), int(avg[2] * 0.5)

        glow = pygame.Surface((rect.width + 80, rect.height + 80), pygame.SRCALPHA)
        for i in range(5):
            expand = (i + 1) * 8
            alpha = max(0, 22 - i * 4)
            glow_rect = pygame.Rect(
                40 - expand, 40 - expand,
                rect.width + expand * 2, rect.height + expand * 2
            )
            pygame.draw.rect(glow, (r, g, b, alpha), glow_rect, border_radius=10 + i * 3)
        surface.blit(glow, (rect.left - 40, rect.top - 40))


def draw_screen_glow_for_rects(surface, rects, strength=1.0):
    for rect in rects:
        if rect.width < 40 or rect.height < 40:
            continue
        try:
            inset_x = min(50, rect.width // 4)
            inset_y = min(50, rect.height // 4)
            sample = surface.subsurface(rect.inflate(-inset_x * 2, -inset_y * 2))
            avg = pygame.transform.average_color(sample)
        except (ValueError, pygame.error):
            avg = (80, 80, 120)
        r = int(avg[0] * 0.45 * strength)
        g = int(avg[1] * 0.45 * strength)
        b = int(avg[2] * 0.45 * strength)

        glow = pygame.Surface((rect.width + 80, rect.height + 80), pygame.SRCALPHA)
        for i in range(5):
            expand = (i + 1) * 8
            alpha = max(0, int((22 - i * 4) * strength))
            glow_rect = pygame.Rect(
                40 - expand, 40 - expand,
                rect.width + expand * 2, rect.height + expand * 2
            )
            pygame.draw.rect(glow, (r, g, b, alpha), glow_rect, border_radius=10 + i * 3)
        surface.blit(glow, (rect.left - 40, rect.top - 40))


def main():
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Computer Vision Project")
    clock = pygame.time.Clock()
    apps = load_apps("assets")
    selected_index = 0
    carousel_position = 0.0
    target_position = 0.0
    animation_speed = 6.0
    running = True
    active_screen = "home"
    doc_scanner  = DocumentScannerScreen()
    filter_ui    = FilterScreen()
    camera_ui    = CameraUI()
    license_ui   = LicenseUI()

    while running:

        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get() :
            if event.type == pygame.QUIT :
                running = False
            elif event.type == pygame.KEYDOWN and apps:
                if active_screen == "home":
                    if event.key == pygame.K_RIGHT:
                        selected_index = (selected_index + 1) % len(apps)
                        target_position += 1
                    elif event.key == pygame.K_LEFT:
                        selected_index = (selected_index - 1) % len(apps)
                        target_position -= 1
                    elif event.key == pygame.K_RETURN:
                        current_index = int(round(carousel_position)) % len(apps)
                        selected_app = apps[current_index]["name"]
                        if selected_app == "Document Scanner":
                            # Open CameraUI in document mode and immediately prompt for image
                            from app.cameraUI import MODE_DOC
                            camera_ui.mode       = MODE_DOC
                            camera_ui.doc_result = None
                            camera_ui.doc_error  = ""
                            active_screen        = "camera"
                            img = camera_ui._open_dialog()
                            if img is not None:
                                camera_ui.image_orig = img
                                camera_ui._scan_document(img)
                            else:
                                camera_ui.doc_error = "No image selected"
                        elif selected_app == "Barcode Scanner":
                            from app.cameraUI import MODE_HOME
                            camera_ui.mode = MODE_HOME
                            camera_ui.image_orig  = None
                            camera_ui.image_disp  = None
                            camera_ui.scan_results = []
                            camera_ui.scan_error   = ""
                            active_screen = "camera"
                        elif selected_app == "Instagram-style Filters":
                            active_screen = "filter"
                        elif "Filter" in selected_app or "filter" in selected_app.lower():
                            active_screen = "filter"
                        elif selected_app == "License Plate" or "license" in selected_app.lower() or "plate" in selected_app.lower():
                            license_ui.status = "Load an image to begin."
                            license_ui.save_status = ""
                            active_screen = "license"
                elif active_screen == "document_scanner":
                    if event.key == pygame.K_ESCAPE:
                        active_screen = "home"
                    else:
                        doc_scanner.handle_event(event)
                elif active_screen == "camera":
                    if event.key == pygame.K_ESCAPE:
                        active_screen = "home"
                    else:
                        camera_ui.handle_event(event)
                elif active_screen == "filter":
                    if event.key == pygame.K_ESCAPE:
                        active_screen = "home"
                    else:
                        filter_ui.handle_event(event)
                elif active_screen == "license":
                    if event.key == pygame.K_ESCAPE:
                        active_screen = "home"
                    else:
                        result = license_ui.handle_event(event)
                        if result == "back":
                            active_screen = "home"
            if active_screen == "document_scanner" and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                doc_scanner.handle_event(event)
            if active_screen == "camera" and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                camera_ui.handle_event(event)
            if active_screen == "filter" and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                filter_ui.handle_event(event)
            if active_screen == "license" and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
                result = license_ui.handle_event(event)
                if result == "back":
                    active_screen = "home"

        if apps and active_screen == "home":
            delta = target_position - carousel_position
            step = animation_speed * dt
            if abs(delta) <= step:
                carousel_position = target_position
            else:
                carousel_position += step if delta > 0 else -step

        screen.fill(BG_COL)
        draw_shell(screen)

        if active_screen == "home":
            draw_home_scren(screen, apps, carousel_position, TOP_RECT, BOT_RECT)
        elif active_screen == "document_scanner":
            doc_scanner.draw(screen)
        elif active_screen == "camera":
            camera_ui.draw(screen)
        elif active_screen == "filter":
            filter_ui.draw(screen)
        elif active_screen == "license":
            license_ui.draw(screen)

        if active_screen == "home":
            draw_screen_glow_for_rects(screen, (TOP_RECT, BOT_RECT), 1.0)
        pygame.display.flip()

    pygame.quit()
if __name__ == '__main__':
    main()
