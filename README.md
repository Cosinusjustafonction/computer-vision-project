# Nintendo DSi Simulator: Computer Vision Suite

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. It provides a unique Nintendo DSi-like interface to access multiple computer vision applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Scope of the DSi Simulator and Computer Vision Apps

The project simulates the dual-screen interface of the Nintendo DSi, presenting users with a horizontal scrolling carousel of computer vision "applications". The UI framework separates rendering, event-handling, and mathematical processing to keep the application responsive.

The applications included in the suite are:

- **Barcode / QR Scanner**: Image-based decoding using a combination of custom gradient analysis/morphological region proposal and robust library decoders (pyzbar/OpenCV) for payload extraction.
- **Document Scanner**: A full pipeline for document digitization. It uses Canny edge detection and contour approximation to locate a document, then applies a perspective homography to provide a flat, top-down scan.
- **Filters**: An interactive tool mimicking Instagram-style photo effects. It applies a combination of linear convolutions (blur, edge, sharpen), non-linear spatial filters (bilateral), and color-space mathematical transformations (sepia matrix).
- **License Plate Deblurring**: A tool to restore motion-blurred license plates. It estimates the Point Spread Function (PSF) directly from the frequency domain via Fourier Transform log-magnitude spectra, and deconvolves the image using a Wiener filter to recover readable text for OCR.

## Run

Install the main dependencies:

```bash
pip install pygame opencv-python numpy scikit-image pyzbar easyocr Pillow imutils
```

Launch the desktop app:

```bash
python mainpage.py
```

Controls in the desktop app:

- `Left` / `Right` to move in the home carousel
- `Enter` to open the selected module
- `Esc` to return to the home screen

## Structure

```text
mainpage.py       # desktop entry point (DSi simulator core)
app/              # application modules (CV algorithms and UI screens)
assets/           # icons used by the carousel
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # Jupyter notebook prototypes and math explanations
reports/          # LaTeX mathematical reports explaining algorithms
```
