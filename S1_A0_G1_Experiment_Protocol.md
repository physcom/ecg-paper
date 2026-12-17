# Follow-up experiments S1, A0, G1: protocol

**Written:** 2026-11-11, before any result of these experiments was computed.
**Context:** `RefNode_Experiment_Protocol.md` (first experiment, completed) and `Thesis_Method_Literature_Review.md`.
**Rule:** every outcome is reported, including null and harmful ones. Settings are not changed after results are seen; any change is logged in section 6 with its date and reason.

## 0. What the thesis method is

The supervisors' original pipeline is in `ML/ekg/pipeline/`. Its "reference nodes" (`uzel` in `myLibrary.MyMethod`) are the points kept by a greedy simplification of each lead's curve. The algorithm:
- Points are (sample index, amplitude).
- Repeat: remove the interior point B with the smallest path-length excess d = |AB| + |BC| − |AC|, where A and C are B's current neighbours.
- Stop when 500 of the 5,000 points remain.

The features ("invariants") are the remaining edge lengths followed by the chord lengths |AC|, divided by their sum: 997 per lead, 11,964 per record. They were fed to dense networks. The proposal names the method "reference node method (SVM)".

Experiment G1 evaluates this method as the supervisors defined it, with an SVM, on the same records and splits as the CNN.

## 1. Shared setup (unchanged from the first experiment)

- **Chapman:** the corpus as cached in `results/refnode_cache/intersection_12lead_100hz.npz`: 43,630 records, 11 classes. Seeds 42–46. For every seed, the split is reproduced exactly as `train_model` makes it:
  - stratified 80/20 test split, then 85/15 train/validation, `random_state = seed`;
  - training split capped at 5,000 per class with `default_rng(seed)`.
- **PTB-XL** (cached intersection sets, same preprocessing and label order):

  | Set | n | Labels human-validated |
  |---|---|---|
  | fold 10 | 2,085 | 100 % |
  | fold 9 | 2,083 | 100 % |
  | folds 1–8 | 16,618 | ≈ 67 % (`validated_by_human` in `ptbxl_database.csv`) |

- **Statistics:** paired bootstrap, 1,000 record-level resamples, two-sided p, per seed (scorer from `scripts/refnode_report.py`).
- **Decision rule:**
  - An arm "improves" if the mean difference is positive and p < 0.05 in at least 4 of 5 seeds, counting only seeds whose difference has the same sign as the mean.
  - "Harms" is the mirror image. Anything else is "no detectable effect".
  - p = 0 from the bootstrap is reported as p < 0.002.
- **"All cases":** every arm and seed, both metrics (macro-F1 and macro-AUROC), and every evaluation set listed for the experiment. Only the endpoint named "primary" carries a confirmatory claim; everything else is descriptive.

## 2. A0: rescoring the 25 trained models on PTB-XL folds 1–9

- **Question:** does the zero-shot macro-F1 trend of the first experiment carry over to records never used to score these models? On fold 10 the trend was `refnode_orig` − `extras` +0.016 and `refnode_corr` − `extras` +0.018, not confirmed.
- **Models:** all 25 runs in `models/refnode/<arm>_seed<k>/`, scored without any change (`pre_probs`, argmax).
- **Pre-check:** the label order of the fold-9 and folds-1–8 caches equals that of the fold-10 cache; the class distributions are printed.
- **Primary endpoint:** macro-F1 on folds 1–9 combined (n = 18,701).
  - Two primary comparisons: `refnode_orig` − `extras` and `refnode_corr` − `extras`.
  - Test: one-sample t-test of the 5 per-seed differences, two-sided, Holm-corrected over the two comparisons, α = 0.05.
  - With n = 18,701 the per-seed bootstrap p is small for almost any difference. The 4-of-5 bootstrap rule could then pass by sign pattern alone, so it is reported only descriptively here.
- **Descriptive:**
  - fold 9 and folds 1–8 separately;
  - macro-AUROC;
  - all 7 comparisons of the first experiment.
- **What A0 can and cannot show:**
  - It tests whether the fold-10 trend holds on new records for the same five trained models per arm.
  - It cannot remove luck from the training runs.
  - A positive primary result would justify a fresh-seed confirmation (about 30 runs). A null result means the fold-10 trend was most likely noise.

