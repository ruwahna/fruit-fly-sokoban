"""Gambar 5 — Komposisi penyebab akhir episode (B/D/L/T) per kuartil pelatihan (100% stacked bar chart).

Usage: python script2/fig5_failure_composition.py <root>
Data: training.json tiap model/seed (field success, deadlock, loop, timeout).
"""
from collections import Counter

import matplotlib.pyplot as plt

from common import EDGE, MODEL_LABEL, OUTCOME_TEXT, OUTCOMES, axis_fmt, cli, legend, outcome, style, title


def plot(exp):
    if not exp.models:
        return
    n = len(exp.models)
    fig, axes = plt.subplots(1, n, figsize=(2.7 * n + 1.3, 2.8), sharey=True, squeeze=False)
    for i, (ax, m) in enumerate(zip(axes[0], exp.models)):
        counts = [Counter() for _ in range(4)]
        for r in exp.runs[m]:
            tr = r["training"]
            for k, e in enumerate(tr):
                counts[min(3, k * 4 // max(1, len(tr)))][outcome(e)] += 1
        bottom = [0.0] * 4
        for code, label, color in OUTCOMES:
            hs = [100 * c[code] / max(1, sum(c.values())) for c in counts]
            ax.bar(range(4), hs, 0.65, bottom=bottom, color=color, edgecolor=EDGE, linewidth=0.8,
                   label=f"{code} = {label}")
            for q, (hgt, b0) in enumerate(zip(hs, bottom)):
                if hgt >= 8:
                    ax.text(q, b0 + hgt / 2, f"{hgt:.0f}", ha="center", va="center", fontsize=7,
                            color=OUTCOME_TEXT[code])
            bottom = [b0 + hgt for b0, hgt in zip(bottom, hs)]
        ax.set_xticks(range(4), ["Q1", "Q2", "Q3", "Q4"])
        ax.set_xlabel("Kuartil pelatihan")
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(axis_fmt(0))
        style(ax, "Proporsi episode (%)" if i == 0 else "", grid_y=False)
        title(ax, f"({'abcdefgh'[i]}) {MODEL_LABEL[m]}")
    legend(axes[0][-1], loc="center left", bbox_to_anchor=(1.03, 0.5), fontsize=7.5)
    fig.tight_layout()
    exp.save(fig, "fig5_failure_composition")


if __name__ == "__main__":
    plot(cli(__doc__)[0])
