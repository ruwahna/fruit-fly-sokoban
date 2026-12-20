"""Gambar 2 — Representasi state 4-channel dan pemetaannya ke pool fotoreseptor.

Usage: python script2/fig2_state_channels.py <root> [--level level01]
Data: levels.json (tata letak level) dan connectome_stats.json (ukuran pool).
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from board import draw_board, parse_rows
from common import SURFACE, TEXT, TEXT2, cli, num


def plot(exp, level="level01"):
    lvl = exp.levels.get(level)
    if not lvl:
        exp.note(f"{level} not in levels.json: Gambar 2 skipped")
        return
    rows = lvl["rows"]
    walls, targets, boxes, player = parse_rows(rows)
    h, w = len(rows), max(len(r) for r in rows)
    channels = [("wall", walls), ("target", targets), ("box", boxes), ("player", {player})]
    fig = plt.figure(figsize=(7.0, 2.3))
    gs = fig.add_gridspec(1, 8, width_ratios=[1.25, 0.35, 1, 1, 1, 1, 0.35, 2.3], wspace=0.25)
    for col in (1, 6):
        arrow = fig.add_subplot(gs[col])
        arrow.axis("off")
        arrow.annotate("", xy=(1, 0.5), xytext=(0, 0.5), xycoords="axes fraction",
                       arrowprops={"arrowstyle": "-|>", "color": TEXT2, "linewidth": 1.4})
    ax = fig.add_subplot(gs[0])
    draw_board(ax, rows, walls, targets, boxes, player)
    ax.set_title(f"Papan ({level})", fontsize=8.5, color=TEXT)
    for i, (name, cells) in enumerate(channels):
        a = fig.add_subplot(gs[2 + i])
        for r in range(h):
            for c in range(w):
                a.add_patch(Rectangle((c, h - 1 - r), 1, 1, facecolor=TEXT if (r, c) in cells else "#eeeeee",
                                      edgecolor=SURFACE, linewidth=0.8))
        a.set_xlim(0, w)
        a.set_ylim(0, h)
        a.set_aspect("equal")
        a.axis("off")
        a.set_title(name, fontsize=8.5, color=TEXT)
    a = fig.add_subplot(gs[7])
    a.axis("off")
    a.set_xlim(0, 1)
    a.set_ylim(0, 1)
    sp = (exp.cs or {}).get("interleaved_splits") or [[None, None], [None, None]]
    for pool, (c1, c2), counts, y in (("R1–R6", ("wall", "target"), sp[0], 0.66),
                                      ("R8", ("box", "player"), sp[1], 0.2)):
        a.text(0.0, y + 0.2, pool, fontsize=8.5, color=TEXT, fontweight="bold")
        a.text(1.0, y + 0.2, "interleaved", fontsize=7, color=TEXT2, ha="right")
        for k in range(16):
            a.add_patch(Rectangle((k / 16, y), 1 / 16 - 0.006, 0.12, facecolor=TEXT if k % 2 == 0 else "#bdbdbd",
                                  edgecolor="none"))
        for x0, name, cnt, col in ((0.0, c1, counts[0], TEXT), (0.5, c2, counts[1], "#bdbdbd")):
            a.add_patch(Rectangle((x0, y - 0.12), 0.04, 0.07, facecolor=col, edgecolor="none"))
            a.text(x0 + 0.06, y - 0.1, f"{name} ({num(cnt, 0)})", fontsize=7, color=TEXT2)
    a.set_title("Pool fotoreseptor", fontsize=8.5, color=TEXT)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.05)
    exp.save(fig, "fig2_state_channels")


if __name__ == "__main__":
    exp, args = cli(__doc__, lambda ap: ap.add_argument("--level", default="level01", help="level yang digambar"))
    plot(exp, args.level)
