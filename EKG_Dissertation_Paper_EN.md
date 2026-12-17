# Reference-Node Methods for 12-Lead ECG Classification Under a Leakage-Free, Multi-Seed Protocol: Null Results and a Confirmed Gain from Model Averaging

**Elaman Nazarkulov**
Department of Computer Engineering, Kyrgyz–Turkish Manas University, Bishkek, Kyrgyzstan
elaman.job@gmail.com

> **Status (2026-11-13).** This text replaces an earlier version, titled "Anti-Aliased Decimation as the Decisive Step in 12-Lead ECG Classification: From 88.43% to 97.34% …". That version is withdrawn: its headline figures were produced by a pipeline with data leakage and are invalid, and two of its references do not exist. Every number below comes from the corrected pipeline, and the result files are listed in §9.

## Abstract

**Background.** An earlier version of this work reported that a plain 1D-CNN reached 97.34 % accuracy on the Chapman–Shaoxing 12-lead ECG corpus. An audit found that the pipeline behind this figure was invalid: augmented copies of records were created before the train/test split, so near-copies of training records sat in the test set. The thesis method, the "reference-node method", had never been evaluated on a correct pipeline.

**Methods.**
- *Pipeline.* We rebuilt the pipeline so that the split comes first, augmentation is applied on the fly to the training split only, labels follow the official SNOMED CT mapping, and duplicate records are removed.
- *Data and model.* Chapman–Shaoxing/Ningbo (43,630 records, 11 diagnoses shared with PTB-XL, 12 leads, 100 Hz) and a residual 1D-CNN (3.72 M parameters). Evaluation is on a held-out Chapman split and, without fine-tuning, on PTB-XL.
- *Statistics.* Every comparison uses five seeds, a paired bootstrap per seed and a decision rule fixed in advance: an effect counts only if it is significant in at least 4 of 5 seeds.
- *What was tested.*
  1. Three readings of "reference node": a fiducial-point time warp used as augmentation; the supervisors' greedy curve simplification, used as features, as an order-free summary and as an augmentation; and the support-vector-machine reading in the thesis proposal.
  2. A separate experiment in which six training changes were selected on validation data only and the winner was confirmed once on unseen seeds.

**Results.**
- *Baseline.* In-domain macro-AUROC 0.950. Zero-shot on PTB-XL it falls to 0.888; Chapman pre-training followed by fine-tuning raises it to 0.959.
- *Reference-node readings.* No reading improved the classifier overall.
  - The fiducial warp had no detectable effect (Δ ≤ 0.002; effects above about ±0.02 excluded).
  - Curve-simplification features alone reached macro-F1 0.123, against 0.720 for the CNN. Their order-free summary scored below the same summary built on uniformly spaced samples.
  - Adding that summary to the CNN raised in-domain macro-F1 (+0.0145), but uniform samples gave the same gain, and the zero-shot part was not confirmed on new seeds.
  - Curve-simplification rebuilds used as augmentation had no detectable effect.
  - An SVM head lowered macro-AUROC. Its macro-F1 was no better than a logistic head on the same embedding.
- *Model averaging.* The only change that passed both stages was an ensemble of five CNNs. Against its own first member it raised Chapman macro-F1 by +0.014 and PTB-XL macro-AUROC by +0.019 (each significant in 4 of 5 groups), with no metric worse.

**Conclusions.** On a correct pipeline, none of the reference-node readings tested improves the classifier overall. The earlier figures are invalid. The one confirmed improvement is a standard deep ensemble, at five times the compute.

**Keywords:** electrocardiogram, 12-lead ECG, deep learning, data leakage, cross-dataset transfer, data augmentation, curve simplification, deep ensembles, pre-registration.

## 1. Introduction

Deep 1D convolutional networks reach cardiologist-level accuracy on single-lead rhythm classification [1], and open corpora such as PTB-XL [2] and Chapman–Shaoxing [10] have made 12-lead benchmarks routine [3]–[5]. ECG-specific augmentation is a common way to try to improve such models [13].

This thesis set out to evaluate a "reference-node method" for 12-lead ECG classification. Earlier versions of this work reported 88.43 % → 97.34 % accuracy with a plain CNN, and a conference paper [6] reported results from the same pipeline. These numbers did not survive an audit of the training pipeline:
- augmented copies were generated before the train/test split, so the test set held near-copies of training records;
- a hand-written SNOMED CT map gave several codes the wrong diagnosis;
- multi-label records were forced into one softmax label.

