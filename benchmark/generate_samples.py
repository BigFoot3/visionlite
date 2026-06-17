"""Génération d'images de test synthétiques (PIL/numpy purs, zéro IA)."""

import os

import numpy as np
from PIL import Image, ImageDraw

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "samples")

# Chemins canoniques des 5 échantillons.
SAMPLE_PATHS = {
    "photo": os.path.join(SAMPLES_DIR, "photo.jpg"),
    "text_doc": os.path.join(SAMPLES_DIR, "text_doc.jpg"),
    "diagram": os.path.join(SAMPLES_DIR, "diagram.jpg"),
    "screenshot": os.path.join(SAMPLES_DIR, "screenshot.jpg"),
    "mixed": os.path.join(SAMPLES_DIR, "mixed.jpg"),
}


def _save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, format="JPEG", quality=95)


def make_photo(path):
    rng = np.random.default_rng(42)
    arr = rng.integers(0, 256, (2000, 3000, 3), dtype=np.uint8)
    _save(Image.fromarray(arr, "RGB"), path)


def make_text_doc(path):
    img = Image.new("RGB", (2480, 3508), (255, 255, 255))
    d = ImageDraw.Draw(img)
    margin = 200
    y = margin
    while y < 3508 - margin:
        d.rectangle([margin, y, 2480 - margin, y + 8], fill=(0, 0, 0))
        y += 24
    _save(img, path)


def make_diagram(path):
    img = Image.new("RGB", (1920, 1080), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for i in range(12):
        x = 100 + (i % 4) * 450
        y = 100 + (i // 4) * 320
        d.rectangle([x, y, x + 300, y + 200], outline=(0, 0, 0), width=4)
    for i in range(6):
        y = 90 + i * 160
        d.line([80, y, 1840, y], fill=(0, 0, 0), width=3)
    _save(img, path)


def make_screenshot(path):
    img = Image.new("RGB", (2560, 1440), (245, 245, 245))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 2560, 120], fill=(60, 60, 70))           # barre de titre
    d.rectangle([0, 120, 360, 1440], fill=(220, 220, 225))      # sidebar grise
    colors = [(70, 130, 180), (200, 90, 90), (90, 180, 120), (210, 180, 70)]
    for i, c in enumerate(colors):
        x = 420 + (i % 2) * 1000
        y = 200 + (i // 2) * 560
        d.rectangle([x, y, x + 900, y + 480], fill=c)
    _save(img, path)


def make_mixed(path):
    img = Image.new("RGB", (1200, 900), (255, 255, 255))
    rng = np.random.default_rng(7)
    noise = rng.integers(0, 256, (900, 600, 3), dtype=np.uint8)
    img.paste(Image.fromarray(noise, "RGB"), (0, 0))            # moitié gauche : bruit
    d = ImageDraw.Draw(img)
    for i in range(15):                                         # moitié droite : lignes
        y = 40 + i * 56
        d.line([620, y, 1160, y], fill=(0, 0, 0), width=4)
    _save(img, path)


GENERATORS = {
    "photo": make_photo,
    "text_doc": make_text_doc,
    "diagram": make_diagram,
    "screenshot": make_screenshot,
    "mixed": make_mixed,
}


def generate_all(verbose=True):
    """Génère les 5 échantillons et retourne {nom: chemin}."""
    for name, fn in GENERATORS.items():
        path = SAMPLE_PATHS[name]
        fn(path)
        if verbose:
            size_kb = os.path.getsize(path) / 1024
            print(f"✅ {name}  ({size_kb:.0f} KB)")
    return dict(SAMPLE_PATHS)


if __name__ == "__main__":
    generate_all()
