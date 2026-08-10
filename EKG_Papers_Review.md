# Review: EKG dissertation papers + IEEE submission

Scope of this review: `EKG_Dissertation_Paper_EN.md`, `_TR.md`, `_KG.md`, and the
hand-edited IEEE conference submission `EKG_IEEE_Submission.tex` (+ its README).
Findings are ordered by how much damage they do if they reach a reviewer.
Everything marked **fixed in RU/KG** is already corrected in the two new
Web-of-Science-format articles (`EKG_WoS_Paper_RU.*`, `EKG_WoS_Paper_KG.*`);
the source papers still carry the defect.

---

## A. Substantive defects

### A1. The IEEE paper and the dissertation state different loss functions for the same model

- `EKG_IEEE_Submission.tex:231-233` — "Loss: focal loss with $\gamma=2$ and class weights, combined with label-smoothed cross-entropy ($\epsilon=0.1$)."
- `EKG_Dissertation_Paper_EN.md:95` — "**Loss.** Binary cross-entropy with class weights ∝ inverse frequency. We did **not** use focal loss [10] or class re-balancing in this study to keep attribution clean."

These describe the same headline model (Table I / §5.1) and contradict each other
outright. The dissertation version is the one that matches the attribution
argument the whole paper rests on — if focal loss *were* enabled, the claim
"decimation alone accounts for +8.91 pp" would be weaker, because a second
imbalance-targeting mechanism would be active.

The resolution is that both are true of *different* models: BCE + inverse-frequency
weights for the 78-class runs, focal + label smoothing for the 11-class
intersection model (`EKG_Dissertation_Paper_EN.md:229`). The IEEE paper's §III-C
folds them into one description.

**Action:** in `EKG_IEEE_Submission.tex`, split the loss description per model.
**Fixed in RU/KG** — see "Схема экспериментов и функции потерь" / "Эксперименттердин схемасы жана жоготуу функциялары".

### A2. Dropped negation inverts the meaning of the calibration result

- `EKG_Dissertation_Paper_EN.md:249` — "the intersection model's ranking quality (AUC 0.838) **translates into** argmax accuracy 0.584 because the per-class decision thresholds inherited from Chapman are mis-aligned…"
- `EKG_Dissertation_Paper_KG.md:318` — same sentence, same missing negation.
- `EKG_IEEE_Submission.tex:403` has it right: "**does not** translate into argmax accuracy".

As written in the dissertation the sentence says the opposite of the finding
(mis-aligned thresholds cannot *cause* a good translation), and it undercuts the
entire §7.5 calibration argument.

**Action:** insert "does not" in EN and the equivalent negation in KG/TR.
**Fixed in RU/KG.**

### A3. Percentage-point unit error, repeated

`EKG_Dissertation_Paper_EN.md:247`, `:256` and the KG/TR equivalents report the
macro-AUC change 0.556 → 0.838 as "**+0.28 pp**". It is either +0.282 (absolute)
or +28.2 pp. The same error recurs for "+0.08 pp" on the calibration accuracy
gain (0.584 → 0.664 = +0.08 absolute = +8 pp).

`EKG_IEEE_Submission.tex:397` is correct (`\SI{+28.2}{pp}`), so the two documents
disagree by two orders of magnitude on the paper's second-headline number.

**Action:** normalise to one convention across all language versions.
**Fixed in RU/KG** — stated as "+0,282 (28,2 п.п.)".

### A4. The 94.8 % comparison is cross-corpus and is presented as if it were not

The abstract and conclusion of `EKG_IEEE_Submission.tex` (lines 50–52, 514–518)
present 97.34 % on Chapman–Shaoxing as "exceeding the 94.8 % accuracy reported
for an attention-hybrid successor". Oh et al. 2018 [8] report that number on
**MIT-BIH**, on variable-length per-beat segments — a different corpus, a
different label set, and a different segmentation unit. This is the single most
likely reason for a reviewer to reject the framing, because it is the claim the
title and abstract are built on.

