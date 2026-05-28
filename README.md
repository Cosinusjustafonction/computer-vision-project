# DSi Simulator Computer Vision Project

Welcome to the DSi Simulator Computer Vision Project! This application is a Nintendo DSi XL hardware shell simulation implemented using Pygame, featuring multiple interactive computer vision applications.

## Project Scope
This project serves as an interactive platform for exploring various image processing techniques within a retro-styled dual-screen interface. It cleanly separates Pygame rendering logic from core computer vision processing pipelines.

## Computer Vision Applications

The simulator features the following core computer vision applications:

1.  **License Plate Deblurring**: Restores images degraded by linear motion blur using unsupervised Wiener deconvolution in the frequency domain. It automatically estimates the point spread function (PSF) and utilizes SSIM as a fallback mechanism to prevent restoration artifacts.
2.  **Document Scanner**: Detects paper documents in images and rectifies perspective distortion to produce a flat, top-down view using edge detection, contour analysis, and perspective projection.
3.  **Instagram-Style Filters**: Applies various color transformations, spatial filtering, and stylistic effects (like Clarendon or Gingham) using point operations, Look-Up Tables (LUTs), and spatial convolutions.
4.  **Barcode and QR Code Scanner**: Detects and decodes 1D barcodes and 2D QR codes using grayscale conversion and structural pattern matching, with robust error handling.

## Running the Application
Ensure you have the required dependencies installed (see `requirements.txt` or install manually: `pygame`, `opencv-python`, `numpy`, `scikit-image`, `pyzbar`, `easyocr`, `Pillow`, `imutils`).

Run the main application:
```bash
python mainpage.py
```

## Reports
Detailed mathematical reports (in LaTeX format) for each application, along with a final synthesis report by Ilyass El Mesbahi, are available in the `reports/` directory.

## Author
Ilyass El Mesbahi
