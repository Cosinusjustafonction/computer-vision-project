# DS Simulator: Computer Vision Project

Welcome to the DS Simulator, a cohesive, interactive system showcasing multiple computer vision applications wrapped in a fun, retro-style UI.

## Overview
We were tasked with choosing an application to implement, and instead, I implemented a majority of them inside a unified DS-style UI. This makes exploring and testing the algorithms engaging and enjoyable.

The system includes the following main applications:
1. **Document Scanner (`documentscannerUI.py` / `notebooks/documentscanner.ipynb`)**
   - Applies perspective transforms to unwarp and flatten documents from images.
2. **Instagram-Style Filters (`filterUI.py` / `notebooks/InstagramStyleFilters.ipynb`)**
   - Stacks multiple convolutions and custom filters (sepia, bilateral, etc.).
3. **Barcode & QR Scanner (`notebooks/BarcodeQRScanner.ipynb`)**
   - Localizes and decodes barcodes using custom algorithms and `pyzbar`.
4. **License Plate Deblurring (`licenseUI.py` / `notebooks/LicensePlateDeblurring.ipynb`)**
   - Restores motion-blurred plates using estimated Point Spread Functions (PSF) and Wiener filtering.

## Recent Updates
- **Deblurring Optimization:** The license plate deblurring algorithm in `licenseUI.py` has been optimized. The `_wiener_channel` and `_make_motion_psf` functions were rewritten to correctly handle boundaries (using `cv2.copyMakeBorder`) and accurately represent the motion blur kernel using OpenCV's `warpAffine`. This resolves poor performance issues previously experienced on blurred images (`lpblur`).
- **Reports:** Complete LaTeX reports for each application, as well as a summarizing Final Report, are included in the repository root.

## Running the Application
Launch the main application by running:
```bash
python mainpage.py
```
This will open the DS Simulator interface, from which you can interact with the various apps.

## Dependencies
- OpenCV (`opencv-python`)
- NumPy
- Pygame
- SciPy
- Matplotlib
