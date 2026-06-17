"""Classe principale VisionLite."""

import io
import os

from PIL import Image

from .detector import detect_content_type
from .models import MODEL_TILE_LIMITS
from .strategies import (
    convert_to_grayscale,
    crop_whitespace,
    resize_to_tile_limit,
    strip_exif,
)

OUTPUT_DIR = "/tmp/visionlite_output"


class VisionLite:
    def __init__(self, model: str = "claude"):
        self.model = model
        self.model_config = MODEL_TILE_LIMITS[model]

    def optimize(
        self,
        image_path: str,
        output_dir: str = None,
        dry_run: bool = False,
    ) -> dict:
        content_type = detect_content_type(image_path)
        img = Image.open(image_path)
        fmt = img.format

        strategy_used = []
        img = strip_exif(img)
        strategy_used.append("strip_exif")
        img = resize_to_tile_limit(img, self.model_config)
        strategy_used.append("resize_to_tile_limit")

        if content_type in ("text", "diagram"):
            img = convert_to_grayscale(img)
            strategy_used.append("convert_to_grayscale")
        if content_type == "text":
            img = crop_whitespace(img)
            strategy_used.append("crop_whitespace")

        out_dir = output_dir or OUTPUT_DIR
        base, ext = os.path.splitext(os.path.basename(image_path))
        output_path = os.path.join(out_dir, f"{base}_optimized{ext}")
        input_size = os.path.getsize(image_path)

        if dry_run:
            # Mesure en mémoire — aucun fichier écrit sur disque.
            buf = io.BytesIO()
            img.save(buf, format=fmt)
            output_size = buf.tell()
            output_path = None
        else:
            os.makedirs(out_dir, exist_ok=True)
            img.save(output_path, format=fmt)
            output_size = os.path.getsize(output_path)

        savings_pct = (1 - output_size / input_size) * 100

        return {
            "output_path": output_path,
            "savings_pct": savings_pct,
            "strategy_used": strategy_used,
        }
