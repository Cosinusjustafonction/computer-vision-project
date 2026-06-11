# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Project Scope

This project simulates a Nintendo DSi XL dual-screen interface using Pygame. The shell serves as an interactive hub for exploring several advanced computer vision and image processing applications.

### Included Modules

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes and OpenCV/pyzbar fallback logic. Uses Sobel gradients for custom barcode localisation.
- **Document Scanner**: Document boundary detection, perspective correction (homography warp), manual corner adjustment, and adaptive scan enhancement.
- **Filters**: Custom 2D kernel convolution, non-linear smoothing (median, bilateral), preset filters, and stacked visual effects like vignette and saturation tuning.
- **License Plate Deblurring**: Highly optimized restoration pipeline featuring motion PSF estimation and `unsupervised_wiener` deconvolution, coupled with an SSIM-guided fallback mechanism to prevent ringing artifacts.
- **Medical Radiomics Extension**: An advanced module (documented in notebooks and reports) utilizing a DenseNet121 model for multi-label disease classification on the NIH ChestX-ray14 dataset, featuring Grad-CAM for visual explainability.

*(Note: The Scene Stitcher / Panorama application has been permanently removed from the suite).*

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
mainpage.py       # desktop entry point (DSi UI)
app/              # application modules and shared helpers
assets/           # icons used by the carousel
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # notebook prototypes and experiments
reports/          # LaTeX reports detailing the mathematics behind each app
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`.
- The deblurring module includes conservative fallback logic for difficult real-world images to avoid unstable restorations.
- For headless execution and automated testing, ensure `SDL_VIDEODRIVER='dummy'` is set and `opencv-python-headless` is used.

## Reports

LaTeX reports are stored in `reports/`. They document the underlying algorithms and math for each module.
