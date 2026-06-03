# Computer Vision Project: Nintendo DSi Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. It replicates the Nintendo DSi XL dual-screen interface, serving as a unified launchpad for several specialized image-processing applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Included modules (The DSi Simulator Scope)

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes (CLAHE, sharpening) and OpenCV fallback logic.
- **Document Scanner**: Document detection using multi-strategy heuristics (RDP approximation, Hough transforms), perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: Instagram-style aesthetic filters using custom kernel editing, preset filters, and stacked visual effects via 2D convolution and affine color space transformations.
- **License Plate Deblurring**: Unsupervised Wiener-Hunt deconvolution in the frequency domain, modeling motion blur PSFs, combined with SSIM-guided fallback logic to ensure robustness on real-world datasets.
- **Medical Radiomics**: An advanced deep learning extension utilizing DenseNet121 for multi-label classification of chest X-ray pathologies, paired with Grad-CAM for visual explainability.

## Run

Install the main dependencies:

```bash
pip install pygame opencv-python-headless numpy scikit-image pyzbar easyocr Pillow imutils torch torchvision
```

Launch the desktop app:

```bash
python mainpage.py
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
reports/          # LaTeX reports
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`. On Debian/Ubuntu: `apt-get install libzbar0`.

## Reports

LaTeX reports explaining the mathematical foundations of each module are stored in `reports/`.
