"""Generate Figure 1: concise architecture diagram for Fruit Fly Connectome + Sokoban RL.

Usage: python scripts/fig1_architecture.py [output_dir]
Writes fig1_architecture.png (300 DPI) and fig1_architecture.svg.
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.patches as mpatches  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path  # noqa: E402


# Palette harmonized with scripts/analyze.py
BLUE = "#257de0"
BLUE_DARK = "#1756a9"
BLUE_BG = "#eef5fd"
ORANGE = "#e06424"
TEAL = "#00a884"
GRAY_BG = "#f4f6f8"
GRAY_CARD = "#e9edf2"
GRAY_BORDER = "#9aa5b1"
GRAY_CARD_BORDER = "#b6c0cb"
TEXT = "#1a1d20"
TEXT2 = "#525a64"
DARK_LINE = "#2b3036"


def rounded_box(ax, x, y, w, h, fc="#ffffff", ec=DARK_LINE, lw=1.4, ls="-", r=0.12, zorder=2):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def draw_mini_sokoban(ax, cx, cy, cell=0.23):
    """Draw a clean 5x4 minimalist Sokoban board icon centered at (cx, cy)."""
    grid = [
        "#####",
        "#@$.#",
        "#  .#",
        "#####",
    ]
    rows, cols = len(grid), len(grid[0])
    x0 = cx - (cols * cell) / 2
    y0 = cy - (rows * cell) / 2
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            x = x0 + c * cell
            y = y0 + (rows - 1 - r) * cell
            if ch == "#":
                ax.add_patch(Rectangle((x, y), cell, cell, fc="#636e72", ec="#ffffff", lw=0.6, zorder=4))
            else:
                ax.add_patch(Rectangle((x, y), cell, cell, fc="#f1f3f5", ec="#dee2e6", lw=0.5, zorder=4))
            if ch == ".":
                d = cell * 0.28
                mx, my = x + cell / 2, y + cell / 2
                ax.add_patch(
                    Polygon(
                        [(mx, my + d), (mx + d, my), (mx, my - d), (mx - d, my)],
                        fc=TEAL,
                        ec="none",
                        zorder=5,
                    )
                )
            elif ch == "$":
                pad = cell * 0.16
                ax.add_patch(
                    FancyBboxPatch(
                        (x + pad, y + pad),
                        cell - 2 * pad,
                        cell - 2 * pad,
                        boxstyle="round,pad=0,rounding_size=0.03",
                        fc="#f47230",
                        ec="#b84a14",
                        lw=0.7,
                        zorder=5,
                    )
                )
            elif ch == "@":
                ax.add_patch(
                    Circle((x + cell / 2, y + cell / 2), cell * 0.30, fc=BLUE, ec=BLUE_DARK, lw=0.7, zorder=5)
                )


def draw_arrow(ax, p1, p2, color=DARK_LINE, lw=1.6, ls="-", rad=0.0, mutation_scale=13, zorder=6):
    arr = FancyArrowPatch(
        p1,
        p2,
        arrowstyle="-|>,head_length=0.55,head_width=0.32",
        mutation_scale=mutation_scale,
        color=color,
        linewidth=lw,
        linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=0,
        shrinkB=0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def draw_orthogonal_arrow(ax, pts, color=DARK_LINE, lw=1.6, ls="-", r=0.14, zorder=5):
    """Draw a crisp orthogonal polyline with smooth rounded corners and an arrowhead at the last point."""
    verts = [pts[0]]
    codes = [Path.MOVETO]
    for i in range(1, len(pts) - 1):
        p_prev, p_curr, p_next = pts[i - 1], pts[i], pts[i + 1]
        dx1, dy1 = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
        dx2, dy2 = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        l1 = max((dx1**2 + dy1**2) ** 0.5, 1e-6)
        l2 = max((dx2**2 + dy2**2) ** 0.5, 1e-6)
        rad = min(r, l1 * 0.45, l2 * 0.45)
        b_start = (p_curr[0] - dx1 / l1 * rad, p_curr[1] - dy1 / l1 * rad)
        b_end = (p_curr[0] + dx2 / l2 * rad, p_curr[1] + dy2 / l2 * rad)
        verts.extend([b_start, p_curr, b_end])
        codes.extend([Path.LINETO, Path.CURVE3, Path.CURVE3])

    p_before, p_end = pts[-2], pts[-1]
    dx, dy = p_end[0] - p_before[0], p_end[1] - p_before[1]
    seg_len = max((dx**2 + dy**2) ** 0.5, 1e-6)
    shaft_end = (p_end[0] - dx / seg_len * 0.12, p_end[1] - dy / seg_len * 0.12)
    verts.append(shaft_end)
    codes.append(Path.LINETO)

    path = Path(verts, codes)
    ax.add_patch(mpatches.PathPatch(path, fc="none", ec=color, lw=lw, ls=ls, capstyle="round", zorder=zorder))

    head_start = (p_end[0] - dx / seg_len * 0.18, p_end[1] - dy / seg_len * 0.18)
    draw_arrow(ax, head_start, p_end, color=color, lw=lw, ls="-", mutation_scale=13, zorder=zorder + 1)


def make_figure(out_dir):
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "mathtext.fontset": "dejavusans",
    })

    fig, ax = plt.subplots(figsize=(14.8, 4.65))
    ax.set_xlim(0.0, 16.45)
    ax.set_ylim(0.05, 4.82)
    ax.axis("off")

    # ------------------------------------------------------------------
    # Top subtle legend strip (right-aligned with right container edge)
    # ------------------------------------------------------------------
    leg_y = 4.60
    items = [
        (7.85, GRAY_CARD, GRAY_BORDER, "-", "Bobot beku (tidak dilatih)"),
        (10.95, BLUE_BG, BLUE, "-", "Parameter dilatih (REINFORCE)"),
        (14.25, None, ORANGE, "--", "Sinyal imbalan"),
    ]
    for lx, fc, ec, ls, label in items:
        if fc is not None:
            rounded_box(ax, lx, leg_y - 0.08, 0.25, 0.16, fc=fc, ec=ec, lw=1.3, ls=ls, r=0.04, zorder=4)
            tx = lx + 0.34
        else:
            ax.plot([lx, lx + 0.30], [leg_y, leg_y], color=ec, lw=1.7, ls=ls, zorder=4)
            tx = lx + 0.38
        ax.text(tx, leg_y, label, va="center", ha="left", fontsize=8.3, color=TEXT2)

    # Shared top-row vertical bounds for crisp architectural alignment
    row_y, row_h = 1.65, 2.65

    # ------------------------------------------------------------------
    # 1. Lingkungan Sokoban (left)
    # ------------------------------------------------------------------
    env_x, env_w = 0.20, 2.25
    rounded_box(ax, env_x, row_y, env_w, row_h, fc="#ffffff", ec=DARK_LINE, lw=1.7, r=0.16, zorder=2)
    ax.text(env_x + env_w / 2, 3.92, "Lingkungan\nSokoban", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color=TEXT, linespacing=1.18)
    draw_mini_sokoban(ax, env_x + env_w / 2, 2.96, cell=0.23)
    ax.text(env_x + env_w / 2, 2.07, "4 kanal biner:\ndinding, target,\nkotak, pemain",
            ha="center", va="center", fontsize=8.1, color=TEXT2, linespacing=1.28)

    # ------------------------------------------------------------------
    # 2. Reservoir Beku (center container + 3 crisp sub-blocks)
    # ------------------------------------------------------------------
    res_x, res_w = 3.65, 7.13
    rounded_box(ax, res_x, row_y, res_w, row_h, fc=GRAY_BG, ec=GRAY_BORDER, lw=1.3, ls="--", r=0.16, zorder=1)
    ax.text(res_x + 0.22, 4.07, "RESERVOIR BEKU  (TIDAK DILATIH)", ha="left", va="center",
            fontsize=8.4, fontweight="bold", color=TEXT2)

    card_y, card_h = 1.88, 1.94
    card_mid = card_y + card_h / 2

    # 2a. Enkoder Retina
    c1_x, c1_w = 3.85, 2.00
    rounded_box(ax, c1_x, card_y, c1_w, card_h, fc=GRAY_CARD, ec=GRAY_CARD_BORDER, lw=1.2, r=0.11, zorder=3)
    ax.text(c1_x + c1_w / 2, 3.47, "Enkoder Retina", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=TEXT, zorder=4)
    ax.text(c1_x + c1_w / 2, 2.62, "R1–R6: dinding, target\nR8: kotak, pemain\nstimulus 0,5",
            ha="center", va="center", fontsize=8.0, color=TEXT2, linespacing=1.45, zorder=4)

    # 2b. Konektom MaleCNS v1.0
    c2_x, c2_w = 6.13, 2.55
    rounded_box(ax, c2_x, card_y, c2_w, card_h, fc=GRAY_CARD, ec=GRAY_CARD_BORDER, lw=1.2, r=0.11, zorder=3)
    ax.text(c2_x + c2_w / 2, 3.47, "Konektom MaleCNS v1.0", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=TEXT, zorder=4)
    ax.text(c2_x + c2_w / 2, 2.62, "164.606 neuron\n10.509.486 sinapsis\nLIF, 48 tick",
            ha="center", va="center", fontsize=8.1, color=TEXT2, linespacing=1.45, zorder=4)

    # 2c. Pembacaan
    c3_x, c3_w = 8.96, 1.62
    rounded_box(ax, c3_x, card_y, c3_w, card_h, fc=GRAY_CARD, ec=GRAY_CARD_BORDER, lw=1.2, r=0.11, zorder=3)
    ax.text(c3_x + c3_w / 2, 3.47, "Pembacaan", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=TEXT, zorder=4)
    ax.text(c3_x + c3_w / 2, 2.62, "1.024 neuron\n512 descending\n512 motorik VNC",
            ha="center", va="center", fontsize=8.0, color=TEXT2, linespacing=1.45, zorder=4)

    # Inner frozen arrows
    draw_arrow(ax, (c1_x + c1_w + 0.02, card_mid), (c2_x - 0.02, card_mid), color=TEXT2, lw=1.45)
    draw_arrow(ax, (c2_x + c2_w + 0.02, card_mid), (c3_x - 0.02, card_mid), color=TEXT2, lw=1.45)

    # ------------------------------------------------------------------
    # 3. Kepala Dilatih (REINFORCE) (right container)
    # ------------------------------------------------------------------
    rl_x, rl_w = 11.73, 4.52
    rounded_box(ax, rl_x, row_y, rl_w, row_h, fc=BLUE_BG, ec=BLUE, lw=1.7, r=0.16, zorder=1)
    ax.text(rl_x + 0.22, 4.07, "KEPALA DILATIH  (REINFORCE)", ha="left", va="center",
            fontsize=8.4, fontweight="bold", color=BLUE_DARK)

    # 3a. Normalisasi Welford (top)
    n_x, n_y, n_w, n_h = 11.93, 3.16, 4.12, 0.66
    rounded_box(ax, n_x, n_y, n_w, n_h, fc="#ffffff", ec=BLUE, lw=1.5, r=0.10, zorder=3)
    ax.text(n_x + n_w / 2, n_y + 0.43, "Normalisasi Welford Daring", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=TEXT, zorder=4)
    ax.text(n_x + n_w / 2, n_y + 0.19, "dimensi aktif saja", ha="center", va="center",
            fontsize=8.0, color=TEXT2, zorder=4)

    # 3b. Kebijakan (bottom-left)
    p_x, p_y, p_w, p_h = 11.93, 1.88, 2.22, 0.86
    rounded_box(ax, p_x, p_y, p_w, p_h, fc="#ffffff", ec=BLUE, lw=1.5, r=0.10, zorder=3)
    ax.text(p_x + p_w / 2, p_y + 0.59, r"Kebijakan $\pi(a|x)$", ha="center", va="center",
            fontsize=9.1, fontweight="bold", color=TEXT, zorder=4)
    ax.text(p_x + p_w / 2, p_y + 0.25, "linear · masking ilegal\n" + r"softmax bertemperatur ($\tau$)",
            ha="center", va="center", fontsize=7.6, color=TEXT2, linespacing=1.24, zorder=4)

    # 3c. Baseline Nilai (bottom-right)
    v_x, v_y, v_w, v_h = 14.59, 1.88, 1.46, 0.86
    rounded_box(ax, v_x, v_y, v_w, v_h, fc="#ffffff", ec=BLUE, lw=1.5, r=0.10, zorder=3)
    ax.text(v_x + v_w / 2, v_y + 0.57, r"Baseline $V(x)$", ha="center", va="center",
            fontsize=9.1, fontweight="bold", color=TEXT, zorder=4)
    ax.text(v_x + v_w / 2, v_y + 0.26, "nilai linear",
            ha="center", va="center", fontsize=8.0, color=TEXT2, zorder=4)

    # Branching arrows from Welford to Policy and Baseline
    draw_arrow(ax, (p_x + p_w / 2, n_y - 0.02), (p_x + p_w / 2, p_y + p_h + 0.02), color=BLUE_DARK, lw=1.45)
    draw_arrow(ax, (v_x + v_w / 2, n_y - 0.02), (v_x + v_w / 2, v_y + v_h + 0.02), color=BLUE_DARK, lw=1.45)

    # Advantage arrow A_t from Baseline to Policy
    a_y = p_y + p_h / 2
    draw_arrow(ax, (v_x - 0.03, a_y), (p_x + p_w + 0.03, a_y), color=ORANGE, lw=1.4, ls="--", mutation_scale=11)
    ax.text((p_x + p_w + v_x) / 2, a_y + 0.18, r"$A_t$", ha="center", va="center",
            fontsize=8.4, fontweight="bold", color=ORANGE, zorder=6)

    # ------------------------------------------------------------------
    # Main forward connectors (left -> center -> right)
    # ------------------------------------------------------------------
    # Environment -> Retina
    draw_arrow(ax, (env_x + env_w + 0.03, card_mid), (c1_x - 0.03, card_mid), color=DARK_LINE, lw=1.7)
    ax.text((env_x + env_w + res_x) / 2, card_mid + 0.16, r"keadaan $s_t$", ha="center", va="bottom",
            fontsize=8.3, fontweight="bold", color=TEXT)

    # Readout -> Welford (clean orthogonal step)
    step_x = (res_x + res_w + rl_x) / 2
    draw_orthogonal_arrow(
        ax,
        [(c3_x + c3_w + 0.02, card_mid), (step_x, card_mid), (step_x, n_y + n_h / 2), (n_x - 0.03, n_y + n_h / 2)],
        color=DARK_LINE,
        lw=1.7,
        r=0.14,
    )
    ax.text(step_x, 2.34, r"fitur $x_t$" + "\n(1.024)", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=TEXT, linespacing=1.20,
            bbox=dict(boxstyle="round,pad=0.14", fc="#ffffff", ec="none"))

    # ------------------------------------------------------------------
    # Bottom feedback loops (zero crossings)
    # ------------------------------------------------------------------
    # 1) Action loop: Policy -> Environment (inner, solid)
    act_y = 1.02
    pol_cx = p_x + p_w / 2
    env_in_x = env_x + env_w * 0.70
    draw_orthogonal_arrow(
        ax,
        [(pol_cx, p_y - 0.02), (pol_cx, act_y), (env_in_x, act_y), (env_in_x, row_y - 0.02)],
        color=DARK_LINE,
        lw=1.7,
        r=0.16,
    )
    ax.text((env_in_x + pol_cx) / 2, act_y, r"aksi legal $a_t$  (Atas, Bawah, Kiri, Kanan)",
            ha="center", va="center", fontsize=8.7, fontweight="bold", color=TEXT,
            bbox=dict(boxstyle="round,pad=0.22", fc="#ffffff", ec="none"), zorder=7)

    # 2) Reward / REINFORCE loop: Environment -> Baseline/REINFORCE (outer, dashed orange)
    rew_y = 0.40
    env_out_x = env_x + env_w * 0.30
    val_cx = v_x + v_w / 2
    draw_orthogonal_arrow(
        ax,
        [(env_out_x, row_y - 0.02), (env_out_x, rew_y), (val_cx, rew_y), (val_cx, v_y - 0.02)],
        color=ORANGE,
        lw=1.6,
        ls="--",
        r=0.16,
    )
    ax.text((env_out_x + val_cx) / 2, rew_y, r"imbalan $r_t$ (+ shaping)  $\rightarrow$  pembaruan REINFORCE",
            ha="center", va="center", fontsize=8.6, fontweight="bold", color=ORANGE,
            bbox=dict(boxstyle="round,pad=0.22", fc="#ffffff", ec="none"), zorder=7)

    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, "fig1_architecture.png")
    svg_path = os.path.join(out_dir, "fig1_architecture.svg")
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.12, facecolor="#ffffff")
    fig.savefig(svg_path, bbox_inches="tight", pad_inches=0.12, facecolor="#ffffff")
    plt.close(fig)
    print(f"wrote {png_path} and {svg_path}")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "docs"
    make_figure(out)
