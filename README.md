# Computer Vision Project

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The project is uniquely presented within a simulated Nintendo DSi XL hardware interface, providing an engaging and intuitive user experience.

**Team:** Windmakers  
**Author:** ilyass el mesbahi

## The DSi Simulator Scope

The core of this project is the integration of complex computer vision algorithms into accessible "apps" within a dual-screen Nintendo DSi environment. The top screen typically displays application titles or supplementary visuals, while the bottom screen serves as an interactive touch-like interface, complete with a horizontally scrolling carousel for app selection. This architecture ensures a clean separation between GUI rendering (handled by Pygame) and backend image processing (handled by OpenCV, NumPy, etc.).

### Included Computer Vision Apps

- **Barcode / QR Scanner**: Image-based decoding with multiple preprocessing passes (grayscale conversion, contrast enhancement, blurring) and an OpenCV fallback logic to ensure high detection rates.
- **Document Scanner**: Detects document boundaries using edge detection and contour approximation, applies a perspective correction (homography) to rectify the image, and includes manual corner adjustment and scan enhancement.
- **Filters**: An interactive laboratory for spatial domain processing. Supports custom convolution kernel editing, preset aesthetic filters (like sepia), and stacked visual effects like vignetting.
- **License Plate Deblurring**: A mathematically rigorous tool that estimates motion Point Spread Function (PSF) parameters from the frequency spectrum, uses Wiener restoration in the Fourier domain for deconvolution, and applies Total Variation (TV) denoising to suppress ringing artifacts before attempting OCR.

## Run

Install the main dependencies:

```bash
pip install pygame opencv-python-headless numpy scikit-image pyzbar easyocr Pillow imutils
```
*(Note: `opencv-python-headless` is recommended for environments without GUI support, such as automated testing or headless execution).*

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
mainpage.py       # desktop entry point (DSi Simulator)
app/              # application modules and shared helpers
assets/           # icons used by the carousel
sample_images/    # local test images used by the app and scripts
scripts/          # standalone experiment scripts
notebooks/        # Jupyter notebooks documenting the CV math and prototypes
reports/          # LaTeX reports explaining the mathematics of each app
```

## Notes

- EasyOCR downloads its model files on first use into `~/.EasyOCR/`.
- `pyzbar` requires `zbar` on the host system. On macOS: `brew install zbar`.
- The deblurring module includes conservative fallback logic for difficult real-world images to avoid unstable restorations.
- For headless execution (e.g., testing), ensure the environment variable `SDL_VIDEODRIVER='dummy'` is set.

## Reports

LaTeX reports detailing the mathematical foundations of each application are stored in `reports/`.
