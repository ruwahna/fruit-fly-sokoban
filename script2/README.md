# script2 — Tabel dan Gambar Artikel (matplotlib)

Skrip di folder ini menjalankan satu **percobaan** (eksperimen bernama), lalu membuat tabel dan gambar
artikel (`docs/susunan_artikel_ilmiah.md`) dari data aslinya. Setiap percobaan disimpan di folder
sendiri (`results/<nama>/`), sehingga eksperimen bisa diulang dengan konfigurasi lain tanpa menimpa hasil
sebelumnya, lalu dibandingkan.

Kebutuhan: Go (untuk `fly`), Python 3 dengan `matplotlib` dan `numpy`, serta `bash` (Git Bash di Windows).
Semua perintah dijalankan dari akar repositori.

## 1. Menjalankan percobaan baru

```bash
bash script2/run_experiment.sh percobaan_a                     # configs/default.json, 1 seed, 3 model
cp configs/default.json configs/percobaan_b.json               # ubah learning_rate, level latih, dst.
bash script2/run_experiment.sh percobaan_b configs/percobaan_b.json
SEEDS="1 2 3 4 5" bash script2/run_experiment.sh percobaan_5seed  # rerata ± SD di tabel, pita di gambar
SWEEP=1 MODELS="" bash script2/run_experiment.sh sweep_a          # hanya uji variasi parameter (Tabel VI, Gambar 7)
```

| Variabel | Default | Arti |
| :--- | :--- | :--- |
| `SEEDS` | `1` | seed per model |
| `MODELS` | `connectome lw64 lw1024` | model yang dilatih |
| `TRAIN_FLAGS` | – | flag tambahan untuk `fly train` dan `fly sweep`, misalnya `-episodes 300` |
| `RANDOM_EPISODES` | `100` | episode kebijakan acak per level per seed |
| `SWEEP` | `0` | `1` = jalankan juga `fly sweep` (berjam-jam dalam mode konektom) |
| `SWEEP_SEEDS`, `SWEEP_MODE` | `1`, `connectome` | seed dan mode jaringan untuk *sweep* |
| `LEARNING_RATES`, `GAMMAS`, `ENTROPY_COEFS`, `TEMP_STARTS` | nilai Tabel II | nilai yang diuji |
| `RESULTS` | `results` | folder induk |
| `PLOT` | `1` | `0` = lewati pembuatan gambar di akhir |
| `FORCE` | `0` | `1` = pakai folder yang sudah berisi percobaan dengan config lain |

Run yang sudah memiliki `evaluation.json` dilewati, jadi percobaan yang terputus bisa dilanjutkan dengan
perintah yang sama. Metadata percobaan (config, seed, flag, *commit* git, waktu mulai) dicatat di
`results/<nama>/experiment.json`.

Perkiraan waktu mode konektom: ±1,4 detik per episode latih (800 episode ≈ 18 menit per seed). Satu *sweep*
penuh (15 nilai × 800 episode, 1 seed) ≈ 4,5 jam.

## 2. Membuat tabel dan gambar dari folder percobaan

```bash
python script2/make_all.py results/percobaan_a        # semua → results/percobaan_a/figures/
python script2/fig6_evaluation.py results/percobaan_a # satu gambar saja
python script2/tables.py results/percobaan_a --out docs --formats png,pdf --dpi 300
```

| Skrip | Keluaran | Data yang dibaca |
| :--- | :--- | :--- |
| `fig2_state_channels.py` (`--level`) | Gambar 2: *state* 4-*channel* → pool fotoreseptor | `levels.json`, `connectome_stats.json` |
| `fig3_connectome.py` | Gambar 3: region neuron, aktivitas *readout* | `connectome_stats.json`, `checkpoint.json` |
| `fig4_learning_curves.py` | Gambar 4: kurva pembelajaran | `training.json`, `evaluation.json`, baseline acak |
| `fig5_failure_composition.py` | Gambar 5: komposisi akhir episode latih | `training.json` |
| `fig6_evaluation.py` | Gambar 6: *seen*/*unseen*, rasio langkah, *heatmap* per level | `evaluation.json`, `levels.json`, baseline acak |
| `fig7_sensitivity.py` | Gambar 7: sensitivitas parameter RL | `sweep/sweep.csv` |
| `fig8_trajectories.py` (`--model`) | Gambar 8: lintasan agen | `evaluation.json → results[].actions` |
| `tables.py` | `tables.md` (Tabel I–VI) dan `summary.json` | semua di atas |
| `make_all.py` | semua skrip di atas | – |

Setiap gambar ditulis sebagai `.png` dan `.pdf`. Data yang belum ada (misalnya *sweep*) membuat gambar atau
tabel terkait dilewati, dan alasannya dicatat di bagian "Catatan" pada `tables.md`. Format angka mengikuti
kaidah Indonesia (koma desimal). Dengan lebih dari satu seed, tabel memuat rerata ± SD dan gambar memuat
pita/*error bar*.

`common.py` berisi pemuat data (`Experiment`) dan gaya bersama (warna per model, warna hasil B/D/L/T),
sedangkan `board.py` menggambar papan Sokoban.

## 3. Folder hasil lama

Folder dari `scripts/reproduce.sh` (`<root>/<model>/evaluation.json`, `random/random_baseline.json`) dibaca
langsung sebagai 1 seed. `levels.json` dibuat otomatis bila belum ada. Folder lama belum menyimpan urutan
aksi, jadi Gambar 8 butuh langkah tambahan:

```bash
bash script2/replay_actions.sh results/exp_2026-12-20_split7_ep800 connectome lw64 lw1024
```

Skrip ini mengulang evaluasi *greedy* dari `checkpoint.json` yang sudah ada ke `<model>/replay/` tanpa
melatih ulang, lalu memastikan hasil per level identik dengan `evaluation.json` asli.

## 4. Membandingkan beberapa percobaan

```bash
python script2/compare_experiments.py results/percobaan_a results/percobaan_b \
    --labels "dasar,lr 0.005" --model connectome --out results/perbandingan
```

Keluaran: `compare.md` (tabel konfigurasi + indikator per percobaan), `compare_success` (SR semua/*seen*/
*unseen*), dan `compare_learning` (kurva *rolling success rate*).
