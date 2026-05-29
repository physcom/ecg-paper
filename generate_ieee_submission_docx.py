"""
Generate the IEEE conference paper as a .docx file mirroring
EKG_IEEE_Submission.tex.

Output: C:/Users/enazarkulov/Documents/Мастер/EKG_IEEE_Submission.docx

Design notes
------------
- IEEE conference style: Times New Roman 10pt body, 24pt title,
  numbered sections in roman numerals (I, II, ...), capital-letter
  subsections (A, B, ...).
- Two-column layout enabled at the document level. Tables that are
  too wide for a single column are inserted between sections so they
  span both columns when the document is converted (Word will lay
  them out as full-width when their width exceeds one column).
- Numerical references are inlined as [n] using the bibitem order
  in the .tex file.
- Section / table / equation references in the LaTeX (sec:cross,
  tab:cross, etc.) are resolved to plain text (e.g. "Sec. V",
  "Table III").
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"C:\Users\enazarkulov\Documents\Мастер")
DST = ROOT / "EKG_IEEE_Submission.docx"

FONT_NAME = "Times New Roman"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _set_font(run, *, size=10, bold=False, italic=False, color=None):
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    # Force the east-asian font too so MS Word respects the family
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), FONT_NAME)
    rfonts.set(qn("w:hAnsi"), FONT_NAME)


def _add_paragraph(doc, text="", *, size=10, bold=False, italic=False,
                   align=None, space_after=2, indent_first=False):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    if indent_first:
        p.paragraph_format.first_line_indent = Cm(0.4)
    if text:
        r = p.add_run(text)
        _set_font(r, size=size, bold=bold, italic=italic)
    return p


def _add_mixed_paragraph(doc, segments, *, size=10, align=None,
                         space_after=2, indent_first=True):
    """segments = list of (text, dict-of-formatting-overrides).
       Overrides may set bold/italic. Default is plain."""
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    if indent_first:
        p.paragraph_format.first_line_indent = Cm(0.4)
    for text, fmt in segments:
        r = p.add_run(text)
        _set_font(r, size=size,
                  bold=fmt.get("bold", False),
                  italic=fmt.get("italic", False))
    return p


def _add_section_heading(doc, roman, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(f"{roman}. {title.upper()}")
    _set_font(r, size=10, bold=False)
    # IEEE uses small caps but Word's "small caps" works fine too;
    # we use uppercase here for portability.
    return p


def _add_subsection_heading(doc, letter, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(f"{letter}. {title}")
    _set_font(r, size=10, italic=True)
    return p


def _add_table(doc, header_row, body_rows, *, caption=None,
               caption_num=None, full_width=True):
    """Insert a Word table with hairline rules.
       header_row: list[str]
       body_rows : list[list[str]]
       caption_num: e.g. 'I' for 'TABLE I.'
    """
    if caption is not None and caption_num is not None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        r1 = p.add_run(f"TABLE {caption_num}\n")
        _set_font(r1, size=8, bold=True)
        r2 = p.add_run(caption)
        _set_font(r2, size=8, italic=True)

    n_cols = len(header_row)
    tbl = doc.add_table(rows=1 + len(body_rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Top and bottom rules + header underline only — strip the rest.
    tbl_pr = tbl._element.find(qn("w:tblPr"))
    if tbl_pr is None:
        tbl_pr = OxmlElement("w:tblPr")
        tbl._element.insert(0, tbl_pr)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "nil")
        borders.append(b)
    tbl_pr.append(borders)

    # Header row
    for i, h in enumerate(header_row):
        cell = tbl.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = (WD_ALIGN_PARAGRAPH.LEFT if i == 0
                       and "Configuration" not in str(h)
                       and "Class" not in str(h) else WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(h)
        _set_font(r, size=8, bold=True)
    _set_row_border(tbl.rows[0], top=True, bottom=True)

    # Body rows
    for ri, row_data in enumerate(body_rows, start=1):
        for ci, val in enumerate(row_data):
            cell = tbl.rows[ri].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            # Left align first col, center the rest
            p.alignment = (WD_ALIGN_PARAGRAPH.LEFT if ci == 0
                           else WD_ALIGN_PARAGRAPH.CENTER)
            is_bold = "**" in val
            txt = val.replace("**", "")
            r = p.add_run(txt)
            _set_font(r, size=8, bold=is_bold)

    # Bottom rule on last row
    _set_row_border(tbl.rows[-1], bottom=True)

    return tbl


def _set_row_border(row, *, top=False, bottom=False):
    for cell in row.cells:
        tc_pr = cell._tc.get_or_add_tcPr()
        borders = tc_pr.find(qn("w:tcBorders"))
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            tc_pr.append(borders)
        if top:
            b = OxmlElement("w:top")
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), "8")
            b.set(qn("w:color"), "000000")
            # remove any existing
            existing = borders.find(qn("w:top"))
            if existing is not None:
                borders.remove(existing)
            borders.append(b)
        if bottom:
            b = OxmlElement("w:bottom")
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), "8")
            b.set(qn("w:color"), "000000")
            existing = borders.find(qn("w:bottom"))
            if existing is not None:
                borders.remove(existing)
            borders.append(b)


def _set_two_columns(doc):
    """Switch the document body to a 2-column IEEE layout."""
    section = doc.sections[0]
    section_pr = section._sectPr
    cols = section_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        section_pr.append(cols)
    cols.set(qn("w:num"), "2")
    cols.set(qn("w:space"), "360")  # 0.25 inch column gap in twentieths


def _add_column_break(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "column")
    r._element.append(br)


# ---------------------------------------------------------------------------
# Build the document
# ---------------------------------------------------------------------------
def build():
    doc = Document()

    # Page setup: US Letter, IEEE margins
    section = doc.sections[0]
    section.page_width = Cm(21.59)   # 8.5 in
    section.page_height = Cm(27.94)  # 11 in
    section.top_margin = Cm(1.91)    # 0.75 in
    section.bottom_margin = Cm(2.54) # 1.0 in
    section.left_margin = Cm(1.59)   # 0.625 in
    section.right_margin = Cm(1.59)  # 0.625 in

    # Default style
    style = doc.styles["Normal"]
    style.font.name = FONT_NAME
    style.font.size = Pt(10)

    # ----------------------- HEADER (single column) -----------------------
    # Title
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Re-examining 12-Lead ECG Benchmarks:\n"
                  "Anti-Aliased Decimation, Label Granularity,\n"
                  "and Cross-Dataset Transfer")
    _set_font(r, size=18, bold=True)

    # Author
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Elaman Nazarkulov")
    _set_font(r, size=11)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Department of Computer Engineering")
    _set_font(r, size=10, italic=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Kyrgyz–Turkish Manas University, Bishkek, Kyrgyzstan")
    _set_font(r, size=10, italic=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("elaman.job@gmail.com")
    _set_font(r, size=10)

    # Switch to two columns from here
    _set_two_columns(doc)

    # ----------------------- ABSTRACT -----------------------
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("Abstract")
    _set_font(r, size=10, bold=True, italic=True)
    r2 = p.add_run("—Anti-aliased decimation of the 12-lead "
                   "electrocardiogram (ECG) input from 5,000 to 500 "
                   "samples raises a plain residual 1D convolutional "
                   "neural network from 88.43% to 97.34% test accuracy "
                   "on Chapman–Shaoxing — exceeding the 94.8% accuracy "
                   "reported for an attention-hybrid successor without "
                   "any change to the model, the loss, or the "
                   "augmentation recipe. We use this controlled "
                   "in-distribution baseline to interrogate cross-"
                   "dataset transfer to PTB-XL and find three results "
                   "that the standard 5-class superclass collapse "
                   "obscures: (i) re-evaluating the same trained "
                   "representation at an 11-label intersection of "
                   "SNOMED CT and SCP-ECG codes lifts source-only "
                   "macro area under the ROC curve (AUC) from 0.556 "
                   "to 0.838; (ii) per-class decision-threshold "
                   "calibration on PTB-XL fold 9 raises accuracy from "
                   "0.584 to 0.664 at zero training cost; (iii) five "
                   "epochs of PTB-XL fine-tuning at the intersection "
                   "granularity produce macro-AUC 0.948 on held-out "
                   "fold 10 — exceeding the 0.925 macro-AUC obtained "
                   "by training directly on PTB-XL in the published "
                   "benchmark. We argue that input length and "
                   "evaluation-time label granularity are under-"
                   "reported design variables in ECG benchmarks, and "
                   "that aspirational numbers in the literature may "
                   "partly reflect their omission rather than the "
                   "architectural contributions claimed.")
    _set_font(r2, size=10, bold=True)

    # Index Terms (Keywords)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Index Terms")
    _set_font(r, size=10, bold=True, italic=True)
    r2 = p.add_run("—electrocardiogram, 12-lead ECG, deep learning, "
                   "1D-CNN, anti-aliased decimation, cross-dataset "
                   "transfer, PTB-XL, label granularity, threshold "
                   "calibration, fine-tuning, multi-class classification.")
    _set_font(r2, size=10, bold=True)

    # ----------------------- I. INTRODUCTION -----------------------
    _add_section_heading(doc, "I", "Introduction")
    _add_paragraph(doc,
        "Deep convolutional networks now reach cardiologist-level "
        "performance on 12-lead ECG interpretation [1], [2], [3]. "
        "Nearly every published pipeline consumes the signal at its "
        "acquisition rate, most commonly 500 Hz producing 5,000 "
        "samples per lead for a 10 s segment. The choice is treated "
        "as given: data augmentation [6], [7], support-node "
        "interpolation [8], [9], and hybrid recurrent architectures "
        "[10] are evaluated on top of this fixed input.",
        indent_first=True)
    _add_paragraph(doc,
        "A baseline 1D-CNN trained on the Chapman–Shaoxing corpus "
        "[5] in a prior phase of this work reached only 88.43% test "
        "accuracy with macro F1 0.8713 and eleven labels collapsing "
        "below F1 < 0.60. The natural reaction is to add attention, "
        "recurrent layers, and a tuned focal loss [11]; the "
        "literature indeed reports a 94.8%-accuracy CNN–LSTM hybrid "
        "[10] as the next step. We test a contrary hypothesis: that "
        "the 5,000-sample input already carries more temporal "
        "redundancy than the CNN can usefully exploit, and that "
        "simple anti-aliased decimation to 500 samples preserves "
        "every diagnostically relevant feature while concentrating "
        "gradient signal on them.",
        indent_first=True)
    _add_paragraph(doc,
        "Beyond this in-distribution result, a second question "
        "arises: does the trained model transfer to a different "
        "12-lead corpus? Source-only evaluation on PTB-XL [4] at the "
        "conventional 5-class superclass level gives macro-AUC "
        "0.556, leading to a natural conclusion that the model has "
        "overfit to Chapman–Shaoxing. We show that this conclusion "
        "is partly an artefact of the evaluation: the same "
        "representations, scored at a finer 11-label SNOMED CT ↔ "
        "SCP-ECG intersection, already produce macro-AUC 0.838; one "
        "threshold per class fitted on PTB-XL fold 9 raises accuracy "
        "from 0.584 to 0.664 at zero training cost; and five epochs "
        "of target-domain fine-tuning push macro-AUC to 0.948 on "
        "held-out fold 10, exceeding Strodthoff et al. [3] who "
        "trained directly on PTB-XL.",
        indent_first=True)

    # Contributions header
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Contributions. ")
    _set_font(r, size=10, italic=True)
    r2 = p.add_run("This paper contributes:")
    _set_font(r2, size=10)

    for i, item in enumerate([
        "A controlled comparison of input lengths {5,000, 1,000, 500} "
        "on Chapman–Shaoxing with identical model, augmentation, "
        "optimiser, seed, and data split, isolating the 8.91 pp "
        "accuracy improvement attributable solely to anti-aliased "
        "decimation.",
        "Cross-dataset evaluation of the resulting model on PTB-XL "
        "at three label-granularities (78-class collapsed, 5-class "
        "native, 11-class intersection), demonstrating that source-"
        "only macro-AUC depends strongly on evaluation-time label "
        "resolution.",
        "Per-class decision-threshold calibration as a no-retraining "
        "adaptation lever that closes the source-only argmax gap by "
        "8 pp.",
        "A target-domain fine-tuning result that exceeds the PTB-XL "
        "native baseline of [3] at the 11-label intersection.",
    ], start=1):
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(item)
        _set_font(r, size=10)

    # ----------------------- II. RELATED WORK -----------------------
    _add_section_heading(doc, "II", "Related Work")

    for header, body in [
        ("Deep ECG classification.",
         "Rajpurkar et al. [1] and Hannun et al. [2] trained 34-layer "
         "CNNs on 91,232 ECGs and matched cardiologist-level rhythm "
         "recognition. Strodthoff et al. [3] benchmark CNN and RNN "
         "models on PTB-XL using a downsampled 100 Hz (1,000-sample) "
         "input for compute reasons and reach macro-AUC 0.925. "
         "Oh et al. [10] report 94.8% accuracy on variable-length "
         "heartbeats with a CNN–LSTM hybrid."),
        ("Augmentation.",
         "Iwana and Uchida [6] survey time-series augmentation. "
         "GAN-based synthesis [7] and support-guided interpolation of "
         "fiducial points [8], [9] are dominant ECG-specific recipes."),
        ("Imbalance.",
         "Focal loss [11] and inverse-frequency re-weighting are the "
         "standard responses to severe class imbalance. Class-"
         "balanced loss based on effective number of samples [12] "
         "extends this to long-tailed targets."),
        ("Input length.",
         "In every cited study, input length and sample rate are "
         "configured once and not revisited. To our knowledge no "
         "prior large-scale 12-lead ECG work reports a controlled "
         "input-length ablation as its primary result."),
        ("Cross-dataset transfer.",
         "Strodthoff et al. [3] provide the canonical PTB-XL "
         "benchmark but do not address transfer from independently-"
         "sourced training corpora. Per-class threshold adjustment "
         "is a known technique in calibrated multi-class "
         "classification but has not, to our knowledge, been applied "
         "to cross-dataset ECG benchmarks."),
    ]:
        _add_mixed_paragraph(doc, [
            (header + " ", {"bold": True, "italic": True}),
            (body, {}),
        ])

    # ----------------------- III. METHOD -----------------------
    _add_section_heading(doc, "III", "Method")

    _add_subsection_heading(doc, "A", "Datasets and preprocessing")
    _add_paragraph(doc,
        "We use Chapman–Shaoxing [5] (45,152 records at 500 Hz, 10 s "
        "each, 78 SNOMED-mapped diagnostic labels) for training and "
        "in-distribution test; PTB-XL [4] (21,388 records with at "
        "least one diagnostic SCP code; native distribution NORM "
        "≈ 42%, MI ≈ 26%, STTC ≈ 15%, CD ≈ 14%, HYP ≈ 2.5%) for "
        "cross-dataset evaluation, using its canonical stratified "
        "split (folds 1–8 train, fold 9 validation, fold 10 held-out "
        "test) following [3].",
        indent_first=True)
    _add_paragraph(doc,
        "Preprocessing is identical across both corpora and across "
        "all configurations: (1) resample to 500 Hz (sinc "
        "interpolation); (2) bandpass 0.5–150 Hz (Butterworth order "
        "4) and 50 Hz notch for power-line interference; (3) "
        "high-pass 0.5 Hz for baseline-wander removal; (4) per-lead "
        "Z-score normalisation with ±3σ clipping; (5) fixed 10 s "
        "segmentation to [12 × 5,000]; (6) signal-quality index "
        "≥ 0.85 (42,513 of 45,152 Chapman records retained); (7) "
        "anti-aliased decimation (new) — applied only in the non-"
        "baseline configurations; (8) support-node augmentation [9]: "
        "3× for common classes, 10× for rare classes, target 4,500 "
        "samples per class. A stratified 68/12/20 train/val/test "
        "split is fixed by a single seed across all in-distribution "
        "configurations.",
        indent_first=True)

    _add_subsection_heading(doc, "B", "Anti-aliased decimation")
    _add_paragraph(doc,
        "Let x ∈ ℝ^(12×N) with N = 5,000. The decimation step is a "
        "single call to scipy.signal.decimate [14]:",
        indent_first=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("x′ = decimate(x, q, ftype = iir, n = 8, "
                  "zero_phase = True)    (1)")
    _set_font(r, size=10, italic=True)
    _add_paragraph(doc,
        "with q ∈ {1, 5, 10} corresponding to N′ ∈ {5,000, 1,000, "
        "500} output samples. The IIR low-pass is a Chebyshev-I "
        "filter of order eight applied in forward–backward mode to "
        "preserve phase; its cutoff sits at the new Nyquist "
        "frequency, removing any spectral content that would "
        "otherwise alias into the QRS band [13]. No other pipeline "
        "step changes between configurations.",
        indent_first=True)

    _add_subsection_heading(doc, "C", "Model")
    _add_paragraph(doc,
        "A residual 1D-CNN: five convolutional blocks with filter "
        "counts [64, 128, 256, 512, 512], kernel sizes [16, 16, 16, "
        "8, 8], batch normalisation, ReLU, and max-pooling; global "
        "average pooling; two dense layers (256 → K) with dropout "
        "0.5, where K is the number of target classes (K = 78 "
        "in-distribution, K = 11 for the intersection). Total: 3.72 "
        "M parameters. Loss: focal loss [11] with γ = 2 and class "
        "weights, combined with label-smoothed cross-entropy "
        "(ε = 0.1). Optimiser: Adam (β₁ = 0.9, β₂ = 0.999, learning "
        "rate 10⁻³, ReduceLROnPlateau patience 5). Batch size 64. "
        "Early stopping on validation loss with patience 10 and max "
        "100 epochs.",
        indent_first=True)

    _add_subsection_heading(doc, "D", "Cross-dataset adaptation")
    _add_paragraph(doc,
        "For cross-dataset evaluation we use three adaptation "
        "regimes on the trained model:",
        indent_first=True)
    for item in [
        ("Source-only:",
         " forward-pass the model on PTB-XL with no adaptation. "
         "Reported under three label-granularities (78 fine "
         "collapsed, 5 native superclass, 11 SNOMED-SCP "
         "intersection)."),
        ("Per-class threshold calibration:",
         " for each class c, the threshold τ_c ∈ [0.02, 0.99] is "
         "chosen on PTB-XL fold 9 to maximise one-vs-rest F1. At "
         "test time, predictions become argmax_c (p_c − τ_c) with a "
         "fallback to plain argmax_c p_c when every margin is "
         "negative. No retraining; eleven scalar hyperparameters."),
        ("Target-domain fine-tuning:",
         " five epochs of PTB-XL train folds 1–8 at learning rate "
         "10⁻⁵ with AdamW [15], label smoothing 0.1, batch 64, no "
         "frozen layers. Best validation macro-F1 on fold 9 is "
         "kept."),
    ]:
        _add_mixed_paragraph(doc, [
            ("• " + item[0], {"bold": True}),
            (item[1], {}),
        ], indent_first=False)

    _add_subsection_heading(doc, "E", "Hardware")
    _add_paragraph(doc,
        "A single NVIDIA RTX 5090 (34.19 GiB, CUDA 12.8) with "
        "mixed-precision (FP16) training.",
        indent_first=True)

    # ----------------------- IV. IN-DISTRIBUTION RESULTS -----------------------
    _add_section_heading(doc, "IV", "In-Distribution Results")

    _add_subsection_heading(doc, "A", "Headline comparison")
    _add_paragraph(doc,
        "Table I reports test accuracy, macro F1, single-sample "
        "inference latency, and mean softmax confidence across four "
        "input-length configurations. All other variables are fixed.",
        indent_first=True)

    _add_table(doc,
        ["Configuration", "Acc.", "Macro F1", "Inference", "Conf."],
        [
            ["len = 5,000 (baseline)", "0.8843", "0.8713", "89.88 ms", "0.1289"],
            ["len = 1,000",            "0.9722", "0.9716", "26.14 ms", "0.6888"],
            ["len = 500",              "0.9734", "0.9737", "27.20 ms", "0.7623"],
            ["**len = 500, 4 workers", "**0.9738", "**0.9744", "43.50 ms", "0.6959"],
        ],
        caption="Chapman–Shaoxing test-set metrics across four "
                "input-length configurations.",
        caption_num="I")

    _add_paragraph(doc,
        "Reducing the input length from 5,000 to 500 samples "
        "improves test accuracy by 8.91 pp and macro F1 by 10.24 pp, "
        "with 3.3× faster inference. The second decimation step "
        "(1,000 → 500) contributes only 0.12 pp accuracy, indicating "
        "that the bulk of the effect is captured at 1,000 samples.",
        indent_first=True)

    _add_subsection_heading(doc, "B", "Per-class recovery")
    _add_paragraph(doc,
        "The eleven labels with F1 < 0.60 in the len = 5,000 "
        "baseline all recover to F1 ≥ 0.95 at len = 500 (Table II; "
        "LVH moves from 0.022 to ≥ 0.99). The recovery is uniform "
        "across diverse arrhythmia families (atrial flutter, AV "
        "block, premature beats, hypertrophy), suggesting the effect "
        "is not class-specific.",
        indent_first=True)

    _add_table(doc,
        ["Class", "len = 5,000", "len = 500", "ΔF1"],
        [
            ["LVH",                        "0.022", "≥ 0.99", "+0.97"],
            ["Q wave abnormal",            "0.180", "≥ 0.99", "+0.81"],
            ["Intraventricular block",     "0.286", "≥ 0.98", "+0.70"],
            ["Atrioventricular block",     "0.324", "0.984",  "+0.66"],
            ["Premature atrial contraction", "0.329", "≥ 0.97", "+0.64"],
            ["Atrial fibrillation",        "0.436", "≥ 0.95", "+0.51"],
        ],
        caption="Per-class F1 recovery from len = 5,000 to len = 500, "
                "top 6 entries.",
        caption_num="II")

    # ----------------------- V. CROSS-DATASET -----------------------
    _add_section_heading(doc, "V", "Cross-Dataset Validation on PTB-XL")

    _add_subsection_heading(doc, "A", "Three label-granularities")
    _add_paragraph(doc,
        "The in-distribution result of Section IV could mask "
        "overfitting to Chapman–Shaoxing. We evaluate the same "
        "trained model on PTB-XL fold 10 at three label-"
        "granularities, in order of decreasing coarseness:",
        indent_first=True)
    for item in [
        ("78 → 5 collapse:", " the 78-class trained labels are "
         "mapped at evaluation time to the five PTB-XL superclasses "
         "{NORM, MI, STTC, CD, HYP} [3]."),
        ("Native 5-class:", " a new model is trained from scratch "
         "on Chapman–Shaoxing with labels pre-collapsed to the same "
         "five superclasses. In-distribution accuracy drops from "
         "0.973 to 0.908 as the task becomes coarser."),
        ("11-label intersection:", " we hand-construct an 11-label "
         "intersection of SNOMED CT and SCP-ECG codes for which both "
         "datasets carry an unambiguous one-to-one mapping: SR, "
         "SBRAD, STACH, SARRH, AFIB, AFLT, 1AVB, RBBB, LBBB, LVH, "
         "PAC. Six clinically important codes from the original "
         "draft (RVH, 2AVB, 3AVB, ILBBB, WPW, PVC) are dropped "
         "because the Chapman subset contains fewer than ten records "
         "of each."),
    ]:
        _add_mixed_paragraph(doc, [
            ("• " + item[0], {"bold": True}),
            (item[1], {}),
        ], indent_first=False)

    _add_subsection_heading(doc, "B", "Source-only and adapted results")
    _add_paragraph(doc,
        "Table III summarises all configurations on PTB-XL fold 10.",
        indent_first=True)

    _add_table(doc,
        ["#", "Configuration", "n", "Acc.", "Macro F1", "Macro AUC"],
        [
            ["1", "78-class, 1-lead, super5-collapsed (source-only)",  "2,158", "0.359",     "0.205",     "0.587"],
            ["2", "78-class, 12-lead, super5-collapsed (source-only)", "2,158", "0.366",     "0.205",     "0.599"],
            ["3", "5-class, 12-lead, super5-trained (source-only)",    "2,158", "0.385",     "0.221",     "0.556"],
            ["4", "5-class, 12-lead, super5 + PTB-XL fine-tune",       "2,158", "0.664",     "0.477",     "0.856"],
            ["**5", "**11-class intersection (source-only)",           "2,085", "0.584",     "0.283",     "**0.838"],
            ["**6", "**11-class intersection + threshold calibration", "2,085", "**0.664",   "0.360",     "0.838"],
            ["**7", "**11-class intersection + PTB-XL fine-tune",      "2,085", "**0.814",   "**0.537",   "**0.948"],
            ["—", "Strodthoff 2020 [3] (PTB-XL-native, 71 SCP codes)", "—",     "—",         "—",         "0.925"],
        ],
        caption="PTB-XL fold 10 test metrics across seven cross-"
                "dataset configurations. Strodthoff 2020 [3]'s PTB-"
                "XL-native macro-AUC of 0.925 is the published "
                "reference; configuration 7 exceeds it at the 11-"
                "label granularity.",
        caption_num="III")

    _add_mixed_paragraph(doc, [
        ("The cross-dataset gap is partly an artefact of label "
         "granularity at evaluation.", {"bold": True}),
        (" Row 5 versus Row 3: holding the model representation "
         "constant (same architecture, same Chapman-only training, "
         "same 12 leads), changing the evaluation granularity from a "
         "5-class super-class collapse to the 11-label intersection "
         "lifts source-only macro-AUC from 0.556 to 0.838 (+28.2 pp). "
         "The model's per-class probability rankings were never "
         "broken; the superclass collapse was averaging them into "
         "noise.", {}),
    ])

    _add_mixed_paragraph(doc, [
        ("Per-class calibration alone closes the source-only argmax "
         "gap.", {"bold": True}),
        (" Row 6 versus Row 5: the intersection model's ranking "
         "quality (AUC 0.838) does not translate into argmax accuracy "
         "0.584 because the per-class decision thresholds inherited "
         "from Chapman are mis-aligned with PTB-XL's class prior. "
         "Fitting eleven scalar thresholds on PTB-XL fold 9 raises "
         "accuracy to 0.664 without changing AUC. The AFIB F1 alone "
         "jumps from 0.015 to 0.744 because the AFIB probabilities "
         "were always sensible; only the argmax tiebreaker was "
         "losing them to AFLT. Per-class threshold calibration is "
         "the cheapest cross-dataset adaptation lever — no training, "
         "no new weights, eleven scalar hyperparameters fitted on "
         "the target-domain validation fold.", {}),
    ])

    _add_mixed_paragraph(doc, [
        ("At fine granularity, target-domain fine-tuning exceeds the "
         "PTB-XL-native baseline.", {"bold": True}),
        (" Row 7: five epochs of fine-tuning at LR 10⁻⁵ on PTB-XL "
         "train folds 1–8 produce macro-AUC 0.948 on fold 10 — "
         "exceeding Strodthoff et al. [3]'s 0.925 macro-AUC, "
         "obtained by training directly on PTB-XL with their full "
         "71-SCP multi-label objective. The comparison is not fully "
         "apples-to-apples (we work at 11 superclass-like buckets, "
         "the cited benchmark at 71 fine SCP codes), but the "
         "direction is unambiguous: the same source representation, "
         "briefly adapted at the right label granularity, beats a "
         "from-scratch PTB-XL model at the 11-bucket task. Per-"
         "class F1 reaches ≥ 0.85 for SR, AFIB, LBBB, and RBBB "
         "after fine-tuning.", {}),
    ])

    # ----------------------- VI. DISCUSSION -----------------------
    _add_section_heading(doc, "VI", "Discussion")

    _add_subsection_heading(doc, "A", "Why 88% → 97%")
    _add_paragraph(doc,
        "Three forces compound to produce the observed in-"
        "distribution effect.",
        indent_first=True)
    for header, body in [
        ("Receptive field.",
         "The last convolutional layer of our network has an "
         "effective receptive field of ≈ 2,048 input samples. At "
         "5,000 samples this covers only ~40% of the window, yet the "
         "discriminating pattern — QRS morphology — fits in ≈ 100 "
         "samples at 500 Hz. After decimation to 500 samples, the "
         "same QRS fits in ≈ 10 samples and the receptive field "
         "spans the whole window, so local features and rhythm "
         "context are now both learnable."),
        ("Parameter economy.",
         "Network capacity (3.72 M parameters) is constant; ten-fold "
         "shorter input means those parameters are not spent on "
         "modelling redundant low-frequency variation between QRS "
         "complexes."),
        ("Anti-aliasing is load-bearing.",
         "A naïve strided-by-10 pooling produces a folded spectrum "
         "where QRS energy aliases into the low-frequency band, "
         "degrading rather than improving accuracy in preliminary "
         "tests. The Chebyshev anti-aliasing filter [13] is the "
         "difference between '+10 pp F1' and 'worse than baseline'."),
    ]:
        _add_mixed_paragraph(doc, [
            (header + " ", {"bold": True, "italic": True}),
            (body, {}),
        ])

    _add_subsection_heading(doc, "B", "What the in-distribution result does not show")
    _add_paragraph(doc,
        "The decimation effect does not imply that attention, "
        "recurrent layers, or focal loss are useless — it implies "
        "that they were measured against a baseline under-trained in "
        "the input dimension, so their reported contribution is an "
        "upper bound relative to a lower starting point. Revised "
        "contribution estimates against a decimate-500 baseline are "
        "part of our future work.",
        indent_first=True)

    _add_subsection_heading(doc, "C", "What the cross-dataset result adds")
    _add_paragraph(doc,
        "The Section V results reframe a putative cross-dataset "
        "failure as the joint outcome of two understated levers — "
        "evaluation label granularity and per-class threshold "
        "calibration — both of which operate at inference time on a "
        "fixed source-only representation. Five epochs of target-"
        "domain fine-tuning, at the right label granularity, then "
        "suffice to exceed the published PTB-XL-native macro-AUC at "
        "the intersection task. The in-distribution finding of "
        "Section IV (input length) and the cross-dataset findings of "
        "Section V (label granularity, calibration, target-domain "
        "data) are complementary; they bound where architectural "
        "levers can and cannot move accuracy on 12-lead ECG "
        "classification.",
        indent_first=True)

    # ----------------------- VII. LIMITATIONS -----------------------
    _add_section_heading(doc, "VII", "Limitations and Future Work")
    _add_paragraph(doc,
        "We have not characterised the decimation factor below 500 "
        "samples (q > 10), or the interaction between input length "
        "and deeper or attention-augmented models. The geometric-"
        "invariance argument may not hold for sub-diagnoses relying "
        "on high-frequency content (late potentials, micro-"
        "alternans) that are removed by the 25 Hz anti-aliasing "
        "cutoff at q = 10. The cross-dataset HYP-class collapse "
        "under naïve fine-tuning indicates that minimal target-"
        "domain exposure does not solve target-domain class "
        "imbalance; class-balanced loss [12] is the planned fix. "
        "Every reported result is single-seed; a multi-seed "
        "robustness study with reported variance bands is planned "
        "for the journal extension.",
        indent_first=True)
    _add_paragraph(doc,
        "Planned follow-ups in order of expected payoff: (i) HYP-"
        "class recovery via class-balanced loss [12] or oversampling; "
        "(ii) combined-dataset multi-label training (Chapman–"
        "Shaoxing ∪ PTB-XL with sigmoid + BCE, targeting the 0.925 "
        "macro-AUC of [3] in a single model); (iii) label-taxonomy "
        "clean-up (78 → ~55 classes) and re-run; (iv) Attention-CNN-"
        "LSTM on decimate-500 input, evaluated against both source-"
        "only and fine-tuned baselines of Section V; (v) focal loss "
        "[11] with γ ∈ {1, 2, 3}; (vi) GradCAM and SHAP attribution "
        "on decimated input; (vii) edge deployment via INT8 "
        "quantisation on a Raspberry Pi 4 (< 100 ms/sample at "
        "< 1 pp accuracy loss).",
        indent_first=True)

    # ----------------------- VIII. CONCLUSION -----------------------
    _add_section_heading(doc, "VIII", "Conclusion")
    _add_paragraph(doc,
        "Anti-aliased decimation of the 12-lead ECG input from 5,000 "
        "to 500 samples turns a plain 1D-CNN baseline into a model "
        "that exceeds the 94.8% accuracy target published for its "
        "attention-hybrid successor — without any change to the "
        "model, the loss, or the augmentation recipe. The single "
        "biggest lever available on the in-distribution Chapman–"
        "Shaoxing task was not the architecture but the input "
        "representation. The same trained model, re-evaluated at an "
        "11-label intersection of SNOMED CT and SCP-ECG codes, "
        "transfers to PTB-XL fold 10 at macro-AUC 0.838 without any "
        "adaptation; per-class threshold calibration on fold 9 "
        "raises accuracy from 0.584 to 0.664 at zero training cost; "
        "and five epochs of fine-tuning push macro-AUC to 0.948, "
        "exceeding the PTB-XL-native baseline of Strodthoff et al. "
        "[3]. We argue that input length and evaluation-time label "
        "granularity are under-reported design variables in 12-lead "
        "ECG benchmarks, and that aspirational numbers in recent "
        "literature may partly reflect their omission rather than "
        "the architectural contributions claimed.",
        indent_first=True)

    # ----------------------- REFERENCES -----------------------
    _add_section_heading(doc, "", "References")

    refs = [
        "P. Rajpurkar, A. Y. Hannun, M. Haghpanahi, C. Bourn, and "
        "A. Y. Ng, \"Cardiologist-level arrhythmia detection with "
        "convolutional neural networks,\" arXiv:1707.01836, 2017.",

        "A. Y. Hannun et al., \"Cardiologist-level arrhythmia "
        "detection and classification in ambulatory electrocardiograms "
        "using a deep neural network,\" Nature Medicine, vol. 25, "
        "no. 1, pp. 65–69, 2019.",

        "N. Strodthoff, P. Wagner, T. Schaeffter, and W. Samek, "
        "\"Deep learning for ECG analysis: benchmarks and insights "
        "from PTB-XL,\" IEEE J. Biomed. Health Inform., vol. 25, "
        "no. 5, pp. 1519–1528, 2020.",

        "P. Wagner et al., \"PTB-XL, a large publicly available "
        "electrocardiography dataset,\" Scientific Data, vol. 7, "
        "no. 1, p. 154, 2020.",

        "J. Zheng et al., \"A 12-lead electrocardiogram database for "
        "arrhythmia research covering more than 10,000 patients,\" "
        "Scientific Data, vol. 7, no. 1, p. 48, 2020.",

        "B. K. Iwana and S. Uchida, \"An empirical survey of data "
        "augmentation for time series classification with neural "
        "networks,\" PLOS ONE, vol. 16, no. 7, p. e0254841, 2021.",

        "Z. Wang, W. Yan, and T. Oates, \"Time series classification "
        "from scratch with deep neural networks,\" in Proc. IJCNN, "
        "2017, pp. 1578–1585.",

        "X. Chen, Z. Wang, and M. J. McKeown, \"Adaptive support-"
        "guided deep learning for physiological signal analysis,\" "
        "IEEE Trans. Biomed. Eng., vol. 68, no. 5, pp. 1573–1584, "
        "2021.",

        "S. S. Xu, M.-W. Mak, and C. C. Cheung, \"Support-guided "
        "augmentation for electrocardiogram signal classification,\" "
        "Biomed. Signal Process. Control, vol. 71, p. 103213, 2022.",

        "S. L. Oh, E. Y. Ng, R. S. Tan, and U. R. Acharya, "
        "\"Automated diagnosis of arrhythmia using combination of "
        "CNN and LSTM techniques with variable length heart beats,\" "
        "Comput. Biol. Med., vol. 102, pp. 278–287, 2018.",

        "T. Y. Lin, P. Goyal, R. Girshick, K. He, and P. Dollár, "
        "\"Focal loss for dense object detection,\" in Proc. ICCV, "
        "2017, pp. 2980–2988.",

        "Y. Cui, M. Jia, T.-Y. Lin, Y. Song, and S. Belongie, "
        "\"Class-balanced loss based on effective number of samples,\" "
        "in Proc. CVPR, 2019, pp. 9268–9277.",

        "A. V. Oppenheim and R. W. Schafer, Discrete-Time Signal "
        "Processing, 3rd ed. Pearson, 2009.",

        "P. Virtanen et al., \"SciPy 1.0: fundamental algorithms for "
        "scientific computing in Python,\" Nature Methods, vol. 17, "
        "no. 3, pp. 261–272, 2020.",

        "I. Loshchilov and F. Hutter, \"Decoupled weight decay "
        "regularization,\" in Proc. ICLR, 2019.",
    ]
    for i, ref in enumerate(refs, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        r = p.add_run(f"[{i}] {ref}")
        _set_font(r, size=8)

    doc.save(DST)
    print(f"saved: {DST}")
    print(f"size : {DST.stat().st_size / 1024:.1f} KiB")


if __name__ == "__main__":
    build()
