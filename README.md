# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The suite simulates the dual-screen interface of a Nintendo DSi XL, presenting multiple interactive image processing applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules

The application simulates the Nintendo DSi XL UI and provides four interactive computer vision apps:

- **Barcode / QR Scanner**: Image-based decoding using a from-scratch gradient-based pipeline combined with OpenCV and pyzbar decoding fallback logic.
- **Document Scanner**: Automatic document boundary detection using Canny edges and polygonal approximation, applying a perspective transformation to produce a flat, rectified scan.
- **Filters (Instagram-style)**: Modular image filtering system supporting custom convolution kernels, non-linear filters (Bilateral, Median), point-wise colour transformations, and stackable visual effects.
- **License Plate Deblurring**: Motion blur Point Spread Function (PSF) estimation and Wiener frequency-domain deconvolution. Includes Total Variation (TV) denoising and conservative SSIM-guided blending to mitigate ringing artifacts on real-world images.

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
mainpage.py       # desktop entry point (Nintendo DSi XL shell simulation)
app/              # application modules (UI and CV logic)
assets/           # icons used by the carousel
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # notebook prototypes and experiments
reports/          # LaTeX reports detailing the mathematical implementations
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`. On Debian/Ubuntu: `sudo apt-get install libzbar0`.
- The deblurring module includes conservative fallback logic for difficult real-world images to avoid unstable restorations.
- The Nintendo DSi UI shell in `mainpage.py` isolates Pygame rendering from computer vision tasks.

## Reports

Compiled PDFs are stored in `reports/`. Although `pdflatex` might not be available on all systems, you can compile them assuming a full TeX Live installation:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
