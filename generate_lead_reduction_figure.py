"""Print-size figure for the IEEE paper: per-class-group AUROC change when a
12-lead model is replaced by a 3-lead or 1-lead model (mean +- SD over 5 seeds).

Reads the lead-subset evaluation written by the ECG training repo and writes
Figure_lead_reduction.png next to this script.

    python generate_lead_reduction_figure.py [path/to/e3_lead_calibration_5seeds.json]
"""

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DEFAULT_RESULTS = Path.home() / "Documents/ML/ekg/results/e3_lead_calibration_5seeds.json"
OUT = Path(__file__).with_name("Figure_lead_reduction.png")

# One hue, light to dark: fewer leads is the darker bar.
COLORS = {3: "#86b6ef", 1: "#184f95"}
LABELS = {3: "3 leads (I, II, V2)", 1: "1 lead (I)"}
GROUP_NAMES = {"form": "morphology", "rhythm": "rhythm", "NORM": "NORM",
               "CD": "CD", "HYP": "HYP", "STTC": "STTC", "MI": "MI"}


def load(path: Path):
    runs = json.loads(path.read_text(encoding="utf-8"))
    by_seed = defaultdict(dict)
    for r in runs:
        seed = r["model"].rsplit("seed", 1)[1][:2]
        by_seed[seed][len(r["lead_indices"])] = r
    groups = list(runs[0]["group_auroc"])
    sizes = {g: runs[0]["group_auroc"][g][1] for g in groups}
    deltas = {}
    for n_leads in (3, 1):
        for g in groups:
            vals = [s[n_leads]["group_auroc"][g][0] - s[12]["group_auroc"][g][0]
                    for s in by_seed.values()]
            deltas[(n_leads, g)] = (statistics.mean(vals), statistics.stdev(vals))
    return groups, sizes, deltas, len(by_seed)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RESULTS
    groups, sizes, deltas, n_seeds = load(path)
    order = sorted(groups, key=lambda g: deltas[(1, g)][0], reverse=True)

    plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans",
                         "axes.edgecolor": "#8a8a85", "axes.linewidth": 0.6})
    fig, ax = plt.subplots(figsize=(3.45, 2.35), dpi=300)
    bar_h, gap = 0.36, 0.04
    for i, g in enumerate(order):
        for j, n_leads in enumerate((3, 1)):
            mean, sd = deltas[(n_leads, g)]
            y = i + (j - 0.5) * (bar_h + gap)
            ax.barh(y, mean, height=bar_h, color=COLORS[n_leads],
                    label=LABELS[n_leads] if i == 0 else None, zorder=2)
            ax.errorbar(mean, y, xerr=sd, fmt="none", ecolor="#3d3d3a",
                        elinewidth=0.7, capsize=1.6, zorder=3)

    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{GROUP_NAMES[g]} ({sizes[g]})" for g in order])
    ax.invert_yaxis()
    ax.axvline(0, color="#3d3d3a", linewidth=0.7, zorder=1)
    ax.grid(axis="x", color="#e4e3df", linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel(f"$\\Delta$AUROC vs. 12 leads (mean $\\pm$ SD, {n_seeds} seeds)")
    ax.set_xticks([-0.15, -0.10, -0.05, 0.0])
    ax.set_xticklabels(["−0.15", "−0.10", "−0.05", "0"])
    ax.set_xlim(-0.15, 0.012)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=2, width=0.6)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, frameon=False,
              handlelength=1.2, columnspacing=1.2, borderaxespad=0.1)
    fig.savefig(OUT, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.03)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
