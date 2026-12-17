# ECG classification research: main points, maths and results

**Master's thesis (Kyrgyz-Turkish Manas University). Reference for an ML engineer.**

For each part: the idea, the maths of the algorithm, and what the experiment showed. All numbers come from the leakage-fixed pipeline and are means over 5 seeds unless a seed is named. Status as of 2026-11-12.

Figures are redrawn from the result JSONs by `generate_ml_summary_figures.py`. Maths uses GitHub/VS Code `$…$` syntax; the diagrams are Mermaid.

---

## 0. Pipeline at a glance

```mermaid
flowchart LR
  A["raw .mat<br/>12 × 5000, µV, 500 Hz"] --> B["centre crop<br/>DC removal"]
  B --> C["Butterworth 0.5–40 Hz<br/>order 4, filtfilt"]
  C --> D["decimate ×5<br/>→ 100 Hz, 1000 samples"]
  D --> E["per-lead z-score"]
  E --> F["ECGCNN<br/>residual 1D CNN"]
  F --> G["128-d embedding z"]
  G --> H["softmax head<br/>11 classes"]
  A -.-> R["MyMethod<br/>reference nodes"]
  R -.-> S["length features V<br/>11,964-d"]
  S -.-> Q["order-free quantile<br/>summary, 264-d"]
  Q -.-> HY["hybrid head<br/>[z ‖ summary]"]
  G -.-> HY
```

The solid path is the CNN. The dashed path is the supervisors' reference-node method and the hybrid head that combines the two.

| Item | Value |
|---|---|
| Task | single-label, $K = 11$ classes: 1AVB, AFIB, AFLT, LBBB, LVH, PAC, RBBB, SARRH, SBRAD, SR, STACH |
| In-domain data | Chapman-Shaoxing + Ningbo, 43,630 records. Training split capped at 5,000 per class, leaving 26,064 |
| Zero-shot data | PTB-XL official folds: fold 10 (2,085), fold 9 (2,083), folds 1–8 (16,618). Never trained on |
| Input to the CNN | $X \in \mathbb{R}^{12 \times 1000}$ |

---

## 1. Preprocessing (`_preprocess_single_signal`)

For each lead $x \in \mathbb{R}^{5000}$, sampled at $f_s = 500$ Hz:

1. **DC removal:** $\tilde x = x - \bar x$.
2. **Band-pass filter.** A Butterworth filter of order $n = 4$ with band 0.5–40 Hz:
   $$|H(j\omega)|^2 = \frac{1}{1 + (\omega/\omega_c)^{2n}}$$
   (shown in low-pass form; the band-pass version comes from the usual low-pass-to-band-pass transform).
   - It is applied **forward and backward** (`filtfilt`). This gives zero phase, so the P, QRS and T waves do not shift in time.
   - The effective magnitude response is $|H|^2$.
3. **Decimation by 5.** An anti-aliasing low-pass filter (scipy default: order-8 Chebyshev I, zero phase), then every 5th sample is kept.
   - The output is at $f_s' = 100$ Hz with Nyquist frequency 50 Hz. This is above the 40 Hz band edge, so the step is alias-free.
4. **Per-lead z-score:** $x' = (x - \mu)/(\sigma + 10^{-8})$.
   - Absolute amplitude (µV) is lost here. This matters for LVH, which is defined by voltage.

---

## 2. Model, loss and optimiser

### ECGCNN
- **Stem:** `Conv1d(12→64, k=7)`.
- **Residual blocks:** 64→128 (k = 5), 128→256 (k = 5), 256→512 (k = 3), 512→512 (k = 3), with pooling between them.
- **Head:** global average pooling, then FC 512→256 (dropout 0.5), FC 256→**128** (dropout 0.3), then FC 128→$K$.

A residual block computes
$$y = \mathrm{ReLU}\big(\mathcal{F}(x) + W_s x\big)$$
where $\mathcal{F}$ is two conv–BN layers and $W_s$ is a 1×1 projection used when the channel count changes.

The **128-d vector** $z$ before the last layer is the "embedding" used by the S1, G2 and G4 heads. The logits are $\ell = W z + b$ and $p = \mathrm{softmax}(\ell)$.