This kind of leakage is a known source of inflated results in applied machine learning [7]. The earlier results are withdrawn.

The phrase "reference-node method" also turned out to cover three different things:
- **R1, fiducial warp.** An augmentation that moves the P, QRS and T boundaries of each beat and resamples the signal. This is the implementation that existed in the project code.
- **R2, curve simplification.** The supervisors' algorithm. It greedily deletes the sample point whose removal changes the polyline least, keeps 500 of 5,000 points per lead (the "reference nodes"), and describes each lead by the lengths of the resulting segments.
- **R3, SVM.** The approved thesis proposal lists the method as "reference node method (SVM)".

This paper does not decide which of these the thesis title intends. It tests all three.

**Contributions.**
1. A leakage-free, label-corrected pipeline and baseline, with the size of the dataset-shift and lead-reduction effects measured on five seeds (§3–§4).
2. A controlled evaluation of all three reference-node readings under one fixed decision rule (§5). Every reading is null or harmful.
3. An analysis of *why* R2 fails: features laid out by position cannot be compared across records, and the simplification selects worse points than uniform sampling (§5.2).
4. A two-stage protocol that selects on validation data and confirms once on unseen seeds. It confirms a five-CNN ensemble as the only overall improvement among six candidates (§6).

## 2. Related work

**Deep ECG classification.**
- Hannun et al. [1] trained a 34-layer CNN on single-lead ambulatory ECGs.
- Strodthoff et al. [3] benchmarked CNNs, recurrent networks and other models on PTB-XL [2], using 100 Hz inputs.
- The PhysioNet/CinC Challenges of 2020 and 2021 [4], [5] pooled several 12-lead corpora and published the SNOMED CT mappings used here.

**Leakage.** Kapoor and Narayanan [7] list leakage between training and test data among the most common causes of irreproducible machine-learning results. Augmentation applied before splitting is one instance.

**Augmentation and training changes.**
- Iwana and Uchida [13] survey augmentation for time series.
- Mixup [17] trains on convex combinations of input pairs and their labels.
- Averaging iterates [18] and its exponential-moving-average variant smooth the optimisation trajectory.
- Time and frequency masking [19] is a standard augmentation in speech recognition.

**Ensembles and calibration.**
- Deep ensembles [16] average several independently trained networks. They are known to be among the most robust predictors under dataset shift [20].
- Temperature scaling [15] is the usual post hoc fix for miscalibrated probabilities.

## 3. Data, pipeline and protocol

### 3.1 Data

**Training corpus.**
- The PhysioNet 12-lead database [9], [11] combines the Chapman–Shaoxing [10] and Ningbo collections: 10 s records at 500 Hz.
- Byte-identical records are removed before splitting.
- Diagnoses are mapped from SNOMED CT with the CinC 2021 tables [5].

**Task.** Eleven diagnoses have one-to-one SNOMED CT ↔ SCP-ECG equivalents:

| Code | Diagnosis |
|---|---|
| SR | sinus rhythm |
| SBRAD | sinus bradycardia |
| STACH | sinus tachycardia |
| SARRH | sinus arrhythmia |
| AFIB | atrial fibrillation |
| AFLT | atrial flutter |
| PAC | premature atrial contraction |
| 1AVB | first-degree AV block |
| RBBB | right bundle branch block |
| LBBB | left bundle branch block |
| LVH | left ventricular hypertrophy |

- A record with several diagnoses takes the first in a fixed priority order.
- The 43,630 records are split into training (29,668), validation (5,236) and test (8,726). The training split is then capped at 5,000 records per class (26,064). Validation and test keep their natural prevalence.

**External corpus.** PTB-XL 1.0.3 [2], with the same label rule:
- fold 10 (n = 2,085) is the zero-shot test set;
- fold 9 (n = 2,083) and folds 1–8 (n = 16,618) are used where stated.

### 3.2 Leakage audit

| Problem in the earlier pipeline | Fix |
|---|---|
| Augmented copies created before the train/test split | Split real records first; augment on the fly, training split only (checked by an assertion) |
| Class cap applied before the split (artificially balanced test set) | Cap the training split only |
| Hand-written SNOMED CT map with wrong names (e.g. PVC labelled "PAC") | Official CinC 2021 mapping [5] |
| Multi-label records forced into one softmax label | Fixed priority rule for the 11-class task; multi-label output for the fine-grained 67-finding task |
| 87 byte-identical recordings | Removed before splitting |
| Decimation ×10 (effective bandwidth about 20 Hz) | Decimation ×5, to 100 Hz |
| Checkpoint selected on accuracy; train and validation losses differed | One loss for both; checkpoint selected on validation macro-F1 (single-label) or macro-AUROC (multi-label) |

