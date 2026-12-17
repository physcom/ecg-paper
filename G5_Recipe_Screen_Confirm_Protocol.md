# G5: training-recipe screen on validation data, then one confirmation on fresh seeds, protocol

**Written:** 2026-11-13, before any G5 model is trained.
**Context:** G4 (`G4_Hybrid_Head_Confirmation_Protocol.md` §7) found no candidate that improves overall. The student asked for a new approach that is not tied to the reference-node method.
**Rule:** every outcome is reported. Settings are not changed after results are seen. Any change is logged in section 8 with its date and reason.

## 1. Why this design

- **Every earlier candidate was judged on test data that had already been looked at.** G5 separates selection from confirmation:
  - **Screening** (seeds 57–61) sees only the Chapman validation split and PTB-XL fold 9. It never computes or prints Chapman test or PTB-XL fold-10 metrics.
  - **Confirmation** retrains the single selected candidate and the baseline on seeds no G5 model has used, and scores the test endpoints once.
- **Size of effect needed.** Across retrained CNNs, the cross-seed SD is about 0.007 on Chapman test macro-F1 and 0.011–0.016 on PTB-XL fold-10 macro-AUROC (none, extras and G3 arms). In G4, a single seed reached p < 0.05 on fold-10 AUROC only at about +0.006 or more. A candidate therefore needs roughly **+0.015 test F1 and +0.02 zero-shot AUROC** to pass the 4-of-5 rule. Small training tweaks are unlikely to reach this. The pool therefore includes model averaging (ensembles), which also reduces seed noise.
- **Not a reference-node method.** Nothing in G5 uses reference nodes. A pass must not be written up as one.

## 2. Baseline

**`extras`**: the same CNN and training as every earlier experiment, plus the `extras` augmentation (time shift ±50 ms, amplitude scale U(0.9, 1.1), 0.5 Hz baseline wander with amplitude U(0, 0.1), Gaussian noise at 20 dB SNR).
- **Why `extras`:** it is the strongest zero-shot recipe on record (mean PTB-XL fold-10 AUROC 0.897 against 0.888 for `none`), with no detectable F1 difference.
- **No rediscovery:** every candidate keeps the `extras` steps, so a pass cannot just rediscover the known `extras` AUROC gain over `none`.

## 3. Candidates (hyperparameters fixed now)

All candidates train with `extras` plus the change listed, and with the same optimiser, schedule, early stopping, loss and split as the baseline.

| ID | Arm | Change on top of `extras` |
|---|---|---|
| C1 | `g5_mixup` | **Mixup**: every training batch, λ ~ Beta(0.2, 0.2), a random permutation π of the batch; x ← λx + (1−λ)x_π, target ← λ·onehot(y) + (1−λ)·onehot(y_π). The loss is the baseline's class-weighted CE with label smoothing 0.1, applied to the soft target. Applied after the `extras` steps. |
| C2 | `g5_ema` | **EMA of weights**: an exponential moving average of all parameters and BN buffers, decay 0.999 per optimiser step. Validation, early stopping, the LR schedule and the saved model all use the EMA weights. |
| C3 | `g5_mask` | **Masking**: with probability 0.5 per record, one random 1-s window (100 samples) is set to 0 on all leads; independently, each lead is set to 0 with probability 0.1, keeping at least one lead. Inputs are z-scored per lead, so 0 is the lead mean. Applied after the `extras` steps. |
| C4 | `g5_all` | C1 + C2 + C3 together (masking, then mixup). |
| C5 | `ens_extras` | **Deep ensemble** of 5 `extras` CNNs: the mean of their softmax outputs. |
| C6 | `ens_all` | Deep ensemble of 5 `g5_all` CNNs. |

**Ensembles and splits.** Members of one ensemble must share one train/val/test split, or one member's training records would sit in another's test set.
- The split seed is therefore separate from the initialisation seed.
- In confirmation, ensemble group g uses split seed g, and its members use init seeds 100·g + m, m = 0…4.
- Member m = 0 is named now as the group's single-model comparator.
- Single-model runs use the same seed for split and init, as in all earlier experiments.

## 4. Stage 1: screening (seeds 57–61, validation data only)

**Runs:** `extras`, C1, C2, C3, C4 on seeds 57–61, 25 runs. Each run is **blind**: no Chapman test or PTB-XL fold-10 metric is computed, printed or saved.

