"""Bandingkan beberapa percobaan (folder hasil) dalam satu grafik dan satu tabel.

Usage: python script2/compare_experiments.py <root1> <root2> ... [--labels A,B,...] [--model connectome]
                                             [--out results/perbandingan]
Writes <out>/compare_success.{png,pdf}, <out>/compare_learning.{png,pdf}, <out>/compare.md.
"""
import argparse
import os

import matplotlib.pyplot as plt

from common import (CATEGORICAL, EDGE, MODEL_LABEL, SURFACE, legend, TEXT, TEXT2, WINDOW, Experiment, axis_fmt, mean_band, num,
                    pm, rolling, short, stat, style, title, yerr)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("roots", nargs="+", help="folder percobaan (results/<nama>)")
    ap.add_argument("--labels", help="label per percobaan, dipisah koma (default: nama folder)")
    ap.add_argument("--model", default="connectome", choices=["connectome", "lw64", "lw1024"])
    ap.add_argument("--out", default="results/perbandingan")
    ap.add_argument("--formats", default="png,pdf")
    args = ap.parse_args()
    if len(args.roots) > len(CATEGORICAL):
        raise SystemExit(f"at most {len(CATEGORICAL)} experiments per comparison")
    formats = tuple(f.strip() for f in args.formats.split(",") if f.strip())
    exps = [Experiment(r, out=args.out, formats=formats) for r in args.roots]
    labels = args.labels.split(",") if args.labels else [e.name for e in exps]
    if len(labels) != len(exps):
        raise SystemExit("--labels needs one label per experiment")
    m = args.model
    exps_m = [(e, lab, CATEGORICAL[i]) for i, (e, lab) in enumerate(zip(exps, labels)) if e.runs[m]]
    if not exps_m:
        raise SystemExit(f"no {m} runs in the given folders")

    # Figure 1: success rate per group of levels.
    fig, ax = plt.subplots(figsize=(1.6 + 1.3 * len(exps_m), 3.0))
    metrics = [("sr", "Semua level"), ("seen", "Seen"), ("unseen", "Unseen")]
    w = 0.8 / len(exps_m)
    for j, (e, lab, color) in enumerate(exps_m):
        xs = [g + (j - (len(exps_m) - 1) / 2) * w for g in range(len(metrics))]
        st = [stat(r[k] for r in e.runs[m]) for k, _ in metrics]
        ax.bar(xs, [s["mean"] or 0 for s in st], w * 0.92, yerr=yerr(st), color=color,
               edgecolor=EDGE, linewidth=0.8, label=lab, error_kw={"ecolor": EDGE, "elinewidth": 0.8, "capsize": 2})
        for x, s in zip(xs, st):
            ax.text(x, (s["mean"] or 0) + (s["sd"] or 0) + 1.5, num(s["mean"], 0), ha="center", fontsize=6.5,
                    color=TEXT)
    ax.set_xticks(range(len(metrics)), [lab for _, lab in metrics])
    ax.set_ylim(0, 105)
    ax.yaxis.set_major_formatter(axis_fmt(0))
    style(ax, "Tingkat keberhasilan evaluasi (%)")
    title(ax, f"Perbandingan percobaan — model {MODEL_LABEL[m]}")
    legend(ax, fontsize=7, loc="upper right")
    fig.tight_layout()
    exps[0].save(fig, "compare_success")

    # Figure 2: rolling training success rate per experiment.
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    for e, lab, color in exps_m:
        mean, _ = mean_band([rolling([100.0 * x["success"] for x in r["training"]]) for r in e.runs[m]])
        ax.plot(range(WINDOW, WINDOW + len(mean)), mean, color=color, linewidth=1.6, label=lab)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Episode", color=TEXT2, fontsize=8)
    ax.xaxis.set_major_formatter(axis_fmt(0))
    ax.yaxis.set_major_formatter(axis_fmt(0))
    style(ax, f"SR latih bergulir {WINDOW} ep (%)")
    title(ax, f"Kurva pembelajaran — model {MODEL_LABEL[m]}")
    legend(ax, fontsize=7, loc="upper left")
    fig.tight_layout()
    exps[0].save(fig, "compare_learning")

    # Table.
    head = ["Percobaan", "Level latih", "Episode", "α", "γ", "β", "τ₀", "Seed", "SR (%)", "Seen (%)",
            "Unseen (%)", "Episode konvergen", "ΔSR (poin)", "Waktu latih (s)"]
    rows = []
    for e, lab, _ in exps_m:
        runs = e.runs[m]
        c = e.cfg
        cfgv = lambda k: short(c[k]) if c.get(k) is not None else "–"  # noqa: E731
        rows.append([lab, f"{len(e.train_levels)} ({', '.join(l.replace('level', 'L') for l in e.train_levels)})",
                     c.get("episodes") or len(runs[0]["training"]), cfgv("learning_rate"), cfgv("gamma"),
                     cfgv("entropy_coef"), cfgv("temp_start"), len(runs),
                     pm(stat(r["sr"] for r in runs)), pm(stat(r["seen"] for r in runs)),
                     pm(stat(r["unseen"] for r in runs)), pm(stat(r["conv_ep"] for r in runs), 0),
                     pm(stat(r["d_sr"] for r in runs)), pm(stat(r["train_s"] for r in runs), 1)])
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "compare.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Perbandingan percobaan — model {MODEL_LABEL[m]}\n\n")
        f.write("| " + " | ".join(head) + " |\n| " + " | ".join([":---"] * 2 + [":-:"] * (len(head) - 2)) + " |\n")
        for row in rows:
            f.write("| " + " | ".join(str(x) for x in row) + " |\n")
        f.write("\n`–` = config.json tidak tersimpan di folder percobaan tersebut.\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
