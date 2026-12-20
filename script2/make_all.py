"""Buat semua tabel (Tabel I–VI) dan grafik (Gambar 2–8) untuk satu percobaan.

Usage: python script2/make_all.py <root> [--out DIR] [--formats png,pdf] [--level level01]
Contoh: python script2/make_all.py results/exp_2026-12-20_split7_ep800
"""
import fig2_state_channels
import fig3_connectome
import fig4_learning_curves
import fig5_failure_composition
import fig6_evaluation
import fig7_sensitivity
import fig8_trajectories
import tables
from common import cli


def main():
    exp, args = cli(__doc__, lambda ap: ap.add_argument("--level", default="level01",
                                                        help="level yang digambar di Gambar 2"))
    fig2_state_channels.plot(exp, args.level)
    fig3_connectome.plot(exp)
    fig4_learning_curves.plot(exp)
    fig5_failure_composition.plot(exp)
    fig6_evaluation.plot(exp)
    fig7_sensitivity.plot(exp)
    fig8_trajectories.plot(exp)
    tables.plot(exp)  # last, so its "Catatan" lists every skipped figure


if __name__ == "__main__":
    main()
