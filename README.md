# Computer Vision Project: DSi Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. It mimics the dual-screen aesthetic of a Nintendo DSi.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope

The DSi Simulator serves as an interactive hub for multiple computer vision applications developed throughout the course. It leverages an event-driven Pygame architecture with a stylized dual-screen interface:
- **Top Screen:** Displays the currently selected application's title and its animated icon.
- **Bottom Screen:** Features a horizontally scrolling carousel for navigating available apps.

### Integrated Applications
1. **Barcode / QR Scanner**: Image-based decoding using multiple preprocessing passes and an OpenCV fallback logic. Employs `pyzbar` for fast reading of 1D and 2D barcodes.
2. **Document Scanner**: An interactive document detection tool featuring perspective correction (homography), manual corner adjustment, and adaptive thresholding for scan enhancement.
3. **Instagram-style Filters**: Applies custom convolutions, color grading, and stacked visual effects. Allows users to tweak filter parameters interactively.
4. **License Plate Deblurring**: Addresses motion blur degradation using Point Spread Function (PSF) estimation via Fourier transform, followed by `unsupervised_wiener` deconvolution. It features SSIM-guided fallback logic and EasyOCR to read the restored license plates.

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
- For headless execution (e.g., in CI environments), ensure `opencv-python-headless` is used and virtual displays are configured.

## Reports

Compiled PDFs are stored in `reports/`. To rebuild the main report:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
