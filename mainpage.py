import pygame 
from components import draw_home_scren, load_apps
from documentscannerUI import DocumentScannerScreen
from filterUI import FilterScreen
from cameraUI import CameraUI
from licenseUI import LicenseUI

pygame.init()

screen = pygame.display.set_mode((1000,1000))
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
                        from cameraUI import MODE_DOC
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
                        from cameraUI import MODE_HOME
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

    screen.fill("gray70")
    if active_screen == "home":
        draw_home_scren(screen, apps, carousel_position)
    elif active_screen == "document_scanner":
        doc_scanner.draw(screen)
    elif active_screen == "camera":
        camera_ui.draw(screen)
    elif active_screen == "filter":
        filter_ui.draw(screen)
    elif active_screen == "license":
        license_ui.draw(screen)
    pygame.display.flip()

pygame.quit()