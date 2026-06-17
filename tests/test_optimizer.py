"""Tests du pipeline VisionLite.optimize."""

import numpy as np
from PIL import Image

from visionlite import VisionLite
from visionlite.models import MODEL_TILE_LIMITS


def test_init_default_model():
    vl = VisionLite()
    assert vl.model == "claude"


def test_init_known_models():
    for model in MODEL_TILE_LIMITS:
        assert VisionLite(model).model_config is MODEL_TILE_LIMITS[model]


def test_optimize_returns_expected_keys(tmp_path):
    img = Image.new("RGB", (800, 600), (100, 150, 200))
    p = tmp_path / "in.jpg"
    img.save(p, format="JPEG")
    result = VisionLite().optimize(str(p))
    assert set(result) == {"output_path", "savings_pct", "strategy_used"}


def test_optimize_output_smaller(tmp_path):
    rng = np.random.default_rng(1)
    arr = rng.integers(0, 256, (2000, 2000, 3), dtype=np.uint8)
    p = tmp_path / "big.jpg"
    Image.fromarray(arr, "RGB").save(p, format="JPEG", quality=95)
    result = VisionLite().optimize(str(p))
    assert result["savings_pct"] > 0
