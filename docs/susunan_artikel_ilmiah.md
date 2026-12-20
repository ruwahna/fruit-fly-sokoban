# Susunan Artikel Ilmiah

Dokumen ini memuat kerangka lengkap (*outline*) artikel ilmiah, dari **Judul** hingga **Kesimpulan** dan
**Daftar Pustaka**. Kerangka disusun berdasarkan rumusan masalah, tujuan penelitian, indikator evaluasi, dan
referensi penelitian, lalu diselaraskan dengan implementasi proyek `fruit-fly-sokoban`. Semua **tabel dan
gambar** sudah disisipkan di posisinya dalam naskah. Spesifikasi teknis lengkapnya (encoding, warna, *field*
data) ada di [rancangan_grafik_tabel.md](rancangan_grafik_tabel.md). Semua tabel dan gambar hasil dibuat
dengan matplotlib oleh skrip di folder `script2/` (lihat [script2/README.md](../script2/README.md)):

```text
# percobaan baru (folder terpisah per percobaan, bisa diulang dengan konfigurasi lain)
bash script2/run_experiment.sh <nama-percobaan> [config.json]
# tabel + gambar dari folder percobaan yang sudah ada
python script2/make_all.py results/<nama-percobaan>        # → results/<nama-percobaan>/figures/
# perbandingan beberapa percobaan
python script2/compare_experiments.py results/<a> results/<b> ...
```

> **Status isi.** Angka dan gambar hasil diambil dari eksperimen nyata
> `results/exp_2026-12-20_split7_ep800`. Konfigurasinya sama dengan `configs/default.json`: 800 episode,
> 7 level latih, **1 seed** (seed 1). Keluarannya ada di `results/exp_2026-12-20_split7_ep800/figures/`
> (`tables.md`, `summary.json`, Gambar 2–8), dan gambarnya disalin ke folder `docs/`. Uji variasi parameter
> (Tabel VI, Gambar 7) terdiri atas 15 run × 800 episode pada konfigurasi yang sama, di
> `results/exp_2026-12-20_split7_ep800/sweep/`. Dua catatan:
> - Karena hanya ada 1 seed, tabel belum memuat ± SD dan gambar belum memuat pita/*error bar*. Jalankan
>   `SEEDS="1 2 3 4 5" bash script2/run_experiment.sh <nama>` untuk versi 5 seed.
> - Data ini dibuat sebelum *field* `raw_reward` ada, sehingga kurva *reward* (Gambar 4b) masih memakai
>   *reward* latih dengan *shaping*.

### Daftar Tabel dan Gambar

| No | Judul | Bagian | Menjawab |
| :-: | :--- | :-: | :-: |
| Gambar 1 | Arsitektur sistem *end-to-end* | 3.1 | RM 1, 2 |
| Gambar 2 | Representasi *state* 4-*channel* dan pemetaan ke pool fotoreseptor | 3.2 | RM 2 |
| Tabel I | Spesifikasi dataset level Sokoban | 3.4 | – |
| Tabel II | Konfigurasi dasar dan rentang variasi parameter | 3.4 | RM 4 |
| Tabel III | Statistik struktur konektom dan *readout* | 4.1 | RM 1 |
| Gambar 3 | Distribusi region neuron dan aktivitas *readout* | 4.1 | RM 1 |
| Gambar 4 | Kurva pembelajaran | 4.2 | RM 3 |
| Gambar 5 *(opsional)* | Penyebab akhir episode selama pelatihan | 4.2 | RM 3 |
| Tabel IV | Ringkasan kinerja lima indikator antar model | 4.2 | RM 3 |
| Tabel V | Hasil evaluasi rinci per level | 4.2 | RM 3 |
| Gambar 6 | Perbandingan kinerja evaluasi | 4.2 | RM 3 |
| Tabel VI | Rekap *parameter sweep* | 4.3 | RM 4 |
| Gambar 7 | Sensitivitas parameter RL | 4.3 | RM 4 |
| Gambar 8 *(opsional)* | Contoh lintasan agen | 4.4 | RM 3 |

Penomoran mengikuti urutan kemunculan di naskah. Jika jurnal membatasi jumlah gambar, buang Gambar 5 dan
Gambar 8 terlebih dahulu.

---

## Judul Penelitian

**Penerapan Algoritma REINFORCE dengan Learned Linear Value Baseline pada Model Jaringan Neuron Fruit Fly untuk Menyelesaikan Game Sokoban**

*(Opsional judul bahasa Inggris untuk jurnal bilingual)*:
*Application of the REINFORCE Algorithm with a Learned Linear Value Baseline on a Fruit Fly Neural Network Model for Solving the Sokoban Game*

---

## Identitas Penulis *(Templat)*

- **Nama Penulis 1, Penulis 2, ...**
- **Afiliasi / Program Studi / Fakultas / Universitas**
- **Email Korespondensi**

---

## Abstrak & Kata Kunci

### Poin-poin Isi Abstrak (±150–250 kata, 1 paragraf)
1. **Latar Belakang Singkat**: Tantangan pemanfaatan model jaringan neuron biologis (*connectome*
   *Drosophila melanogaster* / *fruit fly*) sebagai representasi sensorimotor dalam tugas perencanaan
   diskrit seperti game Sokoban.
2. **Tujuan & Metode**: Penerapan algoritma *on-policy* **REINFORCE** dengan **Learned Linear Value
   Baseline** di atas jaringan neuron *fruit fly* yang dibekukan (*frozen spiking neural network*), dengan
   representasi *state* 4-channel, *masked action*, dan fungsi *reward*.
3. **Skenario Evaluasi**: Evaluasi kinerja pada 12 level Sokoban (*seen*/*unseen*) berdasarkan lima indikator
   (tingkat keberhasilan, efisiensi langkah, konvergensi, efektivitas pelatihan, dan generalisasi), serta
   analisis pengaruh variasi parameter RL (*learning rate*, *discount factor*, dan strategi eksplorasi).
4. **Ringkasan Hasil Utama**: Model konektom *fruit fly* menyelesaikan 5 dari 12 level (SR 41,67%;
   *seen* 71,43%, *unseen* 0%). Pembandingnya:
   - *lightweight random LIF* 64 neuron: 25,00%;
   - *lightweight random LIF* 1.024 neuron: 33,33%;
   - kebijakan acak: 22,25%.

   Semua level yang berhasil diselesaikan dengan jumlah langkah optimal (rasio 1,00 terhadap BFS). Namun
   tidak ada model terlatih yang menyelesaikan level *unseen*. Uji variasi parameter menunjukkan *learning
   rate* dan *discount factor* sebagai parameter paling berpengaruh:
   - $\alpha$ = 0,01 menaikkan SR menjadi 50% (*seen* 85,71%);
   - $\gamma$ = 0,90–0,95 menghasilkan satu-satunya keberhasilan pada level *unseen* (20%);
   - koefisien entropi dan temperatur awal tidak mengubah hasil evaluasi.
5. **Kesimpulan Utama**: Representasi konektom beku dengan *readout* linear cukup untuk menghafal solusi
   pendek pada level latih, tetapi belum menghasilkan kebijakan yang menggeneralisasi ke level baru.

