# Computer Vision Project: DSi Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. It recreates the Nintendo DSi XL interface to host various computer vision applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Scope & Included Modules

This project integrates several computer vision applications within a unified, event-driven Nintendo DSi simulator shell:

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes and OpenCV fallback logic, exploring contour hierarchies and morphological operations.
- **Document Scanner**: Automatic document boundary detection using Canny edge detection and polygon approximation, followed by planar homography for perspective correction.
- **Filters**: A modular image processing pipeline supporting custom 2D convolutions, non-linear edge-preserving filters (bilateral/median), and color space transformations to emulate social media filters.
- **License Plate Deblurring**: Addresses motion blur using frequency-domain analysis to estimate the Point Spread Function (PSF), applying Wiener deconvolution with an SSIM-guided fallback for optimal restoration.

## Run

Install the main dependencies:

```bash
pip install pygame opencv-python numpy scikit-image pyzbar easyocr Pillow imutils
```

Launch the desktop app:

```bash
python mainpage.py
```

Run the standalone document scan demo:

```bash
python scripts/document_scanner.py
```

Controls in the desktop app:

- `Left` / `Right` to move in the home carousel
- `Enter` to open the selected module
- `Esc` to return to the home screen

## Structure

```text
mainpage.py       # desktop entry point (UI shell)
app/              # application modules and shared helpers
assets/           # icons used by the carousel
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # notebook prototypes and experiments
reports/          # LaTeX reports synthesizing the math behind each module
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`.
- The UI color scheme is designed to mimic the matte white/light gray aesthetic of the Nintendo DSi XL white version.

## Reports

Compiled PDFs and LaTeX source files detailing the mathematical foundations of the computer vision techniques are stored in `reports/`.
