# Reference-node augmentation experiment: protocol

**Written:** 2026-11-11, before any run of this experiment.
**Purpose:** test, on the corrected (leakage-free) pipeline, whether the
reference-node (support-node) augmentation named in the thesis title improves a
12-lead ECG classifier, in-domain and under dataset shift. Every outcome,
including no effect or harm, will be reported as it comes out. The results feed
the RU/KG journal articles. They are not part of the IISEC 2027 paper.

## 1. Why this experiment is needed

- No valid run has ever used the reference-node method. The pre-2026-09-25
  results came from a leaky pipeline whose augmentation was amplitude/noise/shift
  oversampling, not support nodes.
- A probe of `ML/ekg/files/augmentation.py` on 200 real Chapman records (2026-11-11)
  found:
  - the support-node step is deterministic (one fixed output per record);
  - 3 % of records return a wrong output length (no-fiducial fallback);
  - each lead is warped separately, which shifts R peaks between leads by more
    than 10 ms in 20.5 % of records;
  - QRS is always lengthened (median +7.6 %) and PR too (median +3.8 %).
- The method's source is to be confirmed with the supervisors (Doç. Dr. Bakyt
  Sharshenbaev, Doç. Dr. Rayimbek Sultanov). The two references previously cited
  for it do not exist.

## 2. Task, data, model (fixed for every arm)

- **Data:** the Chapman–Shaoxing/Ningbo corpus with the corrected pipeline:
  - CinC 2021 label map, duplicates removed;
  - record-level split before any augmentation;
  - training split capped at 5,000 records per class; validation and test at
    natural prevalence.
- **Task:** 11-label intersection (SR, SBRAD, STACH, SARRH, AFIB, AFLT, 1AVB,
  RBBB, LBBB, LVH, PAC), single-label, 12 leads, 100 Hz (1,000 samples).
- **Model and training:** `ECGCNN` (3.72 M parameters) with the unchanged
  `train_model` (AdamW 1e-3, batch 128, at most 100 epochs, early stopping on
  validation macro-F1, patience 10).
- **Seeds:** 42, 43, 44, 45, 46. A seed fixes the split, the initialisation and
  the augmentation draws. All arms of one seed share the same split and test
  records.
- **Code revision:** every arm is run by the same new runner
  (`ML/ekg/scripts/refnode_ablation.py`) on the same code state.

## 3. Arms

Augmentation is applied on the fly to the **training split only**. The runner
checks this with an assertion: the augmenting loader is only ever built for
the training dataset.

| Arm | Augmentation per training draw |
|---|---|
| `none` | none |
| `mild` | the pipeline default: amplitude × U(0.9, 1.1), Gaussian noise σ = 0.01, circular shift ≤ ±2 % shared across leads |
| `extras` | the non-node steps of the original `augment_full_pipeline`, in its order: time shift ±50 ms with edge padding, amplitude × U(0.9, 1.1), baseline wander (0.5 Hz, amplitude U(0, 0.1)), Gaussian noise at 20 dB SNR |
| `refnode_orig` | original support-node warp, then the `extras` steps |
| `refnode_corr` | corrected support-node warp, then the `extras` steps |

**Original support-node warp** (`refnode_orig`): a port of
`SupportNodeAugmenter.augment_with_support_nodes`.
- Fiducial points (P, Q, R, S, T) are detected on **each lead separately** with
  the original `FiducialPointDetector`.
- Each segment (P→Q, Q→S, S→T, T→next P) is stretched as if 5 (QRS) or 3
  (other) support nodes were inserted at 500 Hz, which is a factor
  (L + n/5)/L for a segment of L samples at 100 Hz.
- The lead is then resampled to its original length with cubic (Catmull–Rom)
  interpolation, the same interpolation used by the corrected warp.
- The output is deterministic, so it is computed once per record.
- Two documented deviations, both needed for the code to run:
  1. the no-fiducial fallback returns the lead unchanged instead of a longer
     array;
  2. a segment that overlaps an earlier one is skipped.

**Corrected support-node warp** (`refnode_corr`): the same idea with the
probe's three defects fixed.
- Fiducial points are detected once on **lead II** and the same time warp is
  applied to all 12 leads, so inter-lead timing is preserved.
