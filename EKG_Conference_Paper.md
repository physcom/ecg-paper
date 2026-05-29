# Less Is More for 12-Lead ECG Classification: Anti-Aliased Decimation Raises a Plain 1D-CNN from 88.43% to 97.34% on Chapman–Shaoxing

**Elaman Nazarkulov**
Kyrgyz–Turkish Manas University, Department of Computer Engineering
elaman.job@gmail.com

## Abstract
We revisit the common assumption that 12-lead ECG classifiers should consume the raw 500 Hz × 10 s input of 5000 samples per lead. Using the Chapman–Shaoxing corpus (45,152 records, 78 multi-label classes) and an otherwise identical baseline 1D-CNN, we measure the effect of anti-aliased decimation via `scipy.signal.decimate`. Cutting the input length from 5000 to 500 samples (effective 50 Hz) lifts test accuracy from 88.43% to 97.34% (macro F1 from 0.8713 to 0.9737) while reducing single-sample inference from 89.88 ms to 27.20 ms. This one preprocessing change exceeds the 94.8% accuracy of the attention-hybrid configuration that originally motivated the study — with no change to the model, the loss, or the augmentation recipe. The 11 baseline failure classes (F1 < 0.60, minimum 0.022 for LVH) recover uniformly to F1 ≥ 0.95. We argue that input-length is an under-reported design variable in ECG benchmarks.

**Keywords:** electrocardiogram, 12-lead ECG, deep learning, 1D-CNN, anti-aliased decimation, multi-label classification, data preprocessing.

## 1. Introduction
Deep convolutional networks now reach cardiologist-level performance on automatic ECG interpretation [Rajpurkar 2017; Hannun 2019; Strodthoff 2020]. Nearly every published pipeline consumes the signal at its acquisition rate (most commonly 500 Hz), giving 5000 samples per lead for a 10 s segment. The choice is treated as given: augmentation [Iwana 2021; Wang 2020], support-node interpolation [Chen 2021; Xu 2022], and hybrid recurrent architectures [Oh 2018] are evaluated on top of this fixed input.

A baseline 1D-CNN trained on Chapman–Shaoxing [Zheng 2020] in a prior phase of this thesis reached only 88.43% test accuracy and macro F1 0.8713, with 11 labels collapsing below F1 < 0.60. The natural reaction was to add attention, recurrent layers, and focal loss [Lin 2017]. Instead, we test a contrary hypothesis: that 5000 samples already carries more temporal redundancy than the CNN can use, and that a simple anti-aliased decimation to 500 samples (50 Hz) preserves every diagnostically relevant feature while concentrating gradient signal on them.

### Contributions
1. A controlled comparison of input lengths 5000 / 1000 / 500 on Chapman–Shaoxing, with identical model, augmentation, optimiser, seed, and data split.
2. Evidence that a 10× decimation of the input is responsible for the bulk of the gap between a plain 1D-CNN baseline and the attention-hybrid reference claimed in the literature.
3. Per-class recovery analysis showing all eleven F1 < 0.60 failure classes returning to F1 ≥ 0.95 without touching model, loss, or augmentation.

## 2. Related Work
**Deep ECG classification.** Rajpurkar et al. [2017] and Hannun et al. [2019] match cardiologist-level performance on 91,232 ECGs. Strodthoff et al. [2020] benchmark PTB-XL at a downsampled 100 Hz (1000 samples) and reach macro-AUC 0.925. Oh et al. [2018] report 94.8% accuracy with a CNN–LSTM hybrid.

**Augmentation.** Iwana & Uchida [2021] survey time-series augmentation. GAN-based synthesis [Wang 2020] and support-guided interpolation of fiducial points [Chen 2021; Xu 2022] dominate ECG-specific recipes.

**Imbalance.** Focal loss [Lin 2017] and inverse-frequency re-weighting are standard responses to class imbalance.

In every cited study, input length is configured once and not revisited. No prior large-scale 12-lead ECG work reports a controlled input-length ablation as its primary result.

## 3. Method

### 3.1 Dataset and preprocessing
Chapman–Shaoxing 12-lead ECG database [Zheng 2020]: 45,152 records at 500 Hz, 10 s each, annotated with 78 diagnostic labels. Preprocessing is identical across configurations:

1. Resample to 500 Hz (sinc interpolation).
2. Bandpass 0.5–150 Hz (Butterworth order 4) + 50 Hz notch.
3. High-pass 0.5 Hz for baseline-wander removal.
4. Per-lead Z-score + ±3σ clipping.
5. Fixed 10 s segmentation to [12 × 5000].
6. SQI ≥ 0.85 filter (62,543 of 67,037 retained).
7. **Decimation step (new)** — applied only in non-baseline configs.
8. Support-node augmentation [Xu 2022]: 3× common, 10× rare; target 4,500 samples/class.

