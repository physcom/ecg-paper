# G4: confirmation of the length-summary hybrid head on fresh seeds, protocol

**Written:** 2026-11-12, before any G4 head is fitted.
**Context:** `G2_OrderFree_RefNode_Protocol.md` §7–§8 (the post hoc `logreg_hybrid_uniform` check), `G3_NodeRebuild_Augmentation_Protocol.md`.
**Rule:** every outcome is reported. Settings are not changed after results are seen. Any change is logged in section 6 with its date and reason.

## 1. Why

- **The request.** On 2026-11-12 the student asked for one solution that improves overall, to put into the web app and a paper.
- **The only candidate on record** that met "improves" on both co-primary endpoints is the G2 post hoc head on [CNN 128-d embedding ‖ 264-d uniform500 length summary], compared with a logistic head on the CNN 128-d embedding alone (`cnn128`). On seeds 47–51:
  - test macro-F1: +0.016, 5/5 seeds;
  - PTB-XL fold-10 macro-AUROC: +0.007, 4/5 seeds.
- **Why it needs confirming before any use:**
  - It was post hoc.
  - Its AUROC result sits exactly on the 4/5 boundary.
  - Its zero-shot macro-F1 was slightly negative on every PTB-XL set.
  - The node-summary hybrid, compared with the CNN's own head, met "harms" on folds 1–8 F1.
- G4 re-runs the same heads, unchanged, on CNNs no hybrid head has seen. This is a confirmation, not a search.

## 2. Material (nothing new is trained)

- **CNNs:** the G3 `none` runs `models/refnode/none_seed{52..56}/`. They are trained exactly like the G2 CNNs (seeds 47–51) and have never had a hybrid head fitted.
- **Summaries:** the cached G2 files `results/refnode_features/summary_{uniform500,node500}_{chapman,ptbxl_fold10,ptbxl_fold9,ptbxl_fold1to8}.npy`, unchanged.
  - Per lead: the edge and chord lengths of the polyline, divided by their sum.
  - Then 11 quantiles of the edges and 11 of the chords: 264 values over 12 leads.
- **Split:** `followup_s1_a0.split_indices(y, seed)`. The saved test labels and logits must be reproduced; the code asserts this.

## 3. Heads (as in `g2_classifiers.py`, unchanged)

All heads are logistic regression with `class_weight="balanced"` and `max_iter=5000`.
- **Inputs:** standardised on the training split.
- **C:** chosen on validation macro-F1 from {1e-3 … 10}, extended ×10 toward an edge optimum, at most 3 times.

| Head | Input |
|---|---|
| `cnn` | the CNN's own softmax head (no fit) |
| `cnn128` | CNN 128-d embedding |
| `hybrid_uniform` | CNN 128-d ‖ uniform500 summary |
| `hybrid_node` | CNN 128-d ‖ node500 summary |

## 4. Endpoints, comparisons, decision rule

**Co-primary endpoints** (as in all experiments since experiment 1):
1. Chapman test macro-F1;
2. PTB-XL fold-10 macro-AUROC.

**Statistics:** paired bootstrap per seed, 1,000 resamples (`refnode_report.paired`).
- "Improves" needs a positive mean and p < 0.05 in at least 4 of 5 seeds, counting only seeds whose difference has the same sign as the mean.
- "Harms" is the mirror image.

**Primary comparison H:** `hybrid_uniform` − `cnn128`.

**"Improves overall", fixed now.** Both conditions must hold:
1. H is "improves" on **both** co-primary endpoints;
2. no comparison of `hybrid_uniform` against `cnn128` **or** against `cnn` is "harms" on any set (test, PTB-XL fold 10, fold 9, folds 1–8) or metric (macro-F1, macro-AUROC).

**Possible outcomes:**
- **Both hold:** the hybrid head may be used in the web app and reported as confirmed, described as "a length-distribution summary added to the CNN head".
- **Only condition 1 holds:** it is reported as confirmed with a stated trade-off and is **not** called an overall improvement.
- **Otherwise:** it is reported as not confirmed. No other candidate is tried on seeds 52–56.

**Descriptive** (no claims):
- `hybrid_node` − `cnn128`;
- `hybrid_node` − `hybrid_uniform`;
- `hybrid_uniform` − `cnn`;
- folds 1–9 t-test across seeds;
- per-class test F1.

**Naming rule for any write-up.** G2 already showed the node summary adds nothing over the uniform one. A gain here is therefore not a reference-node gain and must not be written as one.

## 5. Outputs

- **Script:** `scripts/g4_hybrid_confirm.py`. Per seed it writes `results/refnode_features/g4_seed<k>.npz`; the summary goes to `results/g4_summary.json`.
- **Log:** `logs/refnode/g4.log`.

## 6. Amendment and deviation log

(empty)

## 7. Results (run finished 2026-11-12)

**Outcome: not confirmed** (the third outcome in section 4). Neither condition holds:
- **Condition 1 fails.** H improves Chapman test macro-F1 (+0.016, 5/5) but not PTB-XL fold-10 macro-AUROC (+0.001, 1/5).
- **Condition 2 fails.** `hybrid_uniform` against the CNN's own head (`cnn`) is "harms" on PTB-XL folds 1–8 macro-F1 (−0.008, 4/5).

