# Computer Vision Project: Nintendo DSi Simulator

A comprehensive desktop computer vision suite built with Pygame, OpenCV, and NumPy. This project is uniquely presented through an interactive, event-driven user interface inspired by the classic Nintendo DSi operating system, providing a nostalgic hub for exploring various image processing techniques.

**Author:** Ilyass El Mesbahi

## The DSi Simulator Interface

The application mimics the dual-screen layout of the Nintendo DSi hardware:
- **Top Screen:** Displays the currently selected application's title alongside a large, dynamically animated icon.
- **Bottom Screen:** Features a horizontally scrolling carousel for navigating between the different computer vision modules, complete with smooth interpolation for fluid movement.

This UI serves as a unified entry point, cleanly separating the graphical presentation from the complex mathematical operations occurring in the background.

## Included Computer Vision Modules

The suite contains four primary applications, each demonstrating different facets of classical computer vision:

- **Barcode / QR Scanner**: A robust decoding module that utilises a multi-pass preprocessing strategy (incorporating CLAHE, unsharp masking, and Otsu's binarisation) to handle degraded images, combining `pyzbar` and OpenCV fallback logic.
- **Document Scanner**: Automates document digitisation by employing Canny edge detection, morphological dilation, and polygonal contour analysis to identify document boundaries. It then computes a homography matrix to perform a perspective transformation, rectifying skewed photographs into flat scans.
- **Filters**: A versatile image processing engine supporting custom spatial linear convolutions (blurring, sharpening, edge detection), non-linear noise reduction (median, bilateral filtering), and complex colour space transformations. Filters can be stacked sequentially to composite intricate "Instagram-style" effects.
- **License Plate Deblurring**: Addresses motion blur using frequency-domain analysis. It estimates the Point Spread Function (PSF) of the blur via Radon-like variance analysis on the Fourier log-spectrum, and restores the image using a Wiener deconvolution filter. The module features symmetric boundary padding to mitigate ringing artifacts, SSIM-guided fallbacks for challenging images, and an integrated OCR engine to extract the final text.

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
mainpage.py       # desktop entry point and UI layout logic
app/              # application modules, component rendering, and shared utils
assets/           # icons used by the carousel UI
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # Jupyter notebook prototypes detailing the math behind the apps
reports/          # LaTeX reports synthesising the project modules
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`.
- The deblurring module includes conservative fallback logic for difficult real-world images to avoid unstable restorations.

## Reports

LaTeX source files for the project reports are stored in `reports/`. If you have a LaTeX distribution installed, you can compile them to PDF using `pdflatex`:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex license_plate_deblurring_report.tex
pdflatex document_scanner_report.tex
pdflatex instagram_filters_report.tex
pdflatex barcode_qr_scanner_report.tex
```
