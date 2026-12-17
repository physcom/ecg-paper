# G2: order-free reference-node features, protocol

**Written:** 2026-11-11, before any result of this experiment was computed.
**Context:** `S1_A0_G1_Experiment_Protocol.md`. G1 found the supervisors' reference-node features near chance in their original position-ordered layout (Chapman test macro-F1 0.123).
**Rule:** every outcome is reported. Settings are not changed after results are seen. Any change is logged in section 7 with its date and reason.

## 1. Why, and what the earlier probe does and does not show

An exploratory check on seed 42 (logged in the S1/A0/G1 protocol) summarised the same features without their order. It used 11 quantiles of the edge lengths and of the chord lengths per lead, 264 features in all, with a balanced logistic regression. The result was macro-F1 0.431 and AUROC 0.876.

- **What it shows:** an order-free summary of these lengths is informative.
- **What it does not show:** that the reference-node selection contributes. Edge-length quantiles also encode heart rate and amplitude, and 6 of the 11 classes are rhythm classes.
- **Its status:** the summary was chosen after looking at seed 42's test results. Seeds 42–46 are therefore development seeds. Confirmation uses fresh seeds 47–51.

## 2. Questions and primary endpoints

- **A. Does the node selection matter?**
  - Comparison: the same 264-d summary and the same classifier, on the 500 reference nodes against 500 uniformly spaced samples.
  - Primary endpoint: Chapman test macro-F1, node summary − uniform summary.
- **B. Does the reference-node summary improve the CNN?** This is the question the thesis title needs.
  - Comparison: a logistic head on the frozen CNN's 128-d features plus the node summary, against the same head refit on the 128-d features alone.
  - Primary endpoint: Chapman test macro-F1, hybrid − CNN-features-only.
  - Arm `none`.
- **Expectation stated in advance:** the node summary on its own scored 0.43 on the development seed, against the CNN's 0.72. It cannot beat the CNN standalone. B asks whether it adds to the CNN.

## 3. Data, seeds, features

- **Seeds:** 47, 48, 49, 50, 51.
  - New CNNs are trained for arm `none` only, with the unchanged runner (`scripts/run_refnode_ablation.py --arms none --seeds 47 48 49 50 51`).
  - Splits and the training cap are reproduced from the seed as in S1 (`followup_s1_a0.split_indices`).
- **Data:** the cached Chapman corpus (43,630 records) and PTB-XL zero-shot sets.
  - No PTB-XL fold is unscored any more: CNNs have been scored on all of them. For these features the zero-shot numbers are a first look.
  - They are never used for any choice.
- **Summary (frozen exactly as probed):**
  - For each lead, take the normalised feature vector V: the edge lengths, then the chord lengths, divided by their total sum.
  - Compute `np.quantile(·, linspace(0, 1, 11))` of the edge part and of the chord part separately (numpy default, linear interpolation).
  - Layout: edge quantiles then chord quantiles, each ordered quantile-major × 12 leads. That gives 264 features.
- **Point sets** (amplitudes in µV, x = sample index at 500 Hz):

  | Name | Points | Role |
  |---|---|---|
  | `node500` | the 500 reference nodes of `MyMethod` (float64 port; cached features `results/refnode_features/*_uzel500.npy`) | method |
  | `uniform500` | samples 0, 10, 20, …, 4990 | control for A |
  | `raw5000` | all 5,000 samples | descriptive |

- **Caching:** all summaries are computed once for all records and stored in `results/refnode_features/summary_<set>_<corpus>.npy`.

## 4. Classifiers

- **Logistic regression**, used for the primary endpoints:
  - `LogisticRegression`, L2, `class_weight='balanced'`, `max_iter = 5000`;
  - features standardised with the training split's mean and SD;
  - convergence warnings are not suppressed but recorded.
- **C rule:**
  - Start with the grid {0.001, 0.01, 0.1, 1, 10}.
  - If the best validation macro-F1 sits at an edge, extend the grid by a factor of 10 in that direction, up to 3 extensions, until the optimum is interior.
  - The chosen C and any extension are reported.
- **Hybrid (B):**
  - Inputs: the 128-d input of the CNN's final layer (as in S1), concatenated with the 264-d node summary.
  - Both blocks are standardised with training statistics. Same logistic head and C rule.
  - The control is the same head on the 128-d block alone.
- **Descriptive classifiers:**
  - linear SVM (GPU solver from G1) on `node500`;
  - logistic regression on `raw5000`;
  - the "layout" check: each lead's edges and chords sorted, 11,964 dimensions, GPU SVM with the C rule. It differs from G1 only in the order.

## 5. Statistics

