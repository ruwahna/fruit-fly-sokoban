"""Aggregate the outputs of scripts/reproduce.sh into the paper's tables and figures.

Usage: python scripts/analyze.py [results-root]

Reads  <root>/{connectome,lw64,lw1024}/{training.json,evaluation.json,checkpoint.json,timing.json}
       <root>/random/random_baseline.json, <root>/connectome_stats.json
Writes <root>/summary.json, <root>/paper_check.md, <root>/figures/fig{2,3,4}.png
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "results/paper"
# Split the manuscript's numbers were produced with; the "Naskah" column only applies to this split.
PAPER_TRAIN_LEVELS = ["level01", "level02", "level03", "level06", "level10"]


def load_train_levels():
    """Training split of this run: the levels `fly eval` recorded as trained (reproduce.sh passes the
    config's "level" value), falling back to the copy of the config reproduce.sh saves in <root>."""
    for name in ("connectome", "lw64", "lw1024"):
        path = os.path.join(ROOT, name, "evaluation.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                levels = (json.load(f).get("generalization") or {}).get("trained_levels")
            if levels:
                return list(levels)
    path = os.path.join(ROOT, "config.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            level = json.load(f).get("level", "")
        if level and level != "all":
            return [s.strip() for s in level.split(",") if s.strip()]
    sys.exit(f"analyze.py: cannot determine the training split from {ROOT}")


TRAIN_LEVELS = load_train_levels()
SAME_SPLIT_AS_PAPER = sorted(TRAIN_LEVELS) == sorted(PAPER_TRAIN_LEVELS)
MODELS = [("connectome", "Konektom MaleCNS\n(d = 1.024)"),
          ("lw64", "Lightweight-64\n(d = 64)"),
          ("lw1024", "Lightweight-1024\n(d = 1.024)")]
RANDOM_LABEL = "Baseline acak\n(100 ep/level)"

# Values currently written in the manuscript, for the side-by-side check.
PAPER = {
    "connectome": dict(train_wins=234, unique_states=883, active=873, sr=41.67, seen=80.00, unseen=14.29,
                       gap=65.71, avg_steps_solved=1.80, avg_steps_all=59.67, eval_reward=-80.42,
                       conv_ep=490, final_win=60.00, init_sr=36.00, final_sr=62.00, d_sr=26.00,
                       init_r=-49.51, final_r=19.13, d_r=68.63, train_s=180.22, infer_ms=9610),
    "lw64": dict(train_wins=182, unique_states=877, active=58, sr=25.00, seen=60.00, unseen=0.00, gap=60.00,
                 avg_steps_solved=1.33, avg_steps_all=75.25, eval_reward=-130.50, conv_ep=488, final_win=40.00,
                 init_sr=28.00, final_sr=39.00, d_sr=11.00, d_r=15.41, train_s=3.33, infer_ms=177),
    "lw1024": dict(train_wins=193, unique_states=892, active=943, sr=25.00, seen=60.00, unseen=0.00, gap=60.00,
                   avg_steps_solved=1.67, avg_steps_all=75.92, eval_reward=-131.17, conv_ep=498, final_win=35.00,
                   init_sr=39.00, final_sr=41.00, d_sr=2.00, d_r=-15.43, train_s=34.26, infer_ms=1756),
    "random": dict(sr=23.75, seen=40.00, unseen=12.14, gap=27.86, eval_reward=-137.04, avg_steps_all=94.89),
}
PAPER_LAST20 = {"level01": 80, "level02": 0, "level03": 95, "level06": 45, "level10": 90}

# Reference categorical slots (validated adjacent-order palette), neutral gray for the random baseline.
COLORS = {"connectome": "#257de0", "lw64": "#f47230", "lw1024": "#00b894", "random": "#9a9a9a"}
HATCH = {"connectome": "", "lw64": "//", "lw1024": "\\\\", "random": ".."}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def level_order():
    return TRAIN_LEVELS + [f"level{i:02d}" for i in range(1, 13) if f"level{i:02d}" not in TRAIN_LEVELS]


def model_summary(name):
    d = os.path.join(ROOT, name)
    ev = load(os.path.join(d, "evaluation.json"))
    tr = load(os.path.join(d, "training.json"))
    ck = load(os.path.join(d, "checkpoint.json"))
    timing = load(os.path.join(d, "timing.json")) if os.path.exists(os.path.join(d, "timing.json")) else {}
    norm = ck.get("normalizer") or {}
    te, cv, gen, se = ev["training_effectiveness"], ev["convergence"], ev["generalization"], ev["step_efficiency"]
    since = cv.get("stable_since_episode") or cv["episodes_to_converge"] or cv["total_episodes"]
    last20 = {}
    for lvl in TRAIN_LEVELS:
        eps = [e for e in tr if e.get("level") == lvl][-20:]
        last20[lvl] = 100 * sum(e["success"] for e in eps) / len(eps) if eps else None
    return {
        "train_wins": sum(e["success"] for e in tr), "train_episodes": len(tr),
        "unique_states": norm.get("count"), "active": sum(norm.get("active", [])), "dim": ck.get("dimension"),
        "sr": ev["success_rate"]["rate_pct"], "solved": ev["success_rate"]["solved_levels"],
        "seen": gen["seen_success_rate_pct"], "seen_solved": gen["seen_solved"],
        "unseen": gen["unseen_success_rate_pct"], "unseen_solved": gen["unseen_solved"],
        "gap": gen["generalization_gap_pct"],
        "avg_steps_solved": se["avg_steps_solved"], "min_steps_solved": se["min_steps_solved"],
        "max_steps_solved": se["max_steps_solved"], "avg_steps_all": se["avg_steps_all"],
        "eval_reward": ev["avg_reward"], "conv_ep": cv["episodes_to_converge"], "converged": cv["converged"],
        "stable_since": since, "stable_eps": cv.get("stable_episodes", cv["total_episodes"] - since),
        "min_stable": cv.get("min_stable_episodes"),
        "final_win": cv["final_window_success_pct"],
        "init_sr": te["initial_success_pct"], "final_sr": te["final_success_pct"], "d_sr": te["delta_success_pct"],
        "init_r": te["initial_avg_reward"], "final_r": te["final_avg_reward"], "d_r": te["delta_avg_reward"],
        "phases": te.get("phase_success_rates_pct"),
        "train_s": sum(e["duration_ms"] for e in tr) / 1000, "train_wall_s": timing.get("train_wall_ms", 0) / 1000,
        "infer_ms": ev["total_inference_ms"],
        "last20": last20,
        "levels": {r["level"]: {"success": r["success"], "steps": r["steps"], "reward": r["reward"],
                                "loop": r.get("loop", False), "deadlock": r["deadlock"], "timeout": r["timeout"]}
                   for r in ev["results"]},
    }


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def random_summary():
    rb = load(os.path.join(ROOT, "random", "random_baseline.json"))
    per = {e["level"]: e["random_baseline"] for e in rb}
    sr = {k: 100 * v["success_rate"] for k, v in per.items()}
    seen = [sr[l] for l in TRAIN_LEVELS]
    unseen = [v for k, v in sr.items() if k not in TRAIN_LEVELS]
    return {
        "sr": mean(sr.values()), "seen": mean(seen), "unseen": mean(unseen),
        "gap": None if not seen or not unseen else mean(seen) - mean(unseen),
        "eval_reward": sum(v["avg_reward"] for v in per.values()) / len(per),
        "avg_steps_all": sum(v["avg_steps"] for v in per.values()) / len(per),
        "levels": {k: {"sr": sr[k], "avg_reward": v["avg_reward"], "avg_steps": v["avg_steps"]} for k, v in per.items()},
    }


def fmt(v, nd=2):
    if v is None:
        return "—"
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return f"{v}"
    return f"{v:.{nd}f}"


def write_check(summary):
    keys = [("train_wins", "Episode menang latih (/500)"), ("unique_states", "Keadaan unik (normalizer.count)"),
            ("active", "Fitur aktif"), ("sr", "Keberhasilan total (%)"), ("seen", "Keberhasilan seen (%)"),
            ("unseen", "Keberhasilan unseen (%)"), ("gap", "Generalization gap (poin)"),
            ("avg_steps_solved", "Langkah rata-rata (level selesai)"), ("avg_steps_all", "Langkah rata-rata (semua)"),
            ("eval_reward", "Imbalan evaluasi rata-rata"), ("converged", "Konvergen?"),
            ("conv_ep", "Episode konvergensi (0 = belum)"), ("stable_since", "Stabil sejak episode"),
            ("stable_eps", "Panjang ekor stabil (ep)"), ("min_stable", "Minimal ekor stabil (ep)"),
            ("final_win", "SR jendela akhir (%)"), ("init_sr", "SR ep 1–100 (%)"), ("final_sr", "SR ep 401–500 (%)"),
            ("d_sr", "ΔSR (poin)"), ("init_r", "Imbalan ep 1–100"), ("final_r", "Imbalan ep 401–500"),
            ("d_r", "Δ imbalan latih"), ("train_s", "Waktu latih Σduration (dtk)"),
            ("train_wall_s", "Waktu latih wall-clock (dtk)"), ("infer_ms", "Inferensi evaluasi (ms)")]
    lines = [f"# Perbandingan hasil run dengan naskah ({ROOT})", "",
             f"Split latih run ini: {', '.join(TRAIN_LEVELS)}.", ""]
    if SAME_SPLIT_AS_PAPER:
        lines += ["Tanda ⚠ = berbeda dari angka di naskah (toleransi 0,01; waktu tidak ditandai).", ""]
    else:
        lines += [f"Split ini berbeda dari split naskah ({', '.join(PAPER_TRAIN_LEVELS)}), jadi kolom Naskah "
                  "hanya sebagai referensi dan tidak diberi tanda ✓/⚠.", ""]
    for name in ["connectome", "lw64", "lw1024", "random"]:
        s, p = summary[name], PAPER[name]
        lines += [f"## {name}", "", "| Metrik | Run | Naskah | |", "|---|---|---|---|"]
        for k, label in keys:
            if k not in s:
                continue
            run_v, pap_v = s[k], p.get(k)
            flag = ""
            if SAME_SPLIT_AS_PAPER and pap_v is not None and isinstance(run_v, (int, float)) and not isinstance(run_v, bool) and k not in ("train_s", "train_wall_s", "infer_ms"):
                flag = "⚠" if abs(run_v - pap_v) > 0.01 else "✓"
            lines.append(f"| {label} | {fmt(run_v)} | {fmt(pap_v)} | {flag} |")
        lines.append("")
    lines += ["## Win rate 20 episode terakhir per level latih (Konektom)", "", "| Level | Run | Naskah |", "|---|---|---|"]
    for lvl in TRAIN_LEVELS:
        lines.append(f"| {lvl} | {fmt(summary['connectome']['last20'][lvl], 0)}% | {fmt(PAPER_LAST20.get(lvl), 0)}% |")
    lines += ["", "## Tabel IV (langkah / R)", "",
              "| Level | Status | Konektom | LW-64 | LW-1024 | Acak SR (%) |", "|---|---|---|---|---|---|"]
    for lvl in level_order():
        cells = []
        for m, _ in MODELS:
            r = summary[m]["levels"][lvl]
            cells.append(f"{r['steps']} / {r['reward']:+.0f}")
        status = "Seen" if lvl in TRAIN_LEVELS else "Unseen"
        lines.append(f"| {lvl} | {status} | " + " | ".join(cells) + f" | {summary['random']['levels'][lvl]['sr']:.1f} |")
    r4 = summary["random"]["levels"]["level04"]
    lines += ["", f"Acak level04: {r4['avg_steps']:.2f} langkah rata-rata, imbalan {r4['avg_reward']:.2f} "
              "(naskah: 88,73 / −144,55)", ""]
    with open(os.path.join(ROOT, "paper_check.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def id_num(s):
    """Swap English separators for Indonesian ones: 1,234.5 -> 1.234,5."""
    return s.replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "\u2212")


def style(ax, ylabel):
    ax.set_ylabel(ylabel, color=TEXT2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#bdbdbd")
    ax.tick_params(colors=TEXT2, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def bar_labels(ax, bars, fmt_s="{:.1f}"):
    for b in bars:
        h = b.get_height()
        va = "bottom" if h >= 0 else "top"
        ax.annotate(id_num(fmt_s.format(h)), (b.get_x() + b.get_width() / 2, h),
                    xytext=(0, 3 if h >= 0 else -3), textcoords="offset points",
                    ha="center", va=va, fontsize=7.5, color=TEXT)


def bars(ax, x, h, w, key, label=None):
    return ax.bar(x, h, w, color=COLORS[key], hatch=HATCH[key], edgecolor="white", linewidth=1.5, label=label)


def figures(summary):
    out = os.path.join(ROOT, "figures")
    os.makedirs(out, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "hatch.color": "#ffffff",
                         "hatch.linewidth": 1.0, "axes.titlesize": 10, "axes.titleweight": "bold"})
    names = [m for m, _ in MODELS]
    labels = [l for _, l in MODELS]

    # Figure 2: training dynamics.
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8))
    w = 0.36
    xs = range(len(names))
    for i, m in enumerate(names):
        s = summary[m]
        b1 = a.bar(i - w / 2, s["init_sr"], w, color=COLORS[m], alpha=0.45, edgecolor="white", linewidth=1.5)
        b2 = a.bar(i + w / 2, s["final_sr"], w, color=COLORS[m], hatch=HATCH[m], edgecolor="white", linewidth=1.5)
        bar_labels(a, list(b1) + list(b2))
    a.set_xticks(list(xs), labels)
    a.set_ylim(0, 100)
    style(a, "Tingkat keberhasilan latih (%)")
    a.set_title("(a) Episode 1–100 (pudar) vs 401–500 (pekat)", loc="left")
    bb = [bars(b, i, summary[m]["d_r"], 0.55, m)[0] for i, m in enumerate(names)]
    bar_labels(b, bb, "{:+.2f}")
    b.axhline(0, color="#8a8a8a", linewidth=0.8)
    b.set_xticks(list(xs), labels)
    style(b, "Δ imbalan latih rata-rata")
    b.set_title("(b) Perubahan imbalan latih", loc="left")
    lo, hi = b.get_ylim()
    b.set_ylim(lo - 0.12 * (hi - lo), hi + 0.12 * (hi - lo))
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig2_training.png"), dpi=300)
    plt.close(fig)

    # Figure 3: evaluation comparison incl. random baseline.
    keys = names + ["random"]
    labs = labels + [RANDOM_LABEL]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1.7, 1]})
    groups = [("sr", "Semua (12)"), ("seen", "Seen (5)"), ("unseen", "Unseen (7)")]
    w = 0.2
    for j, k in enumerate(keys):
        hs = [summary[k][g] for g, _ in groups]
        bl = bars(a, [gi + (j - 1.5) * w for gi in range(len(groups))], hs, w, k, labs[j].replace("\n", " "))
        bar_labels(a, bl)
    a.set_xticks(range(len(groups)), [g for _, g in groups])
    a.set_ylim(0, 100)
    style(a, "Tingkat keberhasilan evaluasi (%)")
    a.set_title("(a) Keberhasilan per kelompok level", loc="left")
    a.legend(frameon=False, fontsize=7.5, loc="upper right")
    bl = [bars(b, i, summary[k]["eval_reward"], 0.6, k)[0] for i, k in enumerate(keys)]
    bar_labels(b, bl, "{:.2f}")
    b.axhline(0, color="#8a8a8a", linewidth=0.8)
    b.set_xticks(range(len(keys)), ["Konektom", "LW-64", "LW-1024", "Acak"])
    style(b, "Imbalan evaluasi rata-rata")
    b.set_title("(b) Imbalan evaluasi", loc="left")
    lo, _ = b.get_ylim()
    b.set_ylim(lo * 1.12, 0)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig3_evaluation.png"), dpi=300)
    plt.close(fig)

    # Figure 4: per-level rewards and connectome region distribution.
    order = level_order()
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [2.1, 1]})
    w = 0.26
    for j, m in enumerate(names):
        hs = [summary[m]["levels"][l]["reward"] for l in order]
        bars(a, [i + (j - 1) * w for i in range(len(order))], hs, w, m, labels[j].replace("\n", " "))
    a.axhline(0, color="#8a8a8a", linewidth=0.8)
    a.axvline(len(TRAIN_LEVELS) - 0.5, color="#bdbdbd", linewidth=1, linestyle="--")
    a.text(len(TRAIN_LEVELS) / 2 - 0.5, 125, "Seen (latih)", ha="center", color=TEXT2, fontsize=8)
    a.text(len(TRAIN_LEVELS) + (len(order) - len(TRAIN_LEVELS)) / 2 - 0.5, 125, "Unseen (baru)",
           ha="center", color=TEXT2, fontsize=8)
    a.set_ylim(-230, 140)
    a.set_xticks(range(len(order)), [l.replace("level", "L") for l in order])
    style(a, "Imbalan evaluasi murni")
    a.set_title("(a) Imbalan evaluasi per level", loc="left")
    a.legend(frameon=False, fontsize=7.5, loc="upper right", ncol=1, bbox_to_anchor=(1.0, 0.86))
    cs = load(os.path.join(ROOT, "connectome_stats.json"))
    rname = {"optic_lobe": "Lobus optik", "central_brain": "Otak pusat", "ventral_nerve_cord": "Korda saraf ventral",
             "neck_descending_ascending": "Leher / descending", "other": "Lainnya"}
    regs = cs["regions"][::-1]
    hb = b.barh([rname[r["region"]] for r in regs], [r["percent"] for r in regs], color=COLORS["connectome"],
                edgecolor="white", linewidth=1.5, height=0.6)
    for bar_, r in zip(hb, regs):
        b.annotate(id_num(f"{r['percent']:.2f}% ({r['neurons']:,})"),
                   (bar_.get_width(), bar_.get_y() + bar_.get_height() / 2), xytext=(4, 0),
                   textcoords="offset points", va="center", fontsize=7.5, color=TEXT)
    b.set_xlim(0, 85)
    b.spines[["top", "right"]].set_visible(False)
    b.spines[["left", "bottom"]].set_color("#bdbdbd")
    b.tick_params(colors=TEXT2, length=0)
    b.set_xlabel(id_num(f"Proporsi dari {cs['neurons']:,} neuron (%)"), color=TEXT2)
    b.set_title("(b) Distribusi wilayah anatomi", loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig4_levels_regions.png"), dpi=300)
    plt.close(fig)


def learning_curves(summary, window=20):
    """Rolling training success rate per model, with the evaluator's ±5-point band around the final window."""
    out = os.path.join(ROOT, "figures")
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, (m, label) in zip(axes, MODELS):
        tr = load(os.path.join(ROOT, m, "training.json"))
        s = [1 if e["success"] else 0 for e in tr]
        xs = list(range(window, len(s) + 1))
        ys = [100 * sum(s[i - window:i]) / window for i in xs]
        final = ys[-1]
        ax.axhspan(final - 5, final + 5, color=COLORS[m], alpha=0.12, linewidth=0)
        ax.plot(xs, ys, color=COLORS[m], linewidth=1.6)
        since, tail = summary[m]["stable_since"], summary[m]["stable_eps"]
        ax.axvline(since, color="#8a8a8a", linewidth=0.9, linestyle="--")
        verdict = "konvergen" if summary[m]["converged"] else "belum konvergen"
        ax.annotate(f"{verdict}:\nstabil ±5 poin hanya\n{tail} ep terakhir (window {window})",
                    (since, 97), xytext=(-6, 0), textcoords="offset points",
                    ha="right", va="top", fontsize=7.5, color=TEXT2)
        ax.set_title(label.replace("\n", " "), loc="left")
        ax.set_xlim(0, len(s))
        ax.set_ylim(0, 100)
        ax.set_xlabel("Episode", color=TEXT2)
        style(ax, f"SR latih bergulir {window} ep (%)" if ax is axes[0] else "")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_learning_curve.png"), dpi=300)
    plt.close(fig)


def main():
    summary = {m: model_summary(m) for m, _ in MODELS}
    summary["random"] = random_summary()
    with open(os.path.join(ROOT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    write_check(summary)
    figures(summary)
    learning_curves(summary)
    print(f"wrote {ROOT}/summary.json, {ROOT}/paper_check.md, {ROOT}/figures/")


if __name__ == "__main__":
    main()