As section 4 requires, no other candidate is tried on seeds 52–56. Nothing goes into the web app or a paper as an "overall improvement".

**Sanity checks:**
- The saved test labels and logits were reproduced for all five seeds; the asserts passed.
- The `cnn` levels equal the G3 `none` levels (0.716 / 0.955 / 0.518 / 0.889 / 0.898), as they must, because they are the same models.
- No convergence warnings. C extensions: one, `cnn128` at seed 53. Chosen C per seed:

| Seed | `cnn128` | `hybrid_uniform` | `hybrid_node` |
|---|---|---|---|
| 52 | 1 | 1 | 0.1 |
| 53 | 0.001 (1 ext.) | 0.1 | 0.01 |
| 54 | 0.01 | 1 | 0.1 |
| 55 | 0.01 | 0.1 | 0.1 |
| 56 | 0.1 | 0.1 | 0.1 |

### 7.1 Levels (mean ± SD over seeds 52–56)

| Head | Test F1 | Test AUROC | Fold-10 F1 | Fold-10 AUROC | Fold 9 F1 | Fold 9 AUROC | Folds 1–8 F1 | Folds 1–8 AUROC |
|---|---|---|---|---|---|---|---|---|
| `cnn` | 0.716 ± 0.005 | 0.955 ± 0.009 | 0.518 ± 0.020 | 0.889 ± 0.016 | 0.534 ± 0.014 | 0.896 ± 0.012 | 0.535 ± 0.017 | 0.898 ± 0.013 |
| `cnn128` | 0.724 ± 0.008 | 0.956 ± 0.010 | 0.506 ± 0.012 | 0.900 ± 0.013 | 0.525 ± 0.005 | 0.906 ± 0.008 | 0.531 ± 0.013 | 0.905 ± 0.010 |
| `hybrid_uniform` | 0.739 ± 0.007 | 0.956 ± 0.008 | 0.504 ± 0.011 | 0.901 ± 0.012 | 0.521 ± 0.003 | 0.905 ± 0.009 | 0.527 ± 0.011 | 0.903 ± 0.011 |
| `hybrid_node` | 0.738 ± 0.007 | 0.957 ± 0.010 | 0.513 ± 0.009 | 0.904 ± 0.014 | 0.527 ± 0.008 | 0.906 ± 0.008 | 0.532 ± 0.012 | 0.905 ± 0.009 |

`cnn128` against `cnn` was not a planned comparison. The folds 1–8 F1 gap between them (0.535 vs 0.531) is shown as a level only and is not attributed to anything.

### 7.2 All comparisons

Each row gives the mean Δ (b − a), the cross-seed 95 % t-CI, the number of seeds with p < 0.05 in the sign of the mean, and the verdict. `*` marks a co-primary endpoint. The verdict follows the 4-of-5 rule only; a CI that excludes zero does not change it, in either direction.

**H: `hybrid_uniform` − `cnn128` (primary)**

| Set | Metric | Δ | 95 % t-CI | Sig. | Verdict |
|---|---|---|---|---|---|
| test * | F1 | +0.0157 | [+0.0070, +0.0243] | 5/5 | **improves** |
| test | AUROC | +0.0002 | [−0.0059, +0.0064] | 2/5 | null |
| fold 10 | F1 | −0.0022 | [−0.0153, +0.0109] | 1/5 | null |
| fold 10 * | AUROC | +0.0014 | [−0.0046, +0.0074] | 1/5 | null |
| fold 9 | F1 | −0.0035 | [−0.0093, +0.0024] | 0/5 | null |
| fold 9 | AUROC | −0.0006 | [−0.0078, +0.0065] | 1/5 | null |
| folds 1–8 | F1 | −0.0038 | [−0.0091, +0.0016] | 1/5 | null |
| folds 1–8 | AUROC | −0.0016 | [−0.0069, +0.0038] | 1/5 | null |

**`hybrid_uniform` − `cnn` (counts toward condition 2)**

| Set | Metric | Δ | 95 % t-CI | Sig. | Verdict |
|---|---|---|---|---|---|
| test * | F1 | +0.0234 | [+0.0144, +0.0323] | 5/5 | improves |
| test | AUROC | +0.0018 | [−0.0047, +0.0082] | 2/5 | null |
| fold 10 | F1 | −0.0135 | [−0.0298, +0.0029] | 3/5 | null (near miss toward harm) |
| fold 10 * | AUROC | +0.0125 | [+0.0036, +0.0214] | 3/5 | null (CI excludes 0, but 3/5) |
| fold 9 | F1 | −0.0123 | [−0.0297, +0.0051] | 2/5 | null |
| fold 9 | AUROC | +0.0095 | [−0.0004, +0.0193] | 3/5 | null |
| folds 1–8 | F1 | −0.0081 | [−0.0165, +0.0003] | 4/5 | **harms** (CI touches 0, but 4/5) |
| folds 1–8 | AUROC | +0.0050 | [−0.0025, +0.0124] | 3/5 | null |

