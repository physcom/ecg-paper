# G3: node-rebuilt signal variants as augmentation, protocol

**Written:** 2026-11-12, before any training run of this experiment.
**Context:** `S1_A0_G1_Experiment_Protocol.md` §5 (parked idea), `G2_OrderFree_RefNode_Protocol.md`.
**Status of the idea:** this is our extrapolation, not the supervisors' method. Their `pipeline/grafic_signal_SNM.py` rebuilds a lead from N reference nodes (`MyMethod` + `linear_interpol`) to show doctors what N nodes preserve, with N ∈ {250, 500, 750, 1000, 1250}; it does not augment. It is run at the student's request on 2026-11-12. The supervisors have not yet been consulted.
**Rule:** every outcome is reported. Settings are not changed after results are seen. Any change is logged in section 7 with its date and reason.

## 1. Why

- This is the most literal reading of the thesis title "reference-node augmentation".
- G1 and G2 tested the nodes as *features*. G3 tests them as a *training-signal transform* for the CNN.
- Experiment 1 found no augmentation effect within about ±0.02 on its co-primary endpoints.
- **Expectation stated in advance:** a null result is the most likely outcome. A null result closes the title-literal reading.

## 2. Design-time check (label-free, done before this protocol was frozen)

The check used 200 random Chapman records (rng 0) and no labels or outcomes. Each lead was rebuilt at 500 Hz from k points by linear interpolation, and both versions went through the CNN's own `_preprocess_single_signal` (0.5–40 Hz bandpass, ×5 decimation, per-lead z-score).

**Median per-lead RMSE, in SD units:**

| k | 62 | 125 | 250 | 500 | 1000 |
|---|---|---|---|---|---|
| reference nodes | 0.79 | 0.59 | 0.46 | 0.34 | 0.24 |
| uniformly spaced samples | 1.20 | 1.03 | 0.73 | 0.31 | 0.08 |

**Where the node-rebuild error sits:**

| k | Nodes inside QRS windows (±50 ms around lead-II R peaks, 13 % of samples) | In-band error inside QRS | Error energy outside 0.5–40 Hz |
|---|---|---|---|
| 250 | 20 % | 57 % | 14 % |
| 500 | 13 % | 72 % | 15 % |
| 1000 | 10 % | 87 % | 19 % |

**Reading:**
- The node rebuild is a strong perturbation, and most of its error lands in the QRS.
- Classes defined by QRS morphology or amplitude (LBBB, RBBB, LVH) are the ones at risk of label damage. Harm is therefore a reportable outcome.
- A likely mechanism: `MyMethod` scores points by geometric path-length excess in (sample, µV) space. On steep QRS slopes, a small geometric deviation is a large amplitude error.

## 3. Arms (arm `none` plus three augmentation arms; seeds 52, 53, 54, 55, 56)

| Arm | Training-time transform |
|---|---|
| `none` | none |
| `g3_node` | with probability 0.5 per sample per draw, the record is replaced by its rebuild from k reference nodes (float64 `MyMethod` port), k drawn uniformly from {250, 500, 750, 1000, 1250} |
| `g3_unif_count` | the same, rebuilt from k uniformly spaced samples (same k values) |
| `g3_unif_rmse` | the same, rebuilt from k′ uniformly spaced samples, where each k′ is calibrated so the median RMSE (section 2 metric) matches the node rebuild at the corresponding k |

**Shared rules for all arms:**
- The k values are the supervisors' own set from `grafic_signal_SNM.py`, so they are not a free choice. The mixing probability 0.5 is fixed now.
- No other augmentation is applied in any arm. In particular, the experiment-1 `extras` steps are off, and the code asserts this.
- Validation and test records are never transformed.

