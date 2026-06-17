"""CLI visionlite — optimise une image avant envoi à une API vision.

Usage : visionlite image.jpg --model claude [--dry-run] [--quiet]
"""

import argparse
import os
import sys

from .optimizer import VisionLite

_LABEL_W = 11  # largeur de la colonne label dans le rapport


def _wrap_strategies(strategies, max_value_w=28):
    """Découpe la liste de stratégies en lignes tenant dans max_value_w."""
    lines, current = [], ""
    for i, s in enumerate(strategies):
        piece = s if i == len(strategies) - 1 else s + ","
        candidate = f"{current} {piece}".strip() if current else piece
        if current and len(candidate) > max_value_w:
            lines.append(current)
            current = piece
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _render_report(model, input_path, output_path, savings_pct, strategies):
    """Construit la box ASCII du rapport."""
    rows = [
        ("model", model),
        ("input", os.path.basename(input_path)),
        ("output", output_path if output_path else "(dry-run — not saved)"),
        ("saving", f"{savings_pct:.1f}%"),
    ]
    strat_lines = _wrap_strategies(strategies)

    body = [f"{label:<{_LABEL_W}}: {value}" for label, value in rows]
    body.append(f"{'strategies':<{_LABEL_W}}: {strat_lines[0]}")
    for cont in strat_lines[1:]:
        body.append(f"{'':<{_LABEL_W}}  {cont}")

    title = "visionlite report"
    width = max(len(title), max(len(line) for line in body))

    out = []
    out.append("╔" + "═" * (width + 2) + "╗")
    out.append("║ " + title.center(width) + " ║")
    out.append("╠" + "═" * (width + 2) + "╣")
    for line in body:
        out.append("║ " + line.ljust(width) + " ║")
    out.append("╚" + "═" * (width + 2) + "╝")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="visionlite",
        description="Réduit le coût des API vision en optimisant l'image avant envoi.",
    )
    parser.add_argument("image", help="chemin vers l'image à optimiser")
    parser.add_argument(
        "--model", default="claude",
        choices=["claude", "gpt-4o", "gemini"],
        help="modèle cible (défaut: claude)",
    )
    parser.add_argument(
        "--output-dir", default=None,
        help="répertoire de sortie (défaut: /tmp/visionlite_output/)",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="analyse et affiche les économies sans rien sauvegarder",
    )
    parser.add_argument(
        "--quiet", action="store_true",
        help="affiche uniquement le chemin de sortie",
    )
    args = parser.parse_args(argv)

    if not os.path.isfile(args.image):
        print(f"error: file not found: {args.image}", file=sys.stderr)
        sys.exit(1)

    output_dir = args.output_dir
    if output_dir and not args.dry_run:
        os.makedirs(output_dir, exist_ok=True)

    result = VisionLite(model=args.model).optimize(
        args.image, output_dir=output_dir, dry_run=args.dry_run
    )

    if args.quiet:
        print(result["output_path"] or "")
        return

    print(_render_report(
        args.model, args.image, result["output_path"],
        result["savings_pct"], result["strategy_used"],
    ))


if __name__ == "__main__":
    main()
