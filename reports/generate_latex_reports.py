import os

REPORTS_DIR = "reports/"

def ensure_report(filename, title, content):
    filepath = os.path.join(REPORTS_DIR, filename)
    latex_content = f"""\\documentclass[11pt,a4paper]{{article}}
\\usepackage[margin=2.2cm]{{geometry}}
\\usepackage{{amsmath,amssymb}}
\\usepackage{{graphicx}}
\\usepackage{{booktabs}}
\\usepackage{{enumitem}}
\\usepackage{{hyperref}}
\\usepackage{{xcolor}}
\\usepackage{{fancyhdr}}
\\usepackage{{titlesec}}

\\titlespacing*{{\\section}}{{0pt}}{{1.2ex plus .2ex minus .2ex}}{{0.8ex plus .2ex}}
\\titlespacing*{{\\subsection}}{{0pt}}{{0.8ex plus .2ex minus .2ex}}{{0.4ex plus .2ex}}

\\pagestyle{{fancy}}
\\fancyhf{{}}
\\rhead{{Ilyass El Mesbahi -- Windmakers}}
\\lhead{{{title}}}
\\rfoot{{\\thepage}}

\\title{{\\textbf{{{title}}}\\\\[4pt]
\\large Computer Vision Project Report}}
\\author{{Ilyass El Mesbahi \\\\ \\textit{{Windmakers}}}}
\\date{{\\today}}

\\begin{{document}}
\\maketitle
\\thispagestyle{{fancy}}

{content}

\\end{{document}}
"""
    with open(filepath, "w") as f:
        f.write(latex_content)

ensure_report(
    "barcode_qr_scanner_report.tex",
    "Barcode and QR Code Scanner",
    """\\section{Introduction}

This project implements a barcode and QR code detection and decoding pipeline using two complementary approaches: a \\textbf{from-scratch} method based on gradient analysis and morphological processing, and a \\textbf{library-assisted} method using OpenCV's QR detector and the \\texttt{pyzbar} library. The system localises code regions in arbitrary images and decodes their payloads.

\\section{Methodology}

\\subsection{Preprocessing}

Input images undergo a three-stage preprocessing pipeline:
\\begin{enumerate}[nosep]
    \\item \\textbf{Greyscale conversion} -- removes colour information irrelevant to structural detection.
    \\item \\textbf{CLAHE histogram equalisation} -- adaptive contrast enhancement (clip limit 2.0, tile grid $8\\times8$) that outperforms global equalisation on unevenly lit images.
    \\item \\textbf{Gaussian blur} ($5\\times5$) -- suppresses high-frequency noise before gradient computation.
\\end{enumerate}

\\subsection{Edge Detection and Gradient Analysis}

Sobel operators compute horizontal ($G_x$) and vertical ($G_y$) image gradients:
\\[
G_x = \\begin{bmatrix}-1&0&1\\\\-2&0&2\\\\-1&0&1\\end{bmatrix} * I, \\qquad
G_y = \\begin{bmatrix}-1&-2&-1\\\\0&0&0\\\\1&2&1\\end{bmatrix} * I
\\]

The gradient magnitude $G = \\sqrt{G_x^2 + G_y^2}$ highlights all edges. For barcode-specific detection, the \\textbf{directional difference} $|G_x| - |G_y|$ produces high values where horizontal stripes dominate (the parallel bars of a 1-D barcode), providing a cheap region-of-interest mask.

\\subsection{Barcode Localisation -- From Scratch}

\\begin{enumerate}[nosep]
    \\item Compute $|G_x| - |G_y|$ and apply Otsu thresholding to obtain a binary mask.
    \\item \\textbf{Morphological closing} with a wide rectangular kernel ($w/25 \\times h/50$) bridges gaps between adjacent bars.
    \\item Erosion followed by dilation removes thin noise while preserving barcode regions.
    \\item \\texttt{cv2.findContours} extracts connected components; candidates are filtered by minimum area and aspect ratio ($\\geq 1.5$, since barcodes are wider than tall).
    \\item A \\textbf{rotated bounding rectangle} (\\texttt{cv2.minAreaRect}) handles skewed captures.
\\end{enumerate}

\\subsection{QR Code Detection}

\\textbf{OpenCV built-in:} \\texttt{cv2.QRCodeDetector} detects the three finder patterns (concentric squares with ratio 1:1:3:1:1), estimates the transformation matrix, rectifies the QR image, and applies Reed--Solomon decoding.

\\textbf{From-scratch approach:} QR finder patterns produce a four-level contour hierarchy. By calling \\texttt{cv2.findContours} with \\texttt{RETR\\_TREE} and counting each contour's ancestor depth, the innermost square of each finder pattern is identified at depth $\\geq 4$. Three clustered centroids indicate a QR code location.

\\subsection{Decoding}

The \\texttt{pyzbar} library (wrapping ZBar) decodes 1-D barcodes (EAN-8/13, Code-39/128, UPC) and QR codes by sweeping scan lines for bar-width sequences and feeding them to format-specific decoders with Reed--Solomon error correction. OpenCV's QR detector serves as a complementary decoder for robustness.

\\section{Conclusion}

The project demonstrates that barcode and QR code detection can be achieved from first principles using gradient analysis and morphological operations, complemented by specialised decoding libraries for payload extraction. The modular design allows each stage to be tested independently and extended to new barcode formats."""
)