With leakage removed, mild augmentation no longer changes macro-F1 (§5.1). The earlier "0.07 → 0.97" jump with augmentation [6] was entirely leakage.

### 3.3 Preprocessing and model

**Preprocessing**, identical for both corpora:
1. take the central 10 s (5,000 samples);
2. remove the mean;
3. apply a 4th-order Butterworth band-pass, 0.5–40 Hz, with zero phase;
4. decimate ×5 to 100 Hz (1,000 samples) with SciPy's anti-aliasing `decimate` [12];
5. z-score each lead.

**Model.** A residual 1D-CNN with 3.72 M parameters:
- a stem convolution with 64 channels and kernel 7;
- four residual blocks with 128, 256, 512 and 512 channels;
- global average pooling;
- fully connected layers 512 → 256 → 128 → 11, with dropout 0.5 and 0.3.

The 128-dimensional vector before the last layer is the **embedding** used in §5.

**Training.**
- Class-weighted cross-entropy (weights clipped to [0.2, 5]) with label smoothing 0.1.
- AdamW [14], learning rate 10⁻³, weight decay 10⁻².
- The learning rate halves on a validation plateau; batch size 128.
- Early stopping on validation macro-F1 with patience 10.

### 3.4 Statistical protocol

**Protocols.**
- *§5–§6.* Every experiment has a written protocol, fixed before it was run, and settings were not changed after results were seen. Three items were added after results and are marked where they appear:
  - the clarification that only seeds with the sign of the mean count (experiment 1; it changes no primary conclusion);
  - the uniform-sample control of G2-B;
  - the cross-seed t-intervals.
- *§4.* The dataset-shift and lead-reduction hypotheses have numeric thresholds in the thesis research plan. They are reported here as measurements, not as tests fixed in advance.

**Endpoints and replication.**
- The co-primary endpoints are Chapman test macro-F1 and PTB-XL fold-10 macro-AUROC.
- Every arm is trained with five seeds. In §4–§5 a seed sets the split, the initialisation and the augmentation draws.

**Paired bootstrap.** Two arms trained with the same seed are compared on the same records, with 1,000 resamples and a two-sided p-value per seed.

**Decision rule.**
- "Improves": the mean difference is positive, and p < 0.05 in at least 4 of 5 seeds, counting only seeds whose difference has the sign of the mean.
- "Harms": the mirror image.
- Otherwise: "no detectable effect".

**Confidence intervals.** Cross-seed 95 % t-intervals are reported as descriptive values. They do not change any verdict.

## 4. Baseline under dataset and lead shift

**Dataset shift** (11 classes, 12 leads, seeds 42–46). These results are reported in full in a companion manuscript [8]. The in-domain and zero-shot rows are the `mild` training arm, the same runs as the `mild` row in §5.1.

| Arm | Trained on | Macro-F1 | Macro-AUROC |
|---|---|---:|---:|
| In-domain (Chapman test) | Chapman | 0.723 ± 0.006 | 0.950 ± 0.004 |
| Zero-shot (PTB-XL fold 10) | Chapman | 0.508 ± 0.018 | 0.888 ± 0.011 |
| From scratch (PTB-XL fold 10) | PTB-XL folds 1–8 | 0.603 ± 0.029 | 0.943 ± 0.006 |
| Pre-trained + fine-tuned (PTB-XL fold 10) | Chapman → PTB-XL folds 1–8 | **0.673 ± 0.014** | **0.959 ± 0.003** |

- **Cost of the shift.** Moving from in-domain to zero-shot costs 0.062 macro-AUROC and 0.215 macro-F1.
- **Pre-training versus training from scratch.** Chapman pre-training beats training from scratch by +0.017 ± 0.008 AUROC and +0.070 ± 0.039 F1, significant in 4 of 5 seeds for both metrics.
- **Why five seeds matter.** Seed 42 alone shows no AUROC effect (+0.003, p = 0.46).

**Lead reduction** (fine-grained task, 67 findings, multi-label, seeds 42–46).