### Kata Kunci
`Reinforcement Learning`, `REINFORCE`, `Learned Linear Value Baseline`, `Fruit Fly Connectome`, `Spiking Neural Network`, `Sokoban`

*(Sediakan versi **Abstract** dan **Keywords** dalam bahasa Inggris jika dipersyaratkan format jurnal.)*

---

## I. Pendahuluan

### 1.1 Latar Belakang
- Perkembangan pemetaan konektom otak *Drosophila melanogaster* (*fruit fly*), termasuk pencapaian pemetaan
  lengkap otak lalat buah jantan (*FlyEM MaleCNS*). Hal ini membuka peluang studi komputasional jaringan
  neuron biologis sebagai pemroses informasi sensorimotor.
- Potensi pendekatan *frozen biological network* (mirip *reservoir computing* berbasis *spiking neural
  network* / LIF) untuk mengekstraksi fitur dari lingkungan tanpa melatih ulang jutaan sinapsis biologis.
- Karakteristik game **Sokoban** sebagai domain uji kecerdasan buatan: deterministik, berbasis *grid*, dan
  memiliki kendala fisik (kotak hanya bisa didorong, tidak bisa ditarik). Permainan ini juga rentan terhadap
  *deadlock* dan *loop*, sehingga menuntut pengambilan keputusan berurutan jangka panjang. Secara teoretis,
  Sokoban termasuk PSPACE-*complete*.
- Pemilihan **Reinforcement Learning (RL)** dengan algoritma **REINFORCE** (*policy gradient*), yang
  dikombinasikan dengan **Learned Linear Value Baseline** untuk mengurangi varians gradien estimasi *return*.
  Penelitian ini juga perlu memahami pengaruh hyperparameter RL (*learning rate*, *discount factor*, strategi
  eksplorasi) terhadap stabilitas dan generalisasi agen.

### 1.2 Rumusan Masalah
1. Bagaimana menerapkan Algoritma REINFORCE dengan Learned Linear Value Baseline pada model jaringan neuron *Fruit Fly* agar dapat digunakan untuk menentukan tindakan dalam menyelesaikan game Sokoban?
2. Bagaimana merancang mekanisme interaksi antara model jaringan neuron *Fruit Fly* dengan lingkungan game Sokoban, meliputi representasi keadaan (*state*), pemilihan tindakan (*action*), dan pemberian penghargaan (*reward*)?
3. Bagaimana kinerja model jaringan neuron *Fruit Fly* yang dikombinasikan dengan Reinforcement Learning dalam menyelesaikan game Sokoban berdasarkan tingkat keberhasilan, jumlah langkah, dan jumlah episode pelatihan?
4. Bagaimana pengaruh variasi parameter Reinforcement Learning, seperti *learning rate*, *discount factor*, dan strategi eksplorasi, terhadap kinerja model dalam menyelesaikan game Sokoban?

### 1.3 Tujuan Penelitian
1. Menerapkan Algoritma REINFORCE dengan Learned Linear Value Baseline pada model jaringan neuron *Fruit Fly* untuk mempelajari pemilihan tindakan dalam menyelesaikan game Sokoban.
2. Merancang integrasi antara model jaringan neuron *Fruit Fly* dan lingkungan game Sokoban melalui representasi *state*, *action*, dan *reward* sebagai mekanisme pembelajaran agen.
3. Mengevaluasi kinerja model berdasarkan tingkat keberhasilan penyelesaian permainan, jumlah langkah yang dibutuhkan, dan jumlah episode pelatihan.
4. Menganalisis pengaruh variasi parameter Reinforcement Learning terhadap efektivitas pembelajaran dan kemampuan model dalam menyelesaikan level Sokoban.

### 1.4 Ruang Lingkup dan Batasan Penelitian
- Jaringan neuron *Fruit Fly* (konektom biologis MaleCNS v1.0 beserta bobot sinaptik bertanda
  neurotransmiter) dipertahankan dalam keadaan beku (*frozen*). Parameter yang dilatih hanya *linear policy
  head* (4 aksi) dan *learned linear value baseline*.
- Lingkungan pengujian berupa 12 level Sokoban deterministik berukuran dinamis (`level01`–`level12`;
  5 × 5 hingga 10 × 7; 1–3 kotak). Level dibagi menjadi level latih (*seen*) dan level uji generalisasi
  (*unseen*).
- Evaluasi berfokus pada lima indikator terukur serta uji sensitivitas parameter RL (*learning rate*,
  *discount factor*, koefisien entropi, dan temperatur *softmax*).

---

## II. Tinjauan Pustaka / Landasan Teori

### 2.1 Pemetaan Konektom dan Model Jaringan Neuron *Fruit Fly*
- Uraian singkat mengenai proyek pemetaan konektom otak lalat buah jantan (*Drosophila melanogaster* —
  Google Research / Janelia FlyEM MaleCNS) dan arsitektur fungsionalnya (*optic lobe*, *central brain*,
  *ventral nerve cord*, *descending/ascending neurons*).
- Konsep pemodelan simulasi jaringan neuron *fruit fly* berbasis model *Leaky Integrate-and-Fire* (LIF),
  serta pemetaan sensor fotoreseptor (`R1–R6`, `R8`) ke neuron *readout* motorik/desenden (merujuk
  repositori inspirasi `empire/fruit-fly`).

### 2.2 Game Sokoban sebagai *Markov Decision Process* (MDP)
- Definisi aturan permainan Sokoban: pemain (`@`), kotak (`$`), target (`.`), dinding (`#`), kotak di atas
  target (`*`), pemain di atas target (`+`).
- Pemodelan Sokoban sebagai MDP episodik deterministik $(\mathcal{S}, \mathcal{A}, P, R, \gamma)$, termasuk
  kondisi terminasi: *solved*, *corner deadlock*, pengulangan *state* (*loop*), dan batas langkah maksimum
  (*timeout*).
- Kompleksitas Sokoban (PSPACE-*complete*) sebagai alasan perlunya pembelajaran kebijakan, bukan pencarian
  buta. Pada level kecil, solusi optimal tetap dapat dihitung dengan BFS sebagai acuan efisiensi.

### 2.3 Reinforcement Learning dan Algoritma REINFORCE dengan Learned Linear Value Baseline
- Konsep dasar Reinforcement Learning: interaksi agen–lingkungan, kebijakan (*policy*)
  $\pi_\theta(a \mid s)$, dan maksimasi *expected discounted return* $G_t$.
- Algoritma *on-policy* **REINFORCE** (*Monte Carlo Policy Gradient*) dan tantangan varians gradien yang
  tinggi.
- Peran **Learned Linear Value Baseline** $V_w(x_t)$ untuk menghitung *advantage*
  $A_t = G_t - V_w(x_t)$. Dengan *advantage*, pembaruan bobot *policy* lebih stabil tanpa menimbulkan bias
  pada estimasi gradien.
- Mekanisme pendukung pembelajaran: *action masking* pada *temperature-scaled softmax*, regularisasi entropi
  $H(\pi)$ untuk eksplorasi, *potential-based reward shaping* yang mempertahankan kebijakan optimal, dan
  normalisasi fitur daring Welford.