ensure_report(
    "document_scanner_report.tex",
    "Document Scanner",
    """\\section{Introduction}

This project implements an automatic document scanner that detects a document's boundaries in a photograph and applies a perspective transformation to produce a flat, rectified scan. The pipeline mimics the functionality of commercial scanning applications by combining edge detection, contour analysis, and geometric correction.

\\section{Methodology}

\\subsection{Preprocessing}

The input image is preprocessed to facilitate robust edge detection:
\\begin{enumerate}[nosep]
    \\item \\textbf{Greyscale conversion} -- reduces the 3-channel colour image to a single intensity channel.
    \\item \\textbf{Gaussian blur} ($11\\times11$ kernel) -- smooths out texture and noise that would produce spurious edges, while preserving the strong document boundary.
\\end{enumerate}

\\subsection{Edge Detection}

The Canny edge detector is applied to the blurred image with thresholds $(0, 200)$. Canny operates in three stages:
\\begin{itemize}[nosep]
    \\item Gradient computation via Sobel operators
    \\item Non-maximum suppression -- thins edges to single-pixel width
    \\item Hysteresis thresholding -- connects strong edges through weak ones
\\end{itemize}

The resulting edge map is then \\textbf{dilated} with an elliptical $5\\times5$ structuring element to close small gaps along the document boundary.

\\subsection{Contour Detection and Corner Extraction}

Contours are extracted from the dilated edge map using \\texttt{cv2.findContours} with \\texttt{RETR\\_LIST} mode. The five largest contours (by area) are retained as candidates.

For each candidate contour:
\\begin{enumerate}[nosep]
    \\item Compute the \\textbf{convex hull} to handle concavities.
    \\item Apply \\textbf{polygonal approximation} (\\texttt{cv2.approxPolyDP}) with increasing epsilon factors (2\\%--10\\% of arc length) until a quadrilateral (4 vertices) is obtained.
    \\item The first contour yielding 4 corners is accepted as the document boundary.
\\end{enumerate}

If no quadrilateral is found, the bounding rectangle of the largest contour serves as a fallback.

\\subsection{Corner Ordering}

The four detected corners are sorted into a canonical order (top-left, top-right, bottom-right, bottom-left) using the \\texttt{order\\_points()} function:
\\begin{itemize}[nosep]
    \\item \\textbf{Top-left}: smallest coordinate sum ($x + y$)
    \\item \\textbf{Bottom-right}: largest coordinate sum
    \\item \\textbf{Top-right}: smallest coordinate difference ($x - y$)
    \\item \\textbf{Bottom-left}: largest coordinate difference
\\end{itemize}

\\subsection{Perspective Transform}

The output dimensions are computed from the maximum of the top/bottom edge widths and left/right edge heights:
\\[
W = \\max\\left(\\|BR - BL\\|,\\; \\|TR - TL\\|\\right), \\quad
H = \\max\\left(\\|TR - BR\\|,\\; \\|TL - BL\\|\\right)
\\]

A $3\\times3$ perspective transformation matrix $\\mathbf{M}$ is computed using \\texttt{cv2.getPerspectiveTransform}, mapping the four source corners to the destination rectangle $[(0,0),\\,(W,0),\\,(W,H),\\,(0,H)]$. The final rectified image is produced by \\texttt{cv2.warpPerspective} with bilinear interpolation.

\\section{Conclusion}

The document scanner demonstrates a classical computer vision pipeline: preprocessing, edge detection, geometric reasoning, and projective correction. The approach requires no machine learning and runs in real-time, making it suitable for mobile applications."""
)