**Screening metrics, per run:**
- Chapman validation macro-F1 and macro-AUROC;
- PTB-XL fold 9 (n = 2,083) macro-F1 and macro-AUROC.

**Paired differences** against `extras` on the same seed, averaged over the 5 seeds:
- **C1–C4:** Δ val F1, Δ val AUROC, Δ fold-9 F1, Δ fold-9 AUROC.
- **C5 and C6 (leave-one-out):** for each seed s, the mean softmax of the 4 other seeds' models (`extras` for C5, `g5_all` for C6) against the `extras` model of seed s.
  - These use fold 9 only: models with different splits cannot be averaged on Chapman validation data.
  - In screening the ensemble has 4 members; in confirmation it has 5.

**Eligibility:**
- **C1–C4:** mean Δ val F1 > 0, mean Δ fold-9 AUROC > 0, mean Δ fold-9 F1 ≥ 0, and mean Δ val AUROC ≥ 0.
- **C5–C6:** mean Δ fold-9 AUROC > 0 and mean Δ fold-9 F1 > 0.

**Score.** The fraction of the needed effect reached on the weaker endpoint:
- **C1–C4:** score = min(Δ val F1 / 0.015, Δ fold-9 AUROC / 0.02).
- **C5–C6:** score = min(Δ fold-9 F1 / 0.015, Δ fold-9 AUROC / 0.02).

**Selection:**
- The eligible candidate with the highest score is the **winner**. Ties are broken by the lower cost, so C1–C4 come before C5–C6.
- **Stop rule:** if no candidate is eligible, or the winner's score is below 0.5, G5 stops. No confirmation is run, and the result is reported as "no candidate worth confirming".
- Only one candidate is confirmed.

## 5. Stage 2: confirmation (fresh seeds 62–66)

- **Single-model winner (C1–C4):** the winner and `extras` on seeds 62–66, 10 runs.
- **Ensemble winner (C5 or C6):** 5 groups (split seeds 62–66) × 5 members of the ensemble recipe, 25 runs.
  - For C5, the comparator is member 0 of each group.
  - For C6, the comparator is an `extras` model trained on the group's split seed with init seed 100·g, 5 more runs.

**Co-primary endpoints:** Chapman test macro-F1 and PTB-XL fold-10 macro-AUROC.

**Statistics:** as in all earlier experiments, a paired bootstrap per seed or group with 1,000 resamples (`refnode_report.paired`).
- "Improves": a positive mean and p < 0.05 in at least 4 of 5, counting only seeds whose difference has the sign of the mean.
- "Harms" is the mirror image.

**"Improves overall".** Both must hold:
1. "improves" on **both** co-primary endpoints;
2. no "harms" on any set (Chapman test; PTB-XL fold 10, fold 9, folds 1–8) or metric (macro-F1, macro-AUROC).

**Outcomes:**
- **Both hold:** the candidate may go to the web app and a paper, described by what it is (e.g. "an ensemble of five CNNs").
- **Only condition 1 holds:** it is reported as confirmed with the trade-off stated and is not called an overall improvement.
- **Otherwise:** not confirmed. G5 ends.

## 6. Descriptive (no claims)

- Cross-seed 95 % t-CIs for every comparison.
- Per-class test F1.
- Expected calibration error.
- The screening table for all candidates, including those not selected.

## 7. Outputs

- **Code:** `ML/ekg/scripts/refnode_ablation.py`, with the arms `g5_*`, `--blind`, `--split-seed`, and EMA support in `training/ecg_cnn_pytorch.py` (off by default; earlier arms unchanged). Also `scripts/g5_screen.py` and `scripts/g5_confirm.py`. The screening runs used `scripts/run_refnode_ablation.py --blind`; the ensemble confirmation runs used `scripts/g5_confirm_runs.sh <stream 0|1|2>`, added after the runs.
- **Runs:** `models/refnode/<arm>_seed<k>/`; logs in `logs/refnode/`.
- **Summaries:** `results/g5_screen_summary.json` and `results/g5_confirm_summary.json`.

## 8. Amendment and deviation log

(empty)

## 9. Stage 1 results (screening finished 2026-11-13)

- **All 25 blind runs** (`extras`, C1–C4 × seeds 57–61) finished. No Chapman test or PTB-XL fold-10 metric was computed: in blind mode the trainer does not save test logits.
- **Script:** `scripts/g5_screen.py`. **Summary:** `results/g5_screen_summary.json`.

**Levels (mean over seeds 57–61):**

