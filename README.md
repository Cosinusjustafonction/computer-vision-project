# DSi Simulator Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The interface visually mimics the dual-screen aesthetic of a Nintendo DSi XL, presenting a modular carousel of specialized computer vision applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Scope & Included Modules

The project encapsulates several core image processing pipelines within a unified simulation environment, alongside an advanced research extension.

- **Barcode / QR Scanner**: image-based decoding using robust preprocessing and PyzBar, with OpenCV fallback logic.
- **Document Scanner**: dynamic document contour detection, perspective transform correction, manual corner adjustment, and binarization/enhancement.
- **Filters**: interactive image manipulation featuring custom convolutional kernel editing, preset geometric filters, and stacked visual effects.
- **License Plate Deblurring**: blur parameter estimation (PSF length and angle) combined with Wiener deconvolution and SSIM-guided automated fallback for challenging real-world degradations, followed by text extraction via OCR.
- **Medical Radiomics (Extension)**: documented in `notebooks/notebook8ed78bc82c.ipynb`, an advanced multi-label disease classification pipeline using DenseNet121 on the NIH ChestX-ray14 dataset, enhanced with Grad-CAM for explainable AI in medical imaging.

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
