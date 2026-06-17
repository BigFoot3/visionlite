"""Benchmark autonome : mesure les économies réelles de VisionLite.

Exécution :  cd ~/visionlite && venv/bin/python benchmark/run_benchmark.py
"""

import json
import os
import sys
import time

# Permet l'import de generate_samples qu'on soit lancé comme script ou importé.
sys.path.insert(0, os.path.dirname(__file__))

from tabulate import tabulate  # noqa: E402

import generate_samples  # noqa: E402
from visionlite import VisionLite  # noqa: E402

MODELS = ["claude", "gpt-4o", "gemini"]
SAMPLES = ["photo", "text_doc", "diagram", "screenshot", "mixed"]

RESULTS_PATH = os.path.join(os.path.dirname(__file__), "results.json")

# Abréviations des stratégies pour un tableau compact.
_STRAT_SHORT = {
    "strip_exif": "strip_exif",
    "resize_to_tile_limit": "resize",
    "convert_to_grayscale": "gray",
    "crop_whitespace": "crop",
}


def run_single(model, sample, sample_path):
    """Optimise une image et retourne la mesure complète."""
    input_kb = os.path.getsize(sample_path) / 1024
    start = time.perf_counter()
    result = VisionLite(model=model).optimize(sample_path)
    duration_ms = (time.perf_counter() - start) * 1000
    output_kb = os.path.getsize(result["output_path"]) / 1024
    return {
        "model": model,
        "sample": sample,
        "input_kb": round(input_kb, 1),
        "output_kb": round(output_kb, 1),
        "savings_pct": round(result["savings_pct"], 1),
        "strategy_used": result["strategy_used"],
        "duration_ms": round(duration_ms, 1),
    }


def run_all():
    """Génère les échantillons puis mesure toutes les combinaisons."""
    paths = generate_samples.generate_all(verbose=False)
    rows = []
    for model in MODELS:
        for sample in SAMPLES:
            rows.append(run_single(model, sample, paths[sample]))
    return rows


def _short_strategies(strategies):
    return ", ".join(_STRAT_SHORT.get(s, s) for s in strategies)


def build_table(rows):
    """Construit les lignes du tableau ASCII, avec moyenne par modèle."""
    headers = [
        "Model", "Sample", "Input KB", "Output KB",
        "Saving%", "Strategies", "ms",
    ]
    table = []
    for model in MODELS:
        model_rows = [r for r in rows if r["model"] == model]
        for r in model_rows:
            table.append([
                r["model"], r["sample"], f"{r['input_kb']:.0f}",
                f"{r['output_kb']:.0f}", f"{r['savings_pct']:.1f}%",
                _short_strategies(r["strategy_used"]), f"{r['duration_ms']:.0f}",
            ])
        avg = sum(r["savings_pct"] for r in model_rows) / len(model_rows)
        table.append([
            model, "MOYENNE", "—", "—", f"{avg:.1f}%", "—", "—",
        ])
    return headers, table


def main():
    rows = run_all()

    with open(RESULTS_PATH, "w") as f:
        json.dump(rows, f, indent=2)

    headers, table = build_table(rows)
    print(tabulate(table, headers=headers, tablefmt="fancy_grid"))

    global_avg = sum(r["savings_pct"] for r in rows) / len(rows)
    print(f"\n✅ PHASE 3 COMPLETE — saving % moyen global : {global_avg:.1f}%")
    return rows


if __name__ == "__main__":
    main()
