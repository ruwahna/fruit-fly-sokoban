"""Gambar 7 — Sensitivitas tingkat keberhasilan terhadap parameter RL (alpha, gamma, beta, tau0).

Usage: python script2/fig7_sensitivity.py <root>
Data: sweep/sweep.csv dari `fly sweep` (dijalankan oleh script2/run_experiment.sh bila SWEEP=1).

Line plot dengan marker dan error bar per panel (small multiples, sumbu y sama), garis vertikal titik-titik
menandai nilai dasar.
"""
import math

import matplotlib.pyplot as plt

from common import COLORS, EDGE, SWEEP_PARAMS, axis_fmt, cli, legend, short, stat, style, title, yerr

SERIES = (("success_rate_pct", "-", "o", COLORS["connectome"], "Semua level"),
          ("seen_pct", "--", "s", COLORS["lw64"], "Seen"),
          ("unseen_pct", ":", "^", COLORS["lw1024"], "Unseen"))


def plot(exp):
    if not exp.sweep:
        exp.note("sweep/sweep.csv missing: Gambar 7 skipped (run script2/run_experiment.sh with SWEEP=1)")
        return
    groups = exp.sweep_groups()
    fig, axes = plt.subplots(1, 4, figsize=(11.0, 2.9), sharey=True)
    for ax, (param, label) in zip(axes, SWEEP_PARAMS):
        values = sorted(v for p, v in groups if p == param)
        if not values:
            ax.axis("off")
            continue
        xs = list(range(len(values)))
        base = exp.cfg.get(param)
        if base is not None:
            for x, v in zip(xs, values):
                if math.isclose(v, base):
                    ax.axvline(x, color=EDGE, linewidth=0.8, linestyle=(0, (1, 2)), zorder=0)
        for field, ls, mk, color, lab in SERIES:
            st = [stat(r.get(field) for r in groups[(param, v)]) for v in values]
            ax.errorbar(xs, [s["mean"] for s in st], yerr=yerr(st), color=color, linestyle=ls, linewidth=1.2,
                        marker=mk, markersize=5, markerfacecolor="white", markeredgewidth=1.1, capsize=2.5,
                        elinewidth=0.8, label=lab)
        ax.set_xticks(xs, [short(v) for v in values])
        ax.set_xlim(-0.5, len(values) - 0.5)
        ax.set_ylim(-3, 100)
        ax.set_xlabel(label.split(") ", 1)[-1])
        ax.yaxis.set_major_formatter(axis_fmt(0))
        style(ax, "Tingkat keberhasilan (%)" if ax is axes[0] else "", grid_y=True)
        title(ax, label.split(" ", 1)[0])
    handles, labels = axes[0].get_legend_handles_labels()
    handles.append(plt.Line2D([], [], color=EDGE, linewidth=0.8, linestyle=(0, (1, 2))))
    labels.append("Nilai dasar")
    legend(fig, handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    exp.save(fig, "fig7_sensitivity")


if __name__ == "__main__":
    plot(cli(__doc__)[0])