| Leads | Macro-AUROC | ECE before → after temperature scaling |
|---:|---:|---|
| 12 | 0.951 ± 0.004 | 0.034 → 0.032 |
| 6 (I, II, V1, V2, V3, V5) | 0.950 ± 0.001 | 0.035 → 0.033 |
| 3 (I, II, V2) | 0.946 ± 0.002 | 0.038 → 0.036 |
| 1 (I) | 0.906 ± 0.005 | 0.054 → 0.040 |

Going from 12 leads to one costs very different amounts by class group:

| Class group | Δ AUROC (12 → 1 lead) |
|---|---:|
| NORM | −0.002 |
| rhythm | −0.013 |
| conduction | −0.025 |
| hypertrophy | −0.035 |
| ST/T | −0.054 |
| infarction | −0.093 |
| morphology | −0.126 |

- **Where the loss happens.** Almost all of it occurs between three leads and one.
- **Calibration.** The ECE ratio between one lead and twelve is 1.60 ± 0.22 before temperature scaling [15] and 1.26 ± 0.10 after it.

## 5. Three readings of "reference node"

### 5.1 R1: fiducial-point warp as augmentation

**Implementation.** The existing code finds P, Q, R, S and T in each lead (a Pan–Tompkins-style detector), inserts cubic-interpolated nodes into each segment, and resamples the signal to its original length.

**Defects** (checked on 200 Chapman records):
- it is deterministic, so it always produces the same copy;
- each lead is warped separately, so R-peak offsets between leads I and II change by more than 10 ms in 20.5 % of records;
- it only lengthens segments: median QRS +7.6 %, PR +3.8 %;
- in 3 % of records it returns a signal of the wrong length.

**Corrected variant.**
- Fiducial points are found once, in lead II, and one time warp is applied to all 12 leads.
- Each segment is randomly stretched or shrunk (QRS within ±8 %, other segments within ±4 %) on every draw.
- The signal is resampled with Catmull–Rom interpolation.

**Arms** (seeds 42–46, 25 runs):
- `none`;
- `mild` (scale, noise, shift);
- `extras`: shift ±50 ms, amplitude scale, 0.5 Hz baseline wander and 20 dB noise, without the warp;
- `refnode_orig`: the original warp, then the `extras` steps;
- `refnode_corr`: the corrected warp, then the `extras` steps.

| Arm | Chapman F1 | Chapman AUROC | PTB-XL F1 | PTB-XL AUROC |
|---|---:|---:|---:|---:|
| `none` | 0.720 | 0.946 | 0.506 | 0.878 |
| `mild` | 0.723 | 0.950 | 0.508 | 0.888 |
| `extras` | 0.712 | 0.958 | 0.510 | 0.897 |
| `refnode_orig` | 0.714 | 0.956 | 0.526 | 0.898 |
| `refnode_corr` | 0.711 | 0.959 | 0.528 | 0.899 |

**Primary comparisons, against `extras`:**

| Comparison | Chapman F1 | PTB-XL AUROC | Verdict |
|---|---|---|---|
| `refnode_orig` − `extras` | +0.002 (1/5) | +0.001 (0/5) | no detectable effect |
| `refnode_corr` − `extras` | −0.001 (2/5) | +0.002 (2/5) | no detectable effect |

- **Size of effect ruled out.** The t-intervals exclude effects larger than about ±0.02 on both endpoints.
- **Where the AUROC gain over `none` comes from.** Augmentation raises AUROC by about +0.01 in-domain and +0.02 zero-shot. This gain comes from the shared `extras` steps, not from the warp.
- **No F1 gain from augmentation.** No augmentation raises macro-F1.
- **Folds 1–9 (A0).** Rescoring the trained models of this experiment on PTB-XL folds 1–9 also finds no effect. For the warp minus `extras`, the F1 change is +0.006 (original) and +0.018 (corrected), with Holm-adjusted p = 0.55 and 0.49.

### 5.2 R2: the supervisors' curve simplification

**Algorithm.**
- Each lead, as a polyline of 5,000 points, is simplified greedily. Each step deletes the interior point B, between neighbours A and C, with the smallest d(B) = |AB| + |BC| − |AC| ≥ 0. This continues until 500 points remain.
- We reimplemented it with a heap. It matches the original exactly on 24 test leads.
- **Bug in the original:** it squared raw int16 values, which overflow for amplitudes above 181 µV.

**Features.** The normalised lengths of the 499 edges and 498 chords of each lead: 997 values per lead, 11,964 per record.

