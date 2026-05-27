# Nintendo DSi Simulator - Computer Vision Suite

A comprehensive Nintendo DSi simulator environment built with Pygame, integrating multiple advanced computer vision applications built with OpenCV, NumPy, and scikit-image.

**Author:** Ilyass El Mesbahi

## Project Scope

This project simulates the iconic dual-screen Nintendo DSi interface. The top screen displays application context and animated icons, while the bottom screen serves as an interactive touch-like interface.

The primary goal of this simulator is to host a suite of computer vision applications, each developed originally in Jupyter notebooks and ported to a polished, event-driven desktop UI.

### Computer Vision Applications

- **Barcode / QR Scanner**: Image-based decoding using custom gradient analysis and morphological processing, with robust fallback logic using `pyzbar` and OpenCV's `QRCodeDetector`.
- **Document Scanner**: Automatic document detection, perspective correction (homography), manual corner adjustment, and adaptive thresholding for scan enhancement.
- **Instagram-style Filters**: Modular image-filtering system supporting custom 2D convolution kernels, non-linear edge-preserving filters (bilateral, median), color transformations, and special visual effects.
- **License Plate Deblurring**: Advanced motion blur PSF (Point Spread Function) estimation via Fourier magnitude spectrum analysis, paired with frequency-domain Wiener restoration and OCR (Optical Character Recognition) using `easyocr`.

## Environment Setup

Install the required dependencies:

```bash
pip install pygame opencv-python numpy scikit-image pyzbar easyocr Pillow imutils
```

*Note:* `pyzbar` requires the `zbar` library to be installed on your system.
- On macOS: `brew install zbar`
- On Ubuntu/Debian: `sudo apt-get install libzbar0`

*Note:* For headless execution (e.g., testing or automated workflows), install `opencv-python-headless` instead of `opencv-python`, and use a virtual framebuffer: `SDL_VIDEODRIVER='dummy' xvfb-run -a python3 mainpage.py`.

## Running the Application

Launch the main DSi simulator:

```bash
python mainpage.py
```

### Controls

- **Left / Right Arrow Keys**: Navigate the application carousel on the home screen.
- **Enter**: Launch the currently selected application.
- **Esc**: Exit the current application and return to the home screen.
- **Mouse**: Interact with buttons, sliders, and interactive elements on the bottom screen.

## Project Structure

```text
mainpage.py       # Desktop entry point (DSi simulator game loop)
app/              # Application modules, UI components, and shared helpers
assets/           # Icons used by the DSi carousel
sample_images/    # Local test images used by the apps
scripts/          # Standalone experiment scripts
notebooks/        # Original Jupyter notebooks documenting the CV algorithms
reports/          # LaTeX reports detailing the mathematical foundations
```

## Reports

Each application is mathematically detailed in a comprehensive LaTeX report. A final synthesis report is also included.

To compile a report to PDF, navigate to the `reports/` directory and use `pdflatex`. For example, to build the main synthesis report:

```bash
cd reports
pdflatex full_project_report.tex
pdflatex full_project_report.tex
```
