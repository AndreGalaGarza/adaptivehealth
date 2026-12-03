"""Build the editable presentation from the frozen core results (T26 support).

``python presentation/build_deck.py`` writes ``presentation/AdaptiveHealth_slides.pptx``.
Every result number is read or computed from ``artifacts/<run>/summaries.csv`` and
``independent-check-v1.json``; figures are the verified PNGs. Needs
``presentation/requirements.txt`` (kept apart from the scientific environment).
"""

import csv
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts" / "core-design-v1-20261202"
OUT = ROOT / "presentation" / "AdaptiveHealth_slides.pptx"

INK, MUTED = RGBColor(0x19, 0x19, 0x19), RGBColor(0x66, 0x66, 0x66)
BLUE, ORANGE, AQUA = RGBColor(0x25, 0x7D, 0xE0), RGBColor(0xF4, 0x72, 0x30), RGBColor(0x00, 0xB8, 0x94)
NAVY, TINT, WHITE = RGBColor(0x12, 0x2B, 0x4A), RGBColor(0xEE, 0xF3, 0xFA), RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"
POLICIES = ("never", "always", "available")
NAMES = {"never": "Never send", "always": "Always send", "available": "Send if available"}
ESTIMATORS = ("ipw", "dr_full", "dr_reduced")
LABELS = {"ipw": "IPW", "dr_full": "DR, full OLS", "dr_reduced": "DR, reduced OLS"}
SIZES = (500, 1000, 2000)


def load():
    with (ART / "summaries.csv").open(newline="") as handle:
        cells = {(int(r["n_eval"]), r["policy"], r["estimator"]): {k: float(r[k]) for k in
                 ("true_value", "bias", "mcse_bias", "empirical_sd", "rmse")} for r in csv.DictReader(handle)}
    assert len(cells) == 27
    check = json.loads((ART / "independent-check-v1.json").read_text())
    assert check["status"] == "pass"
    return cells, check


def headline(cells):
    ratios = [cells[n, p, "ipw"]["rmse"] / cells[n, p, e]["rmse"]
              for n in SIZES for p in POLICIES for e in ("dr_full", "dr_reduced")]
    excess = [100 * (cells[n, p, "dr_reduced"]["rmse"] / cells[n, p, "dr_full"]["rmse"] - 1)
              for n in SIZES for p in POLICIES]
    shrink = [cells[2000, p, e]["rmse"] / cells[500, p, e]["rmse"] for p in POLICIES for e in ESTIMATORS]
    worst = max(cells, key=lambda k: abs(cells[k]["bias"] / cells[k]["mcse_bias"]))
    assert all(cells[500, p, e]["rmse"] < cells[2000, p, "ipw"]["rmse"]
               for p in POLICIES for e in ("dr_full", "dr_reduced"))
    return {
        "ratio": (min(ratios), max(ratios)), "excess": (min(excess), max(excess)),
        "shrink": (min(shrink), max(shrink)), "worst_key": worst,
        "worst_bias": cells[worst]["bias"],
        "worst_z": abs(cells[worst]["bias"] / cells[worst]["mcse_bias"]),
        "bias_share": 100 * max(c["bias"] ** 2 / c["rmse"] ** 2 for c in cells.values()),
        "rmse": (min(c["rmse"] for c in cells.values()), max(c["rmse"] for c in cells.values())),
    }


def text(slide, x, y, w, h, paragraphs, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT,
         bullets=False, anchor=MSO_ANCHOR.TOP, space=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(0.05)
    for i, item in enumerate([paragraphs] if isinstance(paragraphs, str) else paragraphs):
        level = 0
        if isinstance(item, tuple):
            item, level = item
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        run = p.add_run()
        run.text = item
        run.font.name, run.font.bold = FONT, bold
        run.font.size = Pt(size - 3 * level)
        run.font.color.rgb = MUTED if level else color
        if bullets:
            props = p._p.get_or_add_pPr()
            indent = Inches(0.28)
            props.set("marL", str(Emu(indent * (level + 1))))
            props.set("indent", str(-indent))
            mark = props.makeelement(qn("a:buChar"), {"char": "•" if level == 0 else "–"})
            props.append(mark)
    return box


def rect(slide, x, y, w, h, fill, lines=(), size=16, color=INK, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.5)
    frame = s.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.margin_left = frame.margin_right = Inches(0.1)
    for i, item in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = item
        run.font.name, run.font.size, run.font.bold = FONT, Pt(size if i == 0 else size - 2), i == 0
        run.font.color.rgb = color
    return s


def arrow(slide, x1, y1, x2, y2):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = MUTED
    c.line.width = Pt(2)
    end = c.line._get_or_add_ln()
    end.append(end.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))