## 3. S1: SVM head on the CNN's own features

- **Question:** does replacing the CNN's softmax head with a linear SVM (the proposal's "SVM") change classification? A refitted logistic head is used as the control, so that the comparison isolates the loss, not the refitting.
- **Models:** all 25 runs. The checkpoint is the one that produced the saved `predictions.npz`. A run counts as aligned if the recomputed Chapman test logits equal the saved `test_logits` (max abs difference < 1e-3) and the recomputed `val_y`/`test_y` equal the saved ones. If any run fails this, S1 stops for that run.
- **Features:** the 128-d output of `fc2` after ReLU (the input of the final layer), in eval mode. They are standardised with the training-split mean and SD.
- **Heads:** both are fitted on the capped training split, with C chosen by validation macro-F1 over {0.001, 0.01, 0.1, 1, 10}.
  - **SVM:** `sklearn.svm.LinearSVC`, squared hinge, L2, one-vs-rest, `class_weight='balanced'`, `max_iter = 5000`. Scores are `decision_function`, and the prediction is the argmax.
  - **Logistic control:** `LogisticRegression`, multinomial, L2, `class_weight='balanced'`, `max_iter = 2000`. Scores are probabilities.
- **Primary endpoint:**
  - Comparison: Chapman test macro-F1, SVM − logistic, for arm `none` (the plain CNN), seeds 42–46.
  - Test: the decision rule in section 1.
- **Descriptive:**
  - SVM − logistic for the other 4 arms;
  - SVM − original head, and logistic − original head;
  - macro-AUROC;
  - PTB-XL fold 10, fold 9 and folds 1–8.
- **Seeds:** S1 adds new arms to existing trained models, so it reuses seeds 42–46.

## 4. G1: the supervisors' reference-node features with an SVM

- **Question:** how does the original reference-node method (node features + classifier) perform on the leakage-free split, in-domain and zero-shot, compared with the CNN?
- **Feature extraction:**
  - **Algorithm:** a port of the exact algorithm `myLibrary.MyMethod`, which is what `invarintySignal-01.py` uses. The hierarchical approximation of `invarintySignal-03.py` is not used.
    - N = 500 nodes.
    - x = sample index 0…4999; y = amplitude in µV.
    - Arithmetic in float64. The original code computes squared differences in int16, which overflows above 181 µV; this is a documented deviation (section 6).
    - Ties are broken as `np.argmin` does (first index).
  - **Port validation (before any classifier is trained):** on at least 24 leads from at least 2 Chapman records, the port must give the same surviving node indices and the same feature vector (max abs difference < 1e-12) as the original `MyMethod` run on the same leads cast to float64.
  - **Signals:**
    - Chapman: raw `.mat` `val` (1000/mV, i.e. µV).
    - PTB-XL: `records500` read with `scripts/ptbxl_common.read_record` (mV), multiplied by 1000.
    - Lead order I, II, III, aVR, aVL, aVF, V1–V6 in both corpora.
    - All Chapman records in the corpus are 5,000 samples long. Any record that is not is resampled to 5,000 points with the supervisors' `linear_interpol`, and the count of such records is reported.
  - **Row alignment:** Chapman record names are recovered by re-running the cache builder's record loop. Assert that it gives 43,630 rows with the same labels as the cache, and that re-preprocessing 50 random rows reproduces the cached signals (max abs difference < 1e-4). PTB-XL rows are taken by `ecg_id` from the caches.
- **Classifiers** (on the same splits and training cap as the CNN, per seed):
  - **SVM (primary):** `LinearSVC` as in S1, on features standardised with training-split statistics.
  - **Dense network:** the supervisors' `DiagnosLearning2.py` architecture adapted to 11 classes: Dense(11,964, ReLU) → Dense(11). Training:
    - Adam, learning rate 1e-3, batch 100, unweighted cross-entropy;
    - up to 100 epochs, best epoch by validation macro-F1, patience 10;
    - same standardised inputs.
- **Primary endpoint:**
  - Comparison: Chapman test macro-F1, reference-node SVM − CNN `none` (same seed, same test records).
  - Test: the decision rule in section 1.
- **Descriptive:**
  - dense network − CNN, SVM − dense network;
  - macro-AUROC;
  - PTB-XL fold 10, fold 9 and folds 1–8 (zero-shot: features from PTB-XL, classifier trained on Chapman);
  - per-class F1.