### Loss: class-weighted cross-entropy with label smoothing
The label is smoothed with $\varepsilon = 0.1$:
$$q_c = (1-\varepsilon)\,\mathbb{1}[c = y] + \frac{\varepsilon}{K}$$
Each class gets a "balanced" weight, clipped:
$$w_c = \mathrm{clip}\!\left(\frac{n}{K\, n_c},\; 0.2,\; 5\right)$$
The loss is
$$\mathcal{L} = -\sum_{c} w_c\, q_c \log p_c$$
averaged with weight normalisation, as PyTorch does.

### Optimiser: AdamW
Learning rate $\eta = 10^{-3}$, weight decay $\lambda = 10^{-2}$, with decoupled decay:
$$m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t,\quad v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2,\quad \theta_t = \theta_{t-1} - \eta\left(\frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon} + \lambda\,\theta_{t-1}\right)$$

- **Schedule:** `ReduceLROnPlateau` (factor 0.5, patience 5), and early stopping with patience 10 on the validation metric.
- **Run setup:** batch 128, AMP on an RTX 5090, about 4–8 minutes per run.

---

## 3. Evaluation (used in every experiment)

### Metrics
- **Macro-F1:**
  $$\text{macro-F1} = \frac{1}{K}\sum_{c=1}^{K} \frac{2 P_c R_c}{P_c + R_c}$$
  where $P_c$ and $R_c$ are the precision and recall of class $c$, with the prediction $\hat y = \arg\max_c p_c$. It is sensitive to the decision.
- **Macro-AUROC:**
  $$\text{macro-AUROC} = \frac{1}{K}\sum_c \Pr\big(s_c(x^+) > s_c(x^-)\big)$$
  computed one-vs-rest. It depends only on the ranking of the scores and does not depend on a threshold.

### Paired bootstrap per seed
For models $a$ and $b$ scored on the **same** $n$ test records:
1. Draw multinomial weights $w \sim \mathrm{Mult}(n, \tfrac{1}{n}\mathbf{1})$. This is the same as resampling the records with replacement.
2. Compute $\Delta^{*}_b = M_b(w) - M_a(w)$, for $B = 1000$ draws.
3. Two-sided p-value:
   $$p = \min\!\Big(1,\; 2\min\big(\Pr[\Delta^* \le 0],\, \Pr[\Delta^* \ge 0]\big)\Big)$$

Pairing removes the variance due to "which records are hard", so the test is far more sensitive than comparing two independent CIs.

### Decision rule (fixed before every experiment)
Let $\bar\Delta$ be the mean delta over the 5 seeds, and $S$ the number of seeds with $p_s < 0.05$ **and** $\mathrm{sign}(\Delta_s) = \mathrm{sign}(\bar\Delta)$.

| Condition | Verdict |
|---|---|
| $S \ge 4$, $\bar\Delta > 0$ | **improves** |
| $S \ge 4$, $\bar\Delta < 0$ | **harms** |
| otherwise | **no detectable effect** |

**Effect size:** the 95 % t-CI across seeds,
$$\bar\Delta \pm t_{0.975,\,4}\, \frac{s}{\sqrt5}, \qquad t_{0.975,\,4} = 2.776$$

**Co-primary endpoints:**
1. Chapman test macro-F1 (in-domain);
2. PTB-XL fold-10 macro-AUROC (zero-shot).

Every experiment has a protocol written **before** training. Post hoc checks are labelled as such.

---

## 4. Leakage audit: why the older numbers are void

| | Earlier pipeline | Fixed pipeline |
|---|---|---|
| Order of steps | augment → `train_test_split` | split (record-level) → augment the training split inside the dataloader |
| Labels | hand-written SNOMED map (wrong) | CinC 2021 `dx_mapping` |
| Headline result | 88.4 → **97.3 %** accuracy; PTB-XL AUC 0.948 | effect of augmentation on lead I: AUROC 0.908 → 0.912 (none) |

Augmented copies of test records had reached training. The old numbers were withdrawn on 2026-09-25.

**Baseline after the fix** (IEEE paper, seeds 42–46, 12-lead, macro-AUROC):

| Setting | Macro-AUROC |
|---|---|
| In-domain | 0.950 ± 0.004 |
| Zero-shot PTB-XL | 0.888 ± 0.011 |
| PTB-XL fine-tuned from Chapman | 0.959 ± 0.003 |
| PTB-XL from scratch | 0.943 ± 0.006 |

Lead reduction:
- three leads (I, II, V2) cost 0.005 AUROC; lead I alone costs 0.045;
- with lead I alone, ECE is 1.60× the 12-lead value, and 1.26× after temperature scaling $p = \mathrm{softmax}(\ell / T)$.