def table(slide, x, y, widths, rows, size=16, row_height=0.42):
    shape = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)),
                                   Inches(row_height * len(rows)))
    grid = shape.table
    for j, w in enumerate(widths):
        grid.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        grid.rows[i].height = Inches(row_height)
        for j, value in enumerate(row):
            cell = grid.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            frame = cell.text_frame
            frame.word_wrap = True
            p = frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j < 2 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = value
            run.font.name, run.font.size, run.font.bold = FONT, Pt(size), i == 0
            run.font.color.rgb = WHITE if i == 0 else INK
    return shape


def page(deck, title, number, notes):
    slide = deck.slides.add_slide(deck.slide_layouts[5])  # "Title Only"
    holder = slide.shapes.title
    holder.left, holder.top, holder.width, holder.height = Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.9)
    holder.text_frame.word_wrap = True
    holder.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    holder.text = title
    p = holder.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.runs[0].font.name, p.runs[0].font.size, p.runs[0].font.bold = FONT, Pt(28), True
    p.runs[0].font.color.rgb = NAVY
    rect(slide, 0.6, 1.22, 1.3, 0.06, BLUE, shape=MSO_SHAPE.RECTANGLE)
    if number:
        text(slide, 12.2, 7.02, 0.8, 0.35, str(number), size=12, color=MUTED, align=PP_ALIGN.RIGHT)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def build():
    cells, check = load()
    h = headline(cells)
    recompute = check["independent_recomputation"]["max_relative_estimate_difference"]
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)

    # Title
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    rect(slide, 0, 0, 13.333, 7.5, NAVY, shape=MSO_SHAPE.RECTANGLE)
    text(slide, 0.9, 1.7, 11.5, 1.0, "AdaptiveHealth", size=48, color=WHITE, bold=True)
    text(slide, 0.9, 2.85, 11.5, 1.4,
         "How accurately can we evaluate fixed activity-reminder policies from randomized logs? "
         "IPW versus doubly robust estimation in a synthetic study", size=24, color=WHITE)
    text(slide, 0.9, 5.2, 11.5, 0.9, ["Andre Gala-Garza", "BIOSTAT 830 final project · Fall 2026"],
         size=18, color=WHITE)
    slide.notes_slide.notes_text_frame.text = "0:00–0:25. Name, project, one-sentence question."

    # 1 Motivation
    slide = page(deck, "Can we judge a reminder policy without deploying it?", 1,
                 "0:25–1:35. Motivate with phone activity reminders. Off-policy evaluation. Stress: policies are "
                 "fixed in advance; nothing is learned or optimized here.")
    text(slide, 0.6, 1.65, 7.4, 4.9, [
        "Mobile-health apps must decide, moment by moment, whether to send an activity reminder",
        "Randomized logs record the context, whether a reminder was sent, and the activity that followed",
        "Off-policy evaluation: estimate the average outcome another rule would have produced, using only those logs",
        "Question: how do inverse-probability weighting (IPW) and doubly robust (DR) estimators compare in bias, "
        "variability and RMSE as sample size grows?",
    ], size=21, bullets=True, space=16)
    rect(slide, 8.5, 1.75, 4.2, 1.45, TINT, ["Scope", "Three policies fixed in advance; no policy is learned"], size=19)
    rect(slide, 8.5, 3.4, 4.2, 1.45, TINT, ["Data", "Fully synthetic, so every true policy value is known"], size=19)
    rect(slide, 8.5, 5.05, 4.2, 1.45, TINT, ["Unit", "Independent one-step decisions, not patient histories"], size=19)

    # 2 DGP
    slide = page(deck, "Synthetic data: independent one-step decisions", 2,
                 "1:35–2:50. Define contexts and action. Effect of a reminder depends on availability and time. "
                 "Scaled beta keeps minutes inside 0–60 with the stated mean.")
    text(slide, 0.6, 1.6, 5.9, 3.3, [
        "Context C, drawn independently:",
        ("C1: recent activity, Uniform(0, 60) minutes", 1),
        ("C2: exercise opportunity available, Bernoulli(0.5)", 1),
        ("C3: evening (vs morning), Bernoulli(0.5)", 1),
        "Action A: 1 = send reminder, 0 = do not",
        "Reward R: activity minutes in the next hour",
    ], size=21, bullets=True)
    rect(slide, 6.9, 1.65, 5.85, 1.75, TINT, [
        "Mean reward", "μ(C, A) = 10 + 0.1·C1 + 4·C2 + 2·C3", "+ A·(−2 + 8·C2 + 2·C3)"], size=19)
    rect(slide, 6.9, 3.6, 5.85, 1.75, TINT, [
        "Bounded outcome", "R = 60 × Beta(20μ/60, 20(1 − μ/60))", "E[R] = μ,  Var(R) = μ(60 − μ)/21"], size=19)
    text(slide, 0.6, 5.65, 12.1, 1.1,
         "A reminder changes mean activity by −2 (unavailable, morning), 0 (unavailable, evening), "
         "+6 (available, morning) or +8 (available, evening) minutes.", size=20)

    # 3 Logging and policies (Table 1)
    slide = page(deck, "Randomized logging and three fixed target policies", 3,
                 "2:50–3:50. Propensity is known by design: 0.5 for either action, so positivity holds. "
                 "Truth is exact: average four (C2, C3) cells with E[C1] = 30.")
    text(slide, 0.6, 1.6, 12.1, 1.5, [
        "Logging mechanism: P(A = 1 | C) = 0.5 for every context, independently for each decision",
        "The propensity of the observed action, e(A | C) = 0.5, is known by design; both actions always have support",
    ], size=21, bullets=True)
    table(slide, 1.15, 3.35, [3.0, 5.4, 2.6], [
        ["Target policy", "Rule", "True value (min)"],
        [NAMES["never"], "π(C) = 0", f"{cells[500, 'never', 'ipw']['true_value']:g}"],
        [NAMES["always"], "π(C) = 1", f"{cells[500, 'always', 'ipw']['true_value']:g}"],
        [NAMES["available"], "π(C) = C2", f"{cells[500, 'available', 'ipw']['true_value']:g}"],
    ], size=20, row_height=0.55)
    text(slide, 0.6, 5.9, 12.1, 0.9,
         "True values are exact population means, obtained by averaging over the four (C2, C3) cells with "
         "E[C1] = 30; they are never simulated.", size=19, color=MUTED)

    # 4 Estimators
    slide = page(deck, "Estimators: weighting alone, or weighting plus an outcome model", 4,
                 "3:50–5:20. IPW keeps only rows whose logged action matches the policy, weight 2. DR adds a model "
                 "prediction and weights only the residual. Reduced model is deliberately misspecified. With known "
                 "propensities and an independently fitted model, DR stays unbiased even then.")
    rect(slide, 0.6, 1.6, 12.15, 0.95, TINT, ["IPW:   V̂(π) = (1/n) Σ  1{Aᵢ = π(Cᵢ)} / e(Aᵢ|Cᵢ) · Rᵢ"], size=22)
    rect(slide, 0.6, 2.75, 12.15, 0.95, TINT, [
        "DR:   V̂(π) = (1/n) Σ [ m̂(Cᵢ, π(Cᵢ)) + 1{Aᵢ = π(Cᵢ)} / e(Aᵢ|Cᵢ) · (Rᵢ − m̂(Cᵢ, Aᵢ)) ]"], size=22)
    text(slide, 0.6, 4.0, 12.1, 2.9, [
        "Outcome model m̂ is ordinary least squares, fitted on a separate training batch",
        ("Full: 1, C1, C2, C3, A, A·C2, A·C3 (contains the true mean)", 1),
        ("Reduced: 1, C1, C2, C3, A (omits both interactions, so misspecified)", 1),
        "Known propensities plus a model fitted on independent data: DR is unbiased even with the reduced model",
        "No clipping, weight normalization, estimated propensities or tuning",
    ], size=20, bullets=True)

    # 5 Design (Figure 1)
    slide = page(deck, "Held-out evaluation, repeated 1,000 times per sample size", 5,
                 "5:20–6:20. Walk the diagram left to right. Same evaluation rows feed all nine estimates. "
                 "RMSE is the primary metric. n sets both batch sizes.")
    rect(slide, 0.6, 1.75, 2.9, 1.25, TINT, ["Training batch", "n new decisions"], size=18)
    rect(slide, 0.6, 3.55, 2.9, 1.25, TINT, ["Evaluation batch", "n independent decisions"], size=18)
    rect(slide, 4.35, 1.75, 2.9, 1.25, WHITE, ["Fit OLS", "full and reduced"], size=18, line=ORANGE)
    rect(slide, 8.1, 2.65, 2.15, 1.25, WHITE, ["9 estimates", "3 policies × 3"], size=18, line=BLUE)
    rect(slide, 11.05, 2.65, 1.75, 1.25, WHITE, ["Errors", "vs exact truth"], size=18, line=AQUA)
    arrow(slide, 3.5, 2.375, 4.35, 2.375)
    arrow(slide, 7.25, 2.375, 8.1, 3.0)
    arrow(slide, 3.5, 4.175, 8.1, 3.55)
    arrow(slide, 10.25, 3.275, 11.05, 3.275)
    text(slide, 0.6, 5.1, 12.1, 1.8, [
        "n ∈ {500, 1000, 2000}; B = 1,000 replications each; 27,000 estimates; seeded independent random streams",
        "Per cell: bias = mean error; empirical SD; RMSE = √(mean squared error), the primary metric; "
        "Monte Carlo SE of bias = SD/√B",
    ], size=19, bullets=True)

    # 6 RMSE (Figure 2)
    slide = page(deck, "DR had about half the RMSE of IPW in every setting", 6,
                 "6:20–7:40. Read one panel, then say the pattern repeats. Ratio range. RMSE roughly halves from "
                 "500 to 2000, consistent with 1/√n. Do not attribute this to training size or evaluation size alone.")
    slide.shapes.add_picture(str(ART / "figures" / "rmse_by_n.png"), Inches(0.55), Inches(1.45), width=Inches(12.25))
    text(slide, 0.6, 6.42, 11.5, 0.62,
         f"IPW RMSE ÷ DR RMSE: {h['ratio'][0]:.2f} to {h['ratio'][1]:.2f}.  RMSE at n = 2000 ÷ RMSE at n = 500: "
         f"{h['shrink'][0]:.2f} to {h['shrink'][1]:.2f}.", size=18, bold=True)

    # 7 Bias (Figure 3)
    n, policy, estimator = h["worst_key"]
    slide = page(deck, "Bias was small relative to variability in all 27 cells", 7,
                 "7:40–8:40. Bars are Monte Carlo SE, not confidence intervals for a person or policy. The largest "
                 "standardized bias is well inside the prespecified 6-MCSE screen. RMSE gap is mainly variance.")
    slide.shapes.add_picture(str(ART / "figures" / "bias_with_mcse.png"), Inches(0.55), Inches(1.45), width=Inches(12.25))
    text(slide, 0.6, 6.42, 11.5, 0.62,
         f"Largest |bias| ÷ MCSE: {h['worst_z']:.2f} ({LABELS[estimator]}, {NAMES[policy].lower()}, n = {n}; "
         f"bias {h['worst_bias']:+.3f} min). Squared bias ≤ {h['bias_share']:.1f}% of MSE.", size=18, bold=True)

    # 8 Table 2
    slide = page(deck, "RMSE in minutes, by policy and estimator", 8,
                 "8:40–9:40. Reduced vs full: small gap. Fairness caveat: DR also uses n training rows. Even so, DR "
                 "with 500 + 500 rows had lower RMSE than IPW with 2000 evaluation rows.")
    rows = [["Policy", "Estimator", "n = 500", "n = 1000", "n = 2000", "Bias, n = 2000"]]
    for p in POLICIES:
        for e in ESTIMATORS:
            rows.append([NAMES[p], LABELS[e], *[f"{cells[s, p, e]['rmse']:.3f}" for s in SIZES],
                         f"{cells[2000, p, e]['bias']:+.3f}"])
    table(slide, 0.75, 1.5, [2.6, 2.6, 1.55, 1.55, 1.55, 1.95], rows, size=15, row_height=0.385)
    text(slide, 0.6, 5.55, 12.1, 1.4, [
        f"Misspecifying the outcome model cost little here: reduced-OLS RMSE was {h['excess'][0]:.1f}% to "
        f"{h['excess'][1]:.1f}% above full-OLS RMSE",
        "DR also uses n training rows. Still, DR at n = 500 (1,000 rows in total) had lower RMSE than IPW at "
        "n = 2000, for every policy",
    ], size=18, bullets=True)

    # 9 Validation
    slide = page(deck, "How the results were checked", 9,
                 "9:40–10:30. Name two checks aloud: independent recomputation and clean rerun. Screens were set "
                 "before the full run.")
    text(slide, 0.6, 1.6, 12.1, 5.2, [
        "Exact unit checks of the data-generating process, propensities, policies, truths and estimator formulas, "
        "with deliberately broken inputs that must fail",
        "Prespecified seeded screens on 100,000 draws for contexts, treatment assignment and rewards: all passed",
        "Complete accounting: 3,000 of 3,000 replications, 27,000 estimates, 27 summaries, 6,000 model fits; "
        "no failed or dropped replication",
        "Prespecified screens on the final results (bias within 6 MCSE; IPW SD scaling as 1/√n): no flags",
        f"Separate recomputation of all 27,000 estimates without the project package: largest relative "
        f"difference {recompute:.1e}",
        "Rerun from a clean copy of the code in a new environment: identical result tables (apart from the run ID)",
    ], size=20, bullets=True, space=14)

    # 10 Discussion
    slide = page(deck, "Discussion: what this does and does not show", 10,
                 "10:30–11:40. State the finding, the practical meaning, then limitations. Say interpretation in your "
                 "own words. Finish by 11:45.")
    text(slide, 0.6, 1.55, 5.9, 0.5, "In this simulation", size=22, bold=True, color=NAVY)
    text(slide, 0.6, 2.15, 5.9, 4.7, [
        "With known randomization, adding a held-out outcome model gave more precise policy-value estimates",
        f"True gaps between policies are 0.5 to 3.5 min; single-value RMSE ranged from {h['rmse'][0]:.2f} to "
        f"{h['rmse'][1]:.2f} min, so estimator and sample size matter for evaluating interventions",
        "Policy differences themselves were not analyzed",
    ], size=19, bullets=True, space=14)
    text(slide, 6.85, 1.55, 5.9, 0.5, "Limitations", size=22, bold=True, color=NAVY)
    text(slide, 6.85, 2.15, 5.9, 4.7, [
        "Synthetic, independent one-step decisions: no habituation, carry-over, adherence or missing data",
        "Propensities known and balanced; errors in propensities and unequal logging were not studied",
        "Training and evaluation sizes grow together, so their effects cannot be separated",
        "No uncertainty interval was computed for RMSE differences",
        "No clinical or long-term health claim; no universal ranking of DR over IPW",
    ], size=19, bullets=True, space=12)

    # Thank you
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    rect(slide, 0, 0, 13.333, 7.5, NAVY, shape=MSO_SHAPE.RECTANGLE)
    text(slide, 0.9, 0.9, 11.5, 1.0, "Thank you. Questions?", size=40, color=WHITE, bold=True)
    text(slide, 0.9, 2.3, 11.5, 2.5, [
        "References",
        "Horvitz DG, Thompson DJ (1952). A generalization of sampling without replacement from a finite universe. JASA 47:663–685.",
        "Dudík M, Erhan D, Langford J, Li L (2014). Doubly robust policy evaluation and optimization. Statistical Science 29:485–511.",
        "Klasnja P, et al. (2015). Microrandomized trials: an experimental design for developing just-in-time adaptive interventions. Health Psychology 34S:1220–1228.",
    ], size=15, color=WHITE)
    text(slide, 0.9, 5.0, 11.5, 1.9, [
        "Code: github.com/AndreGalaGarza/adaptivehealth (CPython 3.11.9, NumPy 2.1.3; base seed 8302026)",
        "AI-use disclosure: Anthropic Claude (Claude Code), OpenAI Codex and ChatGPT assisted with planning, code, "
        "verification, tutoring and drafting these slides. The presenter is responsible for the content.",
    ], size=15, color=WHITE)
    slide.notes_slide.notes_text_frame.text = "Q&A: 3 minutes. See presentation/study_guide.md."

    deck.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
