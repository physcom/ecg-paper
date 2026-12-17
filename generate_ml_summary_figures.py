"""Figures for docs/ECG_Research_ML_Summary.md, drawn from the saved result files.

Writes docs/figures/ml_summary_*.png:
  1 reference nodes vs uniform samples on a real Chapman lead, and both rebuilds on one QRS
  2 rebuild RMSE vs number of kept points (label-free calibration of G3)
  3 G2 test macro-F1 per head
  4 forest plot: paired deltas with 95 % t-CI on the two co-primary endpoints, all experiments

    python generate_ml_summary_figures.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

EKG = Path(r"C:/Users/enazarkulov/Documents/ML/ekg")
sys.path.insert(0, str(EKG / "training"))
from reference_node_features import node_mask  # noqa: E402

OUT = Path(__file__).resolve().parent / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
RES = EKG / "results"

BLUE, ORANGE = "#2a78d6", "#eb6834"          # categorical slots 1-2: uniform, node
INK, INK2, MUTED, SURF = "#0b0b0b", "#52514e", "#898781", "#fcfcfb"
plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e6e5e0", "grid.linewidth": 0.6, "font.size": 10, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlecolor": INK, "lines.linewidth": 2,
})


def save(fig, name):
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / name)


def uniform_idx(k):
    return np.unique(np.linspace(0, 4999, k).round().astype(np.int64))


EN_NODES = {
    "raw_lead": "raw lead II (500 Hz)", "uniform": "500 uniform samples (every 10th)",
    "nodes": "500 reference nodes (MyMethod)",
    "title_a": "Reference nodes cluster on steep slopes; uniform samples are evenly spaced  (record {name})",
    "time_s": "time, s", "amp": "amplitude, µV", "raw": "raw",
    "reb_uniform": "rebuilt from {k} uniform samples", "reb_nodes": "rebuilt from {k} reference nodes",
    "title_b": "One QRS complex (±120 ms), linear rebuild from k = {k} points", "time_ms": "time, ms",
}


def fig_nodes(txt=EN_NODES, out_name="ml_summary_1_reference_nodes.png"):
    from scipy.io import loadmat
    names = RES / "refnode_features" / "chapman_record_names.npy"
    name = str(np.load(names)[0]) if names.exists() else "JS00001"  # first Chapman record
    sig = loadmat(str(EKG / "data" / "combined_ecg" / "mat_files" / f"{name}.mat"))["val"].astype(np.float64)
    y = sig[1]                                          # lead II, uV, 500 Hz
    x = np.arange(5000, dtype=np.float64)
    node = np.flatnonzero(node_mask(x, y, 500))
    uni = uniform_idx(500)
    t = x / 500
    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 6.2), gridspec_kw={"height_ratios": [1.25, 1]})
    w = (t >= 0) & (t <= 3)
    a.plot(t[w], y[w], color=MUTED, lw=1, label=txt["raw_lead"])
    nn, uu = node[t[node] <= 3], uni[t[uni] <= 3]
    a.plot(t[uu], y[uu] - 0, "|", color=BLUE, ms=7, mew=1.2, label=txt["uniform"])
    a.plot(t[nn], y[nn], "o", color=ORANGE, ms=3.2, label=txt["nodes"])
    a.set_title(txt["title_a"].format(name=name))
    a.set_xlabel(txt["time_s"]); a.set_ylabel(txt["amp"])
    a.legend(loc="upper right", frameon=False, fontsize=9)
    # zoom on the largest R peak in the first 3 s, rebuild from k = 250
    r = int(np.argmax(np.abs(y[:1500] - np.median(y[:1500]))))
    z = slice(max(r - 60, 0), r + 60)
    k = 250
    nk = np.flatnonzero(node_mask(x, y, k)); uk = uniform_idx(k)
    rn, ru = np.interp(x, x[nk], y[nk]), np.interp(x, x[uk], y[uk])
    b.plot(t[z] * 1000, y[z], color=MUTED, lw=3, alpha=0.6, label=txt["raw"])
    b.plot(t[z] * 1000, ru[z], color=BLUE, lw=1.6, label=txt["reb_uniform"].format(k=k))
    b.plot(t[z] * 1000, rn[z], color=ORANGE, lw=1.6, ls="--", label=txt["reb_nodes"].format(k=k))
    b.set_title(txt["title_b"].format(k=k))
    b.set_xlabel(txt["time_ms"]); b.set_ylabel("µV")
    b.legend(loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout()
    save(fig, out_name)


def fig_rmse():
    c = json.loads((RES / "refnode_cache" / "g3_calibration.json").read_text())
    med = c["median_rmse"]
    grid = sorted(int(k[5:]) for k in med if k.startswith("unif_"))
    nk = [int(k) for k in c["node_k"]]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    ax.plot(grid, [med[f"unif_{g}"] for g in grid], color=BLUE, label="uniform samples")
    ax.plot(nk, [med[f"node_{k}"] for k in nk], "o-", color=ORANGE, ms=6, label="reference nodes")
    for k in nk:
        kp = c["k_rmse"][str(k)]
        ax.plot([kp, k], [med[f"node_{k}"]] * 2, ":", color=MUTED, lw=1)
        ax.plot(kp, med[f"node_{k}"], "o", ms=4, mfc=SURF, mec=BLUE, mew=1.2)
        ax.annotate(f"k={k} ≈ uniform k′={kp}", (k, med[f"node_{k}"]), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=8, color=INK2)
    ax.text(grid[-1], med[f"unif_{grid[-1]}"] + 0.03, "uniform", color=INK2, ha="right", fontsize=9)
    ax.text(nk[-1] + 20, med[f"node_{nk[-1]}"], "nodes", color=INK2, va="center", fontsize=9)
    ax.set_xlabel("points kept per lead (of 5,000)")
    ax.set_ylabel("median RMSE after preprocessing (SD units)")
    ax.set_title("Rebuild error vs points kept: nodes win at small k, uniform wins above ~500")
    ax.set_ylim(0, None)
    fig.tight_layout()
    save(fig, "ml_summary_2_rebuild_rmse.png")


def fig_g2():
    lv = json.loads((RES / "g2_summary.json").read_text())["levels"]
    lu = json.loads((RES / "g2_hybrid_uniform_summary.json").read_text())["levels"]
    rows = [("CNN own softmax head", lv["cnn|test|macro_f1"], INK2),
            ("logreg on CNN 128-d", lv["logreg_cnn128|test|macro_f1"], INK2),
            ("logreg on CNN 128-d + node summary", lv["logreg_hybrid|test|macro_f1"], ORANGE),
            ("logreg on CNN 128-d + uniform summary", lu["logreg_hybrid_uniform|test|macro_f1"], BLUE),
            ("logreg on uniform500 summary", lv["logreg_uniform500|test|macro_f1"], BLUE),
            ("logreg on node500 summary", lv["logreg_node500|test|macro_f1"], ORANGE),
            ("SVM on node500 summary", lv["svm_node500|test|macro_f1"], ORANGE),
            ("logreg on raw5000 summary", lv["logreg_raw5000|test|macro_f1"], MUTED)]
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    ys = np.arange(len(rows))[::-1]
    for yy, (_lab, (m, s), col) in zip(ys, rows):
        ax.barh(yy, m, height=0.62, color=col, xerr=s, error_kw={"ecolor": INK2, "lw": 1, "capsize": 2})
        ax.text(m + s + 0.01, yy, f"{m:.3f}", va="center", fontsize=9, color=INK)
    ax.set_yticks(ys, [r[0] for r in rows]); ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 0.85); ax.set_xlabel("Chapman test macro-F1 (mean ± SD, seeds 47–51)")
    ax.set_title("G2: summaries alone are weak; added to the CNN they help in-domain, nodes or not")
    fig.tight_layout()
    save(fig, "ml_summary_3_g2_heads.png")


def ci(per):
    d = np.array([x["delta"] for x in per])
    h = stats.t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))
    return d.mean(), h


EN_FOREST = {
    "rows": [
        "Exp 1: original warp − extras", "Exp 1: corrected warp − extras",
        "G2-A: node − uniform summary", "G2-B: CNN+node summary − CNN-128",
        "G2 post hoc: CNN+uniform − CNN-128", "G2 post hoc: CNN+node − CNN+uniform",
        "G3 P1: node-rebuild aug − none", "G3 P2: node − RMSE-matched uniform",
        "G4 (fresh seeds): CNN+uniform − CNN-128", "G4: CNN+uniform − CNN own head",
        "G5 (fresh seeds): ensemble of 5 − single CNN",
    ],
    "panel_f1": "Chapman test macro-F1 (in-domain)",
    "panel_auroc": "PTB-XL fold-10 macro-AUROC (zero-shot)",
    "verdict": {"improves": "improves", "harms": "harms", "null": "null"},
    "xlabel": "paired delta, mean over 5 seeds with 95 % t-CI",
    "suptitle": "Every experiment on the two co-primary endpoints (filled = passes the 4-of-5-seeds rule)",
}


def fig_forest(txt=EN_FOREST, out_name="ml_summary_4_forest.png"):
    e1 = json.loads((RES / "refnode_ablation_summary.json").read_text())["comparisons"]
    g2 = json.loads((RES / "g2_summary.json").read_text())["comparisons"]
    gu = json.loads((RES / "g2_hybrid_uniform_summary.json").read_text())["comparisons"]
    g3 = json.loads((RES / "g3_summary.json").read_text())["comparisons"]
    g4 = json.loads((RES / "g4_summary.json").read_text())["comparisons"]
    g5 = [{**c, "label": "ensemble", "per_seed": c["per_replicate"]}
          for c in json.loads((RES / "g5_confirm_summary.json").read_text())["comparisons"]]
    zs = sorted({c["split"] for c in e1} - {"chapman"})
    assert len(zs) == 1, zs

    def pick(src, key, val, st, m, setkey="set"):
        hit = [c for c in src if c.get(key) == val and c[setkey] == st and c["metric"] == m]
        assert len(hit) == 1, (val, st, m, len(hit))
        return hit[0]

    rows = [
        ("Exp 1: original warp − extras", lambda st, m: [c for c in e1 if c["a"] == "extras" and c["b"] == "refnode_orig"
                                                         and c["split"] == ("chapman" if st == "test" else zs[0])
                                                         and c["metric"] == m][0]),
        ("Exp 1: corrected warp − extras", lambda st, m: [c for c in e1 if c["a"] == "extras" and c["b"] == "refnode_corr"
                                                          and c["split"] == ("chapman" if st == "test" else zs[0])
                                                          and c["metric"] == m][0]),
        ("G2-A: node − uniform summary", lambda st, m: pick(g2, "label", "A (primary)", st, m)),
        ("G2-B: CNN+node summary − CNN-128", lambda st, m: pick(g2, "label", "B (primary)", st, m)),
        ("G2 post hoc: CNN+uniform − CNN-128", lambda st, m: pick(gu, "label", "hybrid_uniform - cnn128", st, m)),
        ("G2 post hoc: CNN+node − CNN+uniform", lambda st, m: pick(gu, "label", "hybrid_node - hybrid_uniform", st, m)),
        ("G3 P1: node-rebuild aug − none", lambda st, m: pick(g3, "label", "P1 (primary)", st, m)),
        ("G3 P2: node − RMSE-matched uniform", lambda st, m: pick(g3, "label", "P2 (primary)", st, m)),
        ("G4 (fresh seeds): CNN+uniform − CNN-128", lambda st, m: pick(g4, "label", "H (primary)", st, m)),
        ("G4: CNN+uniform − CNN own head", lambda st, m: pick(g4, "label", "hybrid_uniform vs cnn own head", st, m)),
        ("G5 (fresh seeds): ensemble of 5 − single CNN", lambda st, m: pick(g5, "label", "ensemble", st, m)),
    ]
    assert len(txt["rows"]) == len(rows)
    rows = [(lab, get) for lab, (_, get) in zip(txt["rows"], rows)]
    panels = [("test", "macro_f1", txt["panel_f1"]),
              ("ptbxl_fold10", "macro_auroc", txt["panel_auroc"])]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.3), sharey=True)
    ys = np.arange(len(rows))[::-1]
    for ax, (st, m, title) in zip(axes, panels):
        for yy, (_lab, get) in zip(ys, rows):
            c = get(st, m)
            mu, h = ci(c["per_seed"])
            n_sig = c["n_significant_same_sign"]
            verdict = ("improves" if mu > 0 else "harms") if n_sig >= 4 else "null"
            filled = verdict != "null"
            ax.plot([mu - h, mu + h], [yy, yy], color=INK2, lw=1.4)
            ax.plot(mu, yy, "o", ms=7, mfc=INK if filled else SURF, mec=INK, mew=1.4)
            ax.text(0.99, yy, f"{mu:+.3f}  {n_sig}/5  {txt['verdict'][verdict]}", transform=ax.get_yaxis_transform(),
                    ha="right", va="center", fontsize=8, color=INK if filled else MUTED)
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_title(title); ax.set_xlabel(txt["xlabel"])
        ax.grid(axis="y", visible=False)
        lo = min(ci(get(st, m)["per_seed"])[0] - ci(get(st, m)["per_seed"])[1] for _, get in rows)
        ax.set_xlim(min(lo - 0.01, -0.03), 0.09)
    axes[0].set_yticks(ys, [r[0] for r in rows])
    fig.suptitle(txt["suptitle"],
                 fontsize=11, fontweight="bold", color=INK, x=0.02, ha="left")
    fig.tight_layout()
    save(fig, out_name)


if __name__ == "__main__":
    fig_nodes()
    fig_rmse()
    fig_g2()
    fig_forest()