| Arm | Val F1 | Val AUROC | Fold-9 F1 | Fold-9 AUROC |
|---|---|---|---|---|
| `extras` | 0.7181 | 0.9632 | 0.5201 | 0.9073 |
| `g5_mixup` | 0.7212 | 0.9617 | 0.5173 | 0.9005 |
| `g5_ema` | 0.7220 | 0.9590 | 0.5453 | 0.8980 |
| `g5_mask` | 0.7149 | 0.9639 | 0.5422 | 0.9064 |
| `g5_all` | 0.7236 | 0.9632 | 0.5349 | 0.9023 |

**Candidates (mean paired Δ against `extras`):**

| ID | Δ val F1 | Δ val AUROC | Δ fold-9 F1 | Δ fold-9 AUROC | Eligible | Score |
|---|---|---|---|---|---|---|
| C1 mixup | +0.0031 | −0.0015 | −0.0028 | −0.0068 | no | −0.34 |
| C2 EMA | +0.0039 | −0.0042 | +0.0252 | −0.0093 | no | −0.47 |
| C3 masking | −0.0032 | +0.0007 | +0.0220 | −0.0009 | no | −0.21 |
| C4 all three | +0.0055 | −0.0000 | +0.0148 | −0.0050 | no | −0.25 |
| C5 ensemble of `extras` (LOO, 4 members) | – | – | +0.0185 | +0.0139 | yes | **+0.70** |
| C6 ensemble of `g5_all` (LOO, 4 members) | – | – | +0.0204 | +0.0064 | yes | +0.32 |

**Selected: C5, the ensemble of 5 `extras` CNNs.** Its score of 0.70 is at least 0.5, so it goes to confirmation (section 5).
- **Confirmation runs:** `extras_split{g}_init{100g+m}` for g = 62–66 and m = 0–4, 25 runs. The comparator is member m = 0.
- **Descriptive:**
  - Every single-model tweak has a negative mean Δ on fold-9 AUROC, from −0.001 to −0.009.
  - EMA and masking raise mean fold-9 F1 by about +0.02. This is untested and is not carried forward.

## 10. Stage 2 results (confirmation finished 2026-11-13)

**Outcome: C5 improves overall** (the first outcome in section 5). Both conditions hold:
- **Condition 1:** "improves" on both co-primary endpoints.
  - Chapman test macro-F1: +0.014, 4/5.
  - PTB-XL fold-10 macro-AUROC: +0.019, 4/5.
- **Condition 2:** no "harms" on any of the 8 set × metric cells. Six cells are "improves" and two are null (fold-10 F1 at 1/5, fold-9 F1 at 3/5).

**Material:**
- 25 `extras` CNNs `extras_split{g}_init{100g+m}`, g = 62–66, m = 0–4, all exit 0.
- The members of each group share one split; the script asserts identical test indices and identical PTB-XL labels.
- The comparator is member m = 0 of each group, named in section 3 before any run.
- **Script:** `scripts/g5_confirm.py --winner C5`. **Summary:** `results/g5_confirm_summary.json`.

### 10.1 Levels (mean ± SD over the 5 groups)

| | Test F1 | Test AUROC | Fold-10 F1 | Fold-10 AUROC | Fold-9 F1 | Fold-9 AUROC | Folds 1–8 F1 | Folds 1–8 AUROC |
|---|---|---|---|---|---|---|---|---|
| single CNN (member 0) | 0.713 ± 0.005 | 0.955 ± 0.003 | 0.519 ± 0.010 | 0.892 ± 0.006 | 0.528 ± 0.011 | 0.897 ± 0.009 | 0.534 ± 0.008 | 0.900 ± 0.006 |
| ensemble of 5 | 0.727 ± 0.009 | 0.967 ± 0.003 | 0.525 ± 0.007 | 0.910 ± 0.006 | 0.545 ± 0.012 | 0.918 ± 0.006 | 0.543 ± 0.006 | 0.919 ± 0.004 |

The single-CNN levels are consistent with the earlier `extras` runs (test F1 0.712, fold-10 AUROC 0.897 on seeds 42–46).

### 10.2 Comparisons (ensemble − member 0)

