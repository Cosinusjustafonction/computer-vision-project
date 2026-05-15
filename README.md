# Computer Vision Project: Nintendo DSi Simulator Suite

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. This application uniquely adopts the user interface paradigm of the Nintendo DSi, presenting a suite of distinct computer vision modules in an interactive, dual-screen carousel format.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules

- **Barcode / QR Scanner**: Image-based 1D and 2D code decoding using robust preprocessing pipelines (CLAHE, spatial sharpening) to improve read rates under sub-optimal conditions.
- **Document Scanner**: Automatic document boundary detection using Canny edge detection and Douglas-Peucker contour approximation, combined with projective geometry (Homography) to flatten perspective distortions.
- **Filters**: Interactive spatial convolution laboratory allowing real-time $3 \times 3$ kernel editing, coupled with global color space transformations for aesthetic effects like Sepia and Vignette.
- **License Plate Deblurring**: Frequency-domain analysis to estimate motion blur Point Spread Functions (PSF), applying Wiener Filter deconvolution to restore readability for OCR.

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

## Reports

Compiled PDFs are stored in `reports/`. To rebuild the main report:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
