import os

latex_barcode = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}

\titlespacing*{\section}{0pt}{1.2ex plus .2ex minus .2ex}{0.8ex plus .2ex}
\titlespacing*{\subsection}{0pt}{0.8ex plus .2ex minus .2ex}{0.4ex plus .2ex}

\pagestyle{fancy}
\fancyhf{}
\rhead{Ilyass El Mesbahi -- Windmakers}
\lhead{Barcode \& QR Scanner}
\rfoot{\thepage}

\title{\textbf{Barcode \& QR Scanner}\\[4pt]
\large Computer Vision Project Report}
\author{Ilyass El Mesbahi \\ \textit{Windmakers}}
\date{\today}

\begin{document}
\maketitle
\thispagestyle{fancy}

\section{Introduction}

This report details the implementation of a robust Barcode and QR code scanner. The module leverages the \texttt{pyzbar} library for primary decoding, supplemented by OpenCV's \texttt{QRCodeDetector} as a fallback. It employs a multi-pass preprocessing strategy to handle various image degradations commonly found in real-world scenarios, such as poor lighting, blur, and low contrast.

\section{Methodology}

\subsection{Decoding Engines}

The scanner utilises two primary engines:
\begin{itemize}[nosep]
    \item \textbf{PyZbar}: The primary engine, capable of detecting multiple 1D barcodes and 2D QR codes simultaneously. It is fast and robust for standard, high-quality images.
    \item \textbf{OpenCV QRCodeDetector}: Used as a fallback mechanism specifically for QR codes when PyZbar fails. It can sometimes succeed where PyZbar struggles, particularly with certain types of perspective distortion.
\end{itemize}

\subsection{Multi-Pass Preprocessing Strategy}

To maximise the success rate on challenging images, the scanner applies the decoding engines across multiple preprocessed versions of the input image. If decoding succeeds at any stage, the process halts, returning the results.

The preprocessing passes are applied in the following order:

\begin{enumerate}[nosep]
    \item \textbf{Original Image}: The unmodified greyscale image is tested first. This is the fastest path for good-quality images.
    \item \textbf{Contrast Enhancement (CLAHE)}: Contrast Limited Adaptive Histogram Equalization is applied to improve visibility in unevenly lit or low-contrast images.
    \item \textbf{Sharpening}: An unsharp masking technique is used to enhance edges in slightly blurred images.
        \[ I_{sharp} = I + \alpha (I - G_\sigma(I)) \]
        where $G_\sigma$ is a Gaussian blur and $\alpha$ controls the sharpening strength.
    \item \textbf{Binarisation (Otsu's Thresholding)}: The image is converted to black and white using Otsu's method, which automatically calculates the optimal threshold to separate foreground (the code) from background.
        \[ \tau^* = \arg\min_\tau \sigma_w^2(\tau) \]
    \item \textbf{Morphological Operations (Closing)}: Applied to the binarised image to close small holes or gaps within the barcode bars or QR code modules, often caused by noise or poor print quality.
\end{enumerate}

\subsection{Bounding Box Extraction}

Upon successful decoding, the module extracts the spatial coordinates of the code's boundary.
\begin{itemize}[nosep]
    \item \textbf{PyZbar}: Returns a polygon representing the code's outline.
    \item \textbf{OpenCV}: Returns an array of four points representing the corners of the QR code.
\end{itemize}
These coordinates are used to draw bounding boxes and highlight the detected codes in the user interface.

\section{Conclusion}

By combining multiple decoding engines with a staged preprocessing pipeline, the Barcode and QR scanner achieves high robustness. The fallback mechanisms ensure that the system can handle a wide variety of image qualities, making it suitable for practical applications where ideal capture conditions cannot be guaranteed.

\end{document}
"""

latex_document = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}

\titlespacing*{\section}{0pt}{1.2ex plus .2ex minus .2ex}{0.8ex plus .2ex}
\titlespacing*{\subsection}{0pt}{0.8ex plus .2ex minus .2ex}{0.4ex plus .2ex}

\pagestyle{fancy}
\fancyhf{}
\rhead{Ilyass El Mesbahi -- Windmakers}
\lhead{Document Scanner}
\rfoot{\thepage}

\title{\textbf{Document Scanner}\\[4pt]
\large Computer Vision Project Report}
\author{Ilyass El Mesbahi \\ \textit{Windmakers}}
\date{\today}

\begin{document}
\maketitle
\thispagestyle{fancy}

\section{Introduction}

This report outlines the development of a Document Scanner application. The tool automatically detects document boundaries within an image and applies a perspective transformation to produce a flattened, top-down view. This process is fundamental to creating legible, digital copies of physical documents from casual photographs.

\section{Methodology}

\subsection{Preprocessing}

The initial stage prepares the image for edge detection by reducing noise and simplifying data.
\begin{enumerate}[nosep]
    \item \textbf{Greyscale Conversion}: Transforms the colour image to a single intensity channel, removing unnecessary colour information.
    \item \textbf{Gaussian Blur}: A spatial smoothing filter is applied to suppress high-frequency noise and minor textures that could interfere with boundary detection.
\end{enumerate}

\subsection{Edge Detection}

The Canny edge detector is employed to locate sharp intensity transitions, which correspond to the document's borders.
The process involves calculating image gradients, applying non-maximum suppression to thin the edges, and using hysteresis thresholding to link strong edge pixels while discarding weak noise.
Subsequent morphological dilation thickens the detected edges, helping to connect fragmented boundary segments.

\subsection{Contour Analysis and Corner Extraction}

The core logic revolves around finding the largest quadrilateral shape in the edge map.
\begin{enumerate}[nosep]
    \item \textbf{Contour Detection}: Extracts closed shapes from the binary edge image. The largest contours (by area) are prioritised.
    \item \textbf{Polygonal Approximation}: The Douglas-Peucker algorithm (\texttt{cv2.approxPolyDP}) simplifies complex contours into polygons with fewer vertices. The algorithm iteratively adjusts its precision parameter ($\epsilon$) to find a polygon with exactly four vertices.
    \item \textbf{Fallback}: If no four-sided polygon is found, the system defaults to the bounding rectangle of the largest contour.
\end{enumerate}

\subsection{Corner Ordering}

To ensure a correct perspective transform, the four detected corners are sorted into a consistent order: Top-Left, Top-Right, Bottom-Right, Bottom-Left. This is achieved by analysing the sums and differences of the $(x, y)$ coordinates.

\subsection{Perspective Transformation}

A $3\times3$ homography matrix $\mathbf{M}$ is computed to map the detected document corners to a flat rectangle.
\[ \mathbf{x}' = \mathbf{M}\mathbf{x} \]
The dimensions of the target rectangle are determined by calculating the maximum Euclidean distances between the opposite corners (width and height). Finally, \texttt{cv2.warpPerspective} applies this transformation, interpolating pixel values to generate the rectified scan.

\section{Conclusion}

The Document Scanner effectively combines classical computer vision techniques—edge detection, contour analysis, and projective geometry—to automate document digitisation. The implementation is lightweight and fast, providing a robust solution for extracting documents from complex backgrounds and correcting perspective distortions.

\end{document}
"""

latex_filters = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}

\titlespacing*{\section}{0pt}{1.2ex plus .2ex minus .2ex}{0.8ex plus .2ex}
\titlespacing*{\subsection}{0pt}{0.8ex plus .2ex minus .2ex}{0.4ex plus .2ex}

\pagestyle{fancy}
\fancyhf{}
\rhead{Ilyass El Mesbahi -- Windmakers}
\lhead{Instagram-Style Filters}
\rfoot{\thepage}

\title{\textbf{Instagram-Style Image Filters}\\[4pt]
\large Computer Vision Project Report}
\author{Ilyass El Mesbahi \\ \textit{Windmakers}}
\date{\today}

\begin{document}
\maketitle
\thispagestyle{fancy}

\section{Introduction}

This report describes the implementation of a versatile image filtering engine, capable of applying a variety of visual effects akin to those found in popular social media applications like Instagram. The system supports custom linear convolutions, non-linear noise reduction, colour space manipulations, and complex stacked effects.

\section{Methodology}

\subsection{Linear Spatial Filters (Convolution)}

The foundation of the filtering system is a generic 2D convolution function that applies arbitrary kernels to the image.
\[ (I * K)(x,y) = \sum_{i}\sum_{j} I(x-i, y-j) K(i,j) \]
Various pre-defined kernels are implemented:
\begin{itemize}[nosep]
    \item \textbf{Blurring}: Box and Gaussian kernels for smoothing and noise reduction.
    \item \textbf{Sharpening}: Unsharp masking kernels to enhance high-frequency details.
    \item \textbf{Edge Detection}: Sobel (directional gradients) and Laplacian kernels.
    \item \textbf{Stylisation}: Emboss and motion blur kernels.
\end{itemize}

\subsection{Non-Linear Filters}

These filters are crucial for specific tasks where linear convolution is inadequate, such as edge-preserving smoothing.
\begin{itemize}[nosep]
    \item \textbf{Median Filter}: Replaces each pixel with the median value of its neighbourhood, highly effective at removing salt-and-pepper noise without blurring edges.
    \item \textbf{Bilateral Filter}: Smooths images while preserving edges by considering both spatial proximity and intensity similarity when weighting neighbouring pixels.
\end{itemize}

\subsection{Colour Transformations}

A wide array of colour adjustments are achieved through point operations and matrix multiplications:
\begin{itemize}[nosep]
    \item \textbf{Sepia}: Applied via a fixed $3\times3$ transformation matrix converting RGB values to a warm, brownish tone.
    \item \textbf{Warm/Cool Adjustments}: Simple additive shifts applied predominantly to the Red and Blue channels.
    \item \textbf{HSV/LAB Manipulations}: Transforming to perceptually uniform colour spaces (like HSV or LAB) allows for intuitive adjustments of hue, saturation, and lightness without creating unnatural colour artifacts.
\end{itemize}

\subsection{Special and Stacked Effects}

More complex visual styles are created by combining basic operations or applying specific algorithms:
\begin{itemize}[nosep]
    \item \textbf{Vignette}: Modulating image intensity with a 2D Gaussian mask centred on the image.
    \item \textbf{Pencil Sketch}: Combining greyscale conversion, inversion, Gaussian blur, and colour dodge blending to simulate hand-drawn line art.
    \item \textbf{Effect Stacking}: The system allows multiple filters to be applied sequentially (e.g., Blur + Warm + Sepia = "Dreamy" effect), demonstrating the composability of fundamental image processing operations.
\end{itemize}

\section{Conclusion}

The filter engine provides a comprehensive suite of image processing tools. By decomposing complex visual styles into fundamental operations like convolution, non-linear filtering, and colour space transformation, the system achieves both flexibility and performance, allowing users to create and stack sophisticated photographic effects.

\end{document}
"""

latex_license = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}

\titlespacing*{\section}{0pt}{1.2ex plus .2ex minus .2ex}{0.8ex plus .2ex}
\titlespacing*{\subsection}{0pt}{0.8ex plus .2ex minus .2ex}{0.4ex plus .2ex}

\pagestyle{fancy}
\fancyhf{}
\rhead{Ilyass El Mesbahi -- Windmakers}
\lhead{License Plate Deblurring}
\rfoot{\thepage}

\title{\textbf{License Plate Deblurring via Wiener Filtering}\\[4pt]
\large Computer Vision Project Report}
\author{Ilyass El Mesbahi \\ \textit{Windmakers}}
\date{\today}

\begin{document}
\maketitle
\thispagestyle{fancy}

\section{Introduction}

This report covers the development of an application designed to restore motion-blurred license plates. Fast-moving vehicles often produce images where the text is illegible due to motion blur. This project implements a frequency-domain deconvolution pipeline using the Wiener filter to estimate and reverse the blur, significantly improving readability.

\section{Methodology}

\subsection{Blur Model and PSF Estimation}

Motion blur is modeled mathematically as a convolution of the sharp image with a Point Spread Function (PSF), represented as a line segment of length $L$ at an angle $\theta$.

Estimating the unknown PSF from the blurred image alone is the most critical step. This is performed in the frequency domain:
\begin{enumerate}[nosep]
    \item \textbf{Angle Estimation}: The 2D Fourier Transform of the image is computed. Motion blur creates distinct parallel fringes (nulls) in the magnitude spectrum perpendicular to the direction of motion. A Radon-like variance analysis on the log-spectrum accurately determines the blur angle $\theta$.
    \item \textbf{Length Estimation}: The length $L$ is estimated using a grid search approach. Candidate PSFs of varying lengths are generated, and a trial deconvolution is performed. The length yielding the highest structural quality metric (SSIM) is selected.
\end{enumerate}

\subsection{Wiener Deconvolution}

Once the PSF is estimated, the Wiener filter is applied in the frequency domain to restore the image. The Wiener filter minimises the mean square error between the estimated and true image, balancing deblurring with noise suppression.
\[ \hat{X}(u,v) = \frac{H^*(u,v)}{|H(u,v)|^2 + K} \cdot Y(u,v) \]
Where $Y$ is the Fourier transform of the blurred image, $H$ is the Optical Transfer Function (OTF) derived from the PSF, and $K$ is a regularisation parameter representing the noise-to-signal ratio.

\subsection{Post-Processing and Fallbacks}

To handle inaccuracies in PSF estimation and mitigate artifacts (like ringing) common in deconvolution:
\begin{itemize}[nosep]
    \item \textbf{Padding}: Symmetric reflection padding is used prior to FFT to reduce boundary artifacts.
    \item \textbf{SSIM-Guided Blending}: The restored image's quality is evaluated using the Structural Similarity Index (SSIM). If the quality is poor (indicating catastrophic failure), the system gracefully degrades to a simple enhancement fallback (CLAHE + unsharp masking).
\end{itemize}

\subsection{Optical Character Recognition (OCR)}

As a final verification step, the restored image is processed by EasyOCR. A dedicated bounding box detector locates the license plate region, and the cropped area is passed to the OCR engine to extract the alphanumeric characters, demonstrating the practical utility of the restoration process.

\section{Conclusion}

The frequency-domain Wiener filtering approach effectively restores legibility to motion-blurred license plates when the blur kernel is accurately estimated. The inclusion of automated PSF estimation, boundary padding, and robust SSIM-guided fallbacks creates a resilient pipeline capable of handling challenging real-world imagery where theoretical models often break down.

\end{document}
"""

latex_full = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.0cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{multicol}

\titlespacing*{\section}{0pt}{1.8ex plus .3ex minus .3ex}{1.0ex plus .2ex}
\titlespacing*{\subsection}{0pt}{1.2ex plus .2ex minus .2ex}{0.6ex plus .2ex}

\pagestyle{fancy}
\fancyhf{}
\rhead{Ilyass El Mesbahi -- Windmakers}
\lhead{Computer Vision Platform}
\rfoot{\thepage}

\title{\textbf{Computer Vision Platform: Synthesis Report}\\[4pt]
\large A Desktop Suite for Image Processing and Analysis}
\author{Ilyass El Mesbahi \\ \textit{Windmakers}}
\date{\today}

\begin{document}
\maketitle
\thispagestyle{fancy}

\section{Introduction}

This report synthesizes the development of a comprehensive desktop computer vision platform. Built using Python, Pygame, and OpenCV, the application features a unique user interface inspired by the Nintendo DSi operating system. It serves as an integrated hub for several distinct image processing modules: Barcode/QR Scanning, Document Digitisation, Image Filtering, and License Plate Deblurring. This project demonstrates the practical application of classical computer vision algorithms in a unified, interactive environment.

\section{System Architecture and User Interface}

The platform's architecture is event-driven and state-based, ensuring a clean separation between the graphical user interface (GUI) rendering and the underlying computer vision logic.

The UI mimics the dual-screen layout of the Nintendo DSi.
\begin{itemize}[nosep]
    \item \textbf{Top Screen}: Displays dynamic content, application titles, and large animated icons.
    \item \textbf{Bottom Screen}: Features an interactive, horizontally scrolling carousel for application selection, driven by smooth interpolation algorithms for fluid movement.
\end{itemize}
This design provides an engaging and intuitive method for navigating between the complex computer vision tools.

\section{Module Synthesis}

\subsection{Barcode and QR Scanner}
This module provides robust decoding capabilities by integrating \texttt{pyzbar} with OpenCV's \texttt{QRCodeDetector}. Its strength lies in a multi-pass preprocessing pipeline (incorporating CLAHE, unsharp masking, and Otsu's binarisation) that systematically enhances degraded images until a successful decode is achieved.