---

## 5. The supervisors' reference-node method (`pipeline/myLibrary.MyMethod`)

### Algorithm: greedy polyline simplification
Treat one lead as the polyline $P_i = (i,\, x_i)$, $i = 0, \dots, 4999$, in (sample index, µV) space. Repeat until $N$ points remain (default $N = 500$):
- For each interior point $B$ with current neighbours $A$ and $C$, compute the **path-length excess**
  $$d(B) = |AB| + |BC| - |AC| \;\ge 0$$
  - $d(B) \ge 0$ by the triangle inequality, with equality when $B$ lies on the segment $AC$.
  - So $d$ measures how much the curve "bends" at $B$.
- Delete the $B$ with the smallest $d$ (ties go to the lowest index), then recompute $d$ for its two neighbours.
- The end points are never deleted.

The kept points are the **reference nodes** («опорные узлы»). The method is close to Visvalingam–Whyatt simplification, which uses the triangle area instead of the length excess.

### Complexity
- **Original:** $O(n^2)$ in pure Python.
- **Our port:** a binary heap with lazy invalidation, $O(n \log n)$ (`training/reference_node_features.py`, numba).
  - It is exact against the original on float64 input.
  - The original read int16 values, so $(\Delta x)^2$ **overflowed** above about 181 µV. The port fixes this.

### Features
With the nodes $Q_0, \dots, Q_{N-1}$ sorted in time:
- edges: $e_j = |Q_j Q_{j+1}|$, for $j = 0..N-2$;
- chords: $c_j = |Q_{j-1} Q_{j+1}|$, for $j = 1..N-2$.

Normalised:
$$V = \frac{[e;\, c]}{\sum e + \sum c} \in \mathbb{R}^{(N-1)+(N-2)} = \mathbb{R}^{997}\ \text{per lead} \;\Rightarrow\; 12 \times 997 = 11{,}964$$

**Units caveat.** $|AB| = \sqrt{(\Delta i)^2 + (\Delta x)^2}$ mixes samples with µV. With amplitudes of hundreds of µV and $\Delta i$ of a few samples, the amplitude term dominates.

![reference nodes vs uniform samples](figures/ml_summary_1_reference_nodes.png)

*Figure 1.*
- **Top:** the nodes (orange) cluster on the steep QRS slopes and on noise wiggles. The uniform samples (blue ticks) are evenly spaced.
- **Bottom:** with only $k = 250$ points, the node rebuild keeps the R-peak shape but cuts straight across the S wave and the baseline. The uniform rebuild misses the QRS entirely.

---

## 6. Experiments, with the maths of each

```mermaid
flowchart TD
  E1["Exp 1 (seeds 42–46)<br/>fiducial-spline warp as augmentation"] -->|null| S1A0["S1 / A0<br/>SVM head; rescoring on PTB-XL folds 1–9"]
  S1A0 -->|"F1 null; SVM lowers AUROC"| G1["G1<br/>supervisors' features → SVM / dense net"]
  G1 -->|macro-F1 0.123| G2["G2 (seeds 47–51)<br/>order-free quantile summaries"]
  G2 -->|"A: nodes < uniform<br/>B: hybrid +0.0145, not node-specific"| G3["G3 (seeds 52–56)<br/>node-rebuilt signals as augmentation"]
  G3 -->|null| G4["G4 (seeds 52–56)<br/>confirm the uniform-summary hybrid head"]
  G4 -->|"not confirmed: test F1 +0.016 replicates,<br/>fold-10 AUROC does not"| G5["G5 (screen 57–61, confirm 62–66)<br/>training recipes and ensembles"]
  G5 -->|"ensemble of 5 CNNs:<br/>improves overall"| PASS["first confirmed overall gain"]
```

### Exp 1: fiducial-spline warp as augmentation (seeds 42–46)

**Arms:**
- `none`: no augmentation;
- `mild`: the IEEE baseline's augmentation;
- `extras`: time shift $\pm 50$ ms, amplitude scale $\mathcal{U}(0.9, 1.1)$, 0.5 Hz baseline wander with amplitude $\mathcal{U}(0, 0.1)$, and Gaussian noise at 20 dB SNR;
- `refnode_orig`: `extras` plus a per-lead fiducial warp. Segment boundaries (P, QRS, T) are moved and the signal is resampled through a Catmull-Rom spline;
- `refnode_corr`: `extras` plus a corrected warp that uses the same time map for all 12 leads.

