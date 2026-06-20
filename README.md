# DSi Simulator Computer Vision Project

A cohesive desktop computer vision suite simulating the interface of a Nintendo DSi XL, built with Pygame, OpenCV, NumPy, and scikit-image for a 4th-year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope

The project encapsulates several independent computer vision modules within a unified, interactive shell. The event-driven architecture manages seamless transitions between a horizontally scrolling carousel menu and individual application screens, mimicking the classic DSi experience with a matte white and light gray aesthetic.

## Included Modules

- **Barcode / QR Scanner**: Image-based decoding combining a from-scratch gradient and morphological analysis method with OpenCV and `pyzbar` fallback logic.
- **Document Scanner**: Automatic document boundary detection and perspective rectification, utilizing Canny edge detection, polygonal approximation, and projective transformations.
- **Filters**: An Instagram-style image processing module for custom 2D convolution kernel editing, non-linear filters (median, bilateral), color space transformations, and stacked aesthetic effects.
- **License Plate Deblurring**: A frequency-domain deconvolution pipeline using unsupervised Wiener filtering to estimate Point Spread Functions and restore motion-blurred license plates, supplemented by an OCR verification stage.
- **Medical Radiomics**: A deep learning extension utilizing a fine-tuned DenseNet121 model for multi-label disease classification on the NIH ChestX-ray14 dataset, featuring Grad-CAM heatmaps for explainable AI.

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
