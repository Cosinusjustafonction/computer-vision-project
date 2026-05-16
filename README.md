# Computer Vision Project - DSi Simulator

Desktop computer vision suite built with Pygame, OpenCV, and NumPy for a 4th year computer vision course. The interface is specifically designed as a Nintendo DSi simulator, providing a unique, retro, dual-screen aesthetic for navigating and running various computer vision applications.

**Team:** Windmakers  
**Author:** Ilyass El Mesbahi

## Scope of the DSi Simulator

The goal of this project is to create an interactive desktop application that mirrors the user experience of a Nintendo DSi, while utilizing the underlying framework to execute robust, modern computer vision algorithms.
The application's UI mimics the dual-screen form factor:
- **Top Screen:** Displays the currently selected application's animated icon and title, and is also used to present real-time computer vision results and previews (e.g., side-by-side deblurred image comparisons).
- **Bottom Screen:** Features a horizontally scrolling application carousel for navigation and interactive controls for adjusting algorithm parameters, triggering image processing functions, and saving results.

This retro DSi interface acts as a playful wrapper for four complex computer vision applications seamlessly integrated into the ecosystem:

- **Barcode / QR Scanner**: image-based decoding with multiple preprocessing passes and OpenCV fallback logic.
- **Document Scanner**: document detection, perspective correction, manual corner adjustment, and scan enhancement.
- **Filters**: custom kernel editing, preset filters, and stacked visual effects.
- **License Plate Deblurring**: motion PSF estimation, unsupervised Wiener restoration, and OCR.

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
