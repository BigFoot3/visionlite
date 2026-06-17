"""Tests des fonctions de transformation."""

import io

import numpy as np
import piexif
from PIL import Image

from visionlite.models import MODEL_TILE_LIMITS
from visionlite.detector import detect_content_type
from visionlite.strategies import (
    convert_to_grayscale,
    crop_whitespace,
    resize_to_tile_limit,
    strip_exif,
)

CLAUDE_CFG = MODEL_TILE_LIMITS["claude"]


def _jpeg_with_exif():
    img = Image.new("RGB", (200, 150), (120, 60, 30))
    buf = io.BytesIO()
    exif = {"0th": {piexif.ImageIFD.Make: b"TestCam"}}
    img.save(buf, format="JPEG", exif=piexif.dump(exif))
    buf.seek(0)
    return Image.open(buf)


def test_strip_exif_removes_metadata():
    img = _jpeg_with_exif()
    assert "exif" in img.info
    clean = strip_exif(img)
    assert "exif" not in clean.info


def test_strip_exif_preserves_dimensions():
    img = _jpeg_with_exif()
    clean = strip_exif(img)
    assert clean.size == img.size


def test_resize_large_image():
    img = Image.new("RGB", (3000, 2000))
    out = resize_to_tile_limit(img, CLAUDE_CFG)
    assert max(out.size) == CLAUDE_CFG["optimal_long_edge"]


def test_resize_small_image_unchanged():
    img = Image.new("RGB", (400, 300))
    out = resize_to_tile_limit(img, CLAUDE_CFG)
    assert out.size == (400, 300)


def test_resize_preserves_aspect_ratio():
    img = Image.new("RGB", (3000, 2000))
    out = resize_to_tile_limit(img, CLAUDE_CFG)
    assert abs(out.size[0] / out.size[1] - 3000 / 2000) < 0.01


def test_crop_removes_white_borders():
    img = Image.new("RGB", (500, 500), (255, 255, 255))
    for y in range(200, 300):
        for x in range(200, 300):
            img.putpixel((x, y), (0, 0, 0))
    out = crop_whitespace(img)
    assert 115 <= out.size[0] <= 125
    assert 115 <= out.size[1] <= 125


def test_crop_no_change_on_dense_image():
    img = Image.new("RGB", (300, 300), (0, 0, 0))
    out = crop_whitespace(img)
    assert out.size == (300, 300)


def test_grayscale_output_mode():
    img = Image.new("RGB", (50, 50), (200, 100, 50))
    out = convert_to_grayscale(img)
    assert out.mode == "RGB"


def test_grayscale_reduces_color_variance():
    img = Image.new("RGB", (50, 50), (200, 100, 50))
    for x in range(50):
        img.putpixel((x, 0), (x * 5 % 256, 255 - x, x))
    out = convert_to_grayscale(img)
    arr = np.array(out)
    assert np.array_equal(arr[:, :, 0], arr[:, :, 1])
    assert np.array_equal(arr[:, :, 1], arr[:, :, 2])


def test_detect_photo(tmp_path):
    rng = np.random.default_rng(0)
    arr = rng.integers(0, 256, (300, 300, 3), dtype=np.uint8)
    p = tmp_path / "photo.png"
    Image.fromarray(arr, "RGB").save(p)
    assert detect_content_type(str(p)) == "photo"


def test_detect_diagram(tmp_path):
    from PIL import ImageDraw

    img = Image.new("RGB", (600, 600), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for i in range(4):
        x = 60 + i * 120
        d.rectangle([x, 100, x + 80, 400], outline=(0, 0, 0), width=3)
    p = tmp_path / "diagram.png"
    img.save(p)
    assert detect_content_type(str(p)) == "diagram"
