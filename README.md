# Computer Vision Project - DSi Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. This project integrates multiple computer vision applications into an interactive, event-driven user interface inspired by the Nintendo DSi.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope

The overarching scope of the project is to build a unified environment—a "DSi Simulator"—that acts as a creative sandbox for exploring fundamental computer vision algorithms. By emulating a dual-screen portable console interface, users can seamlessly switch between real-world visual problem-solving tasks. The environment utilizes an event-driven architecture, centralizing input dispatching and state management, separating complex image processing from user interaction.

## Included Computer Vision Apps

- **Barcode / QR Scanner**: Implements 1-D barcode and QR code decoding. Showcases foundational edge detection, gradient analysis, and contour localization from scratch, falling back to OpenCV/`pyzbar` for robust decoding and error-correction.
- **Document Scanner**: Provides robust rectangular document extraction from unconstrained images. Demonstrates a multi-strategy fallback pipeline (adaptive thresholding, Canny edges, Hough lines) to locate corners and uses homography matrices for perspective rectification.
- **Filters (Instagram-style)**: Focuses on pixel manipulation and spatial convolution. Allows users to apply custom linear kernels (e.g., blur, sharpen), per-pixel color matrix transformations (e.g., Sepia), and non-linear effects (e.g., Glitch). Includes an effect stacking system.
- **License Plate Deblurring**: Addresses motion blur degradation using a frequency-domain deconvolution pipeline. Automatically estimates the Point Spread Function (PSF), applies Wiener filtering for restoration, and utilizes SSIM-guided blending for fallback on challenging images, culminating in character recognition via EasyOCR.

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
