# Computer Vision Project - DSi Simulator

A comprehensive desktop computer vision suite integrated within a simulated Nintendo DSi XL interface, built using Pygame, OpenCV, and NumPy for a 4th year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope & Simulator UI

This project uniquely combines advanced computer vision algorithms with an interactive, event-driven user interface that mimics the dual-screen aesthetic of a Nintendo DSi. The shell features a matte white/light gray color scheme, a horizontally scrolling carousel for app selection on the bottom screen, and a top screen displaying the active application or live previews.

## Integrated Computer Vision Applications

- **Barcode / QR Scanner**: Robust image-based decoding utilizing gradient analysis, morphological processing, and fallback logic via OpenCV and `pyzbar` to decode 1-D barcodes and QR codes from images.
- **Document Scanner**: Automatic document boundary detection using Canny edge detection and contour analysis, followed by perspective correction to produce flat, rectified scans. Includes a manual corner adjustment mode in the DSi interface.
- **Filters**: An interactive Instagram-style image processing lab allowing users to apply custom 2D convolution kernels, non-linear filters (e.g., median, bilateral), color-space transformations, and special effects, which can be stacked into reusable pipelines.
- **License Plate Deblurring**: Advanced frequency-domain restoration to recover motion-blurred license plates. It estimates the Point Spread Function (PSF) and applies an optimized, SSIM-guided `unsupervised_wiener` deconvolution to recover a sharp image, culminating with an OCR step.
- **Medical Radiomics**: A deep learning extension utilizing a fine-tuned DenseNet121 architecture to classify up to 14 different lung pathologies from the NIH ChestX-ray14 dataset. Features Grad-CAM explainability to generate heatmaps highlighting disease-specific regions on the X-rays.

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
