"""Fonctions de transformation d'image (stubs — phase 1)."""

import cv2
import numpy as np
from PIL import Image


def resize_to_tile_limit(img: Image.Image, model_config: dict) -> Image.Image:
    """Ramène le long côté à optimal_long_edge sans jamais agrandir."""
    target = model_config["optimal_long_edge"]
    if max(img.size) <= target:
        return img
    resized = img.copy()
    resized.thumbnail((target, target), Image.LANCZOS)
    return resized


def convert_to_grayscale(img: Image.Image) -> Image.Image:
    """Niveaux de gris reconvertis en RGB (compatibilité JPEG)."""
    return img.convert("L").convert("RGB")


def strip_exif(img: Image.Image) -> Image.Image:
    """Recrée une image propre sans aucune métadonnée (EXIF inclus)."""
    clean = Image.frombytes(img.mode, img.size, img.tobytes())
    clean.format = img.format
    return clean


def crop_whitespace(img: Image.Image) -> Image.Image:
    """Rogne les marges blanches autour du contenu (padding 10px)."""
    arr = cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

    nonzero = cv2.findNonZero(mask)
    if nonzero is None:
        return img

    h, w = gray.shape
    # Image déjà dense (>95% non-blanc) : pas de marge à rogner.
    if cv2.countNonZero(mask) / (h * w) > 0.95:
        return img

    x, y, bw, bh = cv2.boundingRect(nonzero)
    pad = 10
    left = max(x - pad, 0)
    top = max(y - pad, 0)
    right = min(x + bw + pad, w)
    bottom = min(y + bh + pad, h)
    return img.crop((left, top, right, bottom))
