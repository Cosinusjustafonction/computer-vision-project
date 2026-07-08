# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The project is designed as a Nintendo DSi simulator, presenting a clean dual-screen-like UI managed in a carousel to navigate between different computer vision applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes and OpenCV fallback logic. Features custom gradient and hierarchy-based code localisation.
- **Document Scanner**: Document detection, perspective correction, manual corner adjustment, and scan enhancement. Built using edge detection and Hough transform strategies.
- **Filters**: Custom kernel editing, preset filters (like sepia, edge, pencil sketch), and stacked visual effects inspired by Instagram.
- **License Plate Deblurring**: Unsupervised frequency-domain Wiener restoration, motion PSF estimation, and OCR. Implements SSIM-guided quality checks to prevent severe artifacts.
- **Medical Radiomics**: An advanced Medical Radiomics extension targeting the NIH ChestX-ray14 dataset. Utilises a DenseNet121 model for multi-label disease classification and Grad-CAM for deep feature explainability and heatmaps (available in notebooks).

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