### 2.4 Penelitian Terkait
- Ringkasan singkat studi terdahulu untuk menegaskan posisi penelitian ini:
  - pemanfaatan konektom biologis / *spiking neural network* beku (*reservoir*) untuk kontrol atau navigasi;
  - penerapan metode *policy gradient* pada permainan *puzzle* diskrit seperti Sokoban.

---

## III. Metodologi Penelitian

### 3.1 Arsitektur Sistem Keseluruhan
- Penjelasan alur pemrosesan *end-to-end*:
  `State Sokoban -> Encoder Retina (4 Channel) -> Jaringan Neuron Fruit Fly (Frozen LIF) -> Vektor Aktivitas Spike & Normalisasi Welford -> Masked Linear Policy & Learned Linear Value Baseline -> Aksi`
- Sinyal *reward/advantage* hanya memperbarui kedua *head* linear; bobot konektom tidak diubah.

![Gambar 1](fig1_architecture.png)

> **Gambar 1.** Arsitektur sistem: *state* Sokoban dikodekan menjadi empat *channel* retina, diproses oleh
> konektom *fruit fly* beku (LIF), dinormalisasi secara daring (Welford), lalu dipetakan oleh *masked linear
> policy* dan *learned linear value baseline* menjadi aksi. Garis putus-putus menunjukkan jalur pembaruan
> bobot REINFORCE.

### 3.2 Perancangan Interaksi Agen dan Lingkungan Sokoban *(Menjawab Rumusan Masalah 2)*
1. **Representasi Keadaan (*State*)**:
   - Konversi papan Sokoban berukuran dinamis ($W \times H$) menjadi 4 *channel* biner: *wall*, *target*,
     *box*, dan *player*. Dengan cara ini status `*` dan `+` tetap terwakili secara terpisah.
   - Pemetaan ke pool fotoreseptor konektom secara *interleaved*: pool `R1–R6` dibagi untuk *wall* dan
     *target*, sedangkan pool `R8` dibagi untuk *box* dan *player* (Gambar 2).

   ![Gambar 2](fig2_state_channels.png)

   > **Gambar 2.** Konversi papan Sokoban (level01) menjadi empat *channel* biner dan pemetaannya ke pool
   > fotoreseptor konektom: R1–R6 (697 *wall* / 697 *target*) dan R8 (665 *box* / 664 *player*), dibagi
   > secara *interleaved*.

2. **Pemilihan Tindakan (*Action*)**:
   - Ruang aksi diskrit 4 arah (`Up`, `Down`, `Left`, `Right`).
   - *Action masking* menyaring aksi ilegal (menabrak dinding atau mendorong kotak ke posisi ilegal) sebelum
     perhitungan *softmax* berskala temperatur.
   - Pengambilan keputusan bersifat *stochastic* saat pelatihan (untuk eksplorasi) dan *greedy* saat
     evaluasi.
