# Rancangan Grafik dan Tabel Artikel Ilmiah

Pendamping [susunan_artikel_ilmiah.md](susunan_artikel_ilmiah.md). Dokumen ini hanya berisi **rancangan**:
struktur kolom, sumbu, encoding visual, sumber data, dan draf keterangan (*caption*). Angka hasil eksperimen
sengaja dikosongkan (`…`) dan diisi setelah eksperimen final dijalankan. Hasil eksperimen yang ada sekarang
tidak dipakai.

Nilai yang **sudah diisi** hanya sifat tetap dari data, bukan hasil pelatihan: dimensi level, jumlah kotak,
langkah optimal hasil BFS, dan statistik struktur konektom.

---

## 0. Peta Tabel dan Gambar

| No | Judul ringkas | Bagian | Rumusan masalah | Sumber data |
| :-: | :--- | :--- | :-: | :--- |
| Gambar 1 | Arsitektur sistem *end-to-end* | 3.1 | RM 1, 2 | `docs/fig1_architecture.png` (sudah ada) |
| Gambar 2 | Representasi *state* 4-*channel* → pool fotoreseptor | 3.2 | RM 2 | `levels.json`, `connectome_stats.json` (sudah dibuat) |
| Tabel I | Spesifikasi dataset level dan pembagian *seen*/*unseen* | 3.4 | – | `data/levels/*.txt` |
| Tabel II | Konfigurasi dasar dan rentang variasi parameter | 3.4 | RM 4 | `configs/default.json` |
| Tabel III | Statistik struktur konektom dan *readout* | 4.1 | RM 1 | `connectome_stats.json` |
| Gambar 3 | Distribusi region neuron dan aktivitas *readout* | 4.1 | RM 1 | `connectome_stats.json`, `checkpoint.json` |
| Gambar 4 | Kurva pembelajaran (keberhasilan, *reward*, kuartil) | 4.2 | RM 3 | `training.json` |
| Gambar 5 *(opsional)* | Distribusi penyebab kegagalan selama pelatihan | 4.2 | RM 3 | `training.json` |
| Tabel IV | Ringkasan 5 indikator antar model | 4.2 | RM 3 | `evaluation.json`, `timing.json` |
| Tabel V | Hasil evaluasi rinci per level | 4.2 | RM 3 | `evaluation.json → results[]` |
| Gambar 6 | Perbandingan evaluasi: keberhasilan, generalisasi, hasil per level | 4.2 | RM 3 | `evaluation.json` |
| Tabel VI | Rekap *parameter sweep* pada 5 indikator | 4.3 | RM 4 | `sweep.csv` / `sweep.json` |
| Gambar 7 | Sensitivitas tiap parameter RL | 4.3 | RM 4 | `sweep.csv` |
| Gambar 8 *(opsional)* | Contoh lintasan agen (kualitatif) | 4.4 | RM 3 | `evaluation.json → results[].actions` |

> Penomoran mengikuti urutan kemunculan di `susunan_artikel_ilmiah.md` dan nama file keluaran
> skrip di `script2/` (`fig2_…` sampai `fig8_…`). Jika jurnal membatasi jumlah gambar, Gambar 5 dan 8
> adalah yang pertama dibuang.

---

## 1. Konvensi Visual Umum

- **Gaya jurnal yang lazim** (diatur di `script2/common.py`):
  - huruf serif (Times New Roman) dan rumus STIX;
  - sumbu berbingkai penuh dengan *tick* menghadap ke dalam di keempat sisi;
  - legenda berbingkai, batang bergaris tepi hitam, dan label panel (a), (b), (c) di atas tiap panel.
- **Jenis grafik yang lazim di artikel RL**:
  - *line plot* untuk kurva pembelajaran (rata-rata bergerak) dan sensitivitas parameter;
  - *grouped bar chart* dengan *error bar* untuk perbandingan model;
  - *100% stacked bar* untuk komposisi hasil;
  - histogram untuk distribusi;
  - *heatmap* untuk matriks hasil model × level.
- **Warna per model, konsisten di semua gambar** (warna standar matplotlib `tab10`): Konektom `#1f77b4`
  (biru), Lightweight-64 `#ff7f0e` (oranye), Lightweight-1024 `#2ca02c` (hijau), Kebijakan acak `#7f7f7f`
  (abu-abu). Setiap model juga diberi arsiran (`""`, `//`, `\\`, `..`) dan penanda garis (○ □ △) agar
  tetap terbaca saat dicetak hitam-putih.
- **Seen vs unseen**: garis/bar padat untuk *seen*, garis putus-putus atau bar berarsir terang untuk *unseen*.
- **Kategori hasil episode** (selalu disertai huruf kodenya): B = Berhasil `#2ca02c` (hijau),
  D = *Deadlock* `#d62728` (merah), L = *Loop* `#9467bd` (ungu), T = *Timeout* `#c7c7c7` (abu-abu). Warna ini dipakai sama di
  Gambar 5, Gambar 6(c), dan kode Tabel V.
- **Ukuran**: satu kolom ≈ 8,5 cm, dua kolom ≈ 17,5 cm. Ekspor PNG 300 dpi dan juga PDF/SVG (vektor).
- **Tipografi**: serif 8–9 pt untuk sumbu, 7–7,5 pt untuk anotasi. Judul gambar ditulis di *caption*,
  bukan di dalam gambar; di dalam gambar hanya ada label panel.
- **Bahasa dan angka**: label berbahasa Indonesia dengan koma desimal (`41,67%`) dan titik ribuan
  (`164.606`). Istilah teknis tetap dimiringkan di *caption* (*success rate*, *deadlock*).
- **Ketidakpastian**: jika memungkinkan, jalankan tiap konfigurasi dengan **5 seed** (misalnya 1–5) lalu
  laporkan rerata ± simpangan baku. Di kurva digambar sebagai pita (*shaded band*), di bar sebagai *error bar*.
  Bila hanya satu seed, tuliskan seed-nya di *caption*.
- **Kolom terbaik** pada tabel perbandingan dicetak **tebal**; arah "lebih baik" diberi panah (↑/↓) di judul kolom.

---

## 2. Rancangan Tabel

### Tabel I — Spesifikasi Dataset Level Sokoban

Langkah optimal dihitung dengan BFS atas *state* (posisi pemain, posisi kotak) dan menjadi acuan efisiensi
langkah (lihat rasio pada Tabel V). Kolom *Split* diisi setelah pembagian level final ditetapkan.

| Level | Ukuran ($W \times H$) | Sel non-dinding | Jumlah kotak | Langkah optimal (BFS) | Kategori kesulitan | Split |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| level01 | 5 × 5 | 9 | 1 | 1 | Mudah | … |
| level02 | 6 × 5 | 12 | 2 | 13 | Sulit | … |
| level03 | 7 × 6 | 20 | 1 | 1 | Mudah | … |
| level04 | 9 × 5 | 21 | 2 | 3 | Sedang | … |
| level05 | 8 × 6 | 24 | 1 | 2 | Mudah | … |
| level06 | 8 × 5 | 18 | 1 | 2 | Mudah | … |
| level07 | 7 × 7 | 25 | 2 | 4 | Sedang | … |
| level08 | 9 × 7 | 35 | 2 | 5 | Sedang | … |
| level09 | 10 × 7 | 40 | 3 | 9 | Sulit | … |
| level10 | 8 × 5 | 18 | 1 | 2 | Mudah | … |
| level11 | 9 × 7 | 35 | 2 | 5 | Sedang | … |
| level12 | 9 × 7 | 35 | 2 | 6 | Sedang | … |

*Usulan aturan kategori*: Mudah = 1 kotak; Sedang = 2 kotak dengan langkah optimal ≤ 6; Sulit = 3 kotak atau
langkah optimal > 6. Saat menentukan *split*, usahakan tiap kategori terwakili di *seen* dan *unseen*.

*Draf caption*: "Spesifikasi 12 level Sokoban. Langkah optimal adalah jumlah langkah minimum menuju solusi
(BFS). Split menunjukkan apakah level digunakan saat pelatihan (S, *seen*) atau hanya saat evaluasi
(U, *unseen*)."

### Tabel II — Konfigurasi Dasar dan Rentang Variasi Parameter

Satu tabel dengan tiga kelompok baris. Kolom "Nilai dasar" diambil dari konfigurasi final, dan kolom "Variasi"
hanya diisi untuk parameter yang diuji pada RM 4.

| Kelompok | Parameter | Simbol | Nilai dasar | Variasi (*one-factor-at-a-time*) |
| :--- | :--- | :-: | :-: | :--- |
| **Pelatihan** | Jumlah episode | $N_{ep}$ | … | – |
| | Episode per *batch* | $B$ | … | – |
| | Langkah maksimum per episode | $T_{max}$ | … | – |
| | Batas kunjungan *state* | – | … | – |
| | Skala *reward shaping* | $c$ | … | – |
| | Seed | – | … | – |
| **Parameter RL (diuji)** | *Learning rate* | $\alpha$ | … | 0,0005 · 0,001 · 0,005 · 0,01 · 0,05 |
| | *Discount factor* | $\gamma$ | … | 0,90 · 0,95 · 0,99 · 0,999 |
| | Koefisien entropi | $\beta$ | … | 0,0 · 0,01 · 0,05 |
| | Temperatur awal → akhir | $\tau_0 \to \tau_1$ | … → … | $\tau_0$ ∈ {1,0 · 2,0 · 3,0} |
| **Jaringan neuron** | Mode jaringan | – | konektom | lw64 · lw1024 (pembanding) |
| | *Tick* LIF per keputusan | $T$ | … | – |
| | Arus stimulus | – | … | – |
| | Ambang neuron | $\theta$ | … | – |
| | Penguatan sinaptik | $g$ | … | – |
| | Sinapsis minimum per koneksi | – | … | – |

*Draf caption*: "Konfigurasi dasar eksperimen dan rentang variasi parameter RL. Pada setiap pengujian
sensitivitas hanya satu parameter yang diubah; parameter lain mengikuti nilai dasar."

### Tabel III — Statistik Struktur Konektom dan *Readout*

Bagian struktur graf bersifat tetap (dari kompilasi MaleCNS v1.0). Bagian aktivitas diisi dari pelatihan final.

| Aspek | Besaran | Nilai |
| :--- | :--- | :-: |
| **Struktur graf** | Jumlah neuron | 164.606 |
| | Jumlah koneksi sinaptik | 10.509.486 |
| | Rata-rata *out-degree* | 63,85 |
| | Proporsi neuron *optic lobe* / *central brain* / VNC / *neck* / lainnya | 62,74% / 22,61% / 12,36% / 2,26% / 0,03% |
| **Sensor (input)** | Neuron fotoreseptor R1–R6 (*wall* / *target*) | 697 / 697 |
| | Neuron fotoreseptor R8 (*box* / *player*) | 665 / 664 |
| **Readout (output)** | Neuron *descending* + VNC motor | 512 + 512 = 1.024 |
| | Neuron *readout* aktif (varians > 0) selama pelatihan | … (…%) |
| | Rata-rata laju *spike readout* per *tick* | … |

*Draf caption*: "Statistik graf konektom MaleCNS v1.0 yang digunakan secara beku, beserta jumlah neuron sensor
per *channel* dan proporsi neuron *readout* yang aktif selama pelatihan."

### Tabel IV — Ringkasan Kinerja Lima Indikator Antar Model

Indikator menjadi baris dan model menjadi kolom, sehingga tabel tetap muat di satu kolom jurnal. Format sel
adalah `rerata ± SD` (5 seed); kebijakan acak tidak dilatih, sehingga baris indikator 3–4 diisi "–".

| Indikator | Metrik | Konektom | LW-64 | LW-1024 | Acak |
| :--- | :--- | :-: | :-: | :-: | :-: |
| 1. Tingkat keberhasilan ↑ | SR seluruh level (%) | … | … | … | … |
| 2. Efisiensi langkah ↓ | Rata-rata langkah (level berhasil) | … | … | … | … |
| | Rasio langkah / optimal | … | … | … | … |
| | Rata-rata langkah (semua level) | … | … | … | … |
| 3. Konvergensi ↓ | Episode hingga stabil (±5%) | … | … | … | – |
| 4. Efektivitas pelatihan ↑ | SR 20% awal → 20% akhir (%) | … → … | … → … | … → … | – |
| | $\Delta$SR (poin %) | … | … | … | – |
| | $\Delta$ rata-rata *reward* | … | … | … | – |
| 5. Generalisasi | SR *seen* (%) ↑ | … | … | … | … |
| | SR *unseen* (%) ↑ | … | … | … | … |
| | *Generalization gap* (poin %) ↓ | … | … | … | … |
| Biaya komputasi | Waktu latih total (s) ↓ | … | … | … | – |
| | Waktu inferensi per langkah (ms) ↓ | … | … | … | … |
| | Dimensi fitur $d$ | 1.024 | 64 | 1.024 | – |

Pemetaan *field* JSON: `success_rate.rate_pct`, `step_efficiency.{avg_steps_solved, avg_steps_all}`,
`convergence.episodes_to_converge`, `training_effectiveness.{initial_success_pct, final_success_pct,
delta_success_pct, delta_avg_reward}`, `generalization.{seen_success_rate_pct, unseen_success_rate_pct,
generalization_gap_pct}`, `timing.json`, `total_inference_ms / Σ steps`.

*Draf caption*: "Ringkasan kinerja model berdasarkan lima indikator evaluasi (mode *greedy*, tanpa pembaruan
bobot). Nilai adalah rerata ± simpangan baku dari 5 seed; nilai terbaik dicetak tebal."

### Tabel V — Hasil Evaluasi Rinci per Level

Level dikelompokkan menjadi blok *Seen* dan blok *Unseen*. Tiap model punya satu kolom sel gabungan berisi
`hasil (langkah)`, dengan kode hasil **B** = berhasil, **D** = *deadlock*, **L** = *loop*, **T** = *timeout*.
Untuk 5 seed, sel ditulis sebagai `jumlah berhasil/5 (median langkah)`.

| Split | Level | Kotak | Optimal | Konektom | LW-64 | LW-1024 | Acak (SR %) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| *Seen* | level.. | … | … | B (…) | D (…) | … | … |
| | … | | | | | | |
| *Unseen* | level.. | … | … | … | … | … | … |
| | … | | | | | | |
| **Total** | | | | …/12 | …/12 | …/12 | … |

Jika ruang mencukupi, tambahkan kolom *reward* evaluasi murni per model, atau pindahkan detail *reward* ke
lampiran.

*Draf caption*: "Hasil evaluasi per level. B = berhasil, D = *deadlock*, L = *loop*, T = *timeout*; angka
dalam kurung adalah jumlah langkah. Kolom Optimal menunjukkan langkah minimum (BFS)."

### Tabel VI — Rekap *Parameter Sweep*

Satu baris untuk tiap nilai yang diuji, dikelompokkan per parameter. Baris dengan nilai dasar diberi tanda (★)
sebagai acuan.

| Parameter | Nilai | SR (%) ↑ | SR *seen* ↑ | SR *unseen* ↑ | Langkah (berhasil) ↓ | Episode konvergen ↓ | $\Delta$SR ↑ |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $\alpha$ | 0,0005 | … | … | … | … | … | … |
| | 0,001 ★ | … | … | … | … | … | … |
| | 0,005 | … | … | … | … | … | … |
| | 0,01 | … | … | … | … | … | … |
| | 0,05 | … | … | … | … | … | … |
| $\gamma$ | 0,90 | … | … | … | … | … | … |
| | 0,95 | … | … | … | … | … | … |
| | 0,99 | … | … | … | … | … | … |
| | 0,999 ★ | … | … | … | … | … | … |
| $\beta$ (entropi) | 0,0 | … | … | … | … | … | … |
| | 0,01 ★ | … | … | … | … | … | … |
| | 0,05 | … | … | … | … | … | … |
| $\tau_0$ (temperatur) | 1,0 | … | … | … | … | … | … |
| | 2,0 ★ | … | … | … | … | … | … |
| | 3,0 | … | … | … | … | … | … |

*Draf caption*: "Pengaruh variasi parameter RL terhadap indikator kinerja model konektom. ★ menandai nilai
dasar. Hanya satu parameter yang diubah per baris."

---

## 3. Rancangan Gambar

### Gambar 1 — Arsitektur Sistem *(sudah ada)*

Gunakan `docs/fig1_architecture.png`. Pastikan label tahapan sama persis dengan istilah di naskah:
Encoder Retina 4-*channel* → Konektom beku (LIF) → Normalisasi Welford → *Masked linear policy* dan
*value baseline* → Aksi. Pastikan juga panah *reward/advantage* kembali hanya ke kedua *head* linear, karena
konektom tidak dilatih.

### Gambar 2 — Representasi *State* 4-*Channel* (diagram, satu kolom)

```
  Papan Sokoban          4 channel biner              Pool fotoreseptor
  #####                  wall   target box  player
  # @ #        ──►       ■■■■■  ·····  ·····  ··■··   ──►   R1–R6: wall | target (interleaved)
  # $ #                  ■···■  ·····  ··■··  ·····         R8   : box  | player (interleaved)
  # . #                  ■■■■■  ··■··  ·····  ·····
  #####
```

- Panel kiri: contoh level kecil (level01) dalam simbol ASCII atau ubin berwarna.
- Panel tengah: empat *grid* biner dengan satu tinta gelap (nama *channel* di judul tiap *grid*).
- Panel kanan: skema pembagian pool R1–R6 dan R8 secara *interleaved*.
- Pesan utama: status `*` dan `+` tetap terwakili karena *channel* dipisah.

*Draf caption*: "Konversi papan Sokoban menjadi empat *channel* biner dan pemetaannya ke pool fotoreseptor
konektom."

**Status**: sudah dibuat di `docs/fig2_state_channels.png` (dan `.pdf`). Gambar ini hanya memakai data
tetap (tata letak level01 dan ukuran pool dari `connectome_stats.json`), sehingga bukan hasil eksperimen.

### Gambar 3 — Karakteristik Jaringan Konektom (dua panel, satu kolom)

```
 (a) Distribusi region neuron          (b) Aktivitas readout selama pelatihan
 Optic lobe      ████████████ 62,7%     jumlah neuron
 Central brain   █████ 22,6%            │   ▃▅█▇▅▃▂▁
 VNC             ███ 12,4%              │ █
 Neck/DN-AN      ▌ 2,3%                 └─────────────── laju spike (normalisasi)
 Lainnya         ▏ 0,0%                  ↑ batang di 0 = neuron diam (dinolkan Welford)
```

- (a) *Horizontal bar*, diurutkan dari yang terbesar, dengan label persentase di ujung batang. Satu warna
  netral, karena ini bukan perbandingan model.
- (b) Histogram laju *spike* 1.024 neuron *readout* (rerata per keputusan), dengan batang khusus untuk
  neuron diam. Alternatifnya adalah *bar* jumlah neuron aktif per kelompok *readout* (*descending* vs VNC
  motor).
- Pesan utama: sebagian besar konektom berada di jalur visual, dan berapa banyak *readout* yang benar-benar
  membawa informasi.

### Gambar 4 — Kurva Pembelajaran (tiga panel, dua kolom)

```
 (a) Rolling success rate (%)        (b) Rolling reward rata-rata        (c) SR per kuartil pelatihan
 100┤                                  ┤                                  ┤   ▐▌
    │            ╭──── konektom        │          ╭─────                  │ ▐▌▐▌ ▐▌▐▌
  50┤     ╭─────╯ ─ ─ LW-64            │    ╭────╯                        │ ▐▌▐▌ ▐▌▐▌ ...
    │ ╭──╯   ┆                         │ ╭─╯                              │
   0┼─┴──────┆──────────── episode     ┼─┴────────────── episode          └ Q1  Q2  Q3  Q4
             ┆ ← episode konvergen (garis vertikal putus-putus per model)
```

- (a) Sumbu x = episode (0…$N_{ep}$), sumbu y = *rolling success rate* (jendela 20 episode) 0–100%.
  Satu garis per model terlatih (tiga warna model), pita ± SD antar seed, dan garis vertikal putus-putus
  pada `episodes_to_converge` tiap model. Garis horizontal abu-abu menunjukkan SR kebijakan acak sebagai
  acuan bawah.
- (b) Sumbu dan seri sama dengan (a), tetapi sumbu y adalah *rolling* rata-rata *reward* (tanpa *shaping*,
  agar sebanding antar konfigurasi).
- (c) *Grouped bar* SR per kuartil pelatihan (`phase_success_rates_pct`), dikelompokkan per kuartil dengan
  warna per model. Panel ini memperlihatkan efektivitas pelatihan (indikator 4) secara diskret.
- Pesan utama: apakah agen benar-benar belajar (tren naik), seberapa cepat menjadi stabil, dan apakah
  konektom berbeda dari jaringan acak.
- *Draf caption*: "Kurva pembelajaran: (a) *rolling success rate* dan (b) *rolling reward* dengan jendela 20
  episode; pita menunjukkan ± SD dari 5 seed dan garis putus-putus menandai episode konvergensi. (c) Tingkat
  keberhasilan per kuartil pelatihan."

### Gambar 5 *(opsional)* — Penyebab Akhir Episode Selama Pelatihan

```
 100%┤▓▓▓▓░░░░▒▒▒▒████     ████ berhasil  ▓▓ deadlock  ▒▒ loop  ░░ timeout
     │▓▓▓░░░▒▒▒██████
     │▓▓░░▒▒█████████
   0%┼──Q1───Q2───Q3───Q4──  (satu bar bertumpuk 100% per kuartil, satu sub-panel per model)
```

- *Stacked bar* 100% per kuartil pelatihan (dari *field* `success, deadlock, loop, timeout` di
  `training.json`, digabung untuk semua seed), satu sub-panel per model. Segmen ≥ 9% diberi huruf kodenya.
- Pesan utama: proses belajar mengubah komposisi kegagalan, misalnya *deadlock* menurun dan keberhasilan
  naik. Ini mendukung pembahasan 4.4.

### Gambar 6 — Perbandingan Kinerja Evaluasi (tiga panel, dua kolom)

```
 (a) SR seen vs unseen per model        (b) Efisiensi langkah            (c) Hasil per level (heatmap)
 100┤ ▐█                                 ┤                                         l01 l02 l03 ... l12
    │ ▐█▐░   ▐█                          │  ●  rasio langkah/optimal      Konektom  B   D   B       T
  50┤ ▐█▐░   ▐█▐░  ▐█▐░  ▐█▐░            │  ●──●                          LW-64     B   D   L       T
    │ ▐█▐░   ▐█▐░  ▐█▐░  ▐█▐░            │                                LW-1024   B   T   B       D
   0┼─Kon────LW64──LW1024─Acak           └─Kon──LW64──LW1024              Acak      ▓   ░   ▓       ░
     █ seen  ░ unseen (arsir)                                                       |── seen ──|unseen|
```

- (a) *Grouped bar*: satu kelompok per model (termasuk acak), dua bar per kelompok (*seen* padat,
  *unseen* berarsir), *error bar* ± SD, dan anotasi *gap* di atas tiap kelompok.
- (b) *Grouped bar* jumlah langkah per level yang berhasil diselesaikan: batang putih = langkah optimal
  (BFS), batang berwarna = langkah tiap model, dan tanda × = model gagal di level itu. Perbandingan per level
  diperlukan karena tiap level punya panjang solusi berbeda (rasio langkah/optimal tetap dilaporkan di
  Tabel IV).
- (c) *Heatmap* model × level. Warna sel mengikuti hasil mayoritas seed (B/D/L/T, lihat konvensi), dan
  sel berisi kode hasil serta jumlah seed yang berhasil (misalnya `B 4/5`). Kolom diurutkan *seen* lalu
  *unseen* (masing-masing dari mudah ke sulit) dengan garis pemisah tebal. Baris acak memakai skala biru
  sekuensial menurut SR (%).
- Pesan utama: di mana model berhasil atau gagal, dan apakah kegagalan pada level *unseen* didominasi
  *deadlock* atau *loop*.
- *Draf caption*: "Kinerja evaluasi *greedy*: (a) tingkat keberhasilan pada level *seen* dan *unseen*;
  (b) jumlah langkah agen dibandingkan langkah optimal (BFS) pada level yang berhasil; (c) hasil per level
  (B = berhasil, D = *deadlock*, L = *loop*, T = *timeout*)."

### Gambar 7 — Sensitivitas Parameter RL (empat panel *small multiples*, dua kolom)

```
 (a) Learning rate α (log)   (b) Discount γ           (c) Koefisien entropi β    (d) Temperatur awal τ0
 SR%┤   ★                    SR%┤          ★          SR%┤    ★                  SR%┤     ★
    │ ●─●─●                     │   ●──●──●              │ ●──●──●                  │ ●──●──●
    │      ╲●                   │  ○- -○- -○             │ ○- -○- -○                │ ○- -○- -○
    └──────────── α             └──────────── γ          └──────────── β           └──────────── τ0
     ● seen (padat)   ○ unseen (putus-putus)   ★ nilai dasar
```

- Tiap panel memiliki sumbu x = nilai parameter yang diuji, kategorikal dengan jarak rata (untuk α setara
  dengan skala log karena nilainya kira-kira berkelipatan), dan sumbu y = SR (%) dengan skala 0–100 yang **sama di keempat panel** agar besar pengaruh dapat
  dibandingkan.
- Tiga seri per panel: SR semua level (garis padat, ○), SR *seen* (putus-putus, □), dan SR *unseen*
  (titik-titik, △), dengan *error bar* ± SD bila memakai beberapa seed. Nilai dasar ditandai garis vertikal
  titik-titik.
- Opsi baris kedua (empat panel lagi): episode konvergensi pada sumbu y, untuk menunjukkan *trade-off*
  kecepatan dan stabilitas (relevan untuk α).
- Pesan utama: parameter mana yang paling sensitif, dan apakah eksplorasi (β, τ) memperkecil
  *generalization gap*.
- *Draf caption*: "Sensitivitas tingkat keberhasilan model konektom terhadap (a) *learning rate*,
  (b) *discount factor*, (c) koefisien entropi, dan (d) temperatur awal *softmax*. Garis vertikal titik-titik
  menandai nilai dasar."

### Gambar 8 *(opsional)* — Contoh Lintasan Agen

- Empat cuplikan papan berurutan pada satu level *seen* yang berhasil (yang solusinya paling panjang) dan
  satu level *unseen* yang gagal (diutamakan yang berakhir *deadlock*). Jalur pemain digambar sebagai garis
  tipis, dan kotak yang terkunci diberi tepi merah. Sumbernya urutan aksi greedy (`actions`) di
  `evaluation.json` model konektom (seed pertama).
- Pesan utama: ilustrasi kualitatif perilaku kebijakan (dorongan yang tepat vs dorongan ke sudut).

---

## 4. Implementasi: dari Eksperimen ke Tabel dan Gambar

Semua tabel dan gambar di atas dibuat dengan matplotlib oleh skrip di folder `script2/` (satu skrip per
gambar; lihat `script2/README.md`):

```text
bash script2/run_experiment.sh <nama-percobaan> [config.json]   # menjalankan eksperimen → results/<nama>/
python script2/make_all.py results/<nama>                       # menulis results/<nama>/figures/*
```

| Keluaran | Isi | Sumber data |
| :--- | :--- | :--- |
| `figures/tables.md` | Tabel I–VI dalam Markdown (format angka Indonesia, rerata ± SD) | semua file di bawah |
| `figures/fig2_state_channels` | Gambar 2 | `levels.json`, `connectome_stats.json` |
| `figures/fig3_connectome` | Gambar 3 | `connectome_stats.json`, normalizer di `checkpoint.json` |
| `figures/fig4_learning_curves` | Gambar 4 | `training.json` (`success`, `raw_reward`), `evaluation.json` |
| `figures/fig5_failure_composition` | Gambar 5 | `training.json` |
| `figures/fig6_evaluation` | Gambar 6 | `evaluation.json`, `levels.json`, `random/seed<k>.json` |
| `figures/fig7_sensitivity` | Gambar 7 | `sweep/sweep.csv` |
| `figures/fig8_trajectories` | Gambar 8 | `evaluation.json → results[].actions` |
| `figures/summary.json` | Semua angka agregat (mean, sd, n) | – |

Setiap gambar ditulis sebagai `.png` (300 dpi) dan `.pdf`. Gambar atau tabel yang datanya belum ada
dilewati, dan alasannya dicatat di bagian "Catatan" pada `tables.md`.

Kode pendukung yang ditambahkan untuk rancangan ini:

- **`fly levels`**: ukuran papan, sel non-dinding, jumlah kotak, dan langkah optimal BFS (`Board.Solve`,
  diuji di `internal/games/sokoban/solver_test.go`) untuk Tabel I dan rasio efisiensi langkah.
- **`fly sweep`**: uji *one-factor-at-a-time* untuk `-learning-rates`, `-gammas`, `-entropy-coefs`, dan
  `-temp-starts` dengan `-seeds`. Hasilnya `sweep.csv`/`sweep.json` serta folder per run.
- **`raw_reward`** di `training.json`/`training.csv`: *reward* tanpa *shaping*, satu skala dengan *reward*
  evaluasi (dipakai Gambar 4b dan Δ *reward* Tabel IV).
- **`actions`** di `evaluation.json`: urutan aksi greedy per level (Gambar 8).
- **Multi-seed**: `script2/run_experiment.sh` menyimpan `<model>/seed<k>/` (variabel `SEEDS`) dan baseline
  acak per seed. Run yang sudah selesai dilewati agar proses panjang bisa dilanjutkan. Folder lama dari
  `scripts/reproduce.sh` (`<model>/evaluation.json`) juga dibaca sebagai 1 seed, dan
  `script2/replay_actions.sh` melengkapi urutan aksinya untuk Gambar 8.

**Perkiraan biaya**: mode konektom membutuhkan beberapa detik per episode latih (±3,7 s/episode pada uji
coba 80 episode). Desain penuh (3 model × 5 seed × 800 episode ditambah 15 nilai *sweep*) memakan waktu
berjam-jam. Kurangi `SEEDS`, `SWEEP_SEEDS`, atau episode lewat `TRAIN_FLAGS` bila perlu.
