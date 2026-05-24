# Computer Vision Project - DSi Simulator

A comprehensive desktop computer vision suite integrated into a Nintendo DSi XL hardware shell simulation. Built with Pygame, OpenCV, and NumPy for a 4th-year computer vision course, this project combines multiple image processing capabilities into a single, cohesive, dual-screen experience.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope & Included Modules

The project serves as a synthesis of various computer vision techniques wrapped in an engaging, event-driven Nintendo DSi emulator-like interface. The top screen is used for main application visualization, while the bottom screen acts as a carousel or control panel.

The suite currently includes the following core applications:

- **Barcode / QR Scanner**: Image-based decoding combining a from-scratch gradient analysis and morphological approach with OpenCV/pyzbar fallback logic for robust localization and payload extraction.
- **Document Scanner**: Automatic document boundary detection using Canny edge detection and contour approximation, followed by perspective transform geometric correction to produce flat scans from angled photos.
- **Instagram-Style Filters**: A modular image filtering system supporting custom 2D convolutions, non-linear smoothing, color-space transformations, and special effects, allowing filters to be stacked into interactive pipelines.
- **License Plate Deblurring**: Fast, frequency-domain deconvolution pipeline. It uses unsupervised Wiener restoration to estimate motion Point Spread Functions (PSF) and automatically handle noise without manual regularisation parameter tuning. It culminates with OCR (EasyOCR) to read the restored license plate text.

*(Note: The previously included Scene Stitcher module has been permanently removed from the project.)*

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
