# Nintendo DSi Simulator - Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The project serves as a unified suite of powerful computer vision applications presented within a nostalgic interface styled after the Nintendo DSi XL.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope & Integrated Modules

This project consolidates various advanced computer vision capabilities into a single, interactive platform. The architecture separates the Pygame rendering logic from the image processing mathematics, creating a scalable, event-driven interface.

The suite includes the following computer vision applications:
- **Barcode / QR Scanner**: Utilises multiple preprocessing passes (e.g., bilateral filtering, Canny edge detection, and morphological operations) alongside OpenCV fallback logic to reliably locate and decode barcodes and QR codes from live input or static images.
- **Document Scanner**: Provides robust document detection through four prioritized fallback strategies. It features perspective correction using homography, a manual corner adjustment interface, and adaptive scan enhancement (e.g., CLAHE, thresholding) to generate clean, legible document scans.
- **Filters (Instagram-style)**: Offers a recipe-based image filtering system where users can apply preset transformations, stack visual effects, and experiment with custom convolution kernel editing in real-time.
- **License Plate Deblurring**: Implements a frequency-domain deconvolution pipeline. It uses automated PSF (Point Spread Function) estimation and an optimized, unsupervised Wiener filter to restore motion-blurred license plates, culminating in automated OCR reading.
- **Medical Radiomics (Extension)**: An advanced module employing a DenseNet121 deep learning architecture optimized with a multi-label Binary Cross-Entropy loss for chest X-ray pathology classification. It incorporates Grad-CAM explainability to provide transparent, interpretable visual localizations of the model's predictions.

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
