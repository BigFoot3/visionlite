"""Smoke tests du benchmark (import du dossier benchmark/ via sys.path)."""

import os
import sys

BENCH_DIR = os.path.join(os.path.dirname(__file__), "..", "benchmark")
sys.path.insert(0, os.path.abspath(BENCH_DIR))

import generate_samples  # noqa: E402
import run_benchmark  # noqa: E402

EXPECTED_KEYS = {
    "model", "sample", "input_kb", "output_kb",
    "savings_pct", "strategy_used", "duration_ms",
}


def test_generate_samples_creates_files():
    paths = generate_samples.generate_all(verbose=False)
    assert set(paths) == {"photo", "text_doc", "diagram", "screenshot", "mixed"}
    for path in paths.values():
        assert os.path.exists(path)


def test_benchmark_results_have_expected_keys():
    paths = generate_samples.generate_all(verbose=False)
    result = run_benchmark.run_single("claude", "photo", paths["photo"])
    assert set(result) == EXPECTED_KEYS


def test_savings_positive_for_large_images():
    paths = generate_samples.generate_all(verbose=False)
    result = run_benchmark.run_single("claude", "photo", paths["photo"])
    assert result["savings_pct"] > 0
