"""Détection du type de contenu d'une image (heuristiques OpenCV, zéro IA)."""

import cv2


def detect_content_type(image_path: str) -> str:
    """Classifie en "photo" | "text" | "diagram" via contours + lignes droites."""
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)

    # Densité de bords élevée = texture pleine (photo/bruit), pas un document.
    if edges.mean() / 255 > 0.2:
        return "photo"

    contours, _ = cv2.findContours(
        edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    n_contours = len(contours)
    avg_area = (
        sum(cv2.contourArea(c) for c in contours) / n_contours
        if n_contours
        else 0
    )

    lines = cv2.HoughLinesP(
        edges, 1, 3.14159 / 180, threshold=50, minLineLength=40, maxLineGap=10
    )
    n_lines = 0 if lines is None else len(lines)

    if n_contours > 200 and avg_area < 500:
        return "text"
    if n_lines > 20 and n_contours < 200:
        return "diagram"
    return "photo"
