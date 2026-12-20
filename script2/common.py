"""Shared loading, statistics and matplotlib style for the script2 figure scripts.

Every figure script takes the root folder of one experiment (written by script2/run_experiment.sh):

    <root>/config.json  levels.json  connectome_stats.json  experiment.json
    <root>/<model>/seed<k>/{training.json,evaluation.json,checkpoint.json,timing.json}
    <root>/random/seed<k>.json
    <root>/sweep/sweep.csv

and writes into <root>/figures/ (or --out). A figure whose inputs are missing is skipped with a note.

Older single-seed folders from scripts/reproduce.sh are read as well: <root>/<model>/{...} counts as one
run and <root>/random/random_baseline.json as the random baseline. When levels.json is missing it is
created with `fly levels`; greedy actions for Gambar 8 are taken from <run>/replay/evaluation.json when
the original evaluation.json has none (see script2/replay_actions.sh).
"""
import argparse
import csv
import glob
import json
import math
import os
import statistics
import subprocess
from collections import Counter, defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

MODELS = [("connectome", "Konektom"), ("lw64", "LW-64"), ("lw1024", "LW-1024")]
MODEL_LABEL = dict(MODELS, random="Acak")
# Conventional journal look: matplotlib's standard "tab10" colors per model, black outlines, and a hatch per
# model so the figures stay readable when printed in black and white; gray = random policy.
COLORS = {"connectome": "#1f77b4", "lw64": "#ff7f0e", "lw1024": "#2ca02c", "random": "#7f7f7f"}
HATCH = {"connectome": "", "lw64": "//", "lw1024": "\\\\", "random": ".."}
MARKER = {"connectome": "o", "lw64": "s", "lw1024": "^", "random": "D"}
# Categorical order when the entities are experiments instead of models (tab10).
CATEGORICAL = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#17becf"]
# Episode outcome, always shown with its letter code as well.
OUTCOMES = [("B", "Berhasil", "#2ca02c"), ("D", "Deadlock", "#d62728"),
            ("L", "Loop", "#9467bd"), ("T", "Timeout", "#c7c7c7")]
OUTCOME_COLOR = {c: col for c, _, col in OUTCOMES}
OUTCOME_TEXT = {"B": "#ffffff", "D": "#ffffff", "L": "#ffffff", "T": "#000000"}
SEQ_BLUE = ["#deebf7", "#c6dbef", "#9ecae1", "#6baed6", "#3182bd", "#08519c"]  # ColorBrewer Blues
TEXT, TEXT2, GRID, SURFACE, EDGE = "#000000", "#000000", "#d9d9d9", "#ffffff", "#000000"
SWEEP_PARAMS = [("learning_rate", "(a) Learning rate α"),
                ("gamma", "(b) Discount factor γ"),
                ("entropy_coef", "(c) Koefisien entropi β"),
                ("temp_start", "(d) Temperatur awal τ₀")]
WINDOW = 20
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ----------------------------------------------------------------------------- small helpers

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def maybe(path):
    return load(path) if os.path.exists(path) else None