- **Per seed:** paired bootstrap on the same test records, 1,000 resamples, two-sided p.
- **Decision rule:**
  - "Improves" requires a positive mean and p < 0.05 in at least 4 of 5 seeds, counting only seeds whose difference has the same sign as the mean.
  - "Harms" is the mirror image. Anything else is "no detectable effect".
- **PTB-XL (descriptive):** the across-seed t-test as in A0, on folds 1–9.
- **Also descriptive:**
  - macro-AUROC;
  - per-class F1 (to see whether any gain sits only in the rhythm classes: SR, SBRAD, STACH, SARRH, AFIB, AFLT, PAC);
  - the levels of all classifiers next to the CNN's own head.
- **Seed count:** S1's paired SD of head differences on Chapman test macro-F1 was about 0.005. With 5 seeds, a gain of about 0.01 is detectable (paired t, 80 % power, α = 0.05). Smaller gains would not matter for the thesis.

## 6. Outputs

- Cached summaries: `results/refnode_features/summary_*.npy`.
- Per-seed scores: `results/refnode_features/g2_seed<k>.npz`.
- Summary: `results/g2_summary.json`.
- Scripts: `scripts/g2_summaries.py`, `scripts/g2_classifiers.py`, `scripts/g2_report.py`.

## 7. Amendment and deviation log

- **2026-11-12, post hoc and descriptive, after the G2 results below were seen.** One arm is added: `logreg_hybrid_uniform` = [CNN 128-d, uniform500 summary], with the same head and C rule as `logreg_hybrid`.
  - **Why:** question A came out "harms" (the uniform summary beats the node summary). B's control therefore cannot tell whether the hybrid gain comes from the reference nodes or from any length-quantile summary.
  - **Seeds:** 47–51, which are already seen. The result is descriptive only and changes no verdict.
  - **Reading fixed in advance:** if `logreg_hybrid` − `logreg_hybrid_uniform` (Chapman test macro-F1) is ≤ 0 on average, the B gain is not specific to the reference nodes.
  - **Check:** the script refits `logreg_cnn128` and `logreg_hybrid` and must reproduce their saved test scores, which proves the recomputed CNN features match.
  - **Script and output:** `scripts/g2_hybrid_uniform.py` writes `results/refnode_features/g2_hybrid_uniform_seed<k>.npz`.
- **2026-11-12, note on the SVM heads.** `GPULinearSVC` never emits a convergence warning, so "0 warnings" for `svm_node500` and `svm_sorted` says nothing about convergence. Its convergence was checked separately in G1 (max gradient below 1e-5). This affects descriptive rows only.

## 8. Results (seeds 47–51, computed 2026-11-12)

Source: `results/g2_summary.json` (`scripts/g2_report.py`). Every C is interior after the C rule. The extensions were:
- `logreg_cnn128`: one extension at seed 47, two at seed 49 (C = 1e-4);
- `logreg_node500`: one extension at seed 50 (C = 10);
- `svm_sorted`: one extension at every seed (C = 0.001).

The logistic heads raised no convergence warnings. The test-logit and label alignment asserts passed for all five CNNs.

### 8.1 Primary endpoints (Chapman test macro-F1, decision rule of section 5)

| Question | Mean Δ ± SD | Per-seed Δ (p) | Same-sign significant | Verdict |
|---|---|---|---|---|
| A: node500 − uniform500 | −0.018 ± 0.008 | 47: −0.024 (<0.002); 48: −0.018 (<0.002); 49: −0.026 (<0.002); 50: −0.018 (0.002); 51: −0.004 (0.48) | 4/5 | **harms** |
| B: hybrid − CNN-128 head | +0.0145 ± 0.007 | 47: +0.017 (<0.002); 48: +0.020 (<0.002); 49: +0.020 (<0.002); 50: +0.006 (0.024); 51: +0.009 (0.008) | 5/5 | **improves** |

- **A.** With this frozen summary, the 500 reference nodes are worse than 500 uniformly spaced samples. The direction is the same on every PTB-XL set and for AUROC (descriptive). The order-free information found in the probe sits in the length distribution, not in the node selection.
- **B.** Adding the node summary to the CNN's 128-d features raises Chapman test macro-F1 by 0.0145 (0.718 → 0.733). Macro-AUROC does not change detectably (+0.002, 2/5 seeds).

### 8.2 Descriptive

**Zero-shot (PTB-XL).** B does not carry over:

| Set | Hybrid − CNN-128 head, macro-F1 | Seeds | Macro-AUROC | Seeds |
|---|---|---|---|---|
| fold 10 | −0.006 | 2/5 | +0.003 | 1/5 |
| fold 9 | −0.012 | 1/5 | +0.001 | 2/5 |
| folds 1–8 | −0.008 | 3/5 | 0.000 | 2/5 |

On folds 1–9 the across-seed t-test gives macro-F1 −0.008 (p = 0.35) and macro-AUROC 0.000 (p = 0.98).