| Experiment (seeds) | What was tested | Result |
|---|---|---|
| **G1** (42–46) | The 11,964 features fed to a linear SVM and to a dense network, as originally proposed | Macro-F1 **0.123** (SVM) and 0.213 (dense), against 0.720 for the CNN. AUROC 0.563 in-domain and 0.521 zero-shot. **Harms**, 5/5 seeds |
| **G2-A** (47–51) | Order-free summary (11 quantiles of edges and chords per lead, 264 values) built on the 500 nodes, against the same summary on 500 uniformly spaced samples | −0.018 F1 (4/5), −0.056 zero-shot AUROC (5/5): **harms**. The nodes are *worse* points than uniform samples |
| **G2-B** (47–51) | CNN embedding plus node summary, against the embedding alone (logistic heads) | +0.0145 test F1 (5/5), from 0.718 to 0.733; no zero-shot effect. A post hoc control built on the uniform summary gives +0.016, and node minus uniform is −0.001 (0/5): **the gain is not node-specific** |
| **G3** (52–56) | Augmentation: with probability 0.5, a training record is replaced by its rebuild from k ∈ {250, …, 1,250} nodes | Node − none: +0.001 F1 [−0.009, +0.011], +0.003 AUROC [−0.018, +0.023]. Node − uniform rebuild matched on error: +0.004 / −0.005. **No detectable effect** |
| **G4** (52–56) | Confirmation of G2-B's uniform-summary hybrid on CNNs that had never been used with it | Test F1 +0.016 (5/5) replicates. Fold-10 AUROC +0.001 (1/5) does not. Against the CNN's own head, it harms folds 1–8 F1 (−0.008, 4/5). **Not confirmed** |

**Why R2 fails.**
1. *Layout.* Feature j is "the j-th edge", but nodes fall at different times in different records, so feature j means something different in every record. The same lengths reach 0.440 macro-F1 as order-free quantiles (G2, seeds 47–51), against 0.123 laid out by position (G1, seeds 42–46). The two come from different seed sets, so this comparison is unpaired.
2. *Point selection.* Measured after preprocessing, a rebuild from the nodes is closer to the signal than a rebuild from uniform samples only below about 480 points. At 1,250 points its error is four times larger (0.21 against 0.055 SD units). A likely reason, not tested here, is that the greedy cost also spends points on high-frequency detail that the 40 Hz filter removes.

### 5.3 R3: the support-vector-machine reading

**S1** (seeds 42–46, arm `none`): a linear SVM on the CNN embedding, compared with a logistic head on the same embedding and with the CNN's own softmax head.

| Comparison | Endpoint | Δ | Seeds | Verdict |
|---|---|---:|---:|---|
| SVM − logistic head | Chapman macro-F1 | +0.005 | 1/5 | no detectable effect |
| SVM − logistic head | Chapman macro-AUROC | −0.030 | 5/5 | **harms** |
| SVM − logistic head | PTB-XL fold-10 macro-AUROC | −0.033 | 4/5 | **harms** |
| SVM − CNN's own head | Chapman macro-F1 | +0.013 | 4/5 | improves |
| SVM − CNN's own head | Chapman macro-AUROC | −0.024 | 4/5 | **harms** |

- The F1 gain over the CNN's own head comes from refitting a linear head on the embedding. A logistic head does as well, so the SVM itself adds nothing.
- The SVM lowers AUROC in every comparison.

G1's SVM on the reference-node features (0.123 macro-F1, §5.2) is the second test of this reading.

## 6. What does improve: selection on validation data, confirmation on unseen seeds

### 6.1 Design (G5)

**Selection and confirmation are separate.**
- *Screening* (seeds 57–61) is **blind**: the trainer does not score or save the Chapman test split or PTB-XL fold 10.
- Candidates are compared with `extras` on Chapman validation macro-F1 and PTB-XL fold-9 macro-AUROC.
- *Confirmation* retrains only the winner, on seeds 62–66, and scores the test endpoints once.

**Candidates**, all built on `extras`, with settings fixed in advance:
1. mixup with λ ~ Beta(0.2, 0.2) [17];
2. an exponential moving average of the weights with decay 0.999 (cf. [18]);
3. masking: a random 1 s window on all leads with p = 0.5, plus each lead zeroed with p = 0.1 (as in [19]);
4. all three together;
5. a deep ensemble of five `extras` CNNs [16];
6. a deep ensemble of five CNNs trained with all three changes.

