# Nintendo DSi Simulator - Computer Vision Project

Desktop computer vision suite mimicking the Nintendo DSi XL dual-screen interface, built with Pygame, OpenCV, and NumPy for a 4th year computer vision course.
The application UI mimics a Nintendo DSi interface: the top screen displays the currently selected application's title and a large animated icon, while the bottom screen contains a horizontally scrolling application carousel.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules

- **Barcode / QR Scanner**: image-based decoding with multiple preprocessing passes and OpenCV fallback logic.
- **Document Scanner**: document detection, perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: custom kernel editing, preset filters, and stacked visual effects.
- **License Plate Deblurring**: motion PSF estimation, unsupervised Wiener restoration, and OCR.
- **Medical Radiomics**: DenseNet121-based multi-label disease classification with Grad-CAM visual explainability.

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