**Hybrid against the CNN's own softmax head:**
- Chapman test: +0.022 (5/5 seeds).
- Folds 1–8: −0.013, "harms" (4/5 seeds).
- Folds 1–9: across-seed t-test −0.013 (p = 0.13).

**Per-class test F1, hybrid − CNN-128 head:**

| Class | Δ |
|---|---|
| LVH | +0.086 |
| AFLT | +0.069 |
| SBRAD | +0.030 |
| AFIB | −0.016 |
| PAC | −0.013 |
| every other class | within ±0.006 |

The gain is not confined to rhythm classes; its largest share is LVH, a voltage diagnosis.

**Levels** (Chapman test macro-F1 / AUROC, mean over seeds):

| Classifier | Test macro-F1 | Test AUROC |
|---|---|---|
| CNN own head | 0.711 | 0.959 |
| `logreg_cnn128` | 0.718 | 0.962 |
| `logreg_hybrid` | 0.733 | 0.964 |
| `logreg_uniform500` | 0.458 | 0.891 |
| `logreg_node500` | 0.440 | 0.878 |
| `logreg_raw5000` | 0.355 | 0.829 |
| `svm_node500` | 0.415 | 0.862 |
| `svm_sorted` | 0.473 | 0.881 |

**Reading the descriptive comparisons:**
- **node500 against raw5000** (+0.085). This does not credit node selection, because uniform500 beats raw5000 by more (+0.103). The effect comes from decimation.
- **SVM against logistic on node500:** −0.025 (5/5 seeds).
- **Layout check.** `svm_sorted` (sorting only, 11,964-d) reaches 0.473, against G1's position-ordered 0.123. This supports the conclusion that the original layout caused G1's near-chance result. The two runs used different seeds (G1 used 42–46), so this is an unpaired comparison of levels.

### 8.3 Post hoc control (section 7; descriptive, seeds already seen)

Source: `results/g2_hybrid_uniform_summary.json`. The refits of `logreg_cnn128` and `logreg_hybrid` reproduced the saved test scores exactly (max difference 0) at every seed. `logreg_hybrid_uniform` chose C = 0.1 at four seeds and 0.01 at one, with no grid extension and no convergence warnings.

| Comparison | Set | Macro-F1 Δ | Seeds | Macro-AUROC Δ | Seeds |
|---|---|---|---|---|---|
| hybrid_node − hybrid_uniform | Chapman test | −0.001 ± 0.002 | 0/5 | −0.002 | 2/5 |
| hybrid_node − hybrid_uniform | PTB-XL fold 10 | +0.003 | 1/5 | −0.004 | 2/5 |
| hybrid_node − hybrid_uniform | PTB-XL fold 9 | −0.002 | 2/5 | −0.005 | 4/5 (meets the "harms" rule) |
| hybrid_node − hybrid_uniform | PTB-XL folds 1–8 | −0.000 | 2/5 | −0.004 | 3/5 |
| hybrid_uniform − CNN-128 head | Chapman test | +0.016 ± 0.007 | 5/5 | +0.004 | 3/5 |
| hybrid_uniform − CNN-128 head | PTB-XL fold 10 | −0.010 | 1/5 | +0.007 | 4/5 (meets the "improves" rule) |
| hybrid_uniform − CNN-128 head | PTB-XL fold 9 | −0.010 | 2/5 | +0.006 | 3/5 |
| hybrid_uniform − CNN-128 head | PTB-XL folds 1–8 | −0.007 | 2/5 | +0.004 | 3/5 |

`logreg_hybrid_uniform` scores 0.734 test macro-F1, against 0.733 for `logreg_hybrid`.

**Reading, by the rule fixed in section 7:** hybrid_node − hybrid_uniform is −0.001, which is ≤ 0. The B gain is therefore not specific to the reference nodes: the uniform500 summary gives the same gain. Only these two summaries were tested.

## 9. What G2 means for the thesis

**Results:**
1. The supervisors' reference-node features contain usable diagnostic information only when their position order is removed: G1 position-ordered 0.123, against 0.440 order-free.
2. The node selection does not add to that information. 500 uniformly spaced samples do as well or better, both alone (A: "harms", −0.018) and added to the CNN (section 8.3: −0.001).
3. Adding either summary to the CNN's features gives about +0.015 Chapman test macro-F1, mostly in LVH, AFLT and SBRAD. It does not transfer zero-shot to PTB-XL macro-F1.

**Interpretation, not tested here:** the information is probably the distribution of segment lengths, which reflects rate, amplitude and slope.

**Recommendation (author's view, for the supervisors to decide):** the data do not support the claim "reference-node augmentation improves the CNN". The defensible contribution is the diagnostic finding:
- what the method measures;
- why its original layout fails;
- that a simpler uniform summary matches it.