**Ensembles in screening.** Models trained on different splits cannot be averaged on Chapman validation data. Ensembles were therefore screened on fold 9 only, leave-one-out: the four other seeds' models against the `extras` model of each seed.

**Eligibility.** A candidate is eligible only if its mean differences are:
- single networks: positive on validation F1 and fold-9 AUROC, and not negative on fold-9 F1 or validation AUROC;
- ensembles: positive on fold-9 F1 and fold-9 AUROC.

**Selection score.**
- score = min(ΔF1 / 0.015, ΔAUROC / 0.02). ΔF1 is validation F1 for single networks and fold-9 F1 for ensembles. The thresholds are the approximate effects that can pass the 4-of-5 rule given the observed seed-to-seed spread.
- Confirmation runs only if the best score is at least 0.5.

**Ensemble members share one split.** Otherwise one member's training records would be in another's test set.
- The split seed is therefore separated from the initialisation seed: group g uses split g and initialisations 100g + m, for m = 0 … 4.
- The comparator is member m = 0, named before any run.

**"Improves overall"** requires both:
- "improves" on both co-primary endpoints;
- "harms" on no set (Chapman test; PTB-XL folds 10, 9 and 1–8) and no metric.

### 6.2 Results

**Screening** (mean Δ against `extras`, validation data only):

| Candidate | Δ val F1 | Δ fold-9 F1 | Δ fold-9 AUROC | Score |
|---|---:|---:|---:|---|
| mixup | +0.003 | −0.003 | −0.007 | not eligible |
| weight averaging | +0.004 | +0.025 | −0.009 | not eligible |
| masking | −0.003 | +0.022 | −0.001 | not eligible |
| all three | +0.006 | +0.015 | −0.005 | not eligible |
| **ensemble of `extras`** | – | +0.019 | +0.014 | **0.70, selected** |
| ensemble of all three | – | +0.020 | +0.006 | 0.32 |

Every single-network change lowered fold-9 AUROC.

**Confirmation** (5 groups × 5 members; ensemble minus member 0; mean, cross-group 95 % t-interval, groups significant in the sign of the mean):

| Set | Metric | Δ | 95 % CI | Groups | Verdict |
|---|---|---:|---|---:|---|
| Chapman test * | macro-F1 | **+0.014** | [+0.007, +0.021] | 4/5 | improves |
| Chapman test | macro-AUROC | +0.012 | [+0.005, +0.018] | 5/5 | improves |
| PTB-XL fold 10 | macro-F1 | +0.007 | [−0.008, +0.021] | 1/5 | no detectable effect |
| PTB-XL fold 10 * | macro-AUROC | **+0.019** | [+0.006, +0.032] | 4/5 | improves |
| PTB-XL fold 9 † | macro-F1 | +0.016 | [+0.012, +0.021] | 3/5 | no detectable effect |
| PTB-XL fold 9 † | macro-AUROC | +0.021 | [+0.008, +0.034] | 4/5 | improves |
| PTB-XL folds 1–8 | macro-F1 | +0.010 | [+0.002, +0.017] | 4/5 | improves |
| PTB-XL folds 1–8 | macro-AUROC | +0.020 | [+0.011, +0.028] | 5/5 | improves |

\* co-primary endpoint. † Fold 9 was the screening set, so these two rows serve only the harm check, not confirmation.

**Verdict: improves overall.**
- Chapman macro-F1 rises from 0.713 to 0.727; PTB-XL fold-10 macro-AUROC from 0.892 to 0.910.
- One group misses significance on each co-primary endpoint: group 62 on F1 (+0.006, p = 0.096) and group 66 on AUROC (+0.002, p = 0.59).
- Expected calibration error on Chapman test is higher for the ensemble (0.167 against 0.145; descriptive, not tested).

## 7. Discussion

**The reference-node readings.**
- *R1 (fiducial warp).* Its defects were fixed, and neither variant changes anything. A plausible reason, not tested here, is size: at 100 Hz a ±8 % change in an 80–100 ms QRS is less than one sample, while the shared shift and noise change the signal far more.
- *R2 (curve simplification).* Fails for two identifiable reasons: a positional layout and worse point selection than uniform sampling.
- *R3 (SVM).* An SVM head lowers AUROC, and its F1 is no better than a logistic head on the same embedding.
- *Scope of the null result.* It holds for the variants and settings tested: the supervisors' node count, the protocol's warp amplitudes, 100 Hz input and 11 classes. Other settings are separate experiments.