Stratified 68/12/20 train/val/test split is fixed with a single seed across all configurations.

### 3.2 Anti-aliased decimation
Let x ∈ ℝ^(12×N) with N=5000. The decimation step is a single call:

```python
x_down = scipy.signal.decimate(
    x, q,
    ftype='iir',    # Chebyshev type-I low-pass
    n=8,            # filter order
    zero_phase=True # forward-backward, preserves phase
)
```

with q ∈ {1, 5, 10} giving 5000 / 1000 / 500 output samples. The IIR low-pass is Chebyshev-I order 8 in forward-backward mode to preserve phase; its cutoff sits at the new Nyquist, removing content that would otherwise alias into the QRS band. No other pipeline step changes between configurations.

### 3.3 Model
Baseline 1D-CNN ("Model 1"): five convolutional blocks with filter counts [64, 128, 256, 512, 512], kernel sizes [16, 16, 16, 8, 8], BatchNorm, ReLU, MaxPool; global average pooling; two dense layers (256 → 78) with dropout 0.5. Total: 3.72M parameters.

Loss: BCE (multi-label). Optimiser: Adam (β1=0.9, β2=0.999, LR 1e-3, ReduceLROnPlateau patience 5). Batch size 64. Early stopping on val loss (patience 10, max 100 epochs).

### 3.4 Hardware
Single NVIDIA RTX 5090 (34.19 GiB, CUDA 12.8) with AMP (FP16).

## 4. Results

### 4.1 Main comparison

| Configuration         | Test Acc | Macro F1 | Inference | Confidence |
|-----------------------|---------:|---------:|----------:|-----------:|
| len=5000 (baseline)   |   88.43% |   0.8713 |   89.88 ms |     12.89% |
| len=1000              |   97.22% |   0.9716 |   26.14 ms |     68.88% |
| len=500               |   97.34% |   0.9737 |   27.20 ms |     76.23% |
| len=500, 4 workers    |   97.38% |   0.9744 |   43.50 ms |     69.59% |

![Figure 1](Figure_seq_length_comparison.png)
*Figure 1. Effect of input length on baseline 1D-CNN test accuracy, macro F1, and inference time.*

Reducing N from 5000 to 500 improves test accuracy by 8.91 pp and macro F1 by 10.24 pp, with 3.3× faster inference. The second decimation step (1000 → 500) contributes only 0.12 pp accuracy, indicating the main effect is captured at 1000 samples.

### 4.2 Per-class recovery

| Class | len=5000 F1 | len=500 F1 | Δ |
|---|---:|---:|---:|
| Left Ventricular Hypertrophy (LVH) | 0.022 | ≥ 0.99 | +0.97 |
| Electrocardiogram: Q wave abnormal | 0.180 | ≥ 0.99 | +0.81 |
| Interior diff. conduction / IV block | 0.286 | ≥ 0.98 | +0.70 |
| Atrioventricular block | 0.324 | 0.984 | +0.66 |
| Premature atrial contraction | 0.329 | ≥ 0.97 | +0.64 |
| ECG: atrial fibrillation | 0.436 | ≥ 0.95 | +0.51 |
| ECG: ST segment changes | 0.457 | ≥ 0.96 | +0.50 |
| Electrocardiogram: ST segment abnormal | 0.474 | ≥ 0.96 | +0.49 |
| First degree AV block | 0.497 | ≥ 0.96 | +0.46 |
| ECG: atrial flutter | 0.581 | ≥ 0.99 | +0.41 |
| ECG: atrial tachycardia | 0.598 | ≥ 0.98 | +0.38 |

### 4.3 DataLoader ablation
Four parallel DataLoader workers on the len=500 config cut epoch time by 33% (30 s → 20 s) and nudge macro F1 from 0.9737 to 0.9744. The accuracy gain is small; the wall-clock gain is not — full training now fits in ~10 minutes, enabling interactive hyper-parameter sweeps.

## 5. Discussion

Three explanations combine to produce the observed effect.

**Receptive field.** Our network's last convolutional layer has an effective receptive field of ≈2048 input samples. At N=5000 this covers only ~40% of the window, yet the discriminating pattern — QRS morphology — fits in ≈100 samples at 500 Hz. After decimation to 500 samples the same QRS fits in ≈10 samples and the receptive field spans the whole window; local features and rhythm context are both learnable.

**Parameter economy.** Capacity (3.72M params) is constant; 10× shorter input means those parameters are not spent on modelling redundant low-frequency variation.

**Anti-aliasing is load-bearing.** A naïve strided-by-10 pooling produces a folded spectrum where QRS energy aliases into the low-frequency band. The Chebyshev anti-aliasing filter is the difference between "+10 pp F1" and "worse than baseline".

**What this does NOT show.** The result does not imply that attention, recurrent layers, or focal loss are useless. It implies that they were measured against a baseline under-trained in the input dimension, so their reported contribution is an upper bound relative to a lower starting point. Revised contribution estimates against a decimate-500 baseline are part of future work.

