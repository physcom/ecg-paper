# IEEE Conference Submission — README

**Paper:** *Dataset Shift and Lead Reduction in a Compact 12-Lead ECG
Classifier: A Leakage-Audited, Multi-Seed Study*
**Target venue:** IISEC 2027 (Ankara, hybrid). Paper deadline **29 November 2026**,
max 6 pages, IEEE conference template, submitted through EasyChair.

> **Rewritten on 2026-11-11.** The earlier version of this paper (anti-aliased
> decimation, 88.43 → 97.34 %, PTB-XL macro-AUC 0.838 / 0.948) reported numbers
> from a pipeline that leaked test data. Those numbers were withdrawn on
> 2026-09-25 (see `ML/ekg/training/MSC_RESEARCH_PLAN.md` §2). Do not reuse
> them in any submission.

## What the paper reports

All numbers are mean ± SD over seeds 42–46, from the corrected pipeline.

1. **Audit.** The earlier pipeline augmented before the train/test split and used a
   wrong hand-written SNOMED map. After the fixes, the same augmentation has no
   measurable effect (lead-I macro-AUROC 0.908 → 0.912).
2. **Dataset shift (Chapman–Shaoxing/Ningbo → PTB-XL, 11 shared findings).**
   Macro-AUROC is 0.950 ± 0.004 in-domain and 0.888 ± 0.011 zero-shot.
   Fine-tuning reaches 0.959 ± 0.003, against 0.943 ± 0.006 from scratch. The
   pre-training gain is significant in 4 of 5 seeds (paired bootstrap).
3. **Lead reduction (67 multi-label findings).** Three leads (I, II, V2) cost
   0.005 macro-AUROC and lead I alone costs 0.045, mostly in morphology, MI
   and STTC. Single-lead ECE is 1.60× the 12-lead value before temperature
   scaling and 1.26× after.

## Files

| File | Role |
|---|---|
| `EKG_IEEE_Submission.tex` | **Main submission.** Single-file LaTeX with inline bibliography. |
| `Figure_lead_reduction.png` | Fig. 1. Upload it next to the `.tex`. |
| `generate_lead_reduction_figure.py` | Redraws Fig. 1 from `ML/ekg/results/e3_lead_calibration_5seeds.json`. |
| `EKG_IEEE_Submission.docx`, `generate_ieee_submission_docx.py` | **Stale.** They still carry the withdrawn paper. Do not submit them. |
| `EKG_Conference_Paper.*`, `EKG_Conference_Presentation*.pptx` | **Stale.** May 2026 conference material with withdrawn numbers. |

## Where each number comes from (`Documents/ML/ekg`)

| Paper item | Source |
|---|---|
| Table I, rows "Zero-shot", "Scratch", "Pre-tr. + FT"; all paired-bootstrap Δ and p | `results/h1_pretrain_vs_scratch.json`, `results/h1_zeroshot_vs_ft.json`, `results/h1_super5_*.json` |
| Table I, row "In-domain" | `models/v2/models_v2_lead12_augon_len1000_{intersection,super5}_seed4?/metadata.json` (`f1_macro`, `macro_auroc`) |
| Split sizes, PTB-XL fold sizes, fine-tuning hyperparameters | the same `metadata.json` files (`dataset_stats`, `fine_tune_data`, `fine_tune_hparams`) |
| Table II, Fig. 1, ECE ratios | `results/e3_lead_calibration_5seeds.json`, `results/e3_lead_calibration_seed42.json` |
| Audit: augmentation on/off | `models/v2/models_v2_lead1_aug{on,off}_len1000_seed42/metadata.json` |
| Method section | `training/ecg_cnn_pytorch.py` (preprocessing, `ECGCNN`, losses, optimiser), `scripts/finetune_*_ptb_xl.py`, `scripts/paired_bootstrap.py`, `scripts/lead_calibration_report.py` |

All references were checked against Crossref or DataCite on 2026-11-11. The one
exception is Guo et al. 2017, which is published in PMLR and has no DOI.

## Compile

No LaTeX is installed on this machine, so the file has **not been compiled**.
Use Overleaf: create a blank project, upload `EKG_IEEE_Submission.tex` and
`Figure_lead_reduction.png`, then compile twice. No `.bib` file is needed.

## Pre-submission checklist

| ✓ | Item |
|---|------|
| ☐ | PDF compiles on Overleaf; page count ≤ 6 (expected about 4–5). |
| ☐ | Affiliation is Kyrgyz–Turkish Manas University. The Manas master's rule requires the university's address and the student as first author, unless the paper is co-written with the advisor. |
| ☑ | Co-author Assoc. Prof. Dr. Rayimbek Sultanov (co-supervisor): department and e-mail added from his Manas profile (bvsis.manas.edu.kg/rayimbek.sultanov). |
| ☐ | Ask whether the scientific supervisor, Assoc. Prof. Dr. Bakyt Sharshenbaev, should also be an author. |
| ☐ | The audit section cites the TURKWAI 2026 paper (Proceedings Book pp. 313–317) and withdraws its results and its references [8] and [9]. Ask the supervisors whether to also send the TURKWAI organisers a correction. |
| ☐ | Add ORCID if EasyChair asks; do not put a placeholder in the PDF. |
| ☐ | Check IISEC's policy on disclosing AI-assisted writing. |
| ☐ | Camera-ready (after the 31 Dec 2026 decision, due 17 Jan 2027): switch to `\documentclass[conference,final]{IEEEtran}` and complete the IEEE copyright form. |
| ☐ | Presentation on 28–30 Jan 2027, in person or online. For the Manas requirement, the student must present it. |

## Reproducibility

Code is in `Documents/ML/ekg` (repository link to be added):
`training/ecg_cnn_pytorch.py`, `training/snomed_labels.py`,
`training/intersection_mapping.py`, `scripts/finetune_intersection_ptb_xl.py`,
`scripts/finetune_ptb_xl.py`, `scripts/paired_bootstrap.py`,
`scripts/lead_calibration_report.py`. Both datasets are public on PhysioNet.