A second, smaller problem sits in the same sentence: the abstract calls [8] an
"attention-hybrid", while §II correctly calls it a CNN–LSTM hybrid. There is no
attention in it.

**Action:** either (a) keep the comparison but label it explicitly as indicative
and cross-corpus, or (b) reproduce a CNN–LSTM on Chapman–Shaoxing under the same
protocol and compare directly. Option (a) costs one sentence.
**Fixed in RU/KG** via (a) — see "Чего внутрикорпусный результат не показывает".

### A5. Single-seed results are reported as if differences of 0.1 pp were meaningful

Limitations (`EKG_IEEE_Submission.tex:490`) correctly says every result is
single-seed. But Table I is then read as "len=500, 4-w is best (0.9738)" over
len=500 (0.9734), and §5.5 concludes "1-lead beats 12-lead by 0.10 pp". Those
deltas are below any plausible seed variance and the papers do not say so
consistently — §5.5 of the EN paper does ("both deltas are at seed-noise level"),
the IEEE Table I discussion does not.

**Action:** state the noise floor once, near Table I, and stop bolding
sub-0.5 pp winners. **Fixed in RU/KG** (deltas explicitly called seed-noise-level;
single-seed limitation restated in bold).

---

## B. Bibliography and citation problems

### B1. `wang2020` is cited for a claim the cited paper does not make

`EKG_IEEE_Submission.tex:147` — "GAN-based synthesis~\cite{wang2020}".
The entry at line 558 is Wang, Yan & Oates, *Time series classification from
scratch with deep neural networks*, IJCNN **2017** — an FCN/ResNet baseline
paper with no GAN in it. The BibTeX key also says 2020 while the entry says 2017.

**Action:** either cite an actual GAN-for-ECG paper, or reword to what [5]
actually supports (strong from-scratch deep baselines for time series).
**Fixed in RU/KG** — reference 5 is cited only for deep time-series baselines,
and its title/year are given correctly.

### B2. Strodthoff 2020 vs 2021

Cited as 2020 throughout; the IEEE JBHI issue (vol. 25, no. 5) is **2021**
(online 2020). Journals that check references will flag it.
**Fixed in RU/KG** — listed as 2021 with DOI.

### B3. No DOIs anywhere

The IEEE bibliography and all three dissertation reference lists carry no DOIs.
Most WoS-indexed journals now require DOIs on every reference that has one, and
a transliterated/second reference list in Latin script.
**Fixed in RU/KG** — dual bibliography (GOST-style *Список литературы* + APA-style
*References*), DOIs on all entries that have them.

---

## C. Kyrgyz-language issues (`EKG_Dissertation_Paper_KG.md`)

### C1. "1Б-ЖНТ" is expanded as "эвристикалык нейрон тармагы"

`EKG_Dissertation_Paper_KG.md:11` (abstract) and `:374` (glossary) expand the
1D-CNN acronym as **эвристикалык** нейрон тармак — "*heuristic* neural network".
The correct word is конволюциялык (convolutional). This is in the abstract, so
it is the first technical term a Kyrgyz reader meets.

**Fixed in RU/KG** — the KG article uses `1Ө-КНТ — бир өлчөмдүү конволюциялык
нейрон тармагы` throughout.

### C2. Figure number 7 is used twice

`:214` — "7-сүрөт. Конфигурация боюнча чыгаруу күтүүсү жана softmax ишеними"
`:275` — "7-сүрөт. Төрт моделдик конфигурация боюнча PTB-XL fold 10 метрикалары"

The KG paper adds a figure in §5.1 that the EN paper does not have, so KG figures
run one ahead from §5.5 onward and then collide at §7. Figures 7 and 8 of §7
should be 8 and 9.

### C3. Mixed decimal separators and percent conventions

The KG paper uses `%88.43` (Turkish-style prefix, dot decimal) in §1–§6 and
`0,359` (Cyrillic-style comma) in §7. Pick one. For a Cyrillic-script Kyrgyz
journal the convention is `88,43 %` — postfix, comma. **Fixed in RU/KG.**

