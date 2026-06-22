# Computer Vision Project - DSi Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The project is designed as a Nintendo DSi XL hardware shell simulation, featuring multiple application screens and computer vision utilities.

The UI logic mimics a dual-screen interface and adopts a state-based screen management pattern, keeping the core computer vision processing cleanly separated from the Pygame rendering.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included Modules

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes and robust OpenCV fallback logic.
- **Document Scanner**: Document edge detection, perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: Custom kernel editing, preset photographic filters, and stacked visual effects.
- **License Plate Deblurring**: Motion PSF estimation, Wiener restoration (`unsupervised_wiener`), and OCR.
- **Advanced Medical Radiomics**: DenseNet121-based multi-label classification of the NIH ChestX-ray14 dataset, complete with Grad-CAM explainability for diagnostics (Notebook only).

## Run

Install the main dependencies:

```bash
pip install pygame opencv-python-headless numpy scikit-image pyzbar easyocr Pillow imutils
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
mainpage.py       # Desktop entry point and DSi XL shell renderer
app/              # Application modules and shared UI/processing helpers
assets/           # Icons used by the carousel UI
sample_images/    # Local test images used by the app and scripts
scripts/          # Standalone experiment scripts
notebooks/        # Jupyter Notebook prototypes and experiments (includes Radiomics)
reports/          # LaTeX reports and compiled PDFs
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`.
- The deblurring module uses SSIM-guided blending to avoid severe artifacts during restoration.
- `opencv-python-headless` is recommended in headless environments to prevent GUI-related import errors.

## Reports

Compiled PDFs are stored in `reports/`. To rebuild the main report:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