| Set | Metric | Δ | 95 % t-CI | Sig. | Verdict | Per group (Δ, p) |
|---|---|---|---|---|---|---|
| test * | F1 | +0.0142 | [+0.0072, +0.0213] | 4/5 | **improves** | 62 +0.006 (0.096); 63 +0.013 (0.002); 64 +0.020 (0.000); 65 +0.018 (0.000); 66 +0.014 (0.000) |
| test | AUROC | +0.0119 | [+0.0054, +0.0184] | 5/5 | improves | all p ≤ 0.048 |
| fold 10 | F1 | +0.0067 | [−0.0080, +0.0214] | 1/5 | null | 62 −0.007; 63 +0.011; 64 +0.022 (0.000); 65 −0.004; 66 +0.012 |
| fold 10 * | AUROC | +0.0188 | [+0.0062, +0.0315] | 4/5 | **improves** | 62 +0.020; 63 +0.022; 64 +0.029; 65 +0.021 (all 0.000); 66 +0.002 (0.594) |
| fold 9 | F1 | +0.0163 | [+0.0118, +0.0209] | 3/5 | null (CI excludes 0, but 3/5) | |
| fold 9 | AUROC | +0.0207 | [+0.0075, +0.0340] | 4/5 | improves | |
| folds 1–8 | F1 | +0.0095 | [+0.0022, +0.0169] | 4/5 | improves | |
| folds 1–8 | AUROC | +0.0197 | [+0.0111, +0.0284] | 5/5 | improves | |

`*` marks a co-primary endpoint. The verdicts follow the 4-of-5 rule only.
- **The fold-9 rows are not independent evidence.** PTB-XL fold 9 was the screening set that selected C5. On fresh seeds it still serves the harm check (condition 2), but its "improves" cell should not be counted as confirmation.
- The co-primary verdicts use Chapman test and PTB-XL fold 10, which screening never scored, so this does not affect them.

### 10.3 Descriptive (no claims)

- **Expected calibration error** (15 bins, top label) is higher for the ensemble on Chapman test (0.145 → 0.167) and roughly unchanged on PTB-XL (fold 10: 0.126 → 0.125).
  - A likely reason: label smoothing 0.1 already makes each CNN under-confident, and averaging makes the outputs less confident still.
  - Not tested. If calibrated probabilities are needed, temperature scaling on the validation split is the usual fix.
- **Per-class test F1:** every one of the 11 classes is higher for the ensemble. The largest differences are LVH (+0.028), SBRAD (+0.023), SARRH (+0.022) and LBBB (+0.021). These are untested means.
- **One group misses on each co-primary endpoint:**
  - group 62 on test F1 (+0.006, p 0.096);
  - group 66 on fold-10 AUROC (+0.002, p 0.594).
  The 4-of-5 rule allows one miss per endpoint, and here both endpoints use that allowance.

### 10.4 Reading and naming

- **What it is:** a 5-CNN deep ensemble of the standard `extras` training recipe improves in-domain F1 and AUROC and zero-shot PTB-XL AUROC over a single CNN, and does not harm any metric. This is the first candidate in the project that meets "improves overall".
- **What it is not:**
  - It is not a reference-node result.
  - It is not a new architecture: deep ensembles are a standard technique (Lakshminarayanan et al., 2017).
  - The contribution is the confirmation design (blind validation screening, then a single test on fresh seeds) and the measured size of the gain on this task.
- **Cost:** 5× the training and 5× the inference compute of one CNN.
- **Scope:** 12 leads, 100 Hz, the 11-class intersection task. The deployed web app uses a different model (lead I, 67 multi-label findings), so this result does not transfer to it without retraining in that setting.

## 11. Use in the web app (2026-11-13, at the student's request)

**Deployed:** the student chose a separate "12-lead mode" in `ecg-webapp`.
- It ships **group 62**, the first confirmation group, fixed by position and not by score.
- Its five members are exported to one ONNX graph that outputs the log of their mean softmax (`ML/ekg/scripts/export_12lead_ensemble.py` → `ecg-webapp/model_12lead/`).

**This group's numbers:**
- Chapman test macro-F1 0.713 (member 0: 0.707) and AUROC 0.968.
- PTB-XL fold-10 AUROC 0.915 (member 0: 0.896).
- It is the group whose test-F1 gain was not significant (+0.006, p = 0.096). That is reported, not worked around.

**Checks** (`ecg-webapp/model_12lead/MODEL_CARD.md`):
- The app's own loader and preprocessing reproduce the ensemble's saved outputs to within 6e-5 on 20 Chapman test files and 20 PTB-XL fold-10 files (`scripts/check_12lead_app_parity.py`).
- A full Docker run on a fresh database checked the upload, the render and the PDF in both modes.