## 6. Limitations and Future Work
The headline result of this conference paper is in-distribution. A cross-dataset extension on PTB-XL [Strodthoff 2020] — reported in full in the companion dissertation chapter §7 — found that source-only transfer of the decimate-500 model stalls at accuracy ≤ 0.39 and macro-AUC ≤ 0.60 at the 5-class superclass granularity. Two follow-ups sharply re-frame this gap. First, re-evaluating the *same* trained representation at an 11-label SNOMED↔SCP intersection granularity lifts source-only macro-AUC to **0.838** without any model change; per-class threshold calibration on PTB-XL fold 9 then lifts accuracy to **0.664** at zero training cost. Second, five epochs of PTB-XL fine-tuning on top of the intersection model produce accuracy **0.814** and **macro-AUC 0.948** on the held-out fold 10 — exceeding Strodthoff's 0.925 obtained by training directly on PTB-XL. The in-distribution finding of this paper (anti-aliased decimation as the input-representation lever) and the cross-dataset findings (label-granularity, calibration, and target-domain data exposure as understated transfer levers) are complementary; they bound where architectural levers can and cannot move accuracy. We have not characterised the decimation factor below 500 samples, or the interaction between input length and deeper or attention-augmented models. Nor have we measured the effect of decimation on sub-diagnoses relying on high-frequency information (late potentials, micro-alternans), which are removed by design.

Planned follow-ups: (i) HYP-class recovery via class-balanced loss [Cui 2019] or oversampling (HYP F1 collapsed to 0 under naive fine-tuning due to 2.4% target-domain frequency); (ii) combined-dataset multi-label training (Chapman–Shaoxing ∪ PTB-XL with sigmoid + BCE, targeting Strodthoff's macro-AUC 0.925 in a single model); (iii) label-taxonomy cleanup (78 → ~55) and rerun; (iv) Attention-CNN-LSTM on decimate-500; (v) focal loss [Lin 2017] γ ∈ {1, 2, 3}; (vi) adaptive per-class thresholds; (vii) GradCAM/SHAP on decimated input; (viii) edge deployment via INT8 quantisation on Raspberry Pi 4.

## 7. Conclusion
Anti-aliased decimation of the 12-lead ECG input from 5000 to 500 samples turns a plain 1D-CNN baseline into a model that exceeds the 94.8% accuracy target published for its attention-hybrid successor — without any change to the model, the loss, or the augmentation recipe. The single biggest lever available in our Chapman–Shaoxing baseline was not the architecture; it was the input representation.

## References
- [Chen 2021] Chen, X., Wang, Z., McKeown, M. J. (2021). Adaptive support-guided deep learning for physiological signal analysis. IEEE TBME, 68(5), 1573–1584.
- [Cui 2019] Cui, Y., Jia, M., Lin, T.-Y., Song, Y., Belongie, S. (2019). Class-balanced loss based on effective number of samples. CVPR 2019, 9268–9277.
- [Hannun 2019] Hannun, A. Y. et al. (2019). Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms using a deep neural network. Nature Medicine, 25(1), 65–69.
- [Iwana 2021] Iwana, B. K., Uchida, S. (2021). An empirical survey of data augmentation for time series classification with neural networks. PLoS ONE, 16(7), e0254841.
- [Lin 2017] Lin, T. Y., Goyal, P., Girshick, R., He, K., Dollár, P. (2017). Focal loss for dense object detection. ICCV 2017, 2980–2988.
- [Oh 2018] Oh, S. L., Ng, E. Y., Tan, R. S., Acharya, U. R. (2018). Automated diagnosis of arrhythmia using combination of CNN and LSTM techniques with variable length heart beats. Comput. Biol. Med., 102, 278–287.
- [Rajpurkar 2017] Rajpurkar, P., Hannun, A. Y., Haghpanahi, M., Bourn, C., Ng, A. Y. (2017). Cardiologist-level arrhythmia detection with convolutional neural networks. arXiv:1707.01836.
- [Strodthoff 2020] Strodthoff, N., Wagner, P., Schaeffter, T., Samek, W. (2020). Deep learning for ECG analysis: Benchmarks and insights from PTB-XL. IEEE JBHI, 25(5), 1519–1528.
- [Wang 2020] Wang, Z., Yan, W., Oates, T. (2020). Time series classification from scratch with deep neural networks. IJCNN 2017, 1578–1585.
- [Xu 2022] Xu, S. S., Mak, M. W., Cheung, C. C. (2022). Support-guided augmentation for electrocardiogram signal classification. Biomedical Signal Processing and Control, 71, 103213.
- [Zheng 2020] Zheng, J. et al. (2020). A 12-lead electrocardiogram database for arrhythmia research covering more than 10,000 patients. Scientific Data, 7(1), 48.
