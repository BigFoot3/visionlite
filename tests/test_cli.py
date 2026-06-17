"""Tests de la CLI via subprocess (comme un vrai utilisateur)."""

import os
import subprocess

import numpy as np
from PIL import Image

VISIONLITE = os.path.join(
    os.path.dirname(__file__), "..", "venv", "bin", "visionlite"
)
VISIONLITE = os.path.abspath(VISIONLITE)


def _make_image(path, size=(2000, 2000)):
    rng = np.random.default_rng(3)
    arr = rng.integers(0, 256, (size[1], size[0], 3), dtype=np.uint8)
    Image.fromarray(arr, "RGB").save(path, format="JPEG", quality=95)


def test_cli_basic(tmp_path):
    img = tmp_path / "input.jpg"
    _make_image(str(img))
    r = subprocess.run(
        [VISIONLITE, str(img), "--model", "claude"],
        capture_output=True, text=True,
    )
    assert r.returncode == 0
    assert "saving" in r.stdout


def test_cli_dry_run(tmp_path):
    img = tmp_path / "input.jpg"
    _make_image(str(img))
    out_dir = tmp_path / "out"
    r = subprocess.run(
        [VISIONLITE, str(img), "--dry-run", "--output-dir", str(out_dir)],
        capture_output=True, text=True,
    )
    assert r.returncode == 0
    expected = out_dir / "input_optimized.jpg"
    assert not expected.exists()


def test_cli_invalid_file():
    r = subprocess.run(
        [VISIONLITE, "/tmp/nonexistent_visionlite.jpg"],
        capture_output=True, text=True,
    )
    assert r.returncode == 1


def test_cli_quiet(tmp_path):
    img = tmp_path / "input.jpg"
    _make_image(str(img))
    out_dir = tmp_path / "out"
    r = subprocess.run(
        [VISIONLITE, str(img), "--quiet", "--output-dir", str(out_dir)],
        capture_output=True, text=True,
    )
    assert r.returncode == 0
    line = r.stdout.strip()
    assert "\n" not in line
    assert "║" not in line
    assert os.path.isfile(line)
