"""Turkish and Kyrgyz figures for the final (Güz 2026) thesis reports.

Writes docs/figures/final_<lang>_*.png for lang in {tr, kg}:
  1 dataset shift: four training arms on PTB-XL fold 10 (and in-domain), macro-F1 and macro-AUROC
  2 lead reduction: AUROC change from 12 leads to Lead I, per class group
  3 reference nodes vs uniform samples on a real Chapman lead (reuses generate_ml_summary_figures)
  4 forest plot of every reference-node / ensemble experiment (reuses generate_ml_summary_figures)

Figures 1-2 plot the 5-seed means and SDs from results/h1_*.json and
results/e3_lead_calibration_5seeds.json, as tabulated in ML/ekg/training/MSC_RESEARCH_PLAN.md.

    python generate_final_report_figures.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

import generate_ml_summary_figures as base

BLUE, INK, INK2, MUTED = base.BLUE, base.INK, base.INK2, base.MUTED

# Dataset shift, 11 intersection labels, 12 leads, seeds 42-46: (mean, SD).
H1 = [  # key, macro-F1, macro-AUROC
    ("indomain", (0.723, 0.006), (0.950, 0.004)),
    ("zeroshot", (0.508, 0.018), (0.888, 0.011)),
    ("scratch", (0.603, 0.029), (0.943, 0.006)),
    ("pretrained", (0.673, 0.014), (0.959, 0.003)),
]
# Lead reduction 12 -> 1 lead, paired delta AUROC, mean ± SD over seeds 42-46.
LEADS = [("norm", -0.002, 0.001), ("rhythm", -0.013, 0.004), ("cd", -0.025, 0.006),
         ("hyp", -0.035, 0.007), ("sttc", -0.054, 0.008), ("mi", -0.093, 0.014),
         ("form", -0.126, 0.008)]

TXT = {
    "tr": {
        "h1": {
            "indomain": "Alan içi (Chapman testi)", "zeroshot": "Sıfır atış (PTB-XL, ek eğitim yok)",
            "scratch": "Sıfırdan eğitim (PTB-XL katman 1–8)",
            "pretrained": "Chapman ön eğitimi + ince ayar",
            "f1": "Macro-F1", "auroc": "Macro-AUROC",
            "title": "Veri kümesi kayması: 11 sınıf, 12 derivasyon (5 tohum, ortalama ± SS)",
        },
        "leads": {
            "norm": "Normal (NORM)", "rhythm": "Ritim", "cd": "İletim bozuklukları",
            "hyp": "Hipertrofi", "sttc": "ST/T değişiklikleri", "mi": "İnfarktüs",
            "form": "Morfoloji (eksen, voltaj)",
            "xlabel": "AUROC değişimi, 12 derivasyondan tek derivasyona (I) (5 tohum, ortalama ± SS)",
            "title": "Derivasyon azaltmanın bedeli sınıf grubuna göre değişir",
        },
        "nodes": {
            "raw_lead": "ham II. derivasyon (500 Hz)", "uniform": "500 düzgün örnek (her 10. nokta)",
            "nodes": "500 referans düğüm (danışmanların yöntemi)",
            "title_a": "Referans düğümler dik eğimlerde toplanır; düzgün örnekler eşit aralıklıdır (kayıt {name})",
            "time_s": "zaman, s", "amp": "genlik, µV", "raw": "ham sinyal",
            "reb_uniform": "{k} düzgün örnekten yeniden kurulum",
            "reb_nodes": "{k} referans düğümden yeniden kurulum",
            "title_b": "Tek bir QRS kompleksi (±120 ms), k = {k} noktadan doğrusal yeniden kurulum",
            "time_ms": "zaman, ms",
        },
        "forest": {
            "rows": [
                "Deney 1: özgün bükme − extras", "Deney 1: düzeltilmiş bükme − extras",
                "G2-A: düğüm özeti − düzgün özet", "G2-B: CNN + düğüm özeti − CNN-128",
                "G2 sonradan: CNN + düzgün özet − CNN-128", "G2 sonradan: CNN + düğüm − CNN + düzgün",
                "G3 P1: düğüm yeniden kurulum art. − none", "G3 P2: düğüm − hatası eşleştirilmiş düzgün",
                "G4 (yeni tohumlar): CNN + düzgün − CNN-128", "G4: CNN + düzgün − CNN'in kendi başlığı",
                "G5 (yeni tohumlar): 5 CNN topluluğu − tek CNN",
            ],
            "panel_f1": "Chapman test macro-F1 (alan içi)",
            "panel_auroc": "PTB-XL katman 10 macro-AUROC",
            "verdict": {"improves": "iyileştirir", "harms": "zarar verir", "null": "etki yok"},
            "xlabel": "eşleştirilmiş fark (5 tohum, %95 t-aralığı)",
            "suptitle": "Tüm deneyler iki eş birincil uç noktada (dolu = 5 tohumdan 4'ü kuralını geçer)",
        },
    },
    "kg": {
        "h1": {
            "indomain": "Домен ичинде (Chapman тести)", "zeroshot": "Кошумча окутуусуз (PTB-XL)",
            "scratch": "Нөлдөн окутуу (PTB-XL 1–8-бөлүктөр)",
            "pretrained": "Chapman боюнча алдын ала окутуу + тууралоо",
            "f1": "Macro-F1", "auroc": "Macro-AUROC",
            "title": "Маалымат топтомунун жылышы: 11 класс, 12 канал (5 баштапкы маани, орточо ± СО)",
        },
        "leads": {
            "norm": "Нормалдуу (NORM)", "rhythm": "Ритм", "cd": "Өткөрүмдүүлүктүн бузулушу",
            "hyp": "Гипертрофия", "sttc": "ST/T өзгөрүүлөрү", "mi": "Инфаркт",
            "form": "Морфология (огу, вольтаж)",
            "xlabel": "AUROCтун өзгөрүшү, 12 каналдан бир каналга (I) (5 баштапкы маани, орточо ± СО)",
            "title": "Каналдарды кыскартуунун баасы класс тобуна жараша ар түрдүү",
        },
        "nodes": {
            "raw_lead": "чийки II канал (500 Hz)", "uniform": "500 бирдей аралыктагы үлгү (ар бир 10-чекит)",
            "nodes": "500 таяныч түйүн (жетекчилердин ыкмасы)",
            "title_a": "Таяныч түйүндөр тик жантаюуларга топтолот; бирдей үлгүлөр бир калыпта жайгашат (жазуу {name})",
            "time_s": "убакыт, с", "amp": "амплитуда, µV", "raw": "чийки сигнал",
            "reb_uniform": "{k} бирдей үлгүдөн кайра куруу",
            "reb_nodes": "{k} таяныч түйүндөн кайра куруу",
            "title_b": "Бир QRS комплекси (±120 мс), k = {k} чекиттен сызыктуу кайра куруу",
            "time_ms": "убакыт, мс",
        },
        "forest": {
            "rows": [
                "1-эксперимент: баштапкы бурмалоо − extras", "1-эксперимент: оңдолгон бурмалоо − extras",
                "G2-A: түйүн жыйынтыгы − бирдей жыйынтык", "G2-B: CNN + түйүн жыйынтыгы − CNN-128",
                "G2 апостериордук: CNN + бирдей − CNN-128", "G2 апостериордук: CNN + түйүн − CNN + бирдей",
                "G3 P1: түйүндөн кайра куруу аугм. − none", "G3 P2: түйүн − катасы дал келген бирдей",
                "G4 (жаңы баштапкы маанилер): CNN + бирдей − CNN-128", "G4: CNN + бирдей − CNNдин өз башы",
                "G5 (жаңы баштапкы маанилер): 5 CNN ансамбли − бир CNN",
            ],
            "panel_f1": "Chapman macro-F1 (домен ичинде)",
            "panel_auroc": "PTB-XL 10-бөлүк macro-AUROC",
            "verdict": {"improves": "жакшыртат", "harms": "начарлатат", "null": "таасир жок"},
            "xlabel": "жуп айырма (5 баштапкы маани, 95 % t-интервал)",
            "suptitle": "Бардык эксперименттер эки ко-негизги аяккы чекитте (толтурулган = «5тен 4» эрежесинен өтөт)",
        },
    },
}


def fig_h1(t, out_name):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
    ys = np.arange(len(H1))[::-1]
    for ax, col, label, lo in ((axes[0], 1, t["f1"], 0.0), (axes[1], 2, t["auroc"], 0.80)):
        for yy, row in zip(ys, H1):
            m, s = row[col]
            colour = BLUE if row[0] == "pretrained" else MUTED
            ax.barh(yy, m - lo, left=lo, height=0.6, color=colour,
                    xerr=s, error_kw={"ecolor": INK2, "lw": 1, "capsize": 2})
            ax.text(m + s + (0.01 if lo == 0 else 0.003), yy, f"{m:.3f}", va="center", fontsize=9, color=INK)
        ax.set_title(label)
        ax.set_xlim(lo, 0.82 if lo == 0 else 0.985)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(ys, [t[r[0]] for r in H1])
    fig.suptitle(t["title"], fontsize=11, fontweight="bold", color=INK, x=0.02, ha="left")
    fig.tight_layout()
    base.save(fig, out_name)


def fig_leads(t, out_name):
    fig, ax = plt.subplots(figsize=(9, 3.9))
    ys = np.arange(len(LEADS))[::-1]
    for yy, (_key, m, s) in zip(ys, LEADS):
        ax.barh(yy, m, height=0.6, color=BLUE, xerr=s, error_kw={"ecolor": INK2, "lw": 1, "capsize": 2})
        ax.text(m - s - 0.003, yy, f"{m:+.3f}", va="center", ha="right", fontsize=9, color=INK)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_yticks(ys, [t[k] for k, _, _ in LEADS])
    ax.set_xlim(-0.16, 0.005)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel(t["xlabel"])
    ax.set_title(t["title"])
    fig.tight_layout()
    base.save(fig, out_name)


if __name__ == "__main__":
    for lang, t in TXT.items():
        fig_h1(t["h1"], f"final_{lang}_1_dataset_shift.png")
        fig_leads(t["leads"], f"final_{lang}_2_lead_reduction.png")
        base.fig_nodes(t["nodes"], f"final_{lang}_3_reference_nodes.png")
        base.fig_forest(t["forest"], f"final_{lang}_4_forest.png")
