"""Gambar 6 — Kinerja evaluasi greedy: seen vs unseen, jumlah langkah vs optimal, hasil per level.

Usage: python script2/fig6_evaluation.py <root>
Data: evaluation.json tiap model/seed, levels.json (langkah optimal BFS), baseline acak.

(a) grouped bar chart SR seen/unseen, (b) grouped bar chart langkah agen vs langkah optimal pada level yang
berhasil, (c) heatmap hasil per level — tiga bentuk yang lazim dipakai di artikel RL.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

from common import (COLORS, EDGE, HATCH, MODEL_LABEL, OUTCOME_COLOR, OUTCOME_TEXT, OUTCOMES, SEQ_BLUE, TEXT,
                    axis_fmt, cli, legend, lighten, num, stat, style, title, yerr)

EK = {"ecolor": EDGE, "elinewidth": 0.8, "capsize": 2.5}


def plot(exp):
    if not exp.models:
        return
    fig = plt.figure(figsize=(11.5, 3.5))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.15, 1.6], wspace=0.3)
    a, b, c = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    seen, unseen = exp.level_order()

    # (a) success rate on seen vs unseen levels
    groups = exp.models + (["random"] if exp.random else [])
    w = 0.38
    for i, m in enumerate(groups):
        runs = exp.random if m == "random" else exp.runs[m]
        s_seen, s_un = stat(r["seen"] for r in runs), stat(r["unseen"] for r in runs)
        for dx, s, face, hatch in ((-w / 2, s_seen, COLORS[m], ""), (w / 2, s_un, lighten(COLORS[m]), "///")):
            a.bar(i + dx, s["mean"] or 0, w, yerr=yerr([s]), color=face, hatch=hatch, edgecolor=EDGE,
                  linewidth=0.8, error_kw=EK)
            a.text(i + dx, (s["mean"] or 0) + (s["sd"] or 0) + 1.5, num(s["mean"], 1), ha="center",
                   fontsize=6.5, color=TEXT)
    a.set_xticks(range(len(groups)), [MODEL_LABEL[m] for m in groups])
    a.set_ylim(0, 100)
    a.yaxis.set_major_formatter(axis_fmt(0))
    style(a, "Tingkat keberhasilan (%)")
    legend(a, handles=[Patch(facecolor="#7f7f7f", edgecolor=EDGE, label=f"Seen ({len(seen)} level)"),
                       Patch(facecolor=lighten("#7f7f7f"), edgecolor=EDGE, hatch="///",
                             label=f"Unseen ({len(unseen)} level)")], loc="upper right")
    title(a, "(a) Tingkat keberhasilan")

    # (b) steps on the solved levels, next to the BFS optimum
    solved = [lvl for lvl in seen + unseen
              if any(v["code"] == "B" for m in exp.models for r in exp.runs[m] for l2, v in r["levels"].items()
                     if l2 == lvl)]
    series = [("optimal", "Optimal (BFS)")] + [(m, MODEL_LABEL[m]) for m in exp.models]
    bw = 0.8 / len(series)
    top = 1
    for j, (key, lab) in enumerate(series):
        xs, hs, errs, fails = [], [], [], []
        for k, lvl in enumerate(solved):
            x = k + (j - (len(series) - 1) / 2) * bw
            if key == "optimal":
                xs.append(x)
                hs.append(exp.levels[lvl]["optimal_steps"])
                errs.append({"sd": None})
                continue
            st = stat(r["levels"][lvl]["steps"] for r in exp.runs[key]
                      if lvl in r["levels"] and r["levels"][lvl]["code"] == "B")
            if st["mean"] is None:
                fails.append(x)
            else:
                xs.append(x)
                hs.append(st["mean"])
                errs.append(st)
        if key == "optimal":
            b.bar(xs, hs, bw, color="white", edgecolor=EDGE, linewidth=0.8, label=lab)
        else:
            b.bar(xs, hs, bw, yerr=yerr(errs), color=COLORS[key], hatch=HATCH[key], edgecolor=EDGE, linewidth=0.8,
                  label=lab, error_kw=EK)
            b.plot(fails, [0.25] * len(fails), linestyle="none", marker="x", color=COLORS[key], markersize=5)
        top = max([top] + hs)
    b.plot([], [], linestyle="none", marker="x", color=EDGE, markersize=5, label="Gagal")
    b.set_xticks(range(len(solved)), [lvl.replace("level", "L") for lvl in solved])
    b.set_xlim(-0.6, len(solved) - 0.4)
    b.set_ylim(0, top * 1.35 + 0.5)
    b.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    b.set_xlabel("Level")
    style(b, "Jumlah langkah")
    legend(b, loc="upper left", ncol=2, fontsize=7)
    title(b, "(b) Langkah agen vs langkah optimal")

    # (c) per-level outcome matrix
    cols = seen + unseen
    rows = exp.models + (["random"] if exp.random else [])
    for y, m in enumerate(rows):
        yy = len(rows) - 1 - y
        for x, lvl in enumerate(cols):
            if m == "random":
                sr = stat(r["levels"].get(lvl) for r in exp.random)["mean"] or 0
                color = SEQ_BLUE[min(len(SEQ_BLUE) - 1, int(sr / 100 * len(SEQ_BLUE)))]
                txt, tc = f"{num(sr, 0)}", TEXT if sr < 65 else "#ffffff"
            else:
                maj = exp.majority(m, lvl)
                if not maj:
                    continue
                code, k, n = maj
                color, tc = OUTCOME_COLOR[code], OUTCOME_TEXT[code]
                txt = f"{code}\n{k}/{n}" if n > 1 else code
            c.add_patch(Rectangle((x, yy), 1, 1, facecolor=color, edgecolor="white", linewidth=1.5))
            c.text(x + 0.5, yy + 0.5, txt, ha="center", va="center", fontsize=7.5, color=tc, linespacing=1.1)
    c.axvline(len(seen), color=EDGE, linewidth=1.5)
    c.set_xlim(0, len(cols))
    c.set_ylim(0, len(rows))
    c.set_xticks([x + 0.5 for x in range(len(cols))], [lvl.replace("level", "L") for lvl in cols])
    c.set_yticks([len(rows) - 0.5 - y for y in range(len(rows))], [MODEL_LABEL[m] for m in rows])
    c.tick_params(length=0, labelsize=8)
    for s in c.spines.values():
        s.set_color(EDGE)
        s.set_linewidth(0.8)
    c.set_xlabel("Level")
    c.text(len(seen) / 2, len(rows) + 0.12, "Seen", ha="center", fontsize=8.5)
    c.text(len(seen) + len(unseen) / 2, len(rows) + 0.12, "Unseen", ha="center", fontsize=8.5)
    legend(c, handles=[Patch(facecolor=col, edgecolor=EDGE, label=f"{code} = {lab}") for code, lab, col in OUTCOMES]
           + [Patch(facecolor=SEQ_BLUE[3], edgecolor=EDGE, label="Acak: SR (%)")],
           ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=7)
    title(c, "(c) Hasil per level" + (" (mayoritas seed)" if exp.seed_count > 1 else ""), pad=14)
    exp.save(fig, "fig6_evaluation")


if __name__ == "__main__":
    plot(cli(__doc__)[0])
