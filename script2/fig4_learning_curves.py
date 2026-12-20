"""Gambar 4 — Kurva pembelajaran: moving-average success rate, moving-average reward, dan SR per kuartil.

Usage: python script2/fig4_learning_curves.py <root>
Data: training.json tiap model/seed, evaluation.json (episode konvergen, fase), baseline acak.
"""
import matplotlib.pyplot as plt

from common import (COLORS, EDGE, HATCH, MARKER, MODEL_LABEL, WINDOW, axis_fmt, cli, legend, mean_band, rolling,
                    stat, style, title, yerr)


def plot(exp):
    if not exp.models:
        exp.note("no trained runs: Gambar 4 skipped")
        return
    if not exp.has_raw:
        exp.note("training.json without raw_reward: Gambar 4(b) shows the shaped training reward")
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(11.0, 3.1), gridspec_kw={"width_ratios": [1.25, 1.25, 1]})
    for m in exp.models:
        runs = exp.runs[m]
        for ax, value in ((a, lambda e: 100.0 * e["success"]),
                          (b, lambda e: e.get("raw_reward", e["reward"]))):
            mean, sd = mean_band([rolling([value(e) for e in r["training"]]) for r in runs])
            if not mean:
                continue
            x = list(range(WINDOW, WINDOW + len(mean)))
            if any(sd):
                ax.fill_between(x, [u - v for u, v in zip(mean, sd)], [u + v for u, v in zip(mean, sd)],
                                color=COLORS[m], alpha=0.2, linewidth=0)
            ax.plot(x, mean, color=COLORS[m], linewidth=1.1, marker=MARKER[m], markersize=4,
                    markevery=max(1, len(x) // 8), markerfacecolor="white", label=MODEL_LABEL[m])
        conv = stat(r["conv_ep"] for r in runs if r["converged"])["mean"]
        if conv:
            a.axvline(conv, color=COLORS[m], linewidth=0.9, linestyle="--")
    if exp.random:
        a.axhline(stat(r["sr"] for r in exp.random)["mean"], color=EDGE, linewidth=1, linestyle=":",
                  label="Kebijakan acak")
    a.plot([], [], color=EDGE, linewidth=0.9, linestyle="--", label="Episode konvergen")
    a.set_ylim(0, 100)
    title(a, "(a) Tingkat keberhasilan latih")
    title(b, "(b) Reward latih" + (" tanpa shaping" if exp.has_raw else " (dengan shaping)"))
    for ax, lab in ((a, "Tingkat keberhasilan (%)"), (b, "Reward")):
        ax.set_xlabel("Episode")
        ax.set_xlim(0, max(len(r["training"]) for m in exp.models for r in exp.runs[m]))
        ax.xaxis.set_major_formatter(axis_fmt(0))
        ax.yaxis.set_major_formatter(axis_fmt(0))
        style(ax, lab, grid_y=False)
    legend(a, loc="upper left", ncol=2, fontsize=7)
    nphase = max(len(r["phases"]) for m in exp.models for r in exp.runs[m])
    w = 0.8 / len(exp.models)
    for j, m in enumerate(exp.models):
        st = [stat(r["phases"][q] for r in exp.runs[m] if len(r["phases"]) > q) for q in range(nphase)]
        xs = [q + (j - (len(exp.models) - 1) / 2) * w for q in range(nphase)]
        c.bar(xs, [s["mean"] or 0 for s in st], w, yerr=yerr(st), color=COLORS[m], hatch=HATCH[m], edgecolor=EDGE,
              linewidth=0.8, label=MODEL_LABEL[m], error_kw={"ecolor": EDGE, "elinewidth": 0.8, "capsize": 2.5})
    c.set_xticks(range(nphase), [f"Q{q + 1}" for q in range(nphase)])
    c.set_xlabel("Kuartil pelatihan")
    c.set_ylim(0, 60)
    c.yaxis.set_major_formatter(axis_fmt(0))
    style(c, "Tingkat keberhasilan (%)")
    legend(c, loc="upper left", ncol=3, fontsize=7)
    title(c, "(c) Tingkat keberhasilan per kuartil")
    fig.tight_layout(w_pad=1.5)
    exp.save(fig, "fig4_learning_curves")


if __name__ == "__main__":
    plot(cli(__doc__)[0])