3. **Pemberian Penghargaan (*Reward*)**:
   - Langkah legal ke *state* baru: `-1`.
   - Langkah kembali ke *state* sebelumnya / tidak berpindah: `-2`.
   - Level berhasil diselesaikan: `+100`.
   - Kondisi *deadlock* atau *loop* (kunjungan *state* mencapai batas `max_state_visits`): penalti `-10` dan
     episode berakhir.
   - *Potential-based reward shaping* saat pelatihan: $\gamma \Phi(s') - \Phi(s)$ dengan
     $\Phi(s) = -c \cdot d_{\min}(s)$. *Shaping* dinonaktifkan saat evaluasi murni.

### 3.3 Penerapan REINFORCE dengan Learned Linear Value Baseline pada Model Jaringan Neuron *Fruit Fly* *(Menjawab Rumusan Masalah 1)*
- **Ekstraksi Fitur Jaringan Neuron *Fruit Fly***:
  - Simulasi graf konektom beku `FLYGRAPH2` (164.606 neuron, 10.509.486 koneksi sinaptik bertanda
    neurotransmiter) selama $T$ *tick* LIF. Hasilnya adalah vektor laju *spike* pada 1.024 neuron *readout*
    (512 *descending* + 512 *VNC motor*).
  - Normalisasi fitur daring (*Welford running mean/variance*) untuk menstandarkan neuron aktif dan
    mengenolkan neuron diam/konstan.
- **Formulasi Policy dan Value Baseline**:
  - *Logit* kebijakan linear: $z = W x_t + b$, diikuti *masked softmax* dengan temperatur $\tau$.
  - Estimasi nilai *baseline* linear: $V(x_t) = w_v^\top x_t + b_v$.
  - Perhitungan *discounted return*:
    $$G_t = \sum_{k=t}^{T-1} \gamma^{k-t} r_k$$
  - Perhitungan *advantage*:
    $$A_t = G_t - V(x_t)$$
  - Pembaruan parameter per *batch* episode:
    - memaksimalkan $A_t \log \pi(a_t \mid x_t) + \beta H(\pi(\cdot \mid x_t))$;
    - meminimalkan galat kuadrat *value baseline* $\frac{1}{2}(V(x_t) - G_t)^2$.
- **Pseudocode / Diagram Alir Pelatihan**: ringkasan langkah iterasi episode, mulai dari reset level,
  *rollout*, penghitungan $G_t$ dan $A_t$, hingga pembaruan bobot *policy* dan *value baseline*.

### 3.4 Desain Eksperimen dan Skenario Pengujian
1. **Dataset Level Sokoban**:
   - 12 level (`level01`–`level12`) dengan variasi ukuran papan, jumlah kotak, dan panjang solusi
     (Tabel I).
   - Pembagian *seen*/*unseen*: 7 level latih (`level01`, `02`, `03`, `04`, `06`, `07`, `10`) dan 5 level
     uji (`level05`, `08`, `09`, `11`, `12`). Level *unseen* mencakup kategori Mudah, Sedang, dan Sulit.
   - Langkah optimal dihitung dengan BFS atas *state* (posisi pemain, posisi kotak) dan menjadi acuan
     efisiensi langkah.

   **Tabel I.** Spesifikasi 12 level Sokoban. Langkah optimal adalah jumlah langkah minimum menuju solusi
   (BFS). Split menunjukkan apakah level digunakan saat pelatihan (S, *seen*) atau hanya saat evaluasi
   (U, *unseen*).

   | Level | Ukuran ($W \times H$) | Sel non-dinding | Jumlah kotak | Langkah optimal (BFS) | Kategori kesulitan | Split |
   | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
   | level01 | 5 × 5 | 9 | 1 | 1 | Mudah | S |
   | level02 | 6 × 5 | 12 | 2 | 13 | Sulit | S |
   | level03 | 7 × 6 | 20 | 1 | 1 | Mudah | S |
   | level04 | 9 × 5 | 21 | 2 | 3 | Sedang | S |
   | level05 | 8 × 6 | 24 | 1 | 2 | Mudah | U |
   | level06 | 8 × 5 | 18 | 1 | 2 | Mudah | S |
   | level07 | 7 × 7 | 25 | 2 | 4 | Sedang | S |
   | level08 | 9 × 7 | 35 | 2 | 5 | Sedang | U |
   | level09 | 10 × 7 | 40 | 3 | 9 | Sulit | U |
   | level10 | 8 × 5 | 18 | 1 | 2 | Mudah | S |
   | level11 | 9 × 7 | 35 | 2 | 5 | Sedang | U |
   | level12 | 9 × 7 | 35 | 2 | 6 | Sedang | U |

   *Aturan kategori*: Mudah = 1 kotak; Sedang = 2 kotak dengan langkah optimal ≤ 6; Sulit = 3 kotak atau
   langkah optimal > 6.

2. **Konfigurasi Model dan Pembanding (*Baseline Comparison*)**:
   - Model utama: **Konektom *Fruit Fly*** (`connectome`, 1.024 *readout*).
   - Model pembanding: *Lightweight Random LIF* 64 neuron (`lw64`), *Lightweight Random LIF* 1.024 neuron
     (`lw1024`), dan kebijakan acak (*random policy*).
   - Untuk reproduktibilitas, setiap konfigurasi dijalankan dengan seed tetap. Eksperimen yang dilaporkan
     memakai 1 seed (seed 1); desain lengkap memakai 5 seed (1–5). Jumlah episode, batas langkah maksimum,
     dan *commit* kode dicatat di `experiment.json` setiap folder percobaan.
   - Evaluasi *greedy* bersifat deterministik: mengulang evaluasi dari *checkpoint* yang sama
     (`script2/replay_actions.sh`) menghasilkan keluaran yang identik per level.
3. **Skenario Variasi Parameter RL *(Menjawab Rumusan Masalah 4)***:
   - Variasi satu parameter per pengujian (*one-factor-at-a-time* melalui `fly sweep`), sementara parameter
     lain tetap pada nilai dasar (Tabel II):
     - *Learning rate* ($\alpha$): `0.0005`, `0.001`, `0.005`, `0.01`, `0.05`.
     - *Discount factor* ($\gamma$): `0.90`, `0.95`, `0.99`, `0.999`.
     - Strategi eksplorasi: koefisien entropi (`entropy_coef`: `0.0`, `0.01`, `0.05`) dan temperatur awal
       *softmax* (`temp_start`: `1.0`, `2.0`, `3.0` menuju `temp_end`).

   **Tabel II.** Konfigurasi dasar eksperimen dan rentang variasi parameter RL. Pada setiap pengujian
   sensitivitas hanya satu parameter yang diubah; parameter lain mengikuti nilai dasar.

   | Kelompok | Parameter | Simbol | Nilai dasar | Variasi (*one-factor-at-a-time*) |
   | :--- | :--- | :-: | :-: | :--- |
   | **Pelatihan** | Jumlah episode | $N_{ep}$ | 800 | – |
   | | Episode per *batch* | $B$ | 9 | – |
   | | Langkah maksimum per episode | $T_{max}$ | 100 | – |
   | | Batas kunjungan *state* | – | 50 | – |
   | | Skala *reward shaping* | $c$ | 2 | – |
   | | Seed | – | 1 (desain lengkap: 1–5) | – |
   | **Parameter RL (diuji)** | *Learning rate* | $\alpha$ | 0,001 | 0,0005 · 0,001 · 0,005 · 0,01 · 0,05 |
   | | *Discount factor* | $\gamma$ | 0,999 | 0,90 · 0,95 · 0,99 · 0,999 |
   | | Koefisien entropi | $\beta$ | 0,01 | 0,0 · 0,01 · 0,05 |
   | | Temperatur awal → akhir | $\tau_0 \to \tau_1$ | 2,0 → 0,5 | $\tau_0$ ∈ {1,0 · 2,0 · 3,0} |
   | **Jaringan neuron** | Mode jaringan | – | konektom | lw64 · lw1024 (pembanding) |
   | | *Tick* LIF per keputusan | $T$ | 48 | – |
   | | Arus stimulus | – | 0,5 | – |
   | | Ambang neuron | $\theta$ | 0,15 | – |
   | | Penguatan sinaptik | $g$ | 2,5 | – |
   | | Sinapsis minimum per koneksi | – | 3 | – |

### 3.5 Indikator Evaluasi Penelitian
Kinerja diukur pada seluruh level evaluasi (mode *greedy*, tanpa pembaruan bobot) berdasarkan lima indikator
berikut:

| No | Indikator | Pengukuran | Definisi Operasional dalam Eksperimen |
| :-: | :--- | :--- | :--- |
| 1 | **Tingkat keberhasilan** | Persentase level yang berhasil diselesaikan | $\frac{\text{jumlah level selesai}}{\text{total level evaluasi}} \times 100\%$ (`success_rate`) |
| 2 | **Efisiensi langkah** | Rata-rata jumlah langkah sampai tujuan tercapai | Rata-rata langkah pada level yang berhasil diselesaikan (`avg_steps_solved`), dilengkapi nilai minimum, maksimum, rata-rata seluruh level (`avg_steps_all`), dan rasio langkah agen terhadap langkah optimal BFS |
| 3 | **Konvergensi** | Jumlah episode yang dibutuhkan hingga performa stabil | Nomor episode ketika *rolling success rate* (jendela bergerak) bertahan stabil dalam toleransi $\pm 5\%$ terhadap performa akhir (`episodes_to_converge`) |
| 4 | **Efektivitas pelatihan** | Perubahan tingkat keberhasilan selama training | Selisih tingkat keberhasilan antara 20% episode akhir dan 20% episode awal ($\Delta \text{SR}$), didukung tren per kuartil pelatihan dan perubahan rata-rata *reward* |
| 5 | **Generalisasi** | Keberhasilan pada level yang belum pernah digunakan selama training | Tingkat keberhasilan pada himpunan level *unseen* dibandingkan level *seen* beserta selisihnya (*generalization gap*) |

---

## IV. Hasil dan Pembahasan

### 4.1 Karakteristik Jaringan Neuron *Fruit Fly*
- Struktur graf konektom hasil kompilasi MaleCNS v1.0: 164.606 neuron, 10.509.486 sinapsis, dan rata-rata
  *out-degree* ~63,85 (Tabel III).
- Distribusi neuron per region: *optic lobe* 62,74%, *central brain* 22,61%, *ventral nerve cord* 12,36%,
  *neck/descending-ascending* 2,26%, lainnya 0,03% (Gambar 3a).
- Neuron sensor per *channel*: 697 (*wall*), 697 (*target*), 665 (*box*), dan 664 (*player*).
- Dari 1.024 neuron *readout*, 902 neuron (88,1%) aktif (varians > 0) selama pelatihan. Sisanya, 122 neuron,
  diam dan dinolkan oleh normalisasi Welford, sehingga tidak ikut membentuk keputusan (Gambar 3b).
- Rata-rata laju *spike readout* per *tick* adalah 0,1498. Distribusinya sangat miring ke kanan: sebagian
  besar neuron menembak jarang, dan hanya sedikit yang menembak dengan laju lebih dari 0,5.

**Tabel III.** Statistik graf konektom MaleCNS v1.0 yang digunakan secara beku, beserta jumlah neuron sensor
per *channel* dan proporsi neuron *readout* yang aktif selama pelatihan.

| Aspek | Besaran | Nilai |
| :--- | :--- | :-: |
| **Struktur graf** | Jumlah neuron | 164.606 |
| | Jumlah koneksi sinaptik | 10.509.486 |
| | Rata-rata *out-degree* | 63,85 |
| | Proporsi neuron *optic lobe* / *central brain* / VNC / *neck* / lainnya | 62,74% / 22,61% / 12,36% / 2,26% / 0,03% |
| **Sensor (input)** | Neuron fotoreseptor R1–R6 (*wall* / *target*) | 697 / 697 |
| | Neuron fotoreseptor R8 (*box* / *player*) | 665 / 664 |
| **Readout (output)** | Neuron *descending* + VNC motor | 512 + 512 = 1.024 |
| | Neuron *readout* aktif (varians > 0) selama pelatihan | 902 (88,1%) |
| | Rata-rata laju *spike readout* per *tick* | 0,1498 |

![Gambar 3](fig3_connectome.png)

> **Gambar 3.** Karakteristik konektom: (a) distribusi 164.606 neuron per region anatomi; (b) histogram
> laju *spike* rata-rata 1.024 neuron *readout* selama pelatihan (902 aktif, 122 diam).

### 4.2 Evaluasi Kinerja Model pada Game Sokoban *(Menjawab Rumusan Masalah 3)*

#### 4.2.1 Analisis Proses Pelatihan (Efektivitas Pelatihan & Konvergensi)
- *Rolling success rate* latih (jendela 20 episode) berfluktuasi di rentang 10–50% sepanjang 800 episode.
  Ketiga model tidak menunjukkan tren naik yang jelas (Gambar 4a). Seluruh kurva berada di atas SR
  kebijakan acak (22,25%) hanya sebagian waktu.
- Episode konvergensi (kriteria ±5% terhadap performa akhir) adalah 794 (konektom), 795 (LW-64), dan
  775 (LW-1024) dari 800 episode. Kriteria baru terpenuhi di ujung pelatihan, artinya **belum ada model yang
  mencapai performa stabil**. Pada uji variasi parameter (Bagian 4.3), *learning rate* lebih besar
  ($\alpha$ = 0,01) menaikkan $\Delta$SR menjadi +31,25 poin, tetapi konvergensi tetap baru tercapai di
  akhir pelatihan.
- Efektivitas pelatihan (Gambar 4c), SR 20% episode awal → 20% episode akhir:
  - konektom: 29,38% → 29,38% ($\Delta$SR = 0,00 poin);
  - LW-64: 33,75% → 28,75% ($\Delta$SR = −5,00 poin);
  - LW-1024: 27,50% → 31,88% ($\Delta$SR = +4,38 poin).

  Per kuartil, SR latih konektom 28,5 / 29,0 / 35,5 / 28,0%. Puncaknya ada di kuartil ketiga, lalu turun
  kembali.
- Rata-rata *reward* latih (dengan *shaping*) naik sedikit untuk konektom (+1,34) dan LW-1024 (+11,23),
  tetapi turun untuk LW-64 (−11,00). *Reward* tetap sangat berisik antar episode (Gambar 4b).
- Komposisi akhir episode latih konektom (Gambar 5) hampir tidak berubah dari Q1 ke Q4. Tiap kuartil
  terdiri atas ±40% *deadlock*, ±30% berhasil, dan ±30% *timeout*. Tidak ada satu pun episode latih yang
  berakhir *loop* (dari 800 episode: 242 berhasil, 325 *deadlock*, 233 *timeout*). Kebijakan stokastik
  (temperatur 2,0 → 0,5) jarang mengunjungi *state* yang sama sampai 50 kali, sehingga kegagalan saat latih
  didominasi *deadlock*.

![Gambar 4](fig4_learning_curves.png)

> **Gambar 4.** Kurva pembelajaran tiga model (800 episode, seed 1): (a) tingkat keberhasilan latih dan
> (b) *reward* latih (dengan *shaping*), keduanya rata-rata bergerak 20 episode. Garis titik-titik
> horizontal adalah SR kebijakan acak, dan garis putus-putus vertikal menandai episode konvergensi tiap
> model. (c) Tingkat keberhasilan latih per kuartil pelatihan (Q1–Q4, masing-masing 200 episode).

![Gambar 5](fig5_failure_composition.png)

> **Gambar 5 *(opsional)*.** Komposisi akhir episode latih per kuartil pelatihan untuk (a) Konektom,
> (b) LW-64, dan (c) LW-1024. Angka di dalam batang adalah persentase episode. B = berhasil,
> D = *deadlock*, L = *loop*, T = *timeout*.

#### 4.2.2 Perbandingan Kinerja Evaluasi (Keberhasilan, Efisiensi Langkah, dan Generalisasi)
- **Keberhasilan**: model konektom menyelesaikan level terbanyak, 5 dari 12 (41,67%). Pembandingnya:
  LW-1024 4 level (33,33%), LW-64 3 level (25,00%), dan rata-rata kebijakan acak 22,25% (Tabel IV,
  Gambar 6a).
- **Efisiensi langkah**: setiap level yang berhasil diselesaikan, oleh model mana pun, ditempuh dengan
  jumlah langkah persis sama dengan solusi optimal BFS (rasio 1,00). Pada Gambar 6b, tinggi batang tiap model
  sama dengan batang Optimal (BFS). Sebaliknya, rata-rata
  langkah di semua level tinggi: 58,75 untuk konektom. Penyebabnya, level yang gagal hampir selalu
  menghabiskan 98–100 langkah.
- **Pola keberhasilan**: keberhasilan terkonsentrasi pada level *seen* yang solusinya pendek (1–3 langkah).
  Model konektom menyelesaikan kelima level tersebut (level01, 03, 06, 10, 04), termasuk level04 yang berisi
  2 kotak. Level *seen* dengan solusi lebih panjang, yaitu level07 (4 langkah) dan level02 (13 langkah),
  berakhir *timeout* (Tabel V, Gambar 6c).
- **Generalisasi**: tidak ada model terlatih yang menyelesaikan level *unseen* (SR *unseen* 0% untuk
  ketiganya). *Generalization gap* konektom 71,43 poin, LW-1024 57,14 poin, dan LW-64 42,86 poin. Kebijakan
  acak justru mencapai SR *unseen* 11,60%; contohnya level05 (1 kotak, optimal 2 langkah) diselesaikan dalam
  40% episode acak. Artinya, kebijakan *greedy* yang dipelajari menghafal level latih dan **lebih buruk
  daripada acak** pada level baru.
- **Mode kegagalan saat evaluasi**: kegagalan *greedy* berupa *loop* (L) dan *timeout* (T), hampir tidak
  pernah *deadlock*; satu-satunya *deadlock* adalah LW-64 di level04. Ini kebalikan dari pelatihan, yang
  didominasi *deadlock*. Kebijakan deterministik cenderung berosilasi di antara beberapa *state* alih-alih
  mendorong kotak ke posisi terkunci.
- **Biaya komputasi**: total waktu latih model konektom 1.091,6 s, yaitu ±455× LW-64 (2,4 s) dan ±31×
  LW-1024 (35,2 s). Waktu inferensinya 20,9 ms per langkah, dibandingkan 0,07 ms dan 1,21 ms. Selisih ini
  adalah harga simulasi 164.606 neuron × 48 *tick* per keputusan.

**Tabel IV.** Ringkasan kinerja model berdasarkan lima indikator evaluasi (mode *greedy*, tanpa pembaruan
bobot; 1 seed). Nilai terbaik di antara model terlatih dicetak tebal. Kebijakan acak tidak dilatih, sehingga
indikator 3–4 tidak berlaku; nilainya adalah rata-rata 100 episode acak per level.

| Indikator | Metrik | Konektom | LW-64 | LW-1024 | Acak |
| :--- | :--- | :-: | :-: | :-: | :-: |
| 1. Tingkat keberhasilan ↑ | SR seluruh level (%) | **41,67** | 25,00 | 33,33 | 22,25 |
| 2. Efisiensi langkah ↓ | Rata-rata langkah (level berhasil) | 1,80 | **1,33** | 1,50 | – |
| | Rasio langkah / optimal | **1,00** | **1,00** | **1,00** | – |
| | Rata-rata langkah (semua level) | **58,75** | 66,58 | 67,17 | 63,47 |
| 3. Konvergensi ↓ | Episode hingga stabil (±5%) | 794 | 795 | **775** | – |
| 4. Efektivitas pelatihan ↑ | SR 20% awal → 20% akhir (%) | 29,38 → 29,38 | 33,75 → 28,75 | 27,50 → 31,88 | – |
| | $\Delta$SR (poin %) | 0,00 | −5,00 | **+4,38** | – |
| | $\Delta$ rata-rata *reward* latih (dengan *shaping*) | +1,34 | −11,00 | **+11,23** | – |
| 5. Generalisasi | SR *seen* (%) ↑ | **71,43** | 42,86 | 57,14 | 29,86 |
| | SR *unseen* (%) ↑ | 0,00 | 0,00 | 0,00 | 11,60 |
| | *Generalization gap* (poin %) ↓ | 71,43 | **42,86** | 57,14 | 18,26 |
| Biaya komputasi | Waktu latih total (s) ↓ | 1.091,6 | **2,4** | 35,2 | – |
| | Waktu inferensi per langkah (ms) ↓ | 20,875 | **0,070** | 1,212 | – |
| | Dimensi fitur $d$ | 1.024 | 64 | 1.024 | – |

*Catatan*: rata-rata langkah pada level berhasil (1,33–1,80) tidak bisa dibandingkan langsung antar model,
karena tiap model berhasil di himpunan level yang berbeda. Gunakan rasio langkah/optimal.

**Tabel V.** Hasil evaluasi per level (1 seed). Sel berisi `kode hasil (jumlah langkah)`: B = berhasil,
D = *deadlock*, L = *loop*, T = *timeout*. Kolom Optimal adalah langkah minimum (BFS), dan kolom Acak adalah
SR dari 100 episode acak. Baris diurutkan menurut jumlah kotak, lalu langkah optimal.

| Split | Level | Kotak | Optimal | Konektom | LW-64 | LW-1024 | Acak (SR %) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| *Seen* | level01 | 1 | 1 | B (1) | B (1) | B (1) | 61 |
| | level03 | 1 | 1 | B (1) | B (1) | B (1) | 60 |
| | level06 | 1 | 2 | B (2) | B (2) | B (2) | 33 |
| | level10 | 1 | 2 | B (2) | L (100) | B (2) | 35 |
| | level04 | 2 | 3 | B (3) | D (5) | L (100) | 10 |
| | level07 | 2 | 4 | T (100) | L (98) | L (100) | 9 |
| | level02 | 2 | 13 | T (100) | L (98) | T (100) | 1 |
| *Unseen* | level05 | 1 | 2 | L (98) | T (100) | T (100) | 40 |
| | level08 | 2 | 5 | T (100) | L (98) | T (100) | 8 |
| | level11 | 2 | 5 | T (100) | L (98) | L (100) | 4 |
| | level12 | 2 | 6 | L (100) | L (98) | T (100) | 6 |
| | level09 | 3 | 9 | L (98) | T (100) | L (100) | 0 |
| **Total berhasil** | | | | **5/12** | 3/12 | 4/12 | 22,2 |

![Gambar 6](fig6_evaluation.png)

> **Gambar 6.** Kinerja evaluasi *greedy* (seed 1): (a) tingkat keberhasilan pada level *seen* (7, batang
> penuh) dan *unseen* (5, batang berarsir) per model; (b) jumlah langkah agen dibandingkan langkah optimal
> BFS pada level yang berhasil diselesaikan, dengan tanda × untuk model yang gagal di level tersebut;
> (c) hasil per level (B = berhasil, D = *deadlock*, L = *loop*, T = *timeout*). Baris Acak pada (c)
> menunjukkan SR kebijakan acak (%), dan garis vertikal tebal memisahkan level *seen* dan *unseen*.

### 4.3 Analisis Pengaruh Variasi Parameter Reinforcement Learning *(Menjawab Rumusan Masalah 4)*

Setiap baris Tabel VI adalah satu run pelatihan model konektom (800 episode, seed 1, 7 level latih) dengan
hanya satu parameter yang diubah dari nilai dasar. Run dengan nilai dasar menghasilkan angka yang identik
dengan eksperimen utama (Tabel IV): SR 41,67%, $\Delta$SR 0, konvergensi episode 794. Ini menegaskan bahwa
pelatihan dan evaluasi bersifat deterministik untuk seed yang sama.

- **Pengaruh *Learning Rate* ($\alpha$)** (Gambar 7a): parameter yang paling sensitif. SR evaluasi
  bergerak antara 16,67% dan 50,00%.
  - $\alpha$ ≤ 0,005: SR evaluasi sama dengan nilai dasar (41,67%), tetapi $\Delta$SR naik dari −3,75 poin
    ($\alpha$ = 0,0005) menjadi +20,00 poin ($\alpha$ = 0,005). Artinya *learning rate* dasar 0,001 terlalu
    kecil untuk mengubah kebijakan dalam 800 episode.
  - $\alpha$ = 0,01: hasil terbaik di semua indikator latih, yaitu SR 50,00%, *seen* 85,71%, dan
    $\Delta$SR +31,25 poin. Agen untuk pertama kalinya menyelesaikan level07 (2 kotak, 4 langkah optimal).
  - $\alpha$ = 0,05: kinerja runtuh menjadi SR 16,67%; hanya level04 dan level10 yang terselesaikan. Ini
    tanda pembaruan *policy* yang terlalu besar dan tidak stabil.
- **Pengaruh *Discount Factor* ($\gamma$)** (Gambar 7b): satu-satunya parameter yang memengaruhi
  generalisasi.
  - $\gamma$ = 0,90 dan 0,95: SR 50,00% dengan SR *unseen* 20,00%. Agen menyelesaikan level08 (*unseen*,
    2 kotak) dalam 7 langkah, dibandingkan optimal 5 langkah; ini satu-satunya solusi tidak optimal di
    seluruh eksperimen. *Generalization gap* turun dari 71,43 menjadi 51,43 poin.
  - $\gamma$ = 0,99: hasil terburuk (SR 33,33%; level04 tidak lagi terselesaikan).
  - Hubungan dengan $\gamma$ tidak monoton. Horizon efektif pendek ($1/(1-\gamma)$ ≈ 10–20 langkah)
    sebanding dengan panjang solusi level uji (≤ 13 langkah), sehingga *return* lebih terfokus pada
    *reward* dekat dan variansnya lebih kecil.
- **Pengaruh Strategi Eksplorasi** (Gambar 7c–d): koefisien entropi ($\beta$ = 0; 0,01; 0,05) dan
  temperatur awal ($\tau_0$ = 1; 2; 3) **tidak mengubah hasil evaluasi *greedy*** sama sekali. Ketiga nilai
  menyelesaikan lima level yang sama (SR 41,67%). Pengaruhnya hanya terlihat pada dinamika latih:
  $\Delta$SR −2,50 sampai +8,13 poin dan episode konvergen 786–794. Ini sejalan dengan pengamatan bahwa
  gradien entropi mendekati nol selama kebijakan masih hampir seragam. Karena $\alpha$ dasar kecil,
  perbedaan eksplorasi tidak sempat terakumulasi menjadi kebijakan yang berbeda.
- **Konfigurasi terbaik**: $\alpha$ = 0,01 untuk keberhasilan pada level latih dan efektivitas pelatihan;
  $\gamma$ = 0,90–0,95 untuk generalisasi. Kombinasi keduanya belum diuji, karena desain *one-factor-at-a-time*
  tidak menangkap interaksi antarparameter.
- **Konvergensi**: episode konvergen tetap 765–797 pada semua variasi, jadi tidak ada konfigurasi yang
  stabil sebelum akhir pelatihan.

**Tabel VI.** Pengaruh variasi parameter RL terhadap indikator kinerja model konektom (800 episode,
1 seed per nilai). ★ menandai nilai dasar. Hanya satu parameter yang diubah per baris. Langkah (berhasil)
adalah rata-rata langkah pada level yang berhasil diselesaikan.

| Parameter | Nilai | SR (%) ↑ | SR *seen* (%) ↑ | SR *unseen* (%) ↑ | Langkah (berhasil) | Episode konvergen ↓ | $\Delta$SR (poin) ↑ |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| $\alpha$ | 0,0005 | 41,67 | 71,43 | 0,00 | 1,80 | 797 | −3,75 |
| | 0,001 ★ | 41,67 | 71,43 | 0,00 | 1,80 | 794 | 0,00 |
| | 0,005 | 41,67 | 71,43 | 0,00 | 1,80 | 789 | +20,00 |
| | 0,01 | **50,00** | **85,71** | 0,00 | 2,17 | 794 | **+31,25** |
| | 0,05 | 16,67 | 28,57 | 0,00 | 2,50 | 765 | +5,00 |
| $\gamma$ | 0,90 | **50,00** | 71,43 | **20,00** | 2,67 | 797 | +9,38 |
| | 0,95 | **50,00** | 71,43 | **20,00** | 2,67 | 779 | +5,63 |
| | 0,99 | 33,33 | 57,14 | 0,00 | 1,50 | 788 | +8,13 |
| | 0,999 ★ | 41,67 | 71,43 | 0,00 | 1,80 | 794 | 0,00 |
| $\beta$ (entropi) | 0 | 41,67 | 71,43 | 0,00 | 1,80 | 794 | 0,00 |
| | 0,01 ★ | 41,67 | 71,43 | 0,00 | 1,80 | 794 | 0,00 |
| | 0,05 | 41,67 | 71,43 | 0,00 | 1,80 | 792 | +0,63 |
| $\tau_0$ (temperatur) | 1,0 | 41,67 | 71,43 | 0,00 | 1,80 | 786 | +8,13 |
| | 2,0 ★ | 41,67 | 71,43 | 0,00 | 1,80 | 794 | 0,00 |
| | 3,0 | 41,67 | 71,43 | 0,00 | 1,80 | 791 | −2,50 |

*Catatan*: kenaikan rata-rata langkah pada $\alpha$ = 0,01 (2,17) dan $\gamma$ = 0,90–0,95 (2,67)
disebabkan bertambahnya level yang lebih panjang yang berhasil diselesaikan (level07 dengan optimal 4 dan
level08 dengan 7 langkah vs optimal 5), bukan penurunan efisiensi pada level yang sama.

![Gambar 7](fig7_sensitivity.png)

> **Gambar 7.** Sensitivitas tingkat keberhasilan model konektom terhadap (a) *learning rate* $\alpha$,
> (b) *discount factor* $\gamma$, (c) koefisien entropi $\beta$, dan (d) temperatur awal *softmax* $\tau_0$.
> Garis padat = semua level, putus-putus = *seen*, titik-titik = *unseen*. Garis vertikal titik-titik
> menandai nilai dasar; hanya satu parameter yang diubah pada setiap panel.

### 4.4 Pembahasan Umum dan Keterbatasan
- **Konektom vs jaringan acak**: dengan dimensi fitur yang sama (1.024), representasi konektom beku
  menyelesaikan satu level lebih banyak daripada LW-1024 (5 vs 4). Selisihnya ada di level04, level *seen*
  dengan 2 kotak. Keunggulan ini hanya terlihat pada level latih; pada level baru kedua model sama-sama 0%.
  Dengan hanya 1 seed dan 12 level, selisih satu level belum bisa disebut signifikan. Kesimpulan
  perbandingan model perlu dikonfirmasi dengan 5 seed.
- **Memorisasi dan *generalization gap***: semua model terlatih lebih buruk daripada kebijakan acak pada
  level *unseen*. Ada dua dugaan penyebab:
  - *policy* linear tanpa memori/rekurensi memetakan pola *spike* langsung ke aksi, sehingga yang
    dipelajari adalah asosiasi papan tertentu → aksi tertentu, bukan aturan mendorong kotak;
  - kebijakan *greedy* deterministik terjebak dalam osilasi (*loop*/*timeout*) begitu menemui papan yang
    tidak dikenal, sedangkan kebijakan acak tetap menjelajah.