**What did help, and why it is credible.**
- The five-CNN ensemble is the only change that passed a selection made blind to the test data, then a single confirmation on unseen seeds.
- G2-B's post hoc hybrid looked as good on its first seeds (+0.007 zero-shot AUROC, 4/5). It failed the same kind of confirmation (G4: +0.001, 1/5).
- A likely reason the ensemble works, not tested here, is that averaging reduces the seed-to-seed variance that otherwise produced significant differences of opposite sign for the same pair of arms (§5.1).
- Its zero-shot AUROC gain (+0.019) is larger than its in-domain gain (+0.012). This is a descriptive comparison, consistent with reports that ensembles are robust under dataset shift [20].

**Lessons.**
1. Split before augmenting, and audit for leakage first.
2. One seed can give any answer. Here, seed 42 alone showed no benefit from pre-training (+0.003 AUROC, p = 0.46), which five seeds confirmed (+0.017, 4/5). A single-seed calibration ratio (1.18) also looked like a falsification, unlike the five-seed value (1.26).
3. Always run a matched control. Uniform sampling matched or beat the reference nodes in G2-A, G2-B and G3.
4. Select on validation data and confirm on unseen data. A post hoc win should not be reported until it has been confirmed.

**Limitations.**
- **Model and data.** One architecture, 100 Hz input and 11 classes for the main experiments.
- **Ensemble comparison.** The ensemble is compared with its own member, not with an independently trained network. It costs five times the compute, and its probabilities are less well calibrated.
- **Multiplicity.** Secondary comparisons have no multiplicity correction.
- **Decimation.** The earlier versions credited their gain to anti-aliased decimation. On the corrected pipeline no input-length comparison has been run, so the effect of decimation itself is untested, not disproved.
- **Thesis title.** The approved proposal does not say which reference-node reading the title means. The answer may change how these results are framed, but not the results themselves.

**Other parts of the thesis, not covered here.** The same pipeline was used to study ECGs digitised from paper images and a vision-language model that reads their layout. On standard 3×4 printouts, the 10 s rhythm strip is a far better classifier input than the 2.5 s lead-I segment (macro-AUROC 0.914 against 0.801). The model's layout reads improve digitisation by more than 3 dB, but its diagnoses are not a useful second opinion. These results are reported separately.

## 8. Conclusion

1. The previously reported 88.43 % → 97.34 % figures came from a pipeline with data leakage and are invalid. On a corrected pipeline the CNN reaches 0.950 macro-AUROC in-domain and 0.888 zero-shot on PTB-XL, and Chapman pre-training plus fine-tuning reaches 0.959.
2. **R1 (fiducial warp).** No detectable effect (effects above about ±0.02 excluded).
3. **R2 (curve simplification).**
   - Its features classify near chance as originally laid out (macro-F1 0.123).
   - It selects worse points than uniform sampling.
   - As augmentation it has no detectable effect.
   - The only gain it appeared to give (G2-B) is not specific to the nodes, and its zero-shot part was not confirmed (G4).
4. **R3 (SVM).** An SVM head lowers AUROC, and its F1 is no better than a logistic head on the same embedding.
5. Among six training changes selected on validation data and confirmed once on unseen seeds, only a five-CNN ensemble improves overall: +0.014 macro-F1 in-domain and +0.019 macro-AUROC zero-shot, with no metric worse.

## 9. Data, code and result files

Both corpora are openly available on PhysioNet [2], [9]. Code, protocols and result files are in the project repository *(link given on publication)*.

| Section | Result file |
|---|---|
| §4 | `results/h1_*.json`, `results/e3_lead_calibration_5seeds.json` |
| §5.1 | `results/refnode_ablation_summary.json` (A0: `results/followup_s1_a0_g1_summary.json`) |
| §5.2 | `results/followup_s1_a0_g1_summary.json`, `results/g2_summary.json`, `results/g2_hybrid_uniform_summary.json`, `results/g3_summary.json`, `results/g4_summary.json` |
| §5.3 | `results/followup_s1_a0_g1_summary.json` |
| §6 | `results/g5_screen_summary.json`, `results/g5_confirm_summary.json` |

