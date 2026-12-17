"""Extra figures for the Kyrgyz master's thesis (labels in Kyrgyz).

    docs/figures/thesis_kg_ecg12.png        a 12-lead Chapman record (sinus rhythm), 10 s
    docs/figures/thesis_kg_preprocess.png   lead II before and after preprocessing (500 Hz -> 100 Hz)
    docs/figures/thesis_kg_pipeline.png     the training pipeline before and after the leakage audit

The record comes from the local PhysioNet copy in ML/ekg/data/combined_ecg; preprocessing is the
same chain the corrected pipeline uses (centre 10 s, demean, 0.5-40 Hz Butterworth, decimate x5,
z-score per lead).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from scipy.io import loadmat
from scipy.signal import butter, decimate, filtfilt

HERE = Path(__file__).resolve().parent
OUT = HERE / "docs" / "figures"
DATA = Path(r"C:\Users\enazarkulov\Documents\ML\ekg\data\combined_ecg")
LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
SR = "426783006"
INK, BLUE, ORANGE, GRID = "#1f1f1f", "#2a78d6", "#eb6834", "#f2c4c4"

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})


def find_sinus_record(max_scan: int = 400) -> str:
    for hea in sorted((DATA / "hea_files").glob("JS*.hea"))[:max_scan]:
        dx = [ln for ln in hea.read_text().splitlines() if ln.startswith("#Dx")]
        if dx and dx[0].split(":", 1)[1].strip() == SR:
            return hea.stem
    raise RuntimeError("no sinus-rhythm-only record in the first records")


def load(name: str) -> np.ndarray:
    return loadmat(DATA / "mat_files" / f"{name}.mat")["val"].astype(float) / 1000.0  # mV


def fig_ecg12(sig: np.ndarray, name: str) -> None:
    fs = 500
    t = np.arange(sig.shape[1]) / fs
    fig, axes = plt.subplots(6, 2, figsize=(11, 9), sharex=True)
    for k, ax in enumerate(axes.T.flat):
        x = sig[k] - np.median(sig[k])
        for gx in np.arange(0, 10.01, 0.2):
            ax.axvline(gx, color=GRID, lw=0.5, zorder=0)
        for gy in np.arange(-2, 2.01, 0.5):
            ax.axhline(gy, color=GRID, lw=0.5, zorder=0)
        ax.plot(t, x, color=INK, lw=0.7)
        ax.set_ylim(-1.5, 2.0)
        ax.set_xlim(0, 10)
        ax.text(0.08, 1.55, LEADS[k], fontsize=12, fontweight="bold")
        ax.set_yticks([])
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel("убакыт, с")
    fig.suptitle(f"{name} жазуусу: синустук ритм, 12 канал, 500 Hz, 10 с "
                 "(тор: 0.2 с × 0.5 мВ)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(OUT / "thesis_kg_ecg12.png", dpi=200)
    plt.close(fig)


def preprocess(x: np.ndarray, fs: int = 500) -> np.ndarray:
    x = x - x.mean()
    b, a = butter(4, [0.5, 40.0], btype="band", fs=fs)
    x = filtfilt(b, a, x)
    x = decimate(x, 5, zero_phase=True)
    return (x - x.mean()) / (x.std() + 1e-8)


def fig_preprocess(sig: np.ndarray) -> None:
    raw = sig[1]
    proc = preprocess(raw)
    t_raw = np.arange(raw.size) / 500
    t_p = np.arange(proc.size) / 100
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True)
    a1.plot(t_raw, raw, color=INK, lw=0.6)
    a1.set_ylabel("мВ")
    a1.set_title("а) II канал, баштапкы сигнал: 500 Hz, 5,000 үлгү", loc="left", fontsize=11)
    a2.plot(t_p, proc, color=BLUE, lw=0.9)
    a2.set_ylabel("z-упай")
    a2.set_xlabel("убакыт, с")
    a2.set_title("б) Алдын ала иштетүүдөн кийин: 0.5–40 Hz чыпка, ×5 децимация (100 Hz, 1,000 үлгү), "
                 "z-нормалоо", loc="left", fontsize=11)
    for ax in (a1, a2):
        ax.grid(True, color="#e6e6e6", lw=0.6)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_xlim(0, 10)
    fig.tight_layout()
    fig.savefig(OUT / "thesis_kg_preprocess.png", dpi=200)
    plt.close(fig)


def box(ax, x, y, w, h, text, color, fill):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fill, ec=color, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10.5, wrap=True)


def arrow(ax, x0, y0, x1, y1, color):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=14,
                                 color=color, lw=1.3))


def fig_pipeline() -> None:
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    w, h = 2.35, 0.95
    xs = [0.2, 2.95, 5.7, 8.45]
    old = ["Бардык жазуулар\n(кайталанмалар менен)", "Аугментация:\nар бир жазууга\nкөчүрмөлөр",
           "Класс чеги +\ntrain/test\nбөлүштүрүү", "Тест: окутуучу\nжазуулардын\nкөчүрмөлөрү бар"]
    new = ["Кайталанма 87\nжазуу алынат", "Адегенде бөлүштүрүү\n(train / val / test)",
           "Класс чеги жана\nаугментация\ntrain бөлүгүндө гана", "Тест: табигый\nжайылыш, көчүрмө жок"]
    ax.text(0.2, 5.75, "а) Мурунку конвейер (маалымат агуусу бар)", fontsize=12, fontweight="bold",
            color=ORANGE)
    ax.text(0.2, 2.75, "б) Оңдолгон конвейер", fontsize=12, fontweight="bold", color=BLUE)
    for i, (a, b) in enumerate(zip(old, new)):
        box(ax, xs[i], 4.35, w, h * 1.25, a, ORANGE, "#fdeee6")
        box(ax, xs[i], 1.35, w, h * 1.25, b, BLUE, "#e8f1fb")
        if i < 3:
            arrow(ax, xs[i] + w + 0.03, 4.35 + h * 0.62, xs[i + 1] - 0.03, 4.35 + h * 0.62, ORANGE)
            arrow(ax, xs[i] + w + 0.03, 1.35 + h * 0.62, xs[i + 1] - 0.03, 1.35 + h * 0.62, BLUE)
    ax.text(5.5, 3.75, "Натыйжа: «97.34 % тактык» — жараксыз, кайтарылып алынды", ha="center",
            fontsize=11, style="italic")
    ax.text(5.5, 0.75, "Кошумча: расмий CinC 2021 SNOMED CT дал келтирүүсү; көп энбелгилүү чыгаруу; "
            "100 Hz; чекит валидация боюнча тандалат", ha="center", fontsize=10.5, style="italic")
    fig.savefig(OUT / "thesis_kg_pipeline.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    name = find_sinus_record()
    sig = load(name)
    fig_ecg12(sig, name)
    fig_preprocess(sig)
    fig_pipeline()
    print("record", name, "-> figures written to", OUT)


if __name__ == "__main__":
    main()
