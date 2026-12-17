# Thesis method: what the title means, what the literature says, what to run next

**Date:** 2026-11-11
**For:** Elaman Nazarkulov, Assoc. Prof. Dr. Bakyt Sharshenbaev (scientific supervisor), Assoc. Prof. Dr. Rayimbek Sultanov (co-supervisor)
**Status:** literature review and options. No new experiment has been run. Any experiment below needs its own protocol, written before it runs.

---

## 1. The title is ambiguous at the source

The approved title (all four languages) is:

> Neural network for diagnosing heart diseases using 12-channel ECG **based on signal augmentation with the reference node method** /
> Referans düğüm yöntemiyle sinyal büyütmeye dayalı… / …на основе аугментации сигнала методом опорного узла / …таяныч түйүн ыкманын жардамы менен сигналды аугментациялоого негизделген…

The approved proposal (`TezOneri_2351y01005_*.pdf`, section 5) defines the method in all four languages as:

> "Reference node method (SVM)… Using the Support Vector Machine (SVM) method allows obtaining accurate results for classification and regression."
> RU: «Метод опорного узла (SVM)… метода опорных векторов (SVM)»; TR: «Referans düğüm yöntemi (SVM)… Destek Vektör Makineleri (SVM)»; KG: «таяныч түйүн ыкмасы (SVM)».

**Update, same day: the supervisors' own pipeline settles the term.** `ML/ekg/pipeline/` contains the supervisors' original code. There the "nodes" are the points kept by a greedy simplification of each lead's curve (`uzel = 500` in `myLibrary.MyMethod`):
- each step removes the point B with the smallest path-length excess |AB| + |BC| − |AC|, until 500 of the 5,000 points remain;
- the normalised edge and chord lengths of the remaining nodes are the features ("invariants"), 11,964 per record;
- the features were classified with dense networks, and the proposal adds "(SVM)".

So «опорный узел» is not a calque of «опорный вектор», as first guessed below; it is a node of this curve simplification. The method is evaluated as reading G in `S1_A0_G1_Experiment_Protocol.md`. The earlier analysis is kept below for the record.

*Earlier analysis (superseded):* "опорный узел / таяныч түйүн / referans düğüm" was taken to come from «опорный вектор» (support vector). Section 5 lists two separate methods: "signal augmentation" and "reference node method (SVM)". The SVM is described as a classifier. Elsewhere, the proposal says that augmentation "using the reference node method" generates new variants of ECG data. These descriptions do not fit together: an SVM is a classifier, not an augmentation method.

The fiducial-point spline warp in `ML/ekg/files/augmentation.py` ("support nodes" inserted between P, Q, R, S, T) was written later to match the wording. No published source for it was found (section 3.1). The two references the old papers gave for it do not exist.

**Is the title wrong?** It is not contradicted by the results: it names a method and does not promise that the method improves accuracy. A rigorous negative result for the method is a valid thesis outcome. But the method itself is undefined. **The first step is to ask both supervisors which of three readings was meant.** Doç. Dr. Sharshenbaev is the scientific supervisor on the form; Doç. Dr. Sultanov signed the RU version.