**Rebuild path:**
- raw `.mat` `val` (µV) at 500 Hz, all 5,000 points;
- per lead, keep k points (the two end points are always kept);
- `np.interp` (linear, identical to the supervisors' `linear_interpol` with `kind='slinear'` on these grids);
- then `_preprocess_single_signal`.

Variants are precomputed per record and level, stored as float16, and cached in `results/refnode_cache/g3_<method>_k<k>.npy`.

**Pre-run checks (must pass before any training):**
1. A rebuild that keeps all 5,000 points reproduces the cached training rows (max abs difference < 1e-4 on 50 random rows).
2. Cache row order equals `chapman_record_names.npy` order, which was verified in G1.
3. The k′ calibration is printed and logged in section 7 before training.

## 4. Endpoints and analysis (copied from `RefNode_Experiment_Protocol.md` §4)

**Co-primary endpoints:**
1. in-domain macro-F1 on the Chapman test split;
2. zero-shot macro-AUROC on PTB-XL fold 10.

**Primary comparisons**, paired per seed:
- **P1: `g3_node` − `none`.** Does the transform help?
- **P2: `g3_node` − `g3_unif_rmse`.** Is any effect specific to the reference nodes, rather than to a distortion of the same size?

**Reading fixed in advance:**
- A P1 "improves" counts as a reference-node effect only if P2 is also positive on that endpoint.
- If P1 improves and P2 does not, any rebuild distortion of that size does the same.

**Statistics and decision rule:** as in experiment 1, including its same-sign clarification (§4a there).
- Paired bootstrap, 1,000 resamples, per seed.
- "Improves" needs a positive mean and p < 0.05 in at least 4 of 5 seeds, counting only seeds whose difference has the same sign as the mean.
- "Harms" is the mirror image. Anything else is "no detectable effect".

**Descriptive:**
- `g3_node` − `g3_unif_count`, and each arm − `none`;
- the other metrics: in-domain macro-AUROC and zero-shot macro-F1;
- PTB-XL fold 9 and folds 1–8, plus the across-seed t-test on folds 1–9, as in A0;
- per-class test F1 for LBBB, RBBB, LVH (QRS-defined) and 1AVB, AFIB, AFLT, PAC (P-wave or rhythm).

## 5. What G3 can and cannot show

**It can show:**
- whether training on node-rebuilt variants changes the CNN, in-domain and zero-shot;
- whether any change needs the reference nodes.

**It cannot show:**
- whether other k sets or other probabilities would help. Those are not tuned.
- whether the supervisors would accept this as their method.

## 6. Outputs

**Code:**
- `scripts/g3_build_variants.py` builds the caches, runs the checks and does the calibration.
- New arms in `scripts/refnode_ablation.py`, run with the unchanged driver `scripts/run_refnode_ablation.py`.
- `scripts/g3_report.py` writes `results/g3_summary.json`.

**Run outputs:** runs are written to `models/refnode/<arm>_seed<k>/`.

## 7. Amendment and deviation log

- **2026-11-12, pre-run checks and calibration, before any training run.** Source: `logs/refnode/g3_build_variants.log`, `results/refnode_cache/g3_calibration.json`.
  1. A no-op rebuild reproduces 50 cached rows (max diff 1.7e-5).
  2. On 300 other random rows, each cache's median RMSE against the training cache matches the calibration. For example, node k = 250 gives 0.456 and node k = 1250 gives 0.212.
  3. The calibrated k′ for `g3_unif_rmse`, chosen from a grid of 100…1500 in steps of 10 by closest median RMSE:

     | node k | node RMSE | uniform k′ | uniform RMSE at k′ | uniform RMSE at the same k (`g3_unif_count`) |
     |---|---|---|---|---|
     | 250 | 0.464 | 380 | 0.473 | 0.731 |
     | 500 | 0.338 | 480 | 0.339 | 0.308 |
     | 750 | 0.273 | 540 | 0.276 | 0.148 |
     | 1000 | 0.235 | 590 | 0.234 | 0.084 |
     | 1250 | 0.212 | 620 | 0.210 | 0.055 |

  - **Strength of the count-matched control:** `g3_unif_count` is a much weaker perturbation than `g3_node` at k ≥ 750 and a stronger one at k = 250. This is why P2 uses the RMSE-matched control.
  - All 15 caches were built in 838 s. They are float16 with all values finite.
- **2026-11-12, post-run check of the training transform (after results; it does not change any setting).** Script: `scripts/g3_align_check.py`.
  - The real `NodeArmTrainDataset.collate` was run on a shuffled 3,000-row subset for 10 batches.
  - In each arm, 48 % of rows were swapped.
  - Median per-lead RMSE of the swapped rows against their own originals: node 0.282, unif_rmse 0.281, unif_count 0.157. Unrelated records give 1.415.
  - So each variant belongs to its own record, and the two RMSE-matched arms carry the same distortion.

## 8. Results (2026-11-12, seeds 52–56, all 20 runs exit 0)

**Sources:** `results/g3_summary.json` and `logs/refnode/g3_report.log`. Every run's PTB-XL fold-10 probabilities, re-scored by `g3_report.py`, match the probabilities saved at training time (< 1e-4).

### 8.1 Primary comparisons, co-primary endpoints

Each delta is the mean ± SD over 5 seeds. Seeds are counted as significant only if p < 0.05 and their difference has the same sign as the mean.

| Comparison | Chapman test macro-F1 | PTB-XL fold-10 macro-AUROC |
|---|---|---|
| **P1** `g3_node` − `none` | +0.001 ± 0.008, 1/5: **no detectable effect** | +0.003 ± 0.017, 1/5: **no detectable effect** |
| **P2** `g3_node` − `g3_unif_rmse` | +0.004 ± 0.009, 1/5: **no detectable effect** | −0.005 ± 0.010, 2/5: **no detectable effect** |

Per-seed P1 deltas:
- test F1: +0.005, −0.000, +0.012, −0.003, −0.009;
- fold-10 AUROC: −0.007, −0.008, −0.000, −0.003, +0.032. The positive mean comes from seed 56 alone. In that seed every augmentation arm is +0.03 to +0.04 above `none`, whose run lasted 80 epochs.

**Post hoc 95 % t-CIs across seeds** (t with 4 df on the per-seed deltas; added after results, as in experiment 1):

| Comparison | test macro-F1 | fold-10 macro-AUROC |
|---|---|---|
| P1 | +0.001 [−0.009, +0.011] | +0.003 [−0.018, +0.023] |
| P2 | +0.004 [−0.007, +0.015] | −0.005 [−0.018, +0.008] |

**All other primary-comparison cells:**
- All 16 P1 and P2 cells (4 sets × 2 metrics) give no detectable effect. The nearest miss is P2 on folds 1–8 macro-AUROC: −0.003, 3/5.
- Across all five comparisons in `g3_report.py`, 39 of 40 cells give no detectable effect. The exception is in section 8.3.
- Full per-seed numbers are in `results/g3_summary.json`.

**Reading, as fixed in section 4:**
- P1 is null on both endpoints. Training on node-rebuilt variants does not change the CNN by a detectable amount, in-domain or zero-shot.
- Because P1 is null, P2 has nothing to attribute. P2 is itself null as well.
- The expectation stated in section 1 holds. The title-literal reading ("reference-node augmentation" as a training-signal transform) is closed with a null result. This holds for the supervisors' k set and p = 0.5 only (section 5). The supervisors have not been consulted.

### 8.2 Levels (mean ± SD over seeds 52–56)

| Arm | test F1 | test AUROC | fold-10 F1 | fold-10 AUROC | folds 1–9 AUROC |
|---|---|---|---|---|---|
| `none` | 0.716 ± 0.005 | 0.955 ± 0.009 | 0.518 ± 0.020 | 0.889 ± 0.016 | 0.898 ± 0.013 |
| `g3_node` | 0.717 ± 0.006 | 0.959 ± 0.005 | 0.515 ± 0.014 | 0.892 ± 0.006 | 0.903 ± 0.006 |
| `g3_unif_count` | 0.713 ± 0.009 | 0.961 ± 0.005 | 0.502 ± 0.034 | 0.896 ± 0.007 | 0.907 ± 0.005 |
| `g3_unif_rmse` | 0.714 ± 0.007 | 0.963 ± 0.005 | 0.516 ± 0.017 | 0.896 ± 0.005 | 0.906 ± 0.005 |

Epochs run (early stopping):
- `none`: 48, 56, 52, 37, 80;
- `g3_node`: 41, 61, 56, 40, 56;
- `g3_unif_count`: 34, 54, 35, 40, 40;
- `g3_unif_rmse`: 38, 32, 36, 55, 56.

### 8.3 Descriptive (not primary; not used for any claim)

- **Only one comparison passes the decision rule:** `g3_unif_rmse` − `none` on in-domain test macro-AUROC, +0.008 ± 0.007, 4/5, which meets the "improves" rule.
  - All three augmentation arms raise test AUROC by +0.004 to +0.008 and lower its seed-to-seed SD (0.009 → 0.005).
  - The node arm is the smallest of the three. P2 on test AUROC is −0.004 (2/5), so the node arm is no better than the RMSE-matched uniform rebuild.
  - If this is an effect, it belongs to "any rebuild distortion of this size", not to the reference nodes. It is one of many descriptive tests and is not a finding.
- **PTB-XL folds 1–9, t-test across seeds:**
  - P1: F1 +0.004 (p = 0.74), AUROC +0.005 (p = 0.40);
  - P2: F1 +0.003 (p = 0.78), AUROC −0.003 (p = 0.56).
- **`g3_node` − `g3_unif_count`:** no detectable effect on any set or metric. The count-matched uniform arm is the least stable on zero-shot F1 (fold-10 SD 0.034; seed 52 is −0.089 against `none`).
- **Per-class test F1 (mean over seeds):**

  | Class | `none` | `g3_node` | `g3_unif_count` | `g3_unif_rmse` |
  |---|---|---|---|---|
  | LBBB | 0.687 | 0.701 | 0.669 | 0.691 |
  | RBBB | 0.913 | 0.916 | 0.908 | 0.912 |
  | LVH | 0.521 | 0.521 | 0.518 | 0.518 |
  | 1AVB | 0.698 | 0.695 | 0.665 | 0.678 |
  | AFIB | 0.346 | 0.348 | 0.310 | 0.352 |
  | AFLT | 0.552 | 0.540 | 0.607 | 0.532 |
  | PAC | 0.734 | 0.753 | 0.752 | 0.745 |

  - No drop in the per-class means for LBBB, RBBB or LVH under `g3_node` compared with `none` (the risk named in section 2).
  - Per-class means carry no per-seed test and are not interpreted further.

### 8.4 What this adds to S1, A0, G1 and G2

- Experiment 1 found no augmentation effect within about ±0.02 (t-CI). For the node-rebuild transform, G3 narrows this to about ±0.01 in-domain (test macro-F1 CI [−0.009, +0.011]). Zero-shot, it does not narrow it: the fold-10 AUROC CI is [−0.018, +0.023].
- Taken with G1 and G2, the reference-node selection has not shown a contribution specific to the nodes in any of the three uses tested:
  - stand-alone features (G1 near chance; G2-A uniform samples beat the nodes);
  - a summary added to the CNN head (G2-B; the uniform summary gives the same gain);
  - training augmentation (G3).