**`hybrid_node` − `cnn128` (descriptive)**

| Set | Metric | Δ | 95 % t-CI | Sig. | Verdict |
|---|---|---|---|---|---|
| test * | F1 | +0.0143 | [+0.0053, +0.0232] | 4/5 | improves |
| test | AUROC | +0.0014 | [−0.0041, +0.0069] | 2/5 | null |
| fold 10 | F1 | +0.0072 | [−0.0011, +0.0155] | 1/5 | null |
| fold 10 * | AUROC | +0.0045 | [+0.0002, +0.0087] | 2/5 | null |
| fold 9 | F1 | +0.0019 | [−0.0105, +0.0143] | 1/5 | null |
| fold 9 | AUROC | +0.0002 | [−0.0084, +0.0087] | 1/5 | null |
| folds 1–8 | F1 | +0.0019 | [−0.0058, +0.0096] | 2/5 | null |
| folds 1–8 | AUROC | +0.0001 | [−0.0048, +0.0051] | 1/5 | null |

**`hybrid_node` − `hybrid_uniform` (descriptive)**

| Set | Metric | Δ | 95 % t-CI | Sig. | Verdict |
|---|---|---|---|---|---|
| test * | F1 | −0.0014 | [−0.0070, +0.0042] | 0/5 | null |
| test | AUROC | +0.0012 | [−0.0029, +0.0052] | 2/5 | null |
| fold 10 | F1 | +0.0094 | [−0.0030, +0.0217] | 2/5 | null |
| fold 10 * | AUROC | +0.0031 | [−0.0027, +0.0089] | 2/5 | null |
| fold 9 | F1 | +0.0053 | [−0.0073, +0.0180] | 1/5 | null |
| fold 9 | AUROC | +0.0008 | [−0.0029, +0.0045] | 0/5 | null |
| folds 1–8 | F1 | +0.0057 | [+0.0012, +0.0102] | 3/5 | null |
| folds 1–8 | AUROC | +0.0017 | [−0.0049, +0.0083] | 2/5 | null |

**PTB-XL folds 1–9, one-sample t-test across seeds (descriptive)**

| Comparison | F1 Δ ± SD (p) | AUROC Δ ± SD (p) |
|---|---|---|
| H | −0.0037 ± 0.0038 (0.098) | −0.0015 ± 0.0044 (0.489) |
| `hybrid_uniform` − `cnn` | −0.0085 ± 0.0072 (0.057) | +0.0054 ± 0.0060 (0.114) |
| `hybrid_node` − `cnn128` | +0.0019 ± 0.0065 (0.543) | +0.0001 ± 0.0043 (0.956) |
| `hybrid_node` − `hybrid_uniform` | +0.0056 ± 0.0041 (0.038) | +0.0016 ± 0.0050 (0.518) |

### 7.3 Per-class test F1 (mean over seeds; descriptive, no claims)

| Head | LBBB | RBBB | LVH | 1AVB | AFIB | AFLT | PAC | SBRAD |
|---|---|---|---|---|---|---|---|---|
| `cnn` | 0.687 | 0.913 | 0.521 | 0.698 | 0.346 | 0.552 | 0.734 | 0.864 |
| `cnn128` | 0.697 | 0.915 | 0.529 | 0.713 | 0.347 | 0.590 | 0.741 | 0.865 |
| `hybrid_uniform` | 0.710 | 0.912 | 0.612 | 0.708 | 0.328 | 0.660 | 0.736 | 0.894 |
| `hybrid_node` | 0.699 | 0.912 | 0.608 | 0.712 | 0.334 | 0.643 | 0.739 | 0.893 |

Against `cnn128`, both hybrids differ most on LVH (+0.08), AFLT (+0.05 to +0.07) and SBRAD (+0.03). AFIB is lower (0.347 → 0.328 for `hybrid_uniform`). These are untested means.

### 7.4 Reading

- **What replicated:** the in-domain gain. On Chapman test macro-F1, adding the uniform length summary to the embedding helps by +0.016 at 5/5 on both seeds 47–51 (G2) and seeds 52–56 (G4).
- **What did not replicate:** the fold-10 AUROC gain. It was +0.007 at 4/5 on seeds 47–51 and is +0.001 at 1/5 here. It was a boundary result and does not hold.
- **Cross-domain:** against `cnn128`, H harms nowhere (0 of 8 cells). Against the CNN's own head, the hybrid harms PTB-XL folds 1–8 F1 at 4/5. On fold 10 F1 it is a near miss toward harm (3/5). This is the same pattern G2 saw for the node hybrid.
- **`hybrid_node`:** it improves test F1 against `cnn128` at 4/5 with no harm against `cnn128`. It is descriptive only: its fold-10 AUROC is null (2/5), it was not compared with `cnn`, and this protocol does not allow it to be promoted on seeds 52–56. Against `hybrid_uniform` it is null on every bootstrap cell. The single folds 1–9 t-test at p = 0.038 is one of eight uncorrected descriptive tests.
- **Naming:** both summaries give the same in-domain gain, so the gain is not specific to reference nodes.
- **Next step:** any new candidate needs its own protocol written before fitting, and seeds that no head has seen.
