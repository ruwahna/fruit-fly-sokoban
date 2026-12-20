"""Gambar 3 — Karakteristik konektom: distribusi region neuron dan aktivitas readout.

Usage: python script2/fig3_connectome.py <root>
Data: connectome_stats.json dan statistik Welford (normalizer) di checkpoint.json model konektom.
"""
import matplotlib.pyplot as plt

from common import COLORS, EDGE, TEXT, TEXT2, axis_fmt, cli, num, style, title

REGION_NAME = {"optic_lobe": "Optic lobe", "central_brain": "Central brain", "ventral_nerve_cord": "VNC",
               "neck_descending_ascending": "Neck / DN-AN", "other": "Lainnya"}


def plot(exp):
    if not exp.cs:
        exp.note("connectome_stats.json missing: Gambar 3 skipped")
        return
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.8), gridspec_kw={"width_ratios": [1.2, 1]})
    regs = exp.cs["regions"][::-1]
    bars = a.barh([REGION_NAME.get(r["region"], r["region"]) for r in regs], [r["percent"] for r in regs],
                  color="#7f7f7f", height=0.6, edgecolor=EDGE, linewidth=0.8)
    for bar, r in zip(bars, regs):
        a.annotate(f"{num(r['percent'], 1)}%", (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                   xytext=(4, 0), textcoords="offset points", va="center", fontsize=7.5, color=TEXT)
    a.set_xlim(0, 80)
    a.xaxis.set_major_formatter(axis_fmt(0))
    style(a, grid_y=False)
    a.tick_params(axis="y", length=0)
    a.set_xlabel(f"Proporsi dari {num(exp.cs['neurons'], 0)} neuron (%)", color=TEXT2, fontsize=8)
    title(a, "(a) Distribusi region neuron")
    run = next((r for r in exp.runs["connectome"] if r["norm_mean"]), None)
    if run:
        means = run["norm_mean"]
        active = run["norm_active"] or [True] * len(means)
        vals = [m for m, ok in zip(means, active) if ok]
        b.hist(vals, bins=30, color=COLORS["connectome"], edgecolor=EDGE, linewidth=0.5)
        b.text(0.98, 0.95, f"aktif: {num(len(vals), 0)}\ndiam: {num(len(means) - len(vals), 0)}",
               transform=b.transAxes, ha="right", va="top", fontsize=7.5, color=TEXT)
        b.xaxis.set_major_formatter(axis_fmt(2))
        b.set_xlabel("Rata-rata nilai fitur readout (laju spike)", color=TEXT2, fontsize=8)
        style(b, "Jumlah neuron", grid_y=False)
        title(b, "(b) Aktivitas 1.024 neuron readout")
    else:
        b.axis("off")
        b.text(0.5, 0.5, "checkpoint konektom belum tersedia", ha="center", color=TEXT2, fontsize=8)
    fig.tight_layout()
    exp.save(fig, "fig3_connectome")


if __name__ == "__main__":
    plot(cli(__doc__)[0])