ensure_report(
    "instagram_filters_report.tex",
    "Instagram-Style Filters",
    """\\section{Introduction}

This project implements a modular image filtering system inspired by Instagram-style photo effects. The system covers four categories of image processing: custom 2D convolution with arbitrary kernels, non-linear filters (median and bilateral), colour-space transformations, and special effects. Filters can be stacked in arbitrary pipelines via an interactive GUI.

\\section{Methodology}

\\subsection{Custom 2D Convolution}

All linear filters are built on a single function \\texttt{apply\\_kernel(image, kernel)} that applies an arbitrary $k\\times k$ kernel channel-wise using zero-padding:
\\[
(I * K)[x,y] = \\sum_{i}\\sum_{j} I[x+i,\\, y+j] \\cdot K[i,j]
\\]

Pre-defined kernels include:
\\begin{center}
\\begin{tabular}{lll}
\\toprule
\\textbf{Kernel} & \\textbf{Size} & \\textbf{Effect} \\\\
\\midrule
Box blur       & $3$--$7$ & Uniform averaging \\\\
Gaussian blur  & $3$--$7$ & Weighted smoothing ($\\sigma = 1$--$2$) \\\\
Sharpen        & $3\\times3$ & Unsharp mask ($[0,-1,0;-1,5,-1;0,-1,0]$) \\\\
Sobel $x$/$y$  & $3\\times3$ & Directional edge detection \\\\
Emboss         & $3\\times3$ & 3D relief effect \\\\
Outline        & $3\\times3$ & Laplacian edge isolation \\\\
High-pass      & $3\\times3$ & Detail enhancement \\\\
Motion blur    & $9\\times9$ & Diagonal/horizontal motion simulation \\\\
\\bottomrule
\\end{tabular}
\\end{center}

The Gaussian kernel is generated analytically:
\\[
G[x,y] = \\frac{1}{2\\pi\\sigma^2}\\exp\\!\\left(-\\frac{x^2+y^2}{2\\sigma^2}\\right)
\\]

\\subsection{Non-Linear Filters}

\\textbf{Median filter:} Replaces each pixel with the median of its $k\\times k$ neighbourhood. Effective against salt-and-pepper noise because outliers cannot affect the median.

\\textbf{Bilateral filter:} Edge-preserving smoothing where the weight of each neighbour depends on both spatial distance and intensity similarity:
\\[
I_\\text{out}[p] = \\frac{1}{W_p}\\sum_{q \\in \\Omega} I[q]\\cdot \\exp\\!\\left(-\\frac{\\|p-q\\|^2}{2\\sigma_s^2}\\right)\\cdot \\exp\\!\\left(-\\frac{(I[p]-I[q])^2}{2\\sigma_c^2}\\right)
\\]

\\textbf{Non-local means:} Denoises by averaging pixels with similar local patch structure across the entire search window, providing superior results on textured regions.

\\subsection{Colour Transformations}

Operations are performed in multiple colour spaces:
\\begin{itemize}[nosep]
    \\item \\textbf{Sepia}: Fixed $3\\times3$ matrix in RGB space producing warm brownish tones.
    \\item \\textbf{Warm/Cool}: Per-channel LUT adjustment (boost red, reduce blue for warm; inverse for cool).
    \\item \\textbf{Fade}: Lift blacks + desaturate in HSV (simulates faded film).
    \\item \\textbf{Cross-process}: Per-channel gamma and contrast curves (simulates slide film in C-41).
    \\item \\textbf{HSV adjust}: Direct hue rotation, saturation scaling, and value scaling in HSV space.
    \\item \\textbf{LAB adjust}: Lightness and chrominance offsets in CIE L*a*b* (perceptually uniform).
    \\item \\textbf{Curves}: Per-channel gamma correction via look-up tables (LUTs).
\\end{itemize}

\\subsection{Special Effects}

\\begin{itemize}[nosep]
    \\item \\textbf{Vignette}: Pixel-wise multiplication with a 2D Gaussian radial mask centred on the image, darkening edges proportionally to distance from centre.
    \\item \\textbf{Pencil Sketch}: Greyscale $\\to$ inversion $\\to$ Gaussian blur $\\to$ colour-dodge blending ($I_\\text{sketch} = \\frac{I_\\text{gray}}{255 - I_\\text{blur}}$) to extract line art.
    \\item \\textbf{Oil Painting}: Intensity-binned mode selection per neighbourhood -- each pixel is replaced by the average colour of the most frequent intensity bin within its local window.
    \\item \\textbf{Pixelate}: Downsample then upsample with nearest-neighbour interpolation.
    \\item \\textbf{Halftone}: Screen-print approximation via thresholded dot patterns.
\\end{itemize}

\\section{Conclusion}

The project demonstrates that a wide range of Instagram-style photo effects can be decomposed into fundamental image processing operations: convolution, non-linear filtering, colour-space manipulation, and spatial masking."""
)


