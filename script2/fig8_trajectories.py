"""Gambar 8 — Contoh lintasan agen konektom (satu level seen berhasil, satu level unseen gagal).

Usage: python script2/fig8_trajectories.py <root> [--model connectome]
Data: urutan aksi greedy (`actions`) di evaluation.json, atau di <run>/replay/evaluation.json yang dibuat
script2/replay_actions.sh untuk hasil lama tanpa aksi.
"""
import matplotlib.pyplot as plt

from board import corner_locked, draw_board, parse_rows, step
from common import TEXT, TEXT2, cli

FRAMES = 4


def _with_actions(exp, model):
    return next((r for r in exp.runs.get(model) or [] if any(v.get("actions") for v in r["levels"].values())), None)


def plot(exp, model="connectome"):
    run = _with_actions(exp, model)
    if not run and model not in exp.models:  # model not trained in this experiment: use the first one that has data
        model = next((m for m in exp.models if _with_actions(exp, m)), model)
        run = _with_actions(exp, model)
    if not run:
        exp.note(f"no greedy actions for {model} (run script2/replay_actions.sh {exp.root}): Gambar 8 skipped")
        return
    lv = run["levels"]
    seen_ok = [(v["steps"], l) for l, v in lv.items() if l in exp.train_levels and v["code"] == "B" and v["actions"]]
    unseen_bad = [(v["code"] != "D", l) for l, v in lv.items()
                  if l not in exp.train_levels and v["code"] != "B" and v["actions"]]
    picks = []
    if seen_ok:
        picks.append((max(seen_ok)[1], "seen, berhasil"))
    if unseen_bad:
        picks.append((min(unseen_bad)[1], "unseen, gagal"))
    if not picks:
        exp.note("no suitable levels for Gambar 8")
        return
    fig, axes = plt.subplots(len(picks), FRAMES, figsize=(1.75 * FRAMES, 1.9 * len(picks)), squeeze=False)
    for r_i, (row, (lvl, tag)) in enumerate(zip(axes, picks)):
        rows = exp.levels[lvl]["rows"]
        walls, targets, boxes, player = parse_rows(rows)
        states = [(boxes, player)]
        for act in lv[lvl]["actions"]:
            boxes, player = step(walls, boxes, player, act)
            states.append((boxes, player))
        idx = sorted({round(i * (len(states) - 1) / (FRAMES - 1)) for i in range(FRAMES)})
        code = lv[lvl]["code"]
        for ax in row:
            ax.axis("off")
        for ax, i in zip(row, idx):
            bx, pl = states[i]
            dead = corner_locked(walls, targets, bx) if i == len(states) - 1 and code == "D" else None
            draw_board(ax, rows, walls, targets, bx, pl, path=[s[1] for s in states[:i + 1]], dead=dead)
            ax.set_title(f"langkah {i}", fontsize=7.5, color=TEXT2)
        row[0].text(-0.08, 0.5, f"({'ab'[r_i]}) {lvl}\n({tag}, {code})", transform=row[0].transAxes, rotation=90,
                    ha="right", va="center", fontsize=7.5, color=TEXT)
    fig.tight_layout()
    exp.save(fig, "fig8_trajectories")


if __name__ == "__main__":
    exp, args = cli(__doc__, lambda ap: ap.add_argument("--model", default="connectome"))
    plot(exp, args.model)