- Each segment gets a **random** stretch on every draw, so the method actually
  produces variety: QRS × U(0.92, 1.08), other segments × U(0.96, 1.04). These
  magnitudes match the probe's median QRS (+7.6 %) and PR (+3.8 %) changes, but
  are symmetric instead of always lengthening.
- The warped lead set is resampled to 1,000 samples with cubic (Catmull–Rom)
  interpolation.
- Pre-run check on 150 records (2026-11-11):
  - the original port reproduces the original's behaviour at 100 Hz (median QRS
    +10 %, inter-lead R-peak shift above 10 ms in 17 % of records);
  - the corrected warp keeps leads aligned (residual 4.7 %, which is detection
    jitter of one 10-ms sample);
  - an identity warp reproduces the input exactly.

## 4. Endpoints and analysis

- **Co-primary endpoints:**
  1. in-domain macro-F1 on the Chapman test split;
  2. zero-shot macro-AUROC on PTB-XL fold 10 (n = 2,085, cached 12-lead
     intersection set).
- **Secondary:** in-domain macro-AUROC, zero-shot macro-F1, per-class F1 for the
  duration-defined classes (1AVB, RBBB, LBBB).
- **Primary comparisons, paired per seed:**
  - `refnode_orig` vs `extras`;
  - `refnode_corr` vs `extras`.
  
  These isolate the support-node step, because the arms differ only in that step.
- **Context comparisons:** each augmentation arm vs `none`; `refnode_corr` vs
  `refnode_orig`.
- **Statistics:**
  - paired bootstrap, 1,000 record-level resamples of the same test records,
    two-sided p per seed (`scripts/paired_bootstrap.py` logic);
  - mean ± SD of the per-seed differences.
- **Decision rule (fixed now):** an arm "improves" an endpoint only if the mean
  difference is positive **and** p < 0.05 in at least 4 of 5 seeds. "Harms" is
  the mirror image. Anything else is "no detectable effect".
- **No tuning on test data.** Augmentation magnitudes are fixed above and are not
  changed after seeing results. If they are ever changed, that is a new,
  separately reported experiment.

## 4a. Amendment log

- **2026-11-11, implementation only.** The augmentation for `extras`, `refnode_orig` and `refnode_corr` moved from NumPy on the CPU to PyTorch on the GPU, because the GPU sat at 13 % utilisation waiting for CPU augmentation.
  - **What did not change:** the mathematics, magnitudes and random-parameter draws. The GPU path reproduces the NumPy reference within float32 rounding (max abs difference 3 × 10⁻⁴ on signals up to 14).
  - **Runs affected:** seed 42 had already run on the CPU for all three arms, and extras seed 43 was partly run. Those results were seen (seed 42 only) and are archived in `models/refnode/_archive_cpu_aug/`. They are not used in the analysis.
  - **Reruns:** all three arms are rerun on the GPU code for every seed, so all seeds share one implementation.
  - **Unaffected:** `none` and `mild` do not use this code, so their runs stand.
  - **Not changed after seeing results:** no setting.
- **2026-11-11, clarification after the results.** Section 4 does not say whether a seed with p < 0.05 counts towards the decision rule when its difference has the sign opposite to the mean.
  - `scripts/refnode_report.py` counts only seeds whose difference has the same sign as the mean. The analysis uses this reading.
  - **Primary comparisons:** no verdict changes under either reading.
  - **Context comparisons:** two cells change. Both are reported in the article.

    | Comparison | Endpoint | Same-sign reading | Literal reading |
    |---|---|---|---|
    | `refnode_corr` − `none` | Chapman macro-F1 | no detectable effect | harms |
    | `refnode_corr` − `refnode_orig` | Chapman macro-AUROC | no detectable effect | improves |
- **Post hoc additions (not in this protocol):**
  - 95 % t-intervals of the mean per-seed difference;
  - the share of identity warps (original: 1.45 % of leads; corrected: 0.20 % of records).

## 5. Outputs

- Per run, `ML/ekg/models/refnode/<arm>_seed<k>/`, containing:
  - `metadata.json`;
  - `predictions.npz` (Chapman validation and test logits);
  - `ptbxl_zeroshot.npz` (`ecg_id`, `y`, `pre_probs`).
- Summary: `ML/ekg/results/refnode_ablation_summary.json`, written by
  `scripts/refnode_report.py`.
