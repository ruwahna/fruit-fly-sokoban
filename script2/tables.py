"""Tabel I–VI artikel (Markdown, format angka Indonesia) dan summary.json untuk satu percobaan.

Usage: python script2/tables.py <root>
Writes <out>/tables.md and <out>/summary.json (default out: <root>/figures).
"""
import json
import math
import os
import statistics
from collections import Counter, defaultdict

from common import MODEL_LABEL, SWEEP_PARAMS, category, cli, num, pm, short, stat


def md_table(header, rows, align=None):
    align = align or [":-:"] * len(header)
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join(align) + " |"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def table_i(exp):
    rows = []
    for name in sorted(exp.levels):
        l = exp.levels[name]
        rows.append([name, f"{l['width']} × {l['height']}", l["playable_cells"], l["boxes"],
                     l["optimal_steps"] if l["solved"] else "–", category(l),
                     "S" if name in exp.train_levels else "U"])
    return ("**Tabel I.** Spesifikasi level Sokoban. Langkah optimal = jumlah langkah minimum (BFS). "
            "S = *seen* (dilatih), U = *unseen* (hanya evaluasi).\n\n" +
            md_table(["Level", "Ukuran (W × H)", "Sel non-dinding", "Jumlah kotak", "Langkah optimal (BFS)",
                      "Kategori kesulitan", "Split"], rows))


def table_ii(exp):
    cfg = exp.cfg
    vals = defaultdict(list)
    for r in exp.sweep:
        if r["value"] not in vals[r["param"]]:
            vals[r["param"]].append(r["value"])
    var = {k: " · ".join(short(v) for v in sorted(vs)) for k, vs in vals.items()}
    g = lambda k: short(cfg[k]) if cfg.get(k) is not None else "–"  # noqa: E731
    seeds = exp.meta.get("seeds") or str(cfg.get("seed", "–"))
    rows = [
        ["**Pelatihan**", "Jumlah episode", "$N_{ep}$", cfg.get("episodes", "–"), "–"],
        ["", "Episode per *batch*", "$B$", cfg.get("batch_episodes", "–"), "–"],
        ["", "Langkah maksimum per episode", "$T_{max}$", cfg.get("max_steps", "–"), "–"],
        ["", "Batas kunjungan *state*", "–", cfg.get("max_state_visits", "–"), "–"],
        ["", "Skala *reward shaping*", "$c$", g("shaping_scale"), "–"],
        ["", "Seed", "–", seeds, "–"],
        ["**Parameter RL (diuji)**", "*Learning rate*", "$\\alpha$", g("learning_rate"), var.get("learning_rate", "–")],
        ["", "*Discount factor*", "$\\gamma$", g("gamma"), var.get("gamma", "–")],
        ["", "Koefisien entropi", "$\\beta$", g("entropy_coef"), var.get("entropy_coef", "–")],
        ["", "Temperatur awal → akhir", "$\\tau_0 \\to \\tau_1$", f"{g('temp_start')} → {g('temp_end')}",
         ("$\\tau_0$ ∈ {" + var["temp_start"] + "}") if "temp_start" in var else "–"],
        ["**Jaringan neuron**", "Mode jaringan", "–", cfg.get("network_mode", "–"), "lw64 · lw1024 (pembanding)"],
        ["", "*Tick* LIF per keputusan", "$T$", cfg.get("connectome_ticks", "–"), "–"],
        ["", "Arus stimulus", "–", g("stimulus_current"), "–"],
        ["", "Ambang neuron", "$\\theta$", g("neuron_threshold"), "–"],
        ["", "Penguatan sinaptik", "$g$", g("synaptic_gain"), "–"],
        ["", "Sinapsis minimum per koneksi", "–", cfg.get("min_synapses", "–"), "–"],
    ]
    if not cfg:
        exp.note("config.json missing: Tabel II has no base values")
    return ("**Tabel II.** Konfigurasi dasar dan rentang variasi parameter RL (*one-factor-at-a-time*).\n\n" +
            md_table(["Kelompok", "Parameter", "Simbol", "Nilai dasar", "Variasi"], rows,
                     [":---", ":---", ":-:", ":-:", ":---"]))


