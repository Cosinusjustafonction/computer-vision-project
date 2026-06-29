# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules

- **Barcode / QR Scanner**: image-based decoding with multiple preprocessing passes and OpenCV fallback logic.
- **Document Scanner**: document detection, perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: custom kernel editing, preset filters, and stacked visual effects.
- **License Plate Deblurring**: motion PSF estimation, Wiener restoration, TV denoising, and OCR.

## Project Scope
The DSi Simulator project aims to encapsulate a suite of advanced computer vision algorithms within an interactive, nostalgic graphical user interface inspired by the Nintendo DSi XL. The goal is to demonstrate practical applications of computer vision theory in real-world scenarios:
- **Barcode & QR Decoding**: Shows feature extraction and geometric pattern matching.
- **Document Scanning**: Showcases edge detection, contour analysis, and perspective (homography) transformations.
- **Image Filters**: Demonstrates spatial convolutions, non-linear filtering, and color space manipulations.
- **License Plate Deblurring**: Focuses on frequency-domain processing, point spread function (PSF) estimation, and Wiener deconvolution for image restoration.
By combining these tools in a single simulator, the project provides an engaging, educational sandbox for exploring the mathematics and algorithms behind modern computer vision.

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
