"""Sokoban board parsing, stepping and drawing for Gambar 2 and Gambar 8."""
from matplotlib.patches import Circle, Rectangle

from common import COLORS, SURFACE, TEXT

DELTA = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}


def parse_rows(rows):
    walls, targets, boxes, player = set(), set(), set(), None
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch == "#":
                walls.add((r, c))
            if ch in ".*+":
                targets.add((r, c))
            if ch in "$*":
                boxes.add((r, c))
            if ch in "@+":
                player = (r, c)
    return walls, targets, boxes, player


def step(walls, boxes, player, action):
    """Same rules as internal/games/sokoban: walk, or push one box into a free cell."""
    dr, dc = DELTA[action]
    nxt = (player[0] + dr, player[1] + dc)
    if nxt in walls:
        return boxes, player
    if nxt in boxes:
        beyond = (nxt[0] + dr, nxt[1] + dc)
        if beyond in walls or beyond in boxes:
            return boxes, player
        boxes = (boxes - {nxt}) | {beyond}
    return boxes, nxt


def corner_locked(walls, targets, boxes):
    """Boxes off target with a wall on one vertical and one horizontal side (the corner deadlock rule)."""
    return {p for p in boxes if p not in targets and
            ((p[0] - 1, p[1]) in walls or (p[0] + 1, p[1]) in walls) and
            ((p[0], p[1] - 1) in walls or (p[0], p[1] + 1) in walls)}


def draw_board(ax, rows, walls, targets, boxes, player, path=None, dead=None):
    h, w = len(rows), max(len(r) for r in rows)
    for r in range(h):
        for c in range(w):
            ax.add_patch(Rectangle((c, h - 1 - r), 1, 1, facecolor="#4a4a4a" if (r, c) in walls else "#f4f4f4",
                                   edgecolor=SURFACE, linewidth=1))
    for (r, c) in targets:
        ax.add_patch(Circle((c + 0.5, h - 0.5 - r), 0.22, fill=False, edgecolor=TEXT, linewidth=1.2, linestyle="--"))
    for (r, c) in boxes:
        locked = bool(dead) and (r, c) in dead
        ax.add_patch(Rectangle((c + 0.14, h - 0.86 - r), 0.72, 0.72,
                               facecolor="#2ca02c" if (r, c) in targets else "#c69c6d",
                               edgecolor="#d62728" if locked else "#5c4a32", linewidth=2.2 if locked else 1))
    if path and len(path) > 1:
        ax.plot([c + 0.5 for _, c in path], [h - 0.5 - r for r, _ in path], color=COLORS["connectome"],
                linewidth=1.2, alpha=0.7)
    if player:
        ax.add_patch(Circle((player[1] + 0.5, h - 0.5 - player[0]), 0.28, color=COLORS["connectome"]))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