def num(v, nd=2):
    """Indonesian number format: 1.234,56."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "–"
    s = f"{v:,.{nd}f}"
    return s.replace(",", "\0").replace(".", ",").replace("\0", ".")


def short(v):
    """Compact parameter value: 0,001 / 0,9 / 2."""
    return num(v, 4).rstrip("0").rstrip(",")


def stat(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if not xs:
        return {"mean": None, "sd": None, "n": 0}
    return {"mean": sum(xs) / len(xs), "sd": statistics.stdev(xs) if len(xs) > 1 else None, "n": len(xs)}


def pm(s, nd=2):
    if s is None or s["mean"] is None:
        return "–"
    return num(s["mean"], nd) if s["sd"] is None else f"{num(s['mean'], nd)} ± {num(s['sd'], nd)}"


def yerr(stats):
    """Error bar values, or None when there is no spread to show (a single seed)."""
    sd = [s["sd"] or 0 for s in stats]
    return sd if any(sd) else None


def axis_fmt(nd=0):
    return FuncFormatter(lambda x, _: num(x, nd))


def style(ax, ylabel="", grid_y=True):
    """Boxed axes with inward ticks on all four sides and an optional light dashed grid."""
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color(EDGE)
        sp.set_linewidth(0.8)
    ax.tick_params(direction="in", top=True, right=True, length=3, width=0.8, colors=TEXT, labelsize=8)
    if grid_y:
        ax.grid(axis="y", color=GRID, linewidth=0.5, linestyle="--")
        ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, color=TEXT, fontsize=9)


def title(ax, text, **kw):
    """Panel label, e.g. "(a) ...", centred above the axes as in most journals."""
    ax.set_title(text, loc="center", fontsize=9, color=TEXT, **kw)


def legend(ax_or_fig, *args, **kw):
    """Framed legend in the usual journal style."""
    kw.setdefault("frameon", True)
    kw.setdefault("fontsize", 7.5)
    leg = ax_or_fig.legend(*args, fancybox=False, edgecolor=EDGE, framealpha=1, **kw)
    leg.get_frame().set_linewidth(0.6)
    return leg


def lighten(color, amount=0.55):
    """Blend a color with white (for the hatched 'unseen' bars)."""
    from matplotlib.colors import to_rgb
    r, g, b = to_rgb(color)
    return (r + (1 - r) * amount, g + (1 - g) * amount, b + (1 - b) * amount)


def outcome(r):
    if r["success"]:
        return "B"
    if r.get("deadlock"):
        return "D"
    if r.get("loop"):
        return "L"
    return "T"


def rolling(xs, w=WINDOW):
    out, acc = [], 0.0
    for i, x in enumerate(xs):
        acc += x
        if i >= w:
            acc -= xs[i - w]
        if i >= w - 1:
            out.append(acc / w)
    return out


def mean_band(series):
    """Pointwise mean and SD of equally indexed series (truncated to the shortest)."""
    n = min((len(s) for s in series), default=0)
    mean = [sum(s[i] for s in series) / len(series) for i in range(n)]
    sd = [statistics.stdev([s[i] for s in series]) if len(series) > 1 else 0.0 for i in range(n)]
    return mean, sd


def category(lvl):
    if lvl["boxes"] <= 1:
        return "Mudah"
    if lvl["boxes"] >= 3 or lvl["optimal_steps"] > 6:
        return "Sulit"
    return "Sedang"


def setup_style():
    """Serif (Times-like) text and STIX math, black axes and inward ticks: the usual journal figure style."""
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "Nimbus Roman", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix", "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
        "axes.edgecolor": EDGE, "axes.linewidth": 0.8, "text.color": TEXT, "axes.labelcolor": TEXT,
        "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
        "legend.frameon": True, "legend.fancybox": False, "legend.edgecolor": EDGE,
        "hatch.color": EDGE, "hatch.linewidth": 0.6, "lines.linewidth": 1.3,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "pdf.fonttype": 42})


# ----------------------------------------------------------------------------- experiment

class Experiment:
    """Everything one experiment folder holds, summarized per model and seed."""

    def __init__(self, root, out=None, formats=("png", "pdf"), dpi=300):
        self.root = root
        self.out = out or os.path.join(root, "figures")
        self.formats = formats
        self.dpi = dpi
        self.notes = []
        self.name = os.path.basename(os.path.normpath(root))
        self.meta = maybe(os.path.join(root, "experiment.json")) or {}
        self.cfg = maybe(os.path.join(root, "config.json")) or {}
        self.levels = {l["name"]: l for l in self._levels()}
        self.cs = maybe(os.path.join(root, "connectome_stats.json"))
        self.train_levels = self._train_split()
        self.runs = {m: [self._run_summary(d) for d in self._seed_dirs(m)] for m, _ in MODELS}
        self.models = [m for m, _ in MODELS if self.runs[m]]
        self.random = self._random_runs()
        self.sweep = self._load_sweep()
        self.has_raw = all(r["has_raw"] for m in self.models for r in self.runs[m])
        self.seed_count = max((len(self.runs[m]) for m in self.models), default=0)
        setup_style()

    # -- output
    def note(self, msg):
        self.notes.append(msg)
        print("note:", msg)

    def save(self, fig, name):
        os.makedirs(self.out, exist_ok=True)
        for ext in self.formats:
            path = os.path.join(self.out, f"{name}.{ext}")
            fig.savefig(path, dpi=self.dpi)
        plt.close(fig)
        print("wrote", os.path.join(self.out, f"{name}.{self.formats[0]}"))

    # -- loading
    def _levels(self):
        path = os.path.join(self.root, "levels.json")
        if not os.path.exists(path):
            print(f"note: {path} missing, creating it with `go run ./cmd/fly levels`")
            out = subprocess.run(["go", "run", "./cmd/fly", "levels", "-levels", "all"], cwd=REPO,
                                 capture_output=True, text=True, check=True).stdout
            with open(path, "w", encoding="utf-8") as f:
                f.write(out)
        return load(path)

    def _train_split(self):
        for m, _ in MODELS:
            for d in [os.path.join(self.root, m)] + sorted(glob.glob(os.path.join(self.root, m, "seed*"))):
                ev = maybe(os.path.join(d, "evaluation.json"))
                levels = ((ev or {}).get("generalization") or {}).get("trained_levels")
                if levels:
                    return list(levels)
        level = self.cfg.get("level", "")
        return [s.strip() for s in level.split(",") if s.strip() and s.strip() != "all"]

    def _seed_dirs(self, model):
        dirs = [d for d in glob.glob(os.path.join(self.root, model, "seed*"))
                if os.path.exists(os.path.join(d, "evaluation.json"))]
        dirs = sorted(dirs, key=lambda d: int(os.path.basename(d)[4:] or 0))
        single = os.path.join(self.root, model)
        if os.path.exists(os.path.join(single, "evaluation.json")):
            dirs.insert(0, single)  # single-seed layout of scripts/reproduce.sh
        return dirs

    def _run_summary(self, d):
        ev = load(os.path.join(d, "evaluation.json"))
        tr = maybe(os.path.join(d, "training.json")) or []
        ck = maybe(os.path.join(d, "checkpoint.json")) or {}
        timing = maybe(os.path.join(d, "timing.json")) or {}
        replay = maybe(os.path.join(d, "replay", "evaluation.json")) or {}
        replay_actions = {r["level"]: r.get("actions") for r in replay.get("results", [])}
        gen, se, cv, te = ev["generalization"], ev["step_efficiency"], ev["convergence"], ev["training_effectiveness"]
        per_level, ratios, total_steps = {}, [], 0
        for r in ev["results"]:
            opt = (self.levels.get(r["level"]) or {}).get("optimal_steps", -1)
            ratio = r["steps"] / opt if r["success"] and opt and opt > 0 else None
            if ratio is not None:
                ratios.append(ratio)
            total_steps += r["steps"]
            per_level[r["level"]] = {"code": outcome(r), "steps": r["steps"], "reward": r["reward"],
                                     "ratio": ratio, "actions": r.get("actions") or replay_actions.get(r["level"])}
        raw = [e.get("raw_reward", e["reward"]) for e in tr]
        seg = max(1, len(raw) // 5)
        norm = ck.get("normalizer") or {}
        return {
            "dir": d,
            "sr": ev["success_rate"]["rate_pct"], "solved": ev["success_rate"]["solved_levels"],
            "seen": gen.get("seen_success_rate_pct"), "unseen": gen.get("unseen_success_rate_pct"),
            "gap": gen.get("generalization_gap_pct"),
            "avg_steps_solved": se["avg_steps_solved"] if se["solved_levels"] else None,
            "avg_steps_all": se["avg_steps_all"], "ratio": stat(ratios)["mean"], "ratios": ratios,
            "conv_ep": cv.get("episodes_to_converge") if cv.get("available") else None,
            "converged": cv.get("converged"),
            "init_sr": te.get("initial_success_pct"), "final_sr": te.get("final_success_pct"),
            "d_sr": te.get("delta_success_pct"), "phases": te.get("phase_success_rates_pct") or [],
            "d_raw": (sum(raw[-seg:]) / seg - sum(raw[:seg]) / seg) if raw else None,
            "has_raw": bool(tr) and "raw_reward" in tr[0],
            "train_s": timing.get("train_wall_ms", sum(e.get("duration_ms", 0) for e in tr)) / 1000 if tr else None,
            "infer_ms_step": ev["total_inference_ms"] / total_steps if total_steps else None,
            "dim": ck.get("dimension"), "active": sum(norm.get("active", [])) if norm else None,
            "norm_mean": norm.get("mean"), "norm_active": norm.get("active"),
            "training": tr, "levels": per_level, "eval_reward": ev.get("avg_reward"),
        }

    def _random_runs(self):
        files = sorted(glob.glob(os.path.join(self.root, "random", "seed*.json")))
        if not files and os.path.exists(os.path.join(self.root, "random", "random_baseline.json")):
            files = [os.path.join(self.root, "random", "random_baseline.json")]
        runs = []
        for f in files:
            data = load(f)
            data = data if isinstance(data, list) else [data]
            sr = {e["level"]: 100 * e["random_baseline"]["success_rate"] for e in data}
            seen = [v for k, v in sr.items() if k in self.train_levels]
            unseen = [v for k, v in sr.items() if k not in self.train_levels]
            runs.append({
                "sr": stat(sr.values())["mean"], "seen": stat(seen)["mean"], "unseen": stat(unseen)["mean"],
                "gap": (stat(seen)["mean"] - stat(unseen)["mean"]) if seen and unseen else None,
                "avg_steps_all": stat(e["random_baseline"]["avg_steps"] for e in data)["mean"],
                "eval_reward": stat(e["random_baseline"]["avg_reward"] for e in data)["mean"],
                "levels": sr,
            })
        return runs

    def _load_sweep(self):
        path = os.path.join(self.root, "sweep", "sweep.csv")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for k, v in r.items():
                if k not in ("param", "run_dir", "converged"):
                    r[k] = float(v)
            r["converged"] = r["converged"] == "true"
        return rows

    # -- derived views
    def level_order(self):
        """Seen then unseen levels, each from easy to hard."""
        key = lambda l: (["Mudah", "Sedang", "Sulit"].index(category(self.levels[l])), l)  # noqa: E731
        seen = sorted((l for l in self.levels if l in self.train_levels), key=key)
        unseen = sorted((l for l in self.levels if l not in self.train_levels), key=key)
        return seen, unseen

    def sweep_groups(self):
        groups = defaultdict(list)
        for r in self.sweep:
            groups[(r["param"], r["value"])].append(r)
        return groups

    def seeds_text(self):
        n = self.seed_count
        return f"{n} seed" if n != 1 else f"1 seed (seed {self.cfg.get('seed', 1)})"

    def majority(self, model, level):
        """(code, successes, total) over seeds for one level."""
        entries = [r["levels"][level] for r in self.runs[model] if level in r["levels"]]
        if not entries:
            return None
        k = sum(e["code"] == "B" for e in entries)
        fails = Counter(e["code"] for e in entries if e["code"] != "B")
        code = "B" if k * 2 >= len(entries) else fails.most_common(1)[0][0]
        return code, k, len(entries)


def cli(doc, extra=None):
    """Parse the common arguments (root, --out, --formats, --dpi) and load the experiment."""
    ap = argparse.ArgumentParser(description=(doc or "").strip().split("\n")[0])
    ap.add_argument("root", help="folder of one experiment, e.g. results/percobaan_a")
    ap.add_argument("--out", help="output folder (default: <root>/figures)")
    ap.add_argument("--formats", default="png,pdf", help="comma-separated file formats (default: png,pdf)")
    ap.add_argument("--dpi", type=int, default=300)
    if extra:
        extra(ap)
    args = ap.parse_args()
    exp = Experiment(args.root, args.out, tuple(f.strip() for f in args.formats.split(",") if f.strip()), args.dpi)
    return exp, args