---

## D. IEEE-format compliance (`EKG_IEEE_Submission.tex`)

| Item | Status | Note |
|---|---|---|
| `\documentclass[conference]{IEEEtran}` | OK | conference mode correct |
| Author block, affiliation, email | OK | ORCID still a placeholder in the README checklist |
| Abstract length (~230 words) | OK | within the usual 150–250 |
| Keyword count | **11 — too many** | IEEE style guidance is ~5; trim to the load-bearing ones |
| Inline `thebibliography` | OK | no `.bib` needed, as the README says |
| Figures | **none** | all-table paper; `Figure_cross_dataset.png` exists but is unreferenced. EMBC/BHI reviewers expect at least one figure — the geometric-invariance figure is the strongest candidate because it carries the mechanism, not just the numbers |
| `\SI{...}{pp}` | **risk** | `pp` is not a siunitx unit. Safest fix: `\DeclareSIUnit{\pp}{pp}` in the preamble and use `\SI{8.91}{\pp}`, or just write `8.91\,pp` |
| `\subsubsection*{Contributions}` | cosmetic | skips the subsection level inside §I; `\subsection*` reads better |
| Page count vs venue | see README | EMBC is 4 pages hard; the draft is ~6 |
| Local compile | **not verified** | no TeX distribution on this machine (`pdflatex`/`xelatex`/`latexmk` all absent). Compile on Overleaf per the README before submitting |

### D1. Table II needs a footnote on the two 0.664 values

Rows 4 and 6 of Table II both report accuracy 0.664 at different $n$ (2158 vs
2085) and different label granularities. It reads like a copy-paste error. One
footnote — "coincidental; different label sets and different $n$" — removes the
doubt. **Fixed in RU/KG** by keeping $n$ in its own column and stating the
intersection filter size in the methods.

### D2. The IEEE paper drops the ablation that justifies the thesis title

The 2×2 leads × augmentation ablation (`EKG_Dissertation_Paper_EN.md:137–168`)
is the only empirical support for the two commitments in the thesis title
(reference-node augmentation, 12-lead). The IEEE submission omits it entirely.
That is a defensible scoping decision for a 6-page conference paper, but it
leaves "why 12-lead?" unanswered for a reviewer, and the augmentation step is
still listed in §III-A as part of the pipeline. Either add one sentence citing
the ablation as prior work, or add a two-row summary.
**Included in RU/KG** — the journal length allows the full ablation (Table 3).

---

## E. What is solid

Worth stating plainly, because most of the paper is in good shape:

- The controlled input-length ablation is genuinely well designed — identical
  model, augmentation, optimiser, seed and split across configurations is exactly
  what the claim needs, and it is stated clearly in both papers.
- The geometric-invariance argument is a real mechanism, not a post-hoc story: it
  predicts the receptive-field coverage numbers, the fiducial-point density
  numbers, and the specific claim that anti-aliasing is load-bearing (naïve
  striding should be *worse*, and it is).
- The label-granularity finding (row 5 vs row 3) is the most publishable result in
  the whole corpus, and it is correctly framed as a measurement artefact rather
  than an algorithmic one.
- The threshold-calibration result has a clean diagnostic (AFIB F1 0.015 → 0.744
  with unchanged AUC) that makes the mechanism unambiguous.
- Limitations are honest — single-seed, the HYP collapse, and the high-frequency
  caveat on the 25 Hz cutoff are all stated rather than buried.

---

## F. Priority order

1. A1 (loss contradiction) and A2 (dropped negation) — both change what the paper claims.
2. A4 (cross-corpus 94.8 % framing) — most likely single cause of a reject.
3. A3 (pp units) and B1 (wrong citation) — cheap, and both are the kind of thing a careful reviewer treats as a signal about the rest.
4. C1/C2 (Kyrgyz terminology and figure numbers) — before the KG dissertation is deposited.
5. D (IEEE keywords, `pp` unit declaration, one figure) — before submitting to EMBC/BHI.
