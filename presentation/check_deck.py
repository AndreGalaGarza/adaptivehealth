"""Automated deck checks: course limits, numerical cross-check against CSV, file integrity."""

import csv
import re
import sys
from pathlib import Path

import fitz
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts" / "core-design-v1-20261202"
HERE = ROOT / "presentation"


def main() -> int:
    problems = []
    deck = Presentation(HERE / "AdaptiveHealth_slides.pptx")
    slides = list(deck.slides)
    body = len(slides) - 2  # excluding title and thank-you pages
    shapes = [s for slide in slides for s in slide.shapes]
    tables = [s for s in shapes if s.has_table]
    pictures = [s for s in shapes if s.shape_type == 13]
    diagrams = 1  # the native-shape pipeline diagram on body slide 5
    if body > 10:
        problems.append(f"{body} body slides > 10")
    if len(tables) + len(pictures) + diagrams > 6:
        problems.append("more than six figures and tables")

    with (ART / "summaries.csv").open(newline="") as handle:
        cells = {(r["n_eval"], r["policy"], r["estimator"]): r for r in csv.DictReader(handle)}
    names = {"Never send": "never", "Always send": "always", "Send if available": "available"}
    labels = {"IPW": "ipw", "DR, full OLS": "dr_full", "DR, reduced OLS": "dr_reduced"}
    checked = 0
    for shape in tables:
        rows = [[c.text for c in row.cells] for row in shape.table.rows]
        if rows[0][-1].startswith("Bias"):
            for row in rows[1:]:
                key = (names[row[0]], labels[row[1]])
                want = [f"{float(cells[(n, *key)]['rmse']):.3f}" for n in ("500", "1000", "2000")]
                want.append(f"{float(cells[('2000', *key)]['bias']):+.3f}")
                checked += 4
                if row[2:] != want:
                    problems.append(f"table mismatch {key}: {row[2:]} vs {want}")
        else:
            for row in rows[1:]:
                checked += 1
                if float(row[2]) != float(cells[("500", names[row[0]], "ipw")]["true_value"]):
                    problems.append(f"truth mismatch {row}")
    if checked != 39:
        problems.append(f"checked {checked} table values, expected 39")

    text = " ".join(s.text_frame.text for s in shapes if s.has_text_frame)
    ratios = [float(cells[(n, p, "ipw")]["rmse"]) / float(cells[(n, p, e)]["rmse"]) for n in ("500", "1000", "2000")
              for p in names.values() for e in ("dr_full", "dr_reduced")]
    worst = max(abs(float(r["bias"]) / float(r["mcse_bias"])) for r in cells.values())
    for needle in (f"{min(ratios):.2f} to {max(ratios):.2f}", f"MCSE: {worst:.2f}", "no policy is learned",
                   "AI-use disclosure"):
        if needle not in text:
            problems.append(f"missing text {needle!r}")
    if re.search(r"\badaptive policy\b|\blearns a\b|95% CI", text, re.I):
        problems.append("claim the project must not make")

    for figure in ("rmse_by_n.png", "bias_with_mcse.png"):
        blob = (ART / "figures" / figure).read_bytes()
        if not any(p.image.blob == blob for p in pictures):
            problems.append(f"embedded {figure} differs from the verified artifact")

    pdf = fitz.open(HERE / "AdaptiveHealth_slides.pdf")
    if pdf.page_count != len(slides):
        problems.append(f"pdf pages {pdf.page_count} != slides {len(slides)}")
    print(f"body_slides={body} tables={len(tables)} figures={len(pictures) + diagrams} "
          f"table_values_checked={checked} pdf_pages={pdf.page_count}")
    print("PASS" if not problems else "FAIL:\n" + "\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