\subsection{Document Scanner}
Designed to automate document digitisation, this tool employs Canny edge detection and morphological dilation to identify object boundaries. By applying polygonal approximation to extract quadrilateral contours, it calculates a perspective transformation matrix to rectify skewed photographs of documents into flat, legible scans.

\subsection{Instagram-Style Filters}
This module is a versatile image processing engine supporting custom spatial convolutions, non-linear smoothing (median, bilateral), and extensive colour space transformations (Sepia, Warm/Cool, LAB adjustments). Its modular architecture allows these fundamental operations to be stacked, enabling the creation of complex, composited visual effects.

\subsection{License Plate Deblurring}
Addressing the challenge of motion blur in vehicular photography, this application uses Fourier analysis to estimate the Point Spread Function (PSF) of the blur. It then applies a Wiener filter in the frequency domain to perform deconvolution. Robustness is ensured via symmetric padding to mitigate ringing artifacts and SSIM-guided fallbacks that prevent catastrophic degradation on difficult images. Finally, an integrated OCR engine demonstrates the practical recovery of illegible text.

\section{Conclusion}

The developed computer vision platform successfully integrates a diverse set of complex image processing techniques into a single, cohesive desktop application. By encapsulating each algorithmic pipeline within a modular, event-driven architecture, the system is both highly functional and easily extensible. The project underscores the power of classical computer vision methods—from spatial filtering and geometric transformations to frequency-domain analysis—in solving practical, real-world visual challenges.

\end{document}
"""

import os
with open("reports/barcode_qr_scanner_report.tex", "w") as f: f.write(latex_barcode)
with open("reports/document_scanner_report.tex", "w") as f: f.write(latex_document)
with open("reports/instagram_filters_report.tex", "w") as f: f.write(latex_filters)
with open("reports/license_plate_deblurring_report.tex", "w") as f: f.write(latex_license)
with open("reports/full_project_report.tex", "w") as f: f.write(latex_full)