- **Batas horizon**: keberhasilan berhenti pada solusi ≤ 3 langkah. Level dengan solusi ≥ 4 langkah tidak
  pernah terselesaikan, termasuk level *seen* level07 (4 langkah) dan level02 (13 langkah). Ini sejalan
  dengan efektivitas pelatihan yang datar: sinyal *reward* +100 jarang muncul pada level panjang, sehingga
  gradien REINFORCE di sana didominasi penalti langkah.
- **Perilaku kebijakan** (Gambar 8): pada level04 (*seen*), agen mendorong dua kotak ke target dalam
  3 langkah optimal. Pada level05 (*unseen*, 1 kotak, optimal 2 langkah), agen bergerak naik-turun di
  sel yang sama tanpa pernah menyentuh kotak sampai batas kunjungan *state* tercapai (*loop*, 98 langkah).
- **Biaya komputasi**: simulasi 164.606 neuron × 48 *tick* membuat inferensi konektom ±17× lebih lambat
  daripada LW-1024 dan ±300× lebih lambat daripada LW-64 (Tabel IV). Pada kinerja yang setara, biaya ini
  menjadi pertimbangan utama.
- **Keterbatasan eksperimen**:
  - semua hasil, termasuk uji variasi parameter, berasal dari 1 seed, sehingga selisih satu level (8,33 poin
    SR) belum bisa diuji signifikansinya;
  - uji variasi bersifat *one-factor-at-a-time*, sehingga interaksi $\alpha$ × $\gamma$ belum diketahui;
  - kurva *reward* masih memakai *reward* dengan *shaping*.

  Ketiganya ditangani dengan menjalankan ulang `script2/run_experiment.sh` (`SEEDS="1 2 3 4 5"`,
  `SWEEP=1 SWEEP_SEEDS="1 2 3 4 5"`), serta percobaan baru dengan konfigurasi gabungan.