| Reading | What "reference node method" means | Status in this project |
|---|---|---|
| **N (nodes)** | interpolation knots placed at fiducial points; the signal is locally stretched between them (numerical-methods meaning of «опорные узлы») | implemented and tested: no detectable effect at the strength used (RefNode_Experiment_Protocol.md) |
| **S (SVM classifier)** | ordinary signal augmentation **plus** a support vector machine classifier, as section 5 of the proposal literally lists them | not implemented; option S1 below |
| **S′ (SVM-guided oversampling)** | support-vector-guided oversampling (SVM-SMOTE) as the "augmentation". **This is our proposed bridge between the SVM and augmentation wordings; the proposal does not mention SMOTE** | not implemented; option S2 below |
| **G (geometric nodes, the supervisors' code)** | nodes kept by greedy curve simplification (`pipeline/myLibrary.MyMethod`); normalised edge and chord lengths as features; classified with an SVM or a dense network | evaluated as G1 in `S1_A0_G1_Experiment_Protocol.md` |

Changing the title is slow (department and institute approval, 4–8 weeks, per `Thesis_Title_vs_Code_Gap_Analysis.md`) and is not needed under either reading.

---

## 2. How the review was done, and how far to trust it

Three searches were run in parallel. They covered three areas: fiducial and time-warp augmentation, SVM-based methods, and published models and augmentations this project has not tried.

- **Identifiers verified.** Every DOI and arXiv id cited here was resolved against Crossref or the arXiv API on 2026-11-11, and each resolves to the paper named. That covers 11 DOIs and 25 arXiv ids found by the searches, not all of them cited below.
- **Numbers and venues not verified.** No paper was read in full. Numbers come from results sections or abstracts, through a summarising fetch tool. Conference venues and years for arXiv-hosted papers come from the agents, not the publisher.
- **Reading depth.** §3.1 and §3.2 give it per entry. In §3.3 every number is "results section via summary" unless the entry says "abstract".
- **Before citing any number in a paper:** open the PDF and check it against the table named.
- **arXiv-only papers are labelled.** They are not peer-reviewed.

---

## 3. Findings

### 3.1 Reading N: fiducial- and time-warp augmentation

- **No source for the method.** Russian, Turkish and English searches found no "reference/support node" ECG augmentation (support/reference nodes, control points, spline interpolation, «опорные узлы», «referans düğüm»). Treat it as a method defined in this project.
- **No controlled study of a fiducial-anchored piecewise warp.** None was found that tests such a warp (P/QRS/T boundaries) on 12-lead classification against a no-augmentation baseline.
- **Published warps are much stronger than ours.** Ours: QRS ±8 %, other segments ±4 %. At 100 Hz that is under one sample.

| Source | Warp used | Reported effect | Read |
|---|---|---|---|
| Soltanieh, Etemad, Hashemi, IJCNN 2022, arXiv:2206.07656 | segment time warp, factors 0.25–0.75, 2–4 segments, **PTB-XL 100 Hz, 12×1000** (our format) | time warp, noise and permutation were the best three of seven augmentations for contrastive pre-training (Table II) | results via summary |
| Iwana & Uchida, PLOS ONE 2021, doi:10.1371/journal.pone.0254841 | window warp (10 % window at 0.5× or 2×); spline time warp σ = 0.2 | 128 UCR datasets. ResNet: none 81.39, window warp 82.32, time warp 79.62 (Tables 1–2). Authors: global time warp too strong; window warp preferred | partial |
| Raghu et al., CHIL 2022, arXiv:2204.04360 (TaskAug) | learned policy incl. random temporal warp, 250 Hz | PTB-XL N = 1000: only MI significant (82.3 vs 80.0 AUROC); gains under 1 point at larger N | results via summary |
| Nemati, arXiv:2510.24740 (**arXiv-only**, STAR) | per-R-R stretch 0.6–1.6× plus amplitude scaling | macro AUROC 0.91 vs 0.85, but the baseline overfits, no seeds are reported, and warp and amplitude are mixed | weak evidence |

- **Why our warp may have shown nothing (inference, not from a paper):**
  - A ±8 % change to an 8–10-sample QRS is below one sample.
  - Shift ±50 ms and 20 dB noise change the signal far more, and they were present in every arm.
  - Augmentation gains shrink as N grows (TaskAug), and we train on up to 5,000 records per class.
- **The case for stronger warps is weaker than it looks.**
  - The strong-warp regime (Soltanieh) is contrastive pre-training, where the label does not have to survive the warp.
  - In supervised training, Iwana & Uchida's global time warp *lowered* ResNet accuracy (81.39 → 79.62).
  - A large QRS stretch can change the diagnosis. Stretching a 100 ms QRS by 40 % gives 140 ms, past the 120 ms bundle-branch-block threshold. Stretching PR changes the 1AVB criterion (200 ms).
  - Any strong-warp arm therefore needs a harm endpoint for 1AVB, RBBB and LBBB.

### 3.2 Reading S: SVM-based methods

| Source | What it is | ECG evidence | Read |
|---|---|---|---|
| Nguyen, Cooper, Kamei 2011, doi:10.1504/IJKESDP.2011.039875 (SVM-SMOTE) | fits an SVM, then synthesises minority samples around its support vectors (`imblearn.over_sampling.SVMSMOTE`) | none found | metadata + implementation source |
| Han et al. 2005, doi:10.1007/11538059_91 (Borderline-SMOTE); Chawla et al. 2002, doi:10.1613/jair.953 (SMOTE) | ancestors, feature-space interpolation | none | metadata / abstract |
| Dablain, Krawczyk, Chawla, IEEE TNNLS 2023, doi:10.1109/TNNLS.2021.3136503 (DeepSMOTE) | SMOTE in an autoencoder's latent space, decoded back to the input | images only | results via summary |
| Qiu et al., arXiv:2202.00567 (**arXiv-only**) | SMOTE / ADASYN on 12-lead PTB-XL | **SMOTE lowered AUROC**: 0.843 → 0.799 (Table 2) | results via summary |
| Tang, arXiv:1306.0239 (ICML 2013 workshop) | squared-hinge (SVM) head on a deep net | non-ECG: about 1–2 points better than softmax | results via summary |
| Mahajan et al., Cardiovasc. Digit. Health J. 2020, doi:10.1016/j.cvdhj.2020.04.001 | CNN features fed to an SVM, single-lead CinC 2017 | about +0.02 F1 on a validation split; split-by-patient not stated | results via summary |
| Ozaltin & Yeniay, Soft Computing 2023, doi:10.1007/s00500-022-07729-x | CNN-SVM on scalograms | 99 % accuracy, but class = source database and the split is random: **leaky, do not cite as evidence** | results via summary |

**Conclusion for readings S and S′:**
- **Reading S (literal proposal):** an SVM classifier on the CNN's features (S1). This matches the proposal's text directly.
- **Reading S′ (our bridge):** support-vector-guided oversampling in the CNN's embedding space (S2). This is feature-space oversampling, not signal augmentation, so call it what it is.
- **Not defensible on raw signals:** run directly on raw 12×1000 signals, SVM-SMOTE would average misaligned heartbeats.
- **Likely outcome:** small. The evidence for an SVM head on ECG is weak, and ordinary SMOTE hurt PTB-XL in the one comparison the search found (an arXiv preprint).

### 3.3 Published models and augmentations not yet tried

Our current numbers: in-domain macro-AUROC 0.95, macro-F1 0.72; PTB-XL zero-shot 0.89 and 0.51.

| # | Candidate | Key evidence (as reported) | Cost on the RTX 5090 (estimate) | Note |
|---|---|---|---|---|
| B1 | CutOut / CutMix / MixUp | Kim et al., CinC 2026 abstract #96 (no DOI): ResNet34, CPSC2018 → US data; external F1 rose significantly only for CutOut (0.588) and CutMix. Guo et al., arXiv:2309.09970: PTB-XL accuracy 77.9 → 79.6 (CutMix) | a few lines in the training loop; 25 runs ≈ 1.5 h | the only area with direct cross-dataset evidence |
| B2 | Test-time adaptation (AdaBN, TENT, SAR, BeatRhythm-TTA) | Jiang et al., arXiv:2608.23347 (**arXiv-only**, 3 runs): PTB-XL → CPSC/Georgia AUC 88.11 → 88.84, F1 60.59 → 62.42; plain TENT gives no gain | no retraining; runs on the existing 25 models | the source-only AUC (88.1) is close to our 0.89 |
| B3 | Pretrained initialisation (ECGFounder, ST-MEM) | ECGFounder, NEJM AI 2025, doi:10.1056/AIoa2401033: external PTB-XL mean AUROC 0.924; MIT weights on Hugging Face. ST-MEM, ICLR 2024, arXiv:2402.09450: PTB-XL AUROC 0.933 vs 0.905 for a from-scratch ViT-B | hours; 76 M parameters at 500 Hz | **contamination audit needed**: ST-MEM pre-trains on Chapman. **ECG-FM** (arXiv:2408.05178) pre-trains on PhysioNet 2021, which includes Chapman and PTB-XL, so it **cannot** be used for a zero-shot claim |
| B4 | CPC self-supervised pre-training | Mehari & Strodthoff, arXiv:2103.12676 (**arXiv-only**): PTB-XL fine-tuned macro-AUC 0.9418 vs 0.9318 for the same architecture trained supervised (Table II; xresnet1d50 0.9242) | days of pre-training | modest in-domain gain |
| B5 | S4 architecture | Mehari & Strodthoff, ML4H 2022, arXiv:2211.07579: 0.9417 vs 0.9286 | moderate | no cross-dataset result |
| B6 | Benchmark CNNs (xresnet1d101, inception1d) | Strodthoff et al., IEEE JBHI 2021, doi:10.1109/JBHI.2020.3022989: confidence intervals overlap with the ResNet baseline | low | a baseline, not a contribution |
| B7 | Generative augmentation (SSSD-ECG, diffusion) | Lopez Alcaraz & Strodthoff, Comput. Biol. Med. 2023, doi:10.1016/j.compbiomed.2023.107115; Núñez et al., arXiv:2411.18456: no gain on single datasets (PTB-XL 0.9530 vs 0.9549) | high | low priority |

Other leads that were found but not verified (not to be cited yet):
- HuBERT-ECG (medRxiv, doi:10.1101/2024.11.14.24317328): numbers not seen;
- CLOCS (ICML 2021, arXiv:2005.13249);
- MERL (arXiv:2403.06659);
- domain generalisation (Ballas & Diou, arXiv:2208.09656, single run);
- the CinC 2020 and 2021 winning methods.

---

## 4. Ranked options

Ranking criteria:
1. Does it fit the title?
2. How strong is the evidence?
3. Does it fit the existing runner?
4. Can it be done before the January 2027 deadline?

| Rank | Option | Title fit | Runs | Why |
|---|---|---|---|---|
| 1 | **S1: SVM classifier on embeddings from the existing 25 models** | reading S, literal | **no new training**: embed, fit, score (under 1 h) | matches the proposal's own wording; cheap; clean comparison on the same models and test records |
| 2 | **A0: retest the zero-shot macro-F1 trend on PTB-XL folds 1–9** | reading N | **no new training**: score the existing 15 models (`extras`, `refnode_orig`, `refnode_corr`) on 18,701 cached PTB-XL records never used to score them | the only lead from the first experiment (+0.016…+0.018); new records rather than reused fold 10. Label order of the cache must be checked first |
| 3 | S2: SVM-SMOTE on embeddings | reading S′ (our bridge) | no new training | cheap, but feature-space only and the evidence points to small or negative effects |
| 4 | **A1: warp-strength ladder.** Corrected warp at ±8 %, ±20 %, ±40 %, plus a window-warp arm and the `extras` control | reading N | about 25 runs (≈ 1.5 h) | asks whether the null result came from a warp that was too weak; strong warps risk changing the diagnosis, so harm is an endpoint |
| 5 | **B1 + B2: CutMix/CutOut, and test-time adaptation** | outside the title | 25 runs + no-retrain TTA | strongest cross-dataset evidence; suits a follow-up paper rather than the thesis title |
| 6 | B3: pretrained initialisation with a contamination audit | outside the title | hours | most work; good for a later paper |

If A0 is ever re-run with fresh training seeds instead:
- the first experiment's per-seed differences in zero-shot macro-F1 had SD ≈ 0.018, against a mean of ≈ 0.017;
- a paired test across seeds then needs about 10 seeds for 80 % power;
- 0.017 is probably an over-estimate, so 10 seeds is a minimum.

### Outcomes so far (added 2026-11-12)

| Option | Outcome | Details in |
|---|---|---|
| S1 | no detectable effect (+0.005, 1/5 seeds) | `S1_A0_G1_Experiment_Protocol.md` |
| A0 | no detectable effect on folds 1–9 | `S1_A0_G1_Experiment_Protocol.md` |
| G1 (supervisors' features, original layout) | near chance (macro-F1 0.123) | `S1_A0_G1_Experiment_Protocol.md` |
| G2 (order-free summary, fresh seeds 47–51) | see below | `G2_OrderFree_RefNode_Protocol.md` |
| G3 (node-rebuilt variants as training augmentation, seeds 52–56) | no detectable effect on both co-primary endpoints, P1 and P2 | `G3_NodeRebuild_Augmentation_Protocol.md` |
| G4 (confirmation of the uniform-summary hybrid head, seeds 52–56) | not confirmed: in-domain F1 gain replicates, zero-shot AUROC gain does not | `G4_Hybrid_Head_Confirmation_Protocol.md` |
| G5 (blind recipe screen, seeds 57–61; confirmation, seeds 62–66) | ensemble of 5 CNNs improves overall; single-model tweaks fail screening | `G5_Recipe_Screen_Confirm_Protocol.md` |

G2 results:
- **Node selection:** the summary built on the reference nodes is worse than the same summary on 500 uniformly spaced samples (−0.018, "harms").
- **Adding the node summary to the CNN:** +0.0145 test macro-F1, "improves", but not on PTB-XL zero-shot.
- **Post hoc check:** the uniform-sample summary gives the same gain, so it is not specific to the reference nodes.

G3 results:
- **Node-rebuild augmentation vs none:** test macro-F1 +0.001, PTB-XL fold-10 AUROC +0.003, no detectable effect.
- **Node rebuild vs an RMSE-matched uniform rebuild:** +0.004 and −0.005, no detectable effect.

G4 results:
- **Uniform-summary hybrid head vs CNN-128 head, on fresh seeds:**
  - test macro-F1: +0.016, 5/5, "improves" (replicates G2);
  - PTB-XL fold-10 AUROC: +0.001, 1/5, no detectable effect (G2's +0.007 at 4/5 did not replicate).
- **Against the CNN's own softmax head:** the hybrid harms PTB-XL folds 1–8 macro-F1 (−0.008, 4/5).
- **Verdict:** not confirmed, so G4's candidate does not improve overall. The node hybrid matches the uniform one, so this is not a reference-node gain either.

G5 results (`G5_Recipe_Screen_Confirm_Protocol.md`):
- **Screening:** blind, on validation data only. Mixup, EMA and masking all lowered zero-shot AUROC. An ensemble of 5 `extras` CNNs was selected.
- **Confirmation on fresh seeds 62–66:** **improves overall**.
  - Chapman test macro-F1: +0.014 (4/5).
  - PTB-XL fold-10 AUROC: +0.019 (4/5).
  - No harm on any set or metric.
- This is a standard deep ensemble, not a reference-node method.

---

## 5. Rules for any follow-up (draft protocol skeleton)

1. **Written before running.** A new protocol file fixes the arms, magnitudes, seeds, endpoints and decision rule before any run.
2. **No reuse of looked-at test data for selection.**
   - The Chapman test split and PTB-XL fold 10 have already been looked at.
   - Choices (e.g. SVM C, the oversampling ratio, which warp magnitude to carry forward) are made on Chapman validation or PTB-XL fold 9 only.
   - The test sets are scored once, at the end.
3. **Seeds.**
   - S1, S2 and A0 reuse the trained models of seeds 42–46. S1 and S2 add new arms to those models. A0 scores the existing models on records never used to score them.
   - New training runs (A1, B1) use fresh seeds (47 onward).
4. **Leakage.** For S1 and S2, the SVM and the oversampler are fit on training-split embeddings only.
5. **One primary endpoint per experiment.**
   - S1, S2: Chapman test macro-F1.
   - A0: PTB-XL folds 1–9 macro-F1.
   - A1: PTB-XL fold 10 macro-AUROC, with 1AVB/RBBB/LBBB F1 as a pre-specified harm endpoint tested with the same paired bootstrap.
6. **Decision rule.** Mean difference of the right sign, and p < 0.05 in at least 4 of 5 seeds **counting only seeds whose difference has the same sign as the mean**. "Harms" is the mirror image.
7. **Reporting.** Every arm is reported, including null and harmful results.

Draft arms for the top two options:
- **S1 (SVM head).** Freeze each trained model (`none`, `extras`, `refnode_corr`; seeds 42–46). Take the penultimate-layer embeddings. Fit `LinearSVC` (C chosen on validation) on training embeddings. Compare with the model's own softmax head. Same metrics, paired bootstrap.
- **S2 (SVM-SMOTE).** Same frozen embeddings. Apply SVMSMOTE to the training embeddings of the minority classes, then fit a linear softmax head and compare it with a head fitted without oversampling.
- **A1 (warp ladder).** Arms:
  - `extras`;
  - corrected warp at QRS ±8 % / other segments ±4 % (the rerun of the first experiment's arm);
  - ±20 % / ±10 %;
  - ±40 % / ±20 %;
  - window warp (10 % window at 0.5× or 2×) followed by `extras`.
  
  Run on fresh seeds 47–51. The primary comparison is each warp arm minus `extras`.

---

## 6. Questions for the supervisors

1. To both supervisors: does "reference node method" mean
   - (N) interpolation nodes at the ECG's fiducial points;
   - (S) ordinary augmentation plus a **support vector machine** classifier, as section 5 of the proposal lists them;
   - or something else?
2. Is a well-documented negative result for the title method acceptable for the defence, provided it is framed as an evaluation?
3. Should Doç. Dr. Sharshenbaev be a co-author on the RU/KG article and the IEEE paper?

**Hold before submission:** the RU/KG article describes the method as the support-node warp. Do not submit it until question 1 is answered. Then add one sentence saying the method is defined in this project and that no published source was found.