**Catmull-Rom segment.** For $t \in [0, 1]$ between the control points $p_1$ and $p_2$:
$$s(t) = \tfrac12\big[2p_1 + (-p_0 + p_2)t + (2p_0 - 5p_1 + 4p_2 - p_3)t^2 + (-p_0 + 3p_1 - 3p_2 + p_3)t^3\big]$$

**Result: null** against `extras` on every metric. The t-CIs rule out effects larger than about ±0.02. The AUROC gain over `none` (+0.01 in-domain, +0.02 zero-shot) comes from `extras`.

### S1 / A0: cheap follow-ups
- **S1:** a linear SVM on the CNN embedding $z$, compared with the logistic head. The SVM minimises
  $$\tfrac12\|W\|^2 + C\sum_i \sum_c \max\big(0,\, 1 - t_{ic}\, w_c^\top z_i\big)^2$$
  (one-vs-rest squared hinge, the `LinearSVC` objective, solved on the GPU).
  - Result:
    - test macro-F1 +0.005 (1/5 seeds): **null**;
    - test macro-AUROC −0.030 (5/5) and PTB-XL fold-10 AUROC −0.033 (4/5): **harms**.
- **A0:** the experiment-1 models rescored on PTB-XL folds 1–9. **Null.**

### G1: the supervisors' features as the classifier
| Classifier on $V$ (11,964-d) | Test macro-F1 |
|---|---|
| linear SVM | **0.123** |
| dense network | 0.213 |
| CNN, for reference | 0.720 |

**Why so low: the layout is positional.** Feature $j$ is "the $j$-th edge". Nodes fall at different times in different records, so feature $j$ means something different in every record. No linear model can use that.

### G2: order-free summaries (seeds 47–51)
**Fix: make the representation permutation-invariant.**
- Take the empirical quantiles $\hat F^{-1}(q)$ for $q \in \{0, 0.1, \dots, 1\}$: 11 for the edges and 11 for the chords of each lead.
- This gives $22 \times 12 = 264$ values, which describe the **distribution** of segment lengths and ignore where the segments are.

**Head:** multinomial logistic regression with balanced weights and L2:
$$\min_W\ \tfrac12\|W\|^2 + C \sum_i w_{y_i}\big(-\log \mathrm{softmax}(W u_i)_{y_i}\big)$$
- **Inputs** $u_i$ are standardised on the training split.
- **C** is chosen on validation macro-F1 from $\{10^{-3}, \dots, 10\}$, extended ×10 toward an edge optimum, at most 3 times.

![G2 heads](figures/ml_summary_3_g2_heads.png)

*Figure 2.* G2 heads, Chapman test macro-F1. Orange uses reference nodes, blue uses uniform samples.

- **A: node500 vs uniform500 summary.**
  - Result: −0.018 F1 (4/5) and −0.056 zero-shot AUROC (5/5): **harms**.
  - The information is in the length distribution, not in **which** points the method keeps.
- **B: hybrid $[z \,\|\, \text{summary}]$ vs $z$ alone.**
  - Result: **+0.0145 F1, 5/5, improves** in-domain; flat zero-shot.
  - **Post hoc control:** the uniform summary gives the same gain (node − uniform = −0.001). So the gain is **not node-specific**.

### G3: node-rebuilt signals as training augmentation (seeds 52–56)
**Rebuild operator.** Keep the indices $\mathcal{I}_k$ ($|\mathcal{I}_k| = k$) and rebuild the lead by piecewise-linear interpolation:
$$R_k(x)(t) = x_{i_j} + \frac{t - i_j}{i_{j+1} - i_j}\big(x_{i_{j+1}} - x_{i_j}\big), \qquad i_j \le t \le i_{j+1}$$

**Augmentation:** each training draw is
$$x' = \begin{cases} x & \text{with prob. } 0.5 \\ R_k(x),\ k \sim \mathcal{U}\{250, 500, 750, 1000, 1250\} & \text{with prob. } 0.5 \end{cases}$$

