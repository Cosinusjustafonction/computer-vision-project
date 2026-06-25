# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi


## Scope

The DSi Simulator is an educational desktop application designed to recreate the look and feel of the Nintendo DSi XL interface while serving as a platform for demonstrating applied computer vision techniques. Built primarily with Pygame for the UI and OpenCV/NumPy for processing, it isolates the user interface logic from the core computer vision algorithms. The project acts as a unified hub for various image processing tasks developed during a computer vision course, ranging from basic filtering and thresholding to more complex tasks like document perspective correction, motion deblurring, and deep learning-based radiomics classification.

## Included modules

- **Barcode / QR Scanner**: image-based decoding with multiple preprocessing passes and OpenCV fallback logic.
- **Document Scanner**: document detection, perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: custom kernel editing, preset filters, and stacked visual effects.
- **Medical Radiomics**: DenseNet121 multi-label classification and Grad-CAM explainability for NIH ChestX-ray14 dataset.
- **License Plate Deblurring**: motion PSF estimation, Wiener restoration, and OCR.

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
