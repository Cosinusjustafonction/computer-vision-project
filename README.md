# Computer Vision Project - Nintendo DSi XL Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. It provides a unique interactive hardware shell simulation, mimicking the UI, sounds, and visual presentation of a Nintendo DSi XL console.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope and Features

This project provides a comprehensive computer vision platform hosted within a nostalgic Nintendo DSi simulator. The UI presents dual screens (top and bottom), a horizontally scrolling carousel, and bouncing icon effects, mimicking the classic DSi home menu. The user interacts through keyboard events, controlling different apps that demonstrate core computer vision concepts.

## Included Modules (CV Apps)

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes (greyscale conversion, CLAHE histogram equalisation, Gaussian blur, Sobel operators) and OpenCV fallback logic.
- **Document Scanner**: Document detection using Canny edge detection, perspective correction via contour matching, manual corner adjustment, and scan enhancement.
- **Filters (Instagram-style)**: Custom kernel editing for convolutions, preset filters (Sepia, Warm, Cool, Outline), and stacked visual effects simulating retro and modern styles.
- **License Plate Deblurring**: Motion PSF estimation (angle and length via frequency domain analysis), Wiener restoration for deconvolution, Total Variation (TV) denoising, and OCR integration (using `easyocr`). Includes optimizations tailored for heavily blurred license plates (up to 60px blur length).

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
mainpage.py       # desktop entry point
app/              # application modules and shared helpers
assets/           # icons used by the carousel
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # notebook prototypes and experiments
reports/          # LaTeX reports and compiled PDFs
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`.
- The deblurring module includes conservative fallback logic for difficult real-world images to avoid unstable restorations.

## Reports

Compiled PDFs are stored in `reports/`. To rebuild the main report:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