![Gambar 8](fig8_trajectories.png)

> **Gambar 8 *(opsional)*.** Lintasan *greedy* model konektom: (a) level04 (*seen*) diselesaikan dalam
> 3 langkah optimal (kotak hijau = kotak di target); (b) level05 (*unseen*) berakhir *loop* setelah
> 98 langkah tanpa menyentuh kotak. Garis biru adalah jejak pemain sejak cuplikan sebelumnya.

---

## V. Kesimpulan dan Saran

### 5.1 Kesimpulan
Disusun untuk menjawab langsung keempat rumusan masalah dan tujuan penelitian:
1. **Penerapan REINFORCE + Learned Linear Value Baseline**: Algoritma REINFORCE dengan *learned linear value
   baseline* berhasil diterapkan di atas model jaringan neuron *Fruit Fly* beku. Yang dilatih secara
   *on-policy* per *batch* episode hanya bobot *linear policy* empat aksi dan *value head*.
2. **Desain Interaksi Agen–Lingkungan**: Mekanisme berikut memungkinkan agen belajar dan dievaluasi lintas
   dimensi papan Sokoban (5 × 5 hingga 10 × 7):
   - integrasi *state* 4-*channel* dinamis ke pool fotoreseptor (`R1–R6` dan `R8`);
   - *masked action* 4 arah;
   - skema *reward*, termasuk penalti *deadlock*/*loop* dan *potential-based shaping*.
3. **Kinerja Model**: model konektom mencapai SR 41,67% (5/12 level; *seen* 71,43%, *unseen* 0%;
   *gap* 71,43 poin %). Pembandingnya: LW-64 25,00%, LW-1024 33,33%, dan kebijakan acak 22,25% (Tabel IV).
   - Setiap level yang berhasil ditempuh dengan langkah optimal (rasio 1,00).
   - Dengan nilai dasar, pelatihan belum efektif: $\Delta$SR 0 poin %, dan kriteria konvergensi baru
     terpenuhi di episode 794 dari 800.
   - Keberhasilan terbatas pada level latih dengan solusi ≤ 3 langkah. Pada level *unseen* semua model
     terlatih kalah dari kebijakan acak (11,60%).
4. **Pengaruh Variasi Parameter RL** (Tabel VI, Gambar 7):
   - *Learning rate* adalah parameter paling sensitif (SR 16,67–50,00%). $\alpha$ = 0,01 memberikan SR
     tertinggi (50,00%; *seen* 85,71%) dan efektivitas pelatihan terbaik ($\Delta$SR +31,25 poin), sedangkan
     $\alpha$ = 0,05 membuat pelatihan tidak stabil (SR 16,67%).
   - *Discount factor* $\gamma$ = 0,90–0,95 adalah satu-satunya pengaturan yang menghasilkan keberhasilan
     pada level *unseen* (20,00%; level08), dan memperkecil *generalization gap* dari 71,43 menjadi
     51,43 poin.
   - Koefisien entropi dan temperatur awal *softmax* tidak mengubah hasil evaluasi pada rentang yang diuji.
   - Tidak ada konfigurasi yang konvergen sebelum episode 765.

### 5.2 Saran untuk Penelitian Selanjutnya
- Eksplorasi *readout* non-linear (misalnya MLP satu lapis tersembunyi atau *recurrent head*) dan *temporal
  feature windowing* untuk meningkatkan kemampuan penyelesaian level multi-kotak dan generalisasi *unseen*.
- Penerapan kurikulum level (*curriculum learning*) dan augmentasi/generasi level Sokoban secara prosedural
  untuk memperkecil *generalization gap*.
- Menguji kombinasi $\alpha$ = 0,01 dan $\gamma$ = 0,90–0,95 dengan 5 seed, serta pelatihan lebih panjang
  dari 800 episode, karena tidak ada konfigurasi yang konvergen sebelum akhir pelatihan.
- Perbandingan dengan algoritma *actor-critic* lainnya (seperti A2C/PPO) dan optimasi akselerasi simulasi
  konektom (paralelisasi/GPU).

---

## Daftar Pustaka / Referensi

### Referensi Utama (Sesuai Dasar Penelitian)
1. Google Research. *A Connectomics Milestone: Mapping the Complete Male Fruit Fly Brain*. Google Research Blog. Tersedia di: https://research.google/blog/a-connectomics-milestone-mapping-the-complete-male-fruit-fly-brain/
2. Wikipedia Contributors. *Reinforcement learning*. Wikipedia, The Free Encyclopedia. Tersedia di: https://en.wikipedia.org/wiki/Reinforcement_learning
3. Wikipedia Contributors. *Sokoban*. Wikipedia, The Free Encyclopedia. Tersedia di: https://en.wikipedia.org/wiki/Sokoban
4. Empire. *fruit-fly: Fruit Fly Connectome Simulation Repository*. GitHub. Tersedia di: https://github.com/empire/fruit-fly

### Rekomendasi Referensi Akademik Pendukung *(Opsional untuk Memperkuat Naskah Jurnal)*
5. Williams, R. J. (1992). Simple statistical gradient-following algorithms for connectionist reinforcement learning. *Machine Learning*, 8(3–4), 229–256. *(Rujukan primer algoritma REINFORCE)*
6. Sutton, R. S., & Barto, A. G. (2018). *Reinforcement Learning: An Introduction* (2nd ed.). MIT Press. *(Rujukan primer RL dan policy gradient dengan baseline)*
7. Ng, A. Y., Harada, D., & Russell, S. (1999). Policy invariance under reward transformations: Theory and application to reward shaping. *Proceedings of the 16th International Conference on Machine Learning (ICML)*, 278–287. *(Rujukan primer potential-based reward shaping)*
8. Janelia FlyEM & Google Research. *MaleCNS v1.0 Drosophila Connectome Dataset* (`gs://flyem-male-cns`). *(Rujukan primer dataset konektom yang digunakan)*
9. Culberson, J. (1999). Sokoban is PSPACE-complete. *Proceedings in Informatics 4: Fun With Algorithms*, Carleton Scientific, 65–76. *(Rujukan kompleksitas Sokoban, Bagian 1.1 dan 2.2)*
10. Welford, B. P. (1962). Note on a method for calculating corrected sums of squares and products. *Technometrics*, 4(3), 419–420. *(Rujukan normalisasi fitur daring, Bagian 3.3)*