Each experiment's protocol and full tables are in `RefNode_Experiment_Protocol.md`, `S1_A0_G1_Experiment_Protocol.md`, `G2_OrderFree_RefNode_Protocol.md`, `G3_NodeRebuild_Augmentation_Protocol.md`, `G4_Hybrid_Head_Confirmation_Protocol.md` and `G5_Recipe_Screen_Confirm_Protocol.md`.

## References

1. Hannun, A. Y., Rajpurkar, P., Haghpanahi, M., et al. (2019). Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms using a deep neural network. *Nature Medicine, 25*(1), 65–69. https://doi.org/10.1038/s41591-018-0268-3
2. Wagner, P., Strodthoff, N., Bousseljot, R.-D., et al. (2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific Data, 7*(1), 154. https://doi.org/10.1038/s41597-020-0495-6
3. Strodthoff, N., Wagner, P., Schaeffter, T., & Samek, W. (2021). Deep learning for ECG analysis: Benchmarks and insights from PTB-XL. *IEEE Journal of Biomedical and Health Informatics, 25*(5), 1519–1528. https://doi.org/10.1109/JBHI.2020.3022989
4. Perez Alday, E. A., et al. (2020). Classification of 12-lead ECGs: the PhysioNet/Computing in Cardiology Challenge 2020. *Physiological Measurement, 41*(12), 124003. https://doi.org/10.1088/1361-6579/abc960
5. Reyna, M. A., Sadr, N., Perez Alday, E. A., et al. (2021). Will two do? Varying dimensions in electrocardiography: The PhysioNet/Computing in Cardiology Challenge 2021. In *Computing in Cardiology* (pp. 1–4). https://doi.org/10.23919/CinC53138.2021.9662687
6. Nazarkulov, E. (2026). Re-examining 12-lead ECG benchmarks: Anti-aliased decimation, label granularity, and cross-dataset transfer. In *Proceedings of the 1st International Turkic World Congress on Artificial Intelligence and Digital Transformation (TURKWAI 2026)* (pp. 313–317). Bishkek. *(Results withdrawn; see §1.)*
7. Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns, 4*(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
8. Nazarkulov, E., & Sultanov, R. Dataset shift and lead reduction in a compact 12-lead ECG classifier: A leakage-audited, multi-seed study. Manuscript in preparation (IISEC 2027).
9. Zheng, J., Guo, H., & Chu, H. (2022). A large scale 12-lead electrocardiogram database for arrhythmia study (version 1.0.0). *PhysioNet*. https://doi.org/10.13026/wgex-er52
10. Zheng, J., Zhang, J., Danioko, S., et al. (2020). A 12-lead electrocardiogram database for arrhythmia research covering more than 10,000 patients. *Scientific Data, 7*(1), 48. https://doi.org/10.1038/s41597-020-0386-x
11. Goldberger, A. L., Amaral, L. A. N., Glass, L., et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. *Circulation, 101*(23), e215–e220. https://doi.org/10.1161/01.CIR.101.23.e215
12. Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2
13. Iwana, B. K., & Uchida, S. (2021). An empirical survey of data augmentation for time series classification with neural networks. *PLoS ONE, 16*(7), e0254841. https://doi.org/10.1371/journal.pone.0254841
14. Loshchilov, I., & Hutter, F. (2019). Decoupled weight decay regularization. In *Proceedings of ICLR*.
15. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. In *Proceedings of ICML*, PMLR 70, 1321–1330.
16. Lakshminarayanan, B., Pritzel, A., & Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. In *Advances in Neural Information Processing Systems 30*. https://doi.org/10.48550/arXiv.1612.01474
17. Zhang, H., Cisse, M., Dauphin, Y. N., & Lopez-Paz, D. (2018). mixup: Beyond empirical risk minimization. In *International Conference on Learning Representations (ICLR)*. https://doi.org/10.48550/arXiv.1710.09412
18. Polyak, B. T., & Juditsky, A. B. (1992). Acceleration of stochastic approximation by averaging. *SIAM Journal on Control and Optimization, 30*(4), 838–855. https://doi.org/10.1137/0330046
19. Park, D. S., Chan, W., Zhang, Y., et al. (2019). SpecAugment: A simple data augmentation method for automatic speech recognition. In *Proc. Interspeech 2019* (pp. 2613–2617). https://doi.org/10.21437/Interspeech.2019-2680
20. Ovadia, Y., Fertig, E., Ren, J., et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift. In *Advances in Neural Information Processing Systems 32*. https://doi.org/10.48550/arXiv.1906.02530