def table_iii(exp):
    cs = exp.cs
    if not cs:
        exp.note("connectome_stats.json missing: Tabel III skipped")
        return ""
    runs = exp.runs["connectome"]
    sp = cs.get("interleaved_splits") or [[None, None], [None, None]]
    rc = cs.get("readout_class_counts") or {}
    active = stat(r["active"] for r in runs)
    act_pct = stat(100 * r["active"] / r["dim"] for r in runs if r["active"] is not None and r["dim"])
    mean_rate = stat(sum(r["norm_mean"]) / len(r["norm_mean"]) for r in runs if r["norm_mean"])
    rows = [
        ["**Struktur graf**", "Jumlah neuron", num(cs["neurons"], 0)],
        ["", "Jumlah koneksi sinaptik", num(cs["connections"], 0)],
        ["", "Rata-rata *out-degree*", num(cs["avg_out_degree"], 2)],
        ["", "Proporsi *optic lobe* / *central brain* / VNC / *neck* / lainnya",
         " / ".join(num(r["percent"], 2) + "%" for r in cs["regions"])],
        ["**Sensor (input)**", "Neuron fotoreseptor R1–R6 (*wall* / *target*)", f"{num(sp[0][0], 0)} / {num(sp[0][1], 0)}"],
        ["", "Neuron fotoreseptor R8 (*box* / *player*)", f"{num(sp[1][0], 0)} / {num(sp[1][1], 0)}"],
        ["**Readout (output)**", "Neuron *descending* + VNC motor",
         " + ".join(num(v, 0) for v in rc.values()) + f" = {num(cs.get('readout_neurons'), 0)}"],
        ["", "Neuron *readout* aktif (varians > 0) selama pelatihan",
         f"{pm(active, 0)} ({pm(act_pct, 1)}%)" if active["n"] else "–"],
        ["", "Rata-rata nilai fitur *readout* (laju *spike*)", pm(mean_rate, 4)],
    ]
    return (f"**Tabel III.** Statistik graf konektom MaleCNS v1.0 (beku) dan aktivitas *readout* selama "
            f"pelatihan; {exp.seeds_text()}.\n\n" + md_table(["Aspek", "Besaran", "Nilai"], rows, [":---", ":---", ":-:"]))


TABLE_IV = [
    ("1. Tingkat keberhasilan ↑", "SR seluruh level (%)", "sr", 2, "sr"),
    ("2. Efisiensi langkah ↓", "Rata-rata langkah (level berhasil)", "avg_steps_solved", 2, None),
    ("", "Rasio langkah / optimal", "ratio", 2, None),
    ("", "Rata-rata langkah (semua level)", "avg_steps_all", 2, "avg_steps_all"),
    ("3. Konvergensi ↓", "Episode hingga stabil (±5%)", "conv_ep", 0, None),
    ("4. Efektivitas pelatihan ↑", "SR 20% awal → 20% akhir (%)", None, 2, None),
    ("", "ΔSR (poin %)", "d_sr", 2, None),
    ("", "Δ rata-rata *reward* latih", "d_raw", 2, None),
    ("5. Generalisasi", "SR *seen* (%) ↑", "seen", 2, "seen"),
    ("", "SR *unseen* (%) ↑", "unseen", 2, "unseen"),
    ("", "*Generalization gap* (poin %) ↓", "gap", 2, "gap"),
    ("Biaya komputasi", "Waktu latih total (s) ↓", "train_s", 1, None),
    ("", "Waktu inferensi per langkah (ms) ↓", "infer_ms_step", 3, None),
    ("", "Dimensi fitur $d$", "dim", 0, None),
]


def table_iv(exp):
    def cell(m, k, nd):
        if k is None:
            return (f"{pm(stat(r['init_sr'] for r in exp.runs[m]), nd)} → "
                    f"{pm(stat(r['final_sr'] for r in exp.runs[m]), nd)}")
        s = stat(r[k] for r in exp.runs[m])
        return num(s["mean"], 0) if k == "dim" else pm(s, nd)
    rows = []
    for group, metric, k, nd, rk in TABLE_IV:
        if k == "d_raw" and not exp.has_raw:
            metric = "Δ rata-rata *reward* latih (dengan *shaping*)"
        row = [group, metric] + [cell(m, k, nd) for m in exp.models]
        row.append(pm(stat(r[rk] for r in exp.random), nd) if rk and exp.random else "–")
        rows.append(row)
    return (f"**Tabel IV.** Ringkasan lima indikator (mode *greedy*), {exp.seeds_text()}"
            + ("; nilai rerata ± SD" if exp.seed_count > 1 else "")
            + ". Kebijakan acak tidak dilatih (100 episode acak per level).\n\n" +
            md_table(["Indikator", "Metrik"] + [MODEL_LABEL[m] for m in exp.models] + ["Acak"], rows,
                     [":---", ":---"] + [":-:"] * (len(exp.models) + 1)))


def level_cell(exp, m, lvl):
    entries = [r["levels"][lvl] for r in exp.runs[m] if lvl in r["levels"]]
    if not entries:
        return "–"
    k = sum(e["code"] == "B" for e in entries)
    if len(entries) == 1:
        e = entries[0]
        return f"{e['code']} ({e['steps']})"
    cell = f"{k}/{len(entries)}"
    if k:
        cell += f" ({num(statistics.median(e['steps'] for e in entries if e['code'] == 'B'), 0)})"
    fails = Counter(e["code"] for e in entries if e["code"] != "B")
    if fails:
        cell += " " + fails.most_common(1)[0][0]
    return cell