- **Memory:** features are stored as float32 memmaps (43,630 × 11,964 ≈ 2.1 GB; PTB-XL ≈ 1.0 GB).

## 5. Not run in this round

- **Node-based signal variants as augmentation.** The idea is to rebuild each lead from k reference nodes with `linear_interpol` and train the CNN on these variants. It is our extrapolation of `grafic_signal_SNM.py`, which rebuilds signals to show doctors what N nodes preserve, not to augment. It will be offered to the supervisors and not run without their agreement.
- **Fresh-seed confirmation of A0.**

## 6. Amendment and deviation log

- **2026-11-11, written before running.** G1 uses float64 arithmetic. The original `MyMethod` receives int16 `.mat` values, and `(y0[i-1]-y0[i+1])**2` overflows in int16.
  - In record JS00001, 856 of 59,976 squared chords at the first stage come out negative.
  - `np.sqrt` turns these into NaN, and `np.argmin` then removes the NaN points first.
  - On the first 1,200 samples of lead II, the int16 and float64 feature vectors differ by up to 0.013. The vector has 997 entries summing to 1, so a typical entry is about 0.001.
  - Results "as written" (int16) are not computed in this round.
- **2026-11-11, implementation only, before any G1 result.** In G1 the SVM is now solved on the GPU (`training/gpu_linear_svc.py`), not with `sklearn.svm.LinearSVC`.
  - **Why:** sklearn's liblinear did not finish the first of 25 fits in 36 minutes on 26,064 × 11,964 features, because it copies the dense matrix into its own sparse format.
  - **What did not change:** the objective is identical (squared hinge, L2, one-vs-rest, balanced class weights, regularised intercept), and so are the C grid and the selection rule.
  - **Check** (`scripts/validate_gpu_linear_svc.py`, 2,500 records):
    - The GPU solution reaches the optimum, with max gradient 7e-7 at C = 0.001 and 9e-6 at C = 0.1.
    - Its objective is lower than sklearn's: 3.404 vs 3.800 and 4.516 vs 4.523. sklearn had stopped early, with max gradient 0.12–0.14.
  - **Unchanged:** S1 keeps `sklearn.svm.LinearSVC`, since its 128-d features are small.
- **2026-11-11, check of S1's solver.** S1's sklearn SVM heads were fitted with warnings suppressed, so one was rechecked (arm `none`, seed 42, chosen C = 0.001).
  - With warnings recorded, sklearn raises none.
  - It reproduces the saved S1 test macro-F1 (0.7311).
  - The GPU solver's exact optimum gives 0.7303, with 97.9 % of test predictions identical.
  - The S1 results stand.
- **2026-11-11, post hoc and exploratory, after the G1 results.** This check is not part of the protocol and carries no confirmatory weight.
  - **Why it was run:** to see whether G1's near-chance result comes from a bug or from the feature layout.
  - **Feature check:** every lead's 997 features sum to 1.000000.
  - **Method:** on seed 42 only, the same reference-node features were summarised without their order (11 quantiles of the edge lengths and of the chord lengths, per lead: 264 features) and fed to a balanced logistic regression, with C chosen on validation.
  - **Result:** Chapman test macro-F1 0.431 and macro-AUROC 0.876, against 0.123 and 0.563 for the protocol's position-ordered features. The nodes carry diagnostic information, and the original layout (feature k = "the k-th remaining edge") hides it.
  - **Next:** a confirmatory test would need its own protocol, with fresh seeds or the untouched PTB-XL data.
- **2026-11-12, forward note.** The confirmatory test was run as G2 (`G2_OrderFree_RefNode_Protocol.md`, seeds 47–51) and corrects the reading above.
  - Question A found the same summary built from 500 uniformly spaced samples better than the one built from the reference nodes: −0.018 test macro-F1, verdict "harms".
  - The information is therefore in the order-free length distribution, not in the node selection.
- **2026-11-12, section 5 item "Node-based signal variants as augmentation".** It is now run as G3 (`G3_NodeRebuild_Augmentation_Protocol.md`).
  - It was run at the student's request. The supervisors have not yet been consulted.
  - It remains our extrapolation of `grafic_signal_SNM.py`, not the supervisors' method.
