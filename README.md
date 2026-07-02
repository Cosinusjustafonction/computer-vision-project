# DSi Simulator Computer Vision Suite

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope

The DSi Simulator is an educational desktop application designed to mimic the dual-screen interface of the Nintendo DSi XL hardware. The top screen displays the currently selected application's title and a large animated icon, while the bottom screen contains a horizontally scrolling application carousel.

This shell houses a suite of advanced computer vision applications:
- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes, morphological localisation algorithms built from scratch, and robust OpenCV/pyzbar fallback logic.
- **Document Scanner**: Automated document detection, perspective correction (homography), and scan enhancement.
- **Instagram-Style Filters**: A modular image-filtering system supporting custom 2D convolutions, non-linear edge-preserving filters (Bilateral, Non-Local Means), color transformations, and special effects.
- **License Plate Deblurring**: Motion Point Spread Function (PSF) estimation via frequency-domain analysis, non-blind Wiener restoration, SSIM-guided quality assessment, and OCR.

## Run

Install the main dependencies:

```bash
pip install pygame opencv-python numpy scikit-image pyzbar easyocr Pillow imutils
```

For headless environments (e.g., testing), install `opencv-python-headless` instead of `opencv-python`, and set `SDL_VIDEODRIVER='dummy'`.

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
- The deblurring module uses `unsupervised_wiener` and includes conservative fallback logic for difficult real-world images to avoid unstable restorations.

## Reports

Compiled PDFs are stored in `reports/`. To rebuild the main report:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