def table_v(exp):
    seen, unseen = exp.level_order()
    rows = []
    for split, group in (("*Seen*", seen), ("*Unseen*", unseen)):
        for i, lvl in enumerate(group):
            row = [split if i == 0 else "", lvl, exp.levels[lvl]["boxes"], exp.levels[lvl]["optimal_steps"]]
            row += [level_cell(exp, m, lvl) for m in exp.models]
            row.append(num(stat(r["levels"].get(lvl) for r in exp.random)["mean"], 0) if exp.random else "–")
            rows.append(row)
    total = ["**Total berhasil**", "", "", ""]
    total += [f"{num(stat(r['solved'] for r in exp.runs[m])['mean'], 0 if exp.seed_count == 1 else 1)}/"
              f"{len(exp.levels)}" for m in exp.models]
    total.append(num(stat(r["sr"] for r in exp.random)["mean"], 1) if exp.random else "–")
    rows.append(total)
    fmt = ("kode hasil (jumlah langkah)" if exp.seed_count == 1
           else "seed berhasil/total (median langkah) + kode kegagalan terbanyak")
    return (f"**Tabel V.** Hasil evaluasi per level. Sel = {fmt}; B = berhasil, D = *deadlock*, L = *loop*, "
            "T = *timeout*. Kolom Acak = SR (%) dari 100 episode acak.\n\n" +
            md_table(["Split", "Level", "Kotak", "Optimal"] + [MODEL_LABEL[m] for m in exp.models]
                     + ["Acak (SR %)"], rows))


def table_vi(exp):
    if not exp.sweep:
        exp.note("sweep/sweep.csv missing: Tabel VI skipped (run script2/run_experiment.sh with SWEEP=1)")
        return ""
    groups = exp.sweep_groups()
    rows = []
    for param, label in SWEEP_PARAMS:
        values = sorted(v for p, v in groups if p == param)
        for i, v in enumerate(values):
            g = groups[(param, v)]
            star = " ★" if exp.cfg.get(param) is not None and math.isclose(exp.cfg[param], v) else ""
            rows.append([label.split(" ", 1)[1] if i == 0 else "", short(v) + star,
                         pm(stat(r["success_rate_pct"] for r in g), 1), pm(stat(r["seen_pct"] for r in g), 1),
                         pm(stat(r["unseen_pct"] for r in g), 1),
                         pm(stat(r["avg_steps_solved"] for r in g if r["success_rate_pct"] > 0), 2),
                         pm(stat(r["episodes_to_converge"] for r in g), 0),
                         pm(stat(r["delta_success_pct"] for r in g), 1)])
    n = max(len(g) for g in groups.values())
    return (f"**Tabel VI.** Pengaruh variasi parameter RL ({n} seed per nilai). ★ = nilai dasar.\n\n" +
            md_table(["Parameter", "Nilai", "SR (%) ↑", "SR *seen* ↑", "SR *unseen* ↑", "Langkah (berhasil) ↓",
                      "Episode konvergen ↓", "ΔSR ↑"], rows, [":---"] + [":-:"] * 7))


SUMMARY_METRICS = ["sr", "solved", "seen", "unseen", "gap", "avg_steps_solved", "ratio", "avg_steps_all",
                   "conv_ep", "init_sr", "final_sr", "d_sr", "d_raw", "train_s", "infer_ms_step", "active",
                   "eval_reward"]


def summary(exp):
    return {"experiment": exp.name, "root": exp.root, "seeds": exp.seed_count, "train_levels": exp.train_levels,
            "has_raw_reward": exp.has_raw, "notes": exp.notes,
            "models": {m: {k: stat(r[k] for r in exp.runs[m]) for k in SUMMARY_METRICS} for m in exp.models},
            "random": {k: stat(r[k] for r in exp.random) for k in ("sr", "seen", "unseen", "gap", "avg_steps_all",
                                                                   "eval_reward")} if exp.random else None}


def plot(exp):
    tables = [table_i(exp), table_ii(exp), table_iii(exp)]
    if exp.models:
        tables += [table_iv(exp), table_v(exp)]
    tables.append(table_vi(exp))
    os.makedirs(exp.out, exist_ok=True)
    path = os.path.join(exp.out, "tables.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Tabel Artikel — percobaan `{exp.name}`\n\n")
        f.write("\n\n".join(t for t in tables if t))
        if exp.notes:
            f.write("\n\n## Catatan\n\n" + "\n".join(f"- {n}" for n in exp.notes))
        f.write("\n")
    print("wrote", path)
    path = os.path.join(exp.out, "summary.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary(exp), f, indent=2, ensure_ascii=False)
    print("wrote", path)


if __name__ == "__main__":
    plot(cli(__doc__)[0])
