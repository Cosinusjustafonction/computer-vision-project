import cv2 
import numpy as np 
from pathlib import Path
from imutils.perspective import four_point_transform

WIDTH,HEIGHT = 800,600
MAX_PREVIEW_WIDTH, MAX_PREVIEW_HEIGHT = 1000, 700


def load_input_image(filename: str = "document.jpg"):
    base_dir = Path(__file__).resolve().parent.parent
    candidate_paths = [
        base_dir / filename,
        base_dir / "sample_images" / filename,
        base_dir / "sample_images" / "annie-spratt-mucCaCLFowY-unsplash.jpg",
    ]

    for path in candidate_paths:
        if path.exists() and path.is_file():
            image = cv2.imread(str(path))
            if image is not None:
                return image, path

    existing_candidates = [str(path) for path in candidate_paths if path.exists()]
    raise FileNotFoundError(
        "Could not load an input image. Checked paths: "
        f"{', '.join(str(path) for path in candidate_paths)}. "
        "If one of these files exists but still fails to load, it may be corrupted or unsupported. "
        f"Existing candidates: {existing_candidates or 'none'}"
    )

def scan8detection(image) : 
    if image is None or image.size == 0:
        raise ValueError("Input image is empty. Verify the file path and image integrity.")

    document_contour = np.array([[0,0],[WIDTH,0],[WIDTH,HEIGHT],[0,HEIGHT]])
    gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray,(5,5),0)
    _,thresh = cv2.threshold(blur,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(thresh,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours,key=cv2.contourArea,reverse=True)
    max_area = 0
    for contour in contours : 
        area = cv2.contourArea(contour)
        if area > 1000 : 
            peri = cv2.arcLength(contour,True)
            approx = cv2.approxPolyDP(contour,0.02*peri,True)
            if len(approx) == 4 : 
                document_contour = approx
                break
    cv2.drawContours(image,[document_contour],-1,(0,255,0),2)
    warped = four_point_transform(image, document_contour.reshape(4, 2))
    return warped


def resize_for_preview(image, max_width=MAX_PREVIEW_WIDTH, max_height=MAX_PREVIEW_HEIGHT):
    height, width = image.shape[:2]
    scale = min(max_width / width, max_height / height, 1.0)
    if scale < 1.0:
        new_size = (int(width * scale), int(height * scale))
        return cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)
    return image

def main():
    picture, picture_path = load_input_image("document.jpg")
    print(f"Loaded image: {picture_path}")
    scanned = scan8detection(picture)
    preview = resize_for_preview(scanned)
    cv2.imshow("Scanned Document", preview)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()