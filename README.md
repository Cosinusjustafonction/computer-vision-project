# Nintendo DSi Computer Vision Simulator

This project is a desktop computer vision suite that simulates the classic Nintendo DSi dual-screen interface. Built with Pygame, OpenCV, and NumPy for a 4th year computer vision course, it encapsulates various image processing algorithms into interactive "DSi applications".

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope and Modules

The simulator provides a cohesive, event-driven GUI mimicking the Nintendo DSi. The top screen displays animated icons and application titles, while the bottom screen offers a horizontally scrolling carousel to navigate and launch different computer vision tools:

- **Barcode / QR Scanner**: Detects and decodes 1-D barcodes and QR codes from still images using gradient analysis, morphological operations, and `pyzbar` with OpenCV fallback logic.
- **Document Scanner**: Automatically detects document quadrilaterals in unconstrained images and applies perspective warping to produce flat, scanned outputs, utilizing Canny edges and Douglas-Peucker approximation.
- **Filters (Instagram-style)**: A modular pipeline for stacking linear convolutions, non-linear filters (e.g., Bilateral, Median), color space transformations (e.g., HSV/LAB adjustments, Sepia), and special effects (e.g., Vignette, Oil Painting).
- **License Plate Deblurring**: Restores motion-blurred license plates by estimating the Point Spread Function (PSF) in the frequency domain and applying an unsupervised Wiener deconvolution, culminating in OCR extraction via EasyOCR.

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