**Controls:**
- the same transform with $k$ uniformly spaced points (`unif_count`);
- uniform points with $k'$ chosen so that the distortion matches the node rebuild (`unif_rmse`), without using labels:
  $$k'(k) = \arg\min_{k'} \Big|\ \mathrm{med}\,\mathrm{RMSE}_{\text{unif}}(k') - \mathrm{med}\,\mathrm{RMSE}_{\text{node}}(k)\ \Big|$$
  The RMSE is measured after preprocessing, in SD units, on 200 records.

![rebuild RMSE](figures/ml_summary_2_rebuild_rmse.png)

*Figure 3.* Nodes beat uniform sampling only below about 480 points. At $k = 1250$ the node rebuild is 4× worse than uniform at the same $k$ (0.21 against 0.055). A likely reason, visible in Figure 1, is that the greedy cost also spends points on small high-frequency wiggles, which the 40 Hz filter removes anyway.

**Results:**

| Comparison | test macro-F1 | fold-10 macro-AUROC |
|---|---|---|
| P1: node aug − none | +0.001 [−0.009, +0.011] | +0.003 [−0.018, +0.023] |
| P2: node − RMSE-matched uniform | +0.004 [−0.007, +0.015] | −0.005 [−0.018, +0.008] |

- Both comparisons are **null** on every set and metric.
- **Check:** the swapped training rows match their own records (RMSE 0.28, against 1.42 for unrelated records). So the null is not caused by a data bug.

### G4: confirming the hybrid head on fresh CNNs (seeds 52–56)
- **Setup:** the same heads as G2-B, on G3's `none` CNNs, which have never had a hybrid head fitted.
- **Primary comparison H:** the uniform-summary hybrid against the CNN-128 head.
- **Pass, fixed before fitting:** both of these must hold:
  1. H is "improves" on **both** co-primary endpoints;
  2. the hybrid is "harms" on no set or metric against either the CNN-128 head or the CNN's own head.

**Results** (Δ, 95 % t-CI, seeds with p < 0.05 in the sign of the mean):

| Comparison | Test macro-F1 | Fold-10 macro-AUROC | Worst other cell |
|---|---|---|---|
| H: uniform hybrid − CNN-128 | **+0.016** [+0.007, +0.024], 5/5 | +0.001 [−0.005, +0.007], 1/5 | no harm in any of the 8 cells |
| uniform hybrid − CNN own head | **+0.023** [+0.014, +0.032], 5/5 | +0.013 [+0.004, +0.021], 3/5 | folds 1–8 F1 **−0.008**, 4/5: **harms** |
| node hybrid − CNN-128 (descriptive) | +0.014 [+0.005, +0.023], 4/5 | +0.005 [+0.000, +0.009], 2/5 | none |
| node hybrid − uniform hybrid (descriptive) | −0.001, 0/5 | +0.003, 2/5 | none |

**Verdict: not confirmed.**
- **Condition 1 fails:** the in-domain F1 gain replicates (+0.016, 5/5 on both seed sets), but the fold-10 AUROC gain does not (+0.007 at 4/5 became +0.001 at 1/5).
- **Condition 2 fails:** against the CNN's own softmax head, the hybrid harms zero-shot F1 on PTB-XL folds 1–8.
- **The rule decides, not the CI.** Two cells show why:
  - fold-10 AUROC against the CNN's own head has a CI that excludes zero, but it is only 3/5, so it is null;
  - the folds 1–8 harm has a CI that touches zero, but it is 4/5, so it is a harm.
- The node hybrid is no better than the uniform one on any bootstrap cell, so nothing here is a reference-node gain.

Full tables are in `G4_Hybrid_Head_Confirmation_Protocol.md` §7.

### G5: screen on validation data, confirm once on fresh seeds
**Change of methodology.** Every earlier candidate was chosen after its test data had been looked at. G5 splits the two steps:
- **Screening** (seeds 57–61) is *blind*: the trainer never scores or saves the Chapman test split or PTB-XL fold 10. Candidates are ranked on Chapman validation and PTB-XL fold 9 only.
- **Confirmation** (seeds 62–66) retrains only the single winner and scores the test endpoints once.
- **Baseline:** `extras`, the best zero-shot recipe on record. Every candidate keeps the `extras` steps.

**Candidates** (settings fixed before any run):
- C1 mixup: $\lambda \sim \mathrm{Beta}(0.2, 0.2)$, $\tilde x = \lambda x_i + (1-\lambda) x_j$, $\tilde y = \lambda e_{y_i} + (1-\lambda) e_{y_j}$;
- C2 EMA of weights: $\bar\theta \leftarrow 0.999\,\bar\theta + 0.001\,\theta$ after every step, with $\bar\theta$ used for validation and saving;
- C3 masking: a random 1-s window on all leads with $p = 0.5$, plus each lead zeroed with $p = 0.1$;
- C4 all three;
- C5 a deep ensemble of 5 `extras` CNNs, $\bar p(x) = \tfrac15 \sum_{m=1}^{5} \mathrm{softmax}(f_{\theta_m}(x))$;
- C6 a deep ensemble of 5 C4 CNNs.

**Selection score** = $\min(\Delta F_1 / 0.015,\ \Delta \mathrm{AUROC}_{\text{fold 9}} / 0.02)$: the fraction of the effect needed to pass the 4-of-5 rule, on the weaker endpoint. Confirmation runs only if the score is at least 0.5.

| Candidate | Δ val F1 | Δ fold-9 F1 | Δ fold-9 AUROC | Score |
|---|---|---|---|---|
| C1 mixup | +0.003 | −0.003 | −0.007 | not eligible |
| C2 EMA | +0.004 | +0.025 | −0.009 | not eligible |
| C3 masking | −0.003 | +0.022 | −0.001 | not eligible |
| C4 all three | +0.006 | +0.015 | −0.005 | not eligible |
| **C5 ensemble of `extras`** | – | +0.019 | +0.014 | **0.70, selected** |
| C6 ensemble of C4 | – | +0.020 | +0.006 | 0.32 |

Every single-model tweak lowered zero-shot AUROC.

**Ensembles need a shared split.** Every member must use the same train/val/test split, or one member's training records would sit in another member's test set. The split seed was therefore separated from the initialisation seed: group $g$ uses split seed $g$ and init seeds $100g + m$. The comparator is member $m = 0$, named before any run.

**Confirmation** (5 groups × 5 members, ensemble − member 0):

| Set | Metric | Δ | 95 % t-CI | Sig. | Verdict |
|---|---|---|---|---|---|
| Chapman test * | macro-F1 | **+0.014** | [+0.007, +0.021] | 4/5 | improves |
| Chapman test | macro-AUROC | +0.012 | [+0.005, +0.018] | 5/5 | improves |
| PTB-XL fold 10 | macro-F1 | +0.007 | [−0.008, +0.021] | 1/5 | null |
| PTB-XL fold 10 * | macro-AUROC | **+0.019** | [+0.006, +0.032] | 4/5 | improves |
| PTB-XL fold 9 | macro-F1 | +0.016 | [+0.012, +0.021] | 3/5 | null |
| PTB-XL fold 9 | macro-AUROC | +0.021 | [+0.008, +0.034] | 4/5 | improves |
| PTB-XL folds 1–8 | macro-F1 | +0.010 | [+0.002, +0.017] | 4/5 | improves |
| PTB-XL folds 1–8 | macro-AUROC | +0.020 | [+0.011, +0.028] | 5/5 | improves |

PTB-XL fold 9 picked the winner during screening. Its two rows therefore serve only the harm check, not as confirmation.

**Verdict: improves overall.** Both co-primary endpoints improve and no cell is harmed.
- Levels: test F1 0.713 → 0.727, fold-10 AUROC 0.892 → 0.910.
- **Limits:**
  - 5× training and inference cost.
  - Test calibration error rises from 0.145 to 0.167 (untested; temperature scaling is the usual fix).
  - Zero-shot F1 on fold 10 is null.
  - The result covers the 12-lead, 100 Hz, 11-class task only.
- **Naming:** a standard deep ensemble (Lakshminarayanan et al., 2017), not a reference-node result.

Full tables are in `G5_Recipe_Screen_Confirm_Protocol.md` §9–§10.

---

## 7. All results on one chart

![forest plot](figures/ml_summary_4_forest.png)

*Figure 4.* Each row is a paired comparison: the mean delta over 5 seeds with its 95 % t-CI. Filled points pass the 4-of-5-seeds rule. "CNN-128" is a logistic head refitted on the CNN's 128-d embedding; "CNN own head" is the network's softmax layer. The plot shows only the two co-primary endpoints, so G4's harm on PTB-XL folds 1–8 F1 is not on it (see the G4 table above).
- Three things clear it on the co-primary endpoints:
  1. **"nodes are worse than uniform samples"** (G2-A);
  2. **"adding a length summary to the CNN head helps in-domain"** (G2-B, its uniform control, and G4 on fresh seeds);
  3. **"an ensemble of 5 CNNs helps on both endpoints"** (G5, bottom row).
- In G2 the uniform-summary hybrid was filled on **both** endpoints, but that result was post hoc. On fresh seeds (G4), its fold-10 AUROC point is hollow: the zero-shot gain did not replicate.
- **The G5 ensemble (bottom row) is the only comparison chosen in advance on validation data that is filled on both endpoints:** test F1 +0.014 and fold-10 AUROC +0.019. It also harms nothing on the other sets (G5 table above).

| Experiment | Question | Verdict |
|---|---|---|
| Exp 1 | Does the fiducial warp help as augmentation? | null |
| S1 | Is an SVM head better than the logistic head? | F1 null; **harms** AUROC (in-domain and zero-shot) |
| A0 | Does any warp effect appear on PTB-XL folds 1–9? | null |
| G1 | Can the supervisors' features classify ECGs? | near chance (0.123) |
| G2-A | Are node lengths better than uniform-sample lengths? | **harms** (uniform is better) |
| G2-B | Does a length summary help the CNN head? | **improves in-domain**, not node-specific, flat zero-shot |
| G3 | Do node-rebuilt variants help as augmentation? | null |
| G4 | Does G2-B's uniform hybrid replicate on fresh seeds? | **not confirmed**: in-domain F1 +0.016 replicates (5/5); fold-10 AUROC does not (1/5); harms folds 1–8 F1 against the CNN's own head |
| G5 | Does any training recipe or ensemble beat `extras`, chosen blind and confirmed on fresh seeds? | **ensemble of 5 CNNs improves overall**: test F1 +0.014 (4/5), fold-10 AUROC +0.019 (4/5), no harm; single-model tweaks failed screening |

---

## 8. Takeaways for an ML engineer

| Lesson | Evidence here |
|---|---|
| Split before you augment; audit for leaks first | the withdrawn 97 % result |
| One seed lies; use paired tests over several seeds | seed 42 alone gave 0.431 for the node summary; five seeds give 0.440 and show uniform is better. Seed 56 alone drives G3's AUROC mean |
| Always include a matched control | uniform samples match or beat the reference nodes in G2-A, G2-B and G3 |
| Representation layout matters as much as content | the same lengths score 0.123 laid out by position and about 0.44 as quantiles |
| In-domain gains often fail to transfer | G2-B and G4: +0.015 to +0.016 in-domain, replicated; no zero-shot gain |
| Pre-register; report nulls; confirm post hoc wins on fresh seeds | the protocols for experiment 1 and G2–G4. G2's boundary 4/5 AUROC result fell to 1/5 in G4 |
| Select on validation data, confirm once on test data | G5: blind screening picked the ensemble; it passed on fresh seeds where the post hoc G2 pick had failed |
| Model averaging is the reliable baseline to beat | G5: none of mixup, EMA or masking beat `extras`; averaging 5 CNNs did |
| Check that the transform does what you think | G3's RMSE check of the swapped rows; G1's int16 overflow found by porting the code |

## 9. Where things live

| What | Path |
|---|---|
| Preprocessing, model, training | `ML/ekg/training/ecg_cnn_pytorch.py` |
| Reference-node port (numba heap) | `ML/ekg/training/reference_node_features.py` |
| GPU linear SVM | `ML/ekg/training/gpu_linear_svc.py` |
| Experiment runner and arms | `ML/ekg/scripts/refnode_ablation.py`, `run_refnode_ablation.py` |
| Paired bootstrap | `ML/ekg/scripts/refnode_report.py` (`paired`) |
| Reports | `ML/ekg/scripts/{followup,g2,g3}_report.py`, `g2_hybrid_uniform.py`, `g4_hybrid_confirm.py`, `g5_screen.py`, `g5_confirm.py` |
| Result JSONs | `ML/ekg/results/*_summary.json` |
| Protocols, with results recorded | `Мастер/RefNode_Experiment_Protocol.md`, `S1_A0_G1_…`, `G2_…`, `G3_…`, `G4_…`, `G5_…` |
| Figures for this page | `Мастер/generate_ml_summary_figures.py` → `docs/figures/ml_summary_*.png` |
| Animated explainers | `Мастер/docs/*-explainer.html` |
| Web app | `ML/ekg/ecg-webapp` (FastAPI + ONNX; currently lead I, 67 multi-label findings) |

> Note: the older papers in this folder (the conference paper, dissertation drafts and the TURKWAI paper) still carry the withdrawn numbers. Use the protocols and `results/*.json` as the source of truth.
