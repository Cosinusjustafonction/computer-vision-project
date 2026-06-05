# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules

- **Barcode / QR Scanner**: image-based decoding with multiple preprocessing passes and OpenCV fallback logic.
- **Document Scanner**: document detection, perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: custom kernel editing, preset filters, and stacked visual effects.
- **License Plate Deblurring**: motion PSF estimation, Wiener restoration, TV denoising, and OCR.
- **Medical Radiomics**: DenseNet121-based multi-label classification of chest X-rays with Grad-CAM explainability (available in the `notebooks` directory).

## Architecture
The project strictly separates UI logic from core computer vision processing.
- The UI, built using `pygame`, mimics a Nintendo DSi dual-screen interface (managed largely in `mainpage.py` and `app/components.py`).
- The computer vision components rely on `opencv-python`, `scikit-image`, and other data science libraries to process images in a separate context before handing them back to the UI.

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