ensure_report(
    "license_plate_deblurring_report.tex",
    "License Plate Deblurring",
    """\\section{Introduction}

Motion blur frequently renders license plates unreadable when vehicles travel at high speed. This project implements a frequency-domain deconvolution pipeline that estimates the blur kernel (Point Spread Function) and applies Wiener filtering to recover a sharp image. Quality is evaluated using PSNR and SSIM on a synthetic dataset, and an optional CNN estimator is compared against the classical spectral method.

\\section{Background -- Wiener Filter}

Given a blurred observation $y = h * x + n$ where $h$ is the PSF, $x$ the sharp image, and $n$ additive noise, the Wiener filter in the frequency domain is:
\\begin{equation}
\\hat{X}(u,v) = \\frac{H^*(u,v)}{|H(u,v)|^2 + K} \\cdot Y(u,v)
\\end{equation}
where $K = \\sigma_n^2 / \\sigma_x^2$ is the noise-to-signal power ratio and $H^*$ is the complex conjugate of the OTF (optical transfer function $= $ DFT of PSF). Small $K$ risks noise amplification; large $K$ over-smooths.

\\section{Methodology}

\\subsection{Synthetic Dataset Generation}

License plates are rendered programmatically (random UK-style text, $256\\times96$ px) and blurred with random motion PSFs:
\\begin{itemize}[nosep]
    \\item Blur length $L \\in [5, 35]$ pixels
    \\item Blur angle $\\theta \\in [0, 179]$ degrees
    \\item Additive Gaussian noise $\\sigma = 0.008$
\\end{itemize}

A dataset of 300 sharp/blurred pairs provides ground truth for quantitative evaluation.

\\subsection{PSF Estimation -- Frequency Domain}

Motion blur produces a characteristic streak in the Fourier magnitude spectrum: a line of dark fringes perpendicular to the blur direction.

\\textbf{Angle estimation:}
\\begin{enumerate}[nosep]
    \\item Compute the log-magnitude spectrum: $S = \\log(1 + |\\mathcal{F}\\{I\\}|)$
    \\item Mask the DC cross ($\\pm5$ pixels) to suppress the dominant low-frequency component
    \\item Apply a Radon-style projection (rotation + column sum) for $\\theta \\in [0°, 180°)$
    \\item The angle with maximum projection variance is perpendicular to the blur direction
    \\item Blur angle $= (\\theta_\\text{max} + 90°) \\bmod 180°$
\\end{enumerate}

\\textbf{Length estimation:} Rotate the spectrum to align the blur direction horizontally, extract the central band, and locate the first null (fringe) in the power spectrum. The fringe spacing gives $L \\approx W / (2 \\cdot f_\\text{null})$.

\\subsection{Wiener Deconvolution}

The PSF is converted to an OTF by placing it at the array origin (avoiding phase shift) and computing the 2D FFT. The Wiener filter transfer function $W = H^* / (|H|^2 + K)$ is applied to the blurred image's DFT, and the inverse FFT yields the restored image.

\\subsection{Post-Processing}

\\textbf{Total Variation denoising} (\\texttt{denoise\\_tv\\_chambolle}, weight $= 0.10$) removes residual ringing artefacts from the Wiener output. \\textbf{SSIM-guided blending} prevents catastrophic results on real images: if $\\text{SSIM}(\\text{restored}, \\text{original}) < 0.45$, the pipeline falls back to CLAHE enhancement; if between 0.45 and 0.75, the result is alpha-blended with the original.

\\subsection{Optional CNN Estimator}

A lightweight CNN takes the log-magnitude FFT spectrum as input and regresses $(L, \\theta)$:
\\[
\\text{Input: } (1, H, W) \\xrightarrow{\\text{Conv16} \\to \\text{Conv32} \\to \\text{Conv64}} \\text{FC}_{256} \\to \\text{FC}_2
\\]
Trained for 30 epochs on 80\\% of the dataset, the CNN provides competitive accuracy with significantly faster inference than the grid-search spectral method.

\\section{Conclusion}

The project demonstrates that frequency-domain Wiener filtering effectively restores motion-blurred license plates when the PSF is reasonably estimated. On synthetic data with known ground truth, PSNR improvements of 8--15\\,dB are achieved."""
)
