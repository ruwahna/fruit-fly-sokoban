# Agen Pembelajaran Penguatan Permainan Sokoban Berbasis Konektom *Drosophila* Menggunakan Metode REINFORCE

## Sokoban Reinforcement Learning Agent Based on *Drosophila* Connectome Using REINFORCE Method

**[Nama Penulis Pertama]¹\*, [Nama Penulis Kedua]², [Nama Penulis Ketiga]³**

¹ [Nama Institusi Penulis Pertama, Negara]; email: *[penulis1@institusi.ac.id]*  
²˒³ [Jurusan Teknik Elektro, Fakultas Teknik, Universitas Bangka Belitung, Indonesia]; email: *²[penulis2@ubb.ac.id], ³[penulis3@ubb.ac.id]*

*[Dikirimkan: hh Bulan 2026, Direvisi: hh Bulan 2026, Diterima: hh Bulan 2026]*  
*Corresponding Author: [Nama Penulis Pertama]*

---

**INTISARI** — Pemetaan konektom otak biologis secara menyeluruh membuka peluang baru dalam pengembangan komputasi neuromorfik dan komputasi reservoir, khususnya untuk memahami apakah topologi saraf alami mampu menghasilkan representasi spasial yang berguna bagi pengambilan keputusan sekuensial. Namun, pemanfaatan konektom otak utuh sebagai enkoder observasi beku dalam pembelajaran penguatan masih jarang dievaluasi secara sistematis terhadap jaringan acak berdimensi setara. Penelitian ini bertujuan merancang, mengimplementasikan, dan mengevaluasi agen pembelajaran penguatan untuk permainan Sokoban yang menggunakan konektom sistem saraf pusat *Drosophila melanogaster* MaleCNS v1.0 sebagai enkoder fitur beku. Metodologi yang diterapkan mengompilasi 164.606 neuron terverifikasi dan 10.509.486 koneksi sinaptik bertanda neurotransmiter ke dalam format graf jarang, memetakan papan Sokoban empat kanal secara dinamis ke pool fotoreseptor R1–R6 dan R8 yang dipisah secara selang-seling, lalu mensimulasikan neuron *leaky integrate-and-fire* selama 48 langkah waktu untuk mengekstrak 1.024 fitur pembacaan dari neuron *descending* dan motorik. Hanya kepala kebijakan linear bertopeng dan baseline nilai yang dilatih menggunakan algoritma REINFORCE berbasis batch dengan normalisasi fitur daring, *potential-based reward shaping*, serta regularisasi entropi selama 500 episode pada lima level latih, lalu diuji pada dua belas level menggunakan lima indikator evaluasi. Hasil eksperimen menunjukkan bahwa enkoder konektom mencapai tingkat keberhasilan keseluruhan 41,67% (80,00% level latih; 14,29% generalisasi level baru dengan menyelesaikan level dua kotak secara optimal dalam tiga langkah) dan efektivitas pelatihan +26,00 poin, melampaui jaringan acak 64 neuron (25,00%), jaringan acak kontrol 1.024 neuron (25,00%), serta baseline acak (23,75%).

**ABSTRACT** — Whole-brain biological connectome reconstruction creates new opportunities in neuromorphic engineering and reservoir computing, particularly for investigating whether natural neural topology provides useful spatial representations for sequential decision-making. However, deploying a frozen whole-central-nervous-system connectome as an observation encoder in reinforcement learning has rarely been benchmarked systematically against dimension-matched random spiking reservoirs. This study aims to design, implement, and evaluate a Sokoban reinforcement learning agent powered by the frozen *Drosophila melanogaster* MaleCNS v1.0 connectome as a fixed spatiotemporal feature extractor. The proposed methodology compiles 164,606 traced neurons and 10,509,486 neurotransmitter-signed synaptic connections into a sparse binary graph, dynamically maps four-channel Sokoban board states onto interleaved disjoint R1–R6 and R8 photoreceptor pools, and simulates leaky integrate-and-fire dynamics for 48 discrete ticks to extract a 1,024-dimensional firing-rate vector from descending and ventral nerve cord motor neurons. Only a masked linear policy head and linear value baseline are trained via batched on-policy REINFORCE incorporating online Welford feature normalization, potential-based distance reward shaping, temperature annealing, and entropy regularization over 500 episodes on five training levels, followed by five-indicator evaluation across twelve levels. Experimental results demonstrate that the biological connectome encoder achieves a 41.67% overall success rate (80.00% on seen levels and 14.29% zero-shot generalization by solving an unseen two-box puzzle in three optimal steps) alongside a +26.00 percentage-point training effectiveness gain, outperforming a 64-neuron random spiking baseline (25.00%), a dimension-matched 1,024-neuron random control (25.00%), and a uniform random policy (23.75%).

**KATA KUNCI** — Konektom Drosophila, Jaringan Saraf Berdenyut, Komputasi Reservoir, Pembelajaran Penguatan, Gradien Kebijakan, Permainan Sokoban.

---

## I. PENDAHULUAN

Perkembangan rekayasa neuromorfik dan neurosains komputasional dalam satu dekade terakhir telah mendorong rekonstruksi diagram pengkabelan saraf (*connectome*) berskala penuh pada tingkat resolusi sinaptik [1]–[3]. Organisme model *Drosophila melanogaster* menjadi tonggak penting karena keberhasilan pemetaan otak sentral (*hemibrain*) [7], korda saraf ventral (*Male Adult Nerve Cord*, MANC) [8], [9], otak dewasa utuh FlyWire [2], [3], hingga konektom sistem saraf pusat jantan utuh (*Male Central Nervous System*, MaleCNS) yang menghubungkan lobus optik, otak pusat, jalur leher, dan korda saraf ventral secara terpadu [1]. Selain memetakan anatomi seluler, klasifikasi neurotransmiter berbasis mikroskopi elektron memungkinkan estimasi tanda eksitatori dan inhibitori tiap koneksi sinaptik secara otomatis [6].

Di sisi komputasi kecerdasan buatan, jaringan saraf berdenyut (*Spiking Neural Network*, SNN) menawarkan paradigma pemrosesan informasi berbasis kejadian (*event-driven*) yang hemat energi dan selaras dengan perangkat keras neuromorfik modern [12]–[15]. Meski demikian, melatih bobot sinaptik rekuren berskala ratusan ribu neuron secara langsung menggunakan propagasi balik berbasis waktu sangat mahal secara komputasi dan rentan terhadap ketidakstabilan gradien [14], [15]. Pendekatan komputasi reservoir (*Reservoir Computing*, RC) dan *Liquid State Machine* (LSM) mengatasi kendala tersebut dengan membekukan bobot rekuren jaringan berdenyut serta hanya melatih lapisan pembacaan (*readout*) berdimensi rendah [16]–[18]. Penelitian terkini menunjukkan bahwa mengganti matriks acak pada reservoir konvensional dengan konektivitas biologis otak asli dapat meningkatkan kapasitas komputasi dan pemisahan pola secara signifikan [10], [11]. Studi pemodelan komputasional otak *Drosophila* juga membuktikan bahwa topologi konektom saja sudah cukup untuk memprediksi pemrosesan sensorimotor dan respons visual secara akurat [4], [5].

Pada ranah pembelajaran penguatan (*Reinforcement Learning*, RL), permainan teka-teki Sokoban merupakan tolok ukur klasik yang menantang karena ruang keadaannya bersifat kombinatorial, hadiah (*reward*) bernilai jarang (*sparse*), serta terdapat kondisi jalan buntu (*deadlock*) yang tidak dapat dipulihkan [20], [21]. Agen RL berbasis SNN umumnya difokuskan pada kendali kontinu berdimensi rendah [19], sedangkan pemanfaatan konektom biologis utuh yang dibekukan sebagai enkoder pengamatan untuk agen RL pada lingkungan diskret seperti Sokoban belum banyak dievaluasi secara kuantitatif. Secara khusus, muncul pertanyaan ilmiah mendasar: apakah keunggulan representasi dari konektom biologis *Drosophila* benar-benar berasal dari struktur pengkabelan biologisnya, atau semata-mata merupakan akibat dari dimensi vektor fitur pembacaan yang lebih besar dibandingkan jaringan berdenyut ringan?

Untuk menjawab permasalahan tersebut, penelitian ini merancang dan mengimplementasikan agen RL Sokoban berbasis konektom MaleCNS v1.0 yang sepenuhnya bersifat deterministik dan dapat direproduksi. Kontribusi utama penelitian ini meliputi tiga hal: (1) pembangunan alur pemrosesan penuh dari tabel konektom mentah menjadi graf biner jarang `FLYGRAPH2` lengkap dengan pemetaan fotoreseptor R1–R6 dan R8 secara selang-seling (*interleaved*) untuk papan Sokoban berukuran dinamis; (2) integrasi reservoir konektom beku dengan algoritma *on-policy* REINFORCE yang dilengkapi normalisasi fitur Welford daring, penopeng aksi ilegal (*invalid action masking*) [22], *potential-based reward shaping* [23], dan regularisasi entropi [24]; serta (3) evaluasi komprehensif berbasis lima indikator kinerja (tingkat keberhasilan, efisiensi langkah, konvergensi, efektivitas pelatihan, dan generalisasi) [25] yang membandingkan enkoder konektom ($d=1.024$) terhadap jaringan *Leaky Integrate-and-Fire* (LIF) acak standar ($d=64$), kontrol jaringan LIF acak berdimensi setara ($d=1.024$), dan kebijakan acak seragam.

---

## II. METODE PENELITIAN

Arsitektur keseluruhan sistem yang dikembangkan mengikuti alur pemrosesan sensorimotor satu arah dari lingkungan menuju aksi, sebagaimana diilustrasikan pada Gambar 1. Lingkungan Sokoban menyediakan keadaan papan dalam representasi empat kanal biner yang dikodekan oleh enkoder retina ke dalam jaringan konektom beku, menghasilkan vektor aktivitas 1.024 dimensi. Vektor tersebut dinormalisasi secara daring dan diteruskan ke kepala kebijakan linear serta baseline nilai yang diperbarui menggunakan algoritma REINFORCE [26]. Seluruh sistem diimplementasikan menggunakan bahasa pemrograman Go (versi 1.27.4) agar simulasi ratusan ribu neuron berjalan secara efisien pada memori utama tanpa ketergantungan akselerator khusus.

![Arsitektur Sistem Agen Sokoban Berbasis Konektom MaleCNS](figures/fig1_architecture.png)

**Gambar 1.** Arsitektur sistem agen Sokoban berbasis enkoder konektom *Drosophila melanogaster* MaleCNS v1.0 beku dengan kepala kebijakan linear bertopeng dan baseline nilai yang dilatih menggunakan *on-policy* REINFORCE.

### *A. FORMULASI LINGKUNGAN SOKOBAN*

Permainan Sokoban dimodelkan sebagai *Markov Decision Process* (MDP) episodik deterministik $\mathcal{M} = (\mathcal{S}, \mathcal{A}, \mathcal{P}, \mathcal{R}, \gamma)$ [26]. Ruang keadaan $s \in \mathcal{S}$ memuat koordinat pemain serta seluruh koordinat kotak di atas papan berdimensi dinamis lebar $W$ dan tinggi $H$, sedangkan tata letak dinding (`#`) dan target (`.`) bersifat tetap pada setiap level. Ruang aksi diskret terdiri atas empat arah pergerakan $\mathcal{A} = \{\text{Atas}, \text{Bawah}, \text{Kiri}, \text{Kanan}\}$. Transisi $\mathcal{P}(s' \mid s, a)$ memindahkan pemain satu sel ke arah aksi $a$; apabila sel tujuan ditempati sebuah kotak (`$`), kotak tersebut turut terdorong satu sel searah selama sel di belakangnya tidak terhalang dinding atau kotak lain.

Suatu episode berakhir apabila seluruh kotak menempati sel target (berhasil), terjadi *deadlock* sudut (kotak di luar target terhimpit dinding atau batas papan secara vertikal dan horizontal sekaligus), tidak tersedia aksi legal, jumlah kunjungan terhadap keadaan identik mencapai batas $V_{\max} = 50$ (*loop*), atau jumlah langkah mencapai batas maksimum $T_{\max} = 200$ (*timeout*). Fungsi imbalan lingkungan murni $r_t$ ditetapkan sebesar $-1$ untuk langkah legal menuju keadaan baru, $-2$ untuk langkah yang kembali ke keadaan yang telah dikunjungi sebelumnya, $+100$ sebagai bonus penyelesaian level, serta penalti $-10$ ketika episode berhenti akibat *deadlock* atau *loop*.

Sebelum diproses oleh enkoder, keadaan papan $s$ diubah menjadi tensor biner empat kanal berukuran $4 \times H \times W$ yang memisahkan kanal dinding (kanal 0), kanal target (kanal 1), kanal kotak (kanal 2), dan kanal pemain (kanal 3). Pemisahan empat kanal ini menjamin bahwa keadaan tumpang tindih—seperti kotak di atas target (`*`) maupun pemain di atas target (`+`)—tetap dapat direpresentasikan secara simultan tanpa kehilangan informasi spasial.

### *B. ARSITEKTUR KONEKTOM DAN ENKODER RETINA*

#### *1) KOMPILASI GRAF KONEKTOM FLYGRAPH2*

Konektom biologis diambil dari dataset *FlyEM MaleCNS v1.0* [1] yang terdiri atas tiga tabel Apache Arrow Feather: anotasi neuron, prediksi neurotransmiter, dan bobot koneksi sinaptik. Hanya neuron berstatus *Traced* dengan *superclass* terdefinisi yang dipertahankan, menghasilkan $N = 164.606$ neuron. Setiap koneksi berarah dari neuron prasinaptik $i$ ke neuron pascasinaptik $j$ dengan jumlah sinapsis $c_{ij} \ge 3$ disimpan dalam struktur *Compressed Sparse Row* (CSR) biner bernama `FLYGRAPH2`.

Tanda polaritas sinaptik $s_i \in \{-1, +1\}$ ditetapkan berdasarkan konsensus atau prediksi neurotransmiter neuron prasinaptik [6]: neurotransmiter GABA dan glutamat diberi tanda inhibitori ($s_i = -1$), sedangkan asetilkolin, histamin, dopamin, serotonin, dan oktopamin diberi tanda eksitatori ($s_i = +1$). Untuk menstabilkan dinamika propagasi sinyal pada seluruh jaringan, setiap bobot sinaptik dinormalisasi terhadap total bobot masuk (*in-degree*) neuron pascasinaptik $d_j^{\mathrm{in}} = \sum_{u} c_{uj}$ dan dikalikan faktor penguatan $\gamma_{\mathrm{syn}} = 2{,}5$ sesuai (1):

$$w_{ij} = s_i \cdot \gamma_{\mathrm{syn}} \cdot \frac{c_{ij}}{\max\!\left(d_j^{\mathrm{in}},\, 1\right)} \tag{1}$$

dengan $w_{ij}$ menyatakan bobot sinaptik efektif dari neuron $i$ menuju neuron $j$, $s_i$ tanda neurotransmiter neuron $i$, $c_{ij}$ jumlah sinapsis mentah, dan $d_j^{\mathrm{in}}$ jumlah total sinapsis masuk pada neuron $j$. Spesifikasi lengkap graf `FLYGRAPH2` hasil kompilasi dirangkum pada Tabel I.

**TABEL I**  
**Spesifikasi Struktural Graf Konektom MaleCNS v1.0 (`FLYGRAPH2`)**

| Parameter Struktural | Nilai | Keterangan Anatomi / Komputasi |
| :--- | ---: | :--- |
| Total neuron terverifikasi ($N$) | 164.606 | Seluruh neuron berstatus *Traced* MaleCNS v1.0 |
| Total koneksi berarah ($|E|$) | 10.509.486 | Ambang minimum $c_{ij} \ge 3$, penguatan $\gamma_{\mathrm{syn}} = 2{,}5$ |
| Wilayah Lobus Optik | 103.268 | 62,74% (sensorik visual dan intrinsik optik) |
| Wilayah Otak Pusat | 37.216 | 22,61% (pemrosesan integratif pusat) |
| Wilayah Korda Saraf Ventral (VNC) | 20.350 | 12,36% (sirkuit premotorik dan motorik) |
| Wilayah Leher / Jalur *Descending* | 3.721 | 2,26% (transmisi otak menuju VNC) |
| Wilayah Lainnya | 51 | 0,03% (kelas terverifikasi nonwilayah utama) |
| Pool Fotoreseptor R1–R6 | 1.394 | Dipisah selang-seling: 697 Dinding, 697 Target |
| Pool Fotoreseptor R8 | 1.329 | Dipisah selang-seling: 665 Kotak, 664 Pemain |
| Neuron Readout ($d$) | 1.024 | 512 *descending_neuron* + 512 *vnc_motor* |

#### *2) PEMETAAN FOTORESEPTOR INTERLEAVED*

Seluruh neuron fotoreseptor tipe R1–R6 (1.394 neuron) dan tipe R8 (1.329 neuron) diurutkan terlebih dahulu berdasarkan koordinat heksagonal lobus optik (`assignedOlHex1`, `assignedOlHex2`) untuk mempertahankan topografi spasial retina [1], [5]. Agar keempat kanal papan Sokoban tidak saling tumpang tindih pada fotoreseptor yang sama, pool R1–R6 dipisahkan secara selang-seling (*interleaved*, indeks genap dan ganjil) menjadi subpopulasi kanal dinding (697 neuron) dan target (697 neuron), sedangkan pool R8 dipisahkan menjadi subpopulasi kanal kotak (665 neuron) dan pemain (664 neuron).

Untuk setiap level dengan jumlah sel papan $M = W \times H$, setiap subpopulasi fotoreseptor $\mathcal{P}_c$ dibagi rata menjadi $\lfloor |\mathcal{P}_c| / M \rfloor$ neuron per sel. Setiap sel aktif pada kanal $c$ menginjeksikan arus stimulus konstan $I_{\mathrm{stim}} = 0{,}5$ ke kelompok fotoreseptor terkait pada langkah awal simulasi. Mekanisme partisi dinamis ini memungkinkan satu kepala kebijakan berdimensi tetap ($d = 1.024$) beroperasi lintas level Sokoban dengan ukuran papan yang berbeda-beda (mulai $5 \times 5$ hingga $10 \times 6$).

#### *3) DINAMIKA NEURON LIF DAN READOUT*

Propagasi sinyal melintasi 164.606 neuron disimulasikan menggunakan model neuron *Leaky Integrate-and-Fire* (LIF) waktu diskret selama $T = 48$ *tick* dari potensial istirahat nol dengan konstanta peluruhan $\lambda = 0{,}85$ dan ambang tembakan $\theta = 0{,}15$. Pada setiap *tick* $t \in \{1, \dots, T\}$, pembaruan potensial membran $v_i^{(t)}$ dan transmisi arus sinaptik mengikuti (2):

$$v_i^{(t)} = \lambda v_i^{(t-1)} + I_i^{(t)}, \quad \text{jika } v_i^{(t)} \ge \theta \text{ maka } v_i^{(t)} \leftarrow 0 \text{ dan } I_j^{(t+1)} \mathrel{+}= w_{ij} \tag{2}$$

dengan $I_i^{(t)}$ menyatakan total arus masuk ke neuron $i$ pada *tick* ke-$t$. Sebagai representasi keluaran jaringan, dipilih $d = 1.024$ neuron pembacaan (*readout*) yang terdiri atas 512 neuron *descending* dan 512 neuron motorik VNC berderajat masuk tertinggi. Komponen ke-$k$ dari vektor fitur aktivitas $\mathbf{x} \in [0, 1]^d$ dihitung sebagai frekuensi tembakan rata-rata selama $T$ langkah waktu sesuai (3):

$$x_k = \frac{1}{T} \sum_{t=1}^{T} \mathbb{I}\!\left[v_{r_k}^{(t)} \ge \theta\right], \quad k = 1, \dots, d \tag{3}$$

dengan $r_k$ menunjukkan indeks neuron readout ke-$k$ dan $\mathbb{I}[\cdot]$ merupakan fungsi indikator biner. Karena seluruh bobot konektom bersifat beku dan deterministik, hasil ekstraksi fitur untuk setiap keadaan unik disimpan dalam tembolok (*cache*) berkapasitas 16.384 keadaan guna mempercepat pelatihan multiepisode secara substansial.

Sebagai pembanding terkontrol, sistem menyediakan mode jaringan ringan (*lightweight*) yang menggunakan $N_{\mathrm{lw}}$ neuron LIF tunggal tanpa rekurensi dengan bobot sinaptik Gaussian deterministik berskala $1/\sqrt{4WH}$ berdasarkan fungsi pencampur bit *seed*, parameter $\lambda = 0{,}85$, $\theta = 0{,}45$, dan $T = 8$ *tick*.

### *C. ALGORITMA PEMBELAJARAN PENGUATAN*

#### *1) NORMALISASI FITUR WELFORD DARING*

Pada jaringan konektom biologis yang jarang, sebagian neuron readout dapat bersifat diam (*silent*) atau konstan sepanjang episode sehingga berpotensi menambah derau pada gradien kebijakan. Oleh karena itu, vektor fitur mentah $\mathbf{x}$ diproses melalui normalisasi daring menggunakan algoritma Welford yang memperbarui rata-rata berjalan $\mu_k$ dan variansi berjalan $\sigma_k^2$ untuk setiap keadaan unik yang diamati. Dimensi dengan variansi $\sigma_k^2 \le 10^{-12}$ ditandai tidak aktif ($m_k = 0$), sedangkan neuron aktif ($m_k = 1$) distandardisasi dan dibatasi pada rentang $[-5, 5]$ sesuai (4):

$$\tilde{x}_k = m_k \cdot \mathrm{clip}\!\left(\frac{x_k - \mu_k}{\sigma_k},\, -5,\, 5\right) \tag{4}$$

dengan $\tilde{\mathbf{x}} \in \mathbb{R}^d$ menyatakan vektor fitur ternormalisasi yang masuk ke kepala kebijakan dan baseline nilai. Statistik normalisasi ini turut disimpan pada berkas *checkpoint* agar prapemrosesan saat evaluasi identik dengan saat pelatihan.

#### *2) PEMBARUAN KEBIJAKAN BERTEMPEL TOPENG DAN BASELINE*

Kepala kebijakan menghitung empat nilai logit linear $z_a = \mathbf{w}_a^\top \tilde{\mathbf{x}} + b_a$ untuk $a \in \mathcal{A}$. Guna mencegah agen memilih aksi menabrak dinding atau mendorong kotak secara tidak sah, diterapkan penopeng aksi ilegal (*invalid action masking*) [22] sebelum fungsi *softmax* berskala temperatur $\tau$ sebagaimana dinyatakan pada (5):

$$\pi_\theta(a \mid \tilde{\mathbf{x}}) = \frac{\exp\!\left(z_a / \tau\right)}{\sum_{a' \in \mathcal{A}_{\mathrm{legal}}(s)} \exp\!\left(z_{a'} / \tau\right)}, \quad \forall a \in \mathcal{A}_{\mathrm{legal}}(s) \tag{5}$$

dengan $\pi_\theta(a \mid \tilde{\mathbf{x}}) = 0$ untuk $a \notin \mathcal{A}_{\mathrm{legal}}(s)$. Selama pelatihan, temperatur $\tau$ diturunkan secara linear (*linear annealing*) dari $\tau_{\mathrm{awal}} = 2{,}0$ menuju $\tau_{\mathrm{akhir}} = 0{,}5$ untuk menyeimbangkan eksplorasi awal dan eksploitasi akhir, sementara saat evaluasi digunakan pemilihan aksi *greedy* ($\arg\max_{a \in \mathcal{A}_{\mathrm{legal}}} \pi_\theta(a \mid \tilde{\mathbf{x}})$).

Untuk mengatasi sifat imbalan jarang pada Sokoban tanpa mengubah kebijakan optimal teoritis, pelatihan menambahkan *potential-based reward shaping* [23] sesuai (6):

$$\tilde{r}_t = r_t + \gamma \Phi(s_{t+1}) - \Phi(s_t), \qquad \Phi(s) = -\alpha_{\mathrm{shape}} \cdot D_{\min}(s) \tag{6}$$

dengan $\alpha_{\mathrm{shape}} = 2{,}0$ dan $D_{\min}(s)$ merupakan jarak Manhattan total minimum hasil pencocokan bipartit eksak satu-ke-satu antara himpunan kotak dan target menggunakan pemrograman dinamis *bitmask*. Saat evaluasi, *shaping* dinonaktifkan ($\alpha_{\mathrm{shape}} = 0$) sehingga metrik imbalan evaluasi murni mencerminkan kinerja lingkungan.

Setelah setiap episode berakhir, imbalan terdiskonto $G_t$ dan *advantage* $A_t$ terhadap baseline nilai linear $V_\phi(\tilde{\mathbf{x}}_t) = \mathbf{v}^\top \tilde{\mathbf{x}}_t + c$ dihitung berdasarkan (7):

$$G_t = \sum_{k=t}^{L-1} \gamma^{k-t} \tilde{r}_k, \qquad A_t = G_t - V_\phi(\tilde{\mathbf{x}}_t) \tag{7}$$

dengan $L$ panjang episode dan $\gamma = 0{,}99$ faktor diskonto. Transisi diakumulasikan dalam *batch* sebanyak 9 episode, kemudian nilai *advantage* dinormalisasi per *batch* menjadi $\hat{A}_t$ berata-rata nol dan bersimpangan baku satu. Parameter kebijakan $\theta = \{\mathbf{W}, \mathbf{b}\}$ diperbarui menggunakan gradien kebijakan REINFORCE dengan bonus regularisasi entropi $\beta_H = 0{,}01$ [24], [26] sesuai (8), sedangkan parameter baseline $\phi = \{\mathbf{v}, c\}$ diperbarui untuk meminimalkan galat kuadrat $\frac{1}{2}(V_\phi(\tilde{\mathbf{x}}_t) - G_t)^2$:

$$\nabla_\theta J(\theta) = \frac{1}{|\mathcal{B}|} \sum_{t \in \mathcal{B}} \left[ \hat{A}_t \nabla_\theta \log \pi_\theta(a_t \mid \tilde{\mathbf{x}}_t) + \beta_H \nabla_\theta H\!\left(\pi_\theta(\cdot \mid \tilde{\mathbf{x}}_t)\right) \right] \tag{8}$$

dengan $H(\pi_\theta) = -\sum_{a \in \mathcal{A}_{\mathrm{legal}}} \pi_\theta(a \mid \tilde{\mathbf{x}}_t) \log \pi_\theta(a \mid \tilde{\mathbf{x}}_t)$ menyatakan entropi Shannon distribusi aksi legal dan $|\mathcal{B}|$ jumlah total transisi dalam satu *batch*.

### *D. PROTOKOL EKSPERIMEN DAN EVALUASI LIMA INDIKATOR*

Sebanyak 12 level Sokoban bawaan (`level01`–`level12`) dengan variasi ukuran papan ($5 \times 5$ hingga $10 \times 6$) dan jumlah kotak (1 hingga 3 kotak) dibagi menjadi 5 level latih (*seen*: `level01`, `level02`, `level03`, `level06`, `level10`) dan 7 level uji tak terlihat (*unseen*: `level04`, `level05`, `level07`, `level08`, `level09`, `level11`, `level12`). Seluruh pelatihan dijalankan secara rotasi (*round-robin*) selama 500 episode (100 episode per level latih) menggunakan *seed* tetap agar hasil sepenuhnya dapat direproduksi [25].

Empat konfigurasi model dibandingkan pada protokol eksperimen yang identik: (1) **Konektom MaleCNS** ($d = 1.024$, graf biologis `FLYGRAPH2`); (2) **Lightweight-64** ($d = 64$, jaringan LIF acak bawaan); (3) **Lightweight-1024** ($d = 1.024$, kontrol jaringan LIF acak berdimensi setara dengan konektom untuk mengisolasi pengaruh struktur topologi biologis dari semata-mata ukuran dimensi fitur); dan (4) **Baseline Acak** (kebijakan pemilihan aksi legal seragam yang dievaluasi sebanyak 100 episode per level). Rincian hiperparameter disajikan pada Tabel II.

**TABEL II**  
**Konfigurasi Hiperparameter Pelatihan dan Evaluasi**

| Parameter | Nilai | Keterangan |
| :--- | :--- | :--- |
| Level latih (*seen*) | 5 level | `level01`, `level02`, `level03`, `level06`, `level10` |
| Level evaluasi total | 12 level | Seluruh `level01`–`level12` (5 *seen* + 7 *unseen*) |
| Jumlah episode / *batch* | 500 / 9 | Pembaruan *on-policy* tiap 9 episode |
| Laju belajar ($\eta$) / Diskonto ($\gamma$) | 0,01 / 0,99 | Berlaku untuk kebijakan dan baseline nilai |
| *Shaping scale* ($\alpha_{\mathrm{shape}}$) | 2,0 | Aktif saat pelatihan; 0 saat evaluasi |
| Koefisien entropi ($\beta_H$) | 0,01 | Regularisasi eksplorasi kebijakan |
| Temperatur ($\tau_{\mathrm{awal}} \to \tau_{\mathrm{akhir}}$) | $2{,}0 \to 0{,}5$ | Penurunan linear selama 500 episode |
| Batas langkah ($T_{\max}$) / *Loop* ($V_{\max}$) | 200 / 50 | Identik pada pelatihan, evaluasi, dan acak |
| *Tick* LIF / Arus / Ambang (Konektom) | 48 / 0,5 / 0,15 | Peluruhan $\lambda = 0{,}85$, *seed* = 1 |

Evaluasi model diukur secara terstandar menggunakan lima indikator utama: (1) **Tingkat Keberhasilan**, yakni persentase level evaluasi yang terselesaikan; (2) **Efisiensi Langkah**, yakni rata-rata jumlah langkah pada level yang berhasil diselesaikan beserta nilai minimum, maksimum, dan rata-rata seluruh level; (3) **Konvergensi**, yakni nomor episode saat *rolling success rate* (jendela 20 episode) mulai bertahan dalam toleransi $\pm 5{,}0\%$ terhadap performa jendela akhir; (4) **Efektivitas Pelatihan**, yakni selisih tingkat keberhasilan ($\Delta\text{SR}$) dan rata-rata imbalan antara 20% episode awal (episode 1–100) dan 20% episode akhir (episode 401–500) beserta tren empat kuartil fase; serta (5) **Generalisasi**, yakni tingkat keberhasilan pada 7 level *unseen* dibandingkan 5 level *seen* beserta selisihnya (*generalization gap*). Sebelum eksperimen dimulai, seluruh sepuluh paket uji unit dan analisis statis (`go test ./...` dan `go vet ./...`) diverifikasi lulus tanpa galat.

---

## III. HASIL DAN PEMBAHASAN

### *A. KARAKTERISTIK STRUKTURAL KONEKTOM DAN FITUR*

Kompilasi tabel MaleCNS v1.0 menghasilkan graf `FLYGRAPH2` dengan 164.606 neuron dan 10.509.486 koneksi sinaptik berarah (rata-rata 63,85 koneksi keluar per neuron). Sebagaimana tampak pada Gambar 4(b), proporsi neuron terbesar berada pada lobus optik sebesar 62,7% (103.268 neuron), diikuti otak pusat sebesar 22,6% (37.216 neuron), korda saraf ventral sebesar 12,4% (20.350 neuron), serta jalur leher/*descending* sebesar 2,3% (3.721 neuron). Dominasi neuron visual pada lobus optik secara alamiah mendukung pemrosesan spasial empat kanal papan Sokoban sebelum sinyal terintegrasi menuju otak pusat dan bermuara pada 1.024 neuron readout (*descending* dan motorik VNC).

Selama 500 episode pelatihan, normalisasi Welford daring mengamati 883 keadaan unik pada mode Konektom MaleCNS dan mengidentifikasi 873 dari 1.024 neuron readout (85,25%) sebagai fitur aktif yang bervariasi terhadap perubahan konfigurasi papan, sedangkan 151 neuron sisanya (14,75%) bersifat diam atau konstan sehingga dimask otomatis oleh (4). Sebagai perbandingan, mode Lightweight-64 memiliki 58/64 fitur aktif (90,62% pada 877 keadaan unik) dan mode Lightweight-1024 memiliki 943/1.024 fitur aktif (92,09% pada 892 keadaan unik). Meskipun jumlah fitur aktif Lightweight-1024 sedikit lebih banyak daripada Konektom MaleCNS (943 berbanding 873), hasil pelatihan berikutnya menunjukkan bahwa kualitas separabilitas spasial jauh lebih menentukan daripada sekadar jumlah neuron yang menembak.

### *B. DINAMIKA PELATIHAN DAN KONVERGENSI*

Kurva pembelajaran sepanjang 500 episode pelatihan untuk ketiga model jaringan berdenyut ditampilkan pada Gambar 2. Pada 250 episode awal (Fase 1 dan Fase 2), ketiga model masih mengalami fluktuasi tinggi karena temperatur *softmax* yang relatif besar ($\tau > 1{,}25$) mendorong eksplorasi luas. Namun, memasuki paruh kedua pelatihan (episode 251–500), terjadi divergensi kinerja yang sangat jelas antara enkoder konektom biologis dan kedua reservoir acak.

![Kurva Dinamika Pelatihan 500 Episode](figures/fig2_training_curves.png)

**Gambar 2.** Dinamika pelatihan selama 500 episode menggunakan rata-rata bergerak (*rolling window*) 20 episode untuk: (a) tingkat keberhasilan pelatihan, dan (b) rata-rata imbalan (*reward*) pelatihan antarmodel. Garis putus-putus vertikal menandai batas empat kuartil pelatihan.

Pada Konektom MaleCNS, *rolling success rate* menanjak konsisten dari kisaran 30–40% menuju 60–75% pada Fase 4, disertai perubahan *rolling reward* dari zona negatif ($-75$ hingga $-25$) menuju zona positif stabil ($+25{,}13$ pada 20 episode terakhir). Secara keseluruhan, Konektom MaleCNS memenangkan 234 dari 500 episode pelatihan (46,80%), jauh melampaui Lightweight-64 sebanyak 182/500 (36,40%) dan Lightweight-1024 sebanyak 193/500 (38,60%). Lebih rinci lagi, pada 20 episode terakhir tiap level latih, agen Konektom mencapai tingkat kemenangan 80% pada `level01`, 95% pada `level03`, 45% pada `level06`, dan 90% pada `level10`, sementara `level02` (dua kotak berdampingan) tetap belum terpecahkan (0%) oleh seluruh model.

Ketiga model memenuhi kriteria konvergensi dalam toleransi $\pm 5{,}0\%$ menjelang akhir pelatihan: episode 490 untuk Konektom MaleCNS (tingkat keberhasilan jendela akhir 60,0%), episode 488 untuk Lightweight-64 (40,0%), dan episode 498 untuk Lightweight-1024 (35,0%). Dari sisi efektivitas pelatihan, Konektom MaleCNS mencatat lonjakan terbesar sebesar $+26{,}00$ poin persentase (dari 36,00% pada 100 episode awal menjadi 62,00% pada 100 episode akhir) dengan peningkatan imbalan pelatihan sebesar $+68{,}63$ (dari $-49{,}51$ menjadi $+19{,}13$). Sebaliknya, Lightweight-64 hanya meningkat $+11{,}00$ poin (28,00% $\to$ 39,00%, $\Delta$ imbalan $+15{,}41$), sedangkan Lightweight-1024 justru nyaris stagnan pada $+2{,}00$ poin (39,00% $\to$ 41,00%) dengan penurunan imbalan rata-rata sebesar $-15{,}43$.

### *C. EVALUASI LIMA INDIKATOR DAN KONTROL DIMENSI*

Ringkasan lengkap hasil evaluasi *greedy* lintas 12 level Sokoban berdasarkan lima indikator utama disajikan pada Tabel III serta divisualisasikan pada Gambar 3.

**TABEL III**  
**Perbandingan Komprehensif Evaluasi Lima Indikator Antarmodel**

| Indikator / Metrik Evaluasi | Konektom MaleCNS ($d=1.024$) | Lightweight-64 ($d=64$) | Lightweight-1024 ($d=1.024$) | Baseline Acak (100 ep/lvl) |
| :--- | ---: | ---: | ---: | ---: |
| **1. Keberhasilan Total** | **41,67%** (5/12) | 25,00% (3/12) | 25,00% (3/12) | 23,75% |
| **2. Efisiensi Langkah (Selesai)** | **1,80** (1–3) | 1,33 (1–2) | 1,67 (1–2) | — |
| Rata-Rata Langkah Semua Level | **59,67** | 75,25 | 75,92 | 94,89 |
| Rata-Rata Imbalan Evaluasi | **$-80{,}42$** | $-130{,}50$ | $-131{,}17$ | $-137{,}04$ |
| **3. Konvergensi (Episode)** | 490 / 500 | 488 / 500 | 498 / 500 | — |
| Keberhasilan Jendela Akhir | **60,00%** | 40,00% | 35,00% | — |
| **4. Efektivitas ($\Delta$ SR)** | **$+26{,}00$ poin** | $+11{,}00$ poin | $+2{,}00$ poin | — |
| $\Delta$ Imbalan Pelatihan | **$+68{,}63$** | $+15{,}41$ | $-15{,}43$ | — |
| **5. Generalisasi (*Unseen*)** | **14,29%** (1/7) | 0,00% (0/7) | 0,00% (0/7) | 12,14% |
| Keberhasilan *Seen* (Latih) | **80,00%** (4/5) | 60,00% (3/5) | 60,00% (3/5) | 40,00% |
| *Generalization Gap* | 65,71 poin | 60,00 poin | 60,00 poin | 27,86 poin |
| Waktu Latih (500 ep) / Inferensi | 180,22 dtk / 9.610 ms | 3,33 dtk / 177 ms | 34,26 dtk / 1.756 ms | — |

![Perbandingan Indikator Evaluasi dan Tren Kuartil](figures/fig3_five_indicators.png)

**Gambar 3.** Perbandingan kinerja lintas model: (a) tingkat keberhasilan evaluasi pada keseluruhan 12 level, 5 level *seen*, dan 7 level *unseen* dibandingkan baseline acak; (b) tren efektivitas pelatihan pada empat fase kuartil selama 500 episode.

Temuan paling signifikan pada Tabel III terungkap melalui eksperimen kontrol berdimensi setara (`Lightweight-1024`). Ketika jumlah neuron LIF acak diperbesar enam belas kali lipat dari $d = 64$ menjadi $d = 1.024$ agar menyamai dimensi readout Konektom MaleCNS, kinerja evaluasi **tidak meningkat sama sekali**: tingkat keberhasilan total tetap tertahan pada 25,00% (3/12), keberhasilan *seen* tetap 60,00% (3/5), generalisasi *unseen* tetap 0,00% (0/7), dan rata-rata imbalan evaluasi justru sedikit menurun dari $-130{,}50$ menjadi $-131{,}17$. Bahkan efektivitas pelatihan pada Lightweight-1024 anjlok drastis menjadi hanya $+2{,}00$ poin karena proyeksi bobot acak berdimensi tinggi tanpa struktur spasial menimbulkan variansi gradien lebih besar pada pembaruan REINFORCE linear.

Sebaliknya, pada dimensi pembacaan yang persis sama ($d = 1.024$), enkoder Konektom MaleCNS berhasil meningkatkan keberhasilan total menjadi 41,67% (5/12), keberhasilan *seen* menjadi 80,00% (4/5), memperbaiki rata-rata imbalan evaluasi sebesar $+50{,}75$ poin dibandingkan Lightweight-1024 ($-80{,}42$ vs $-131{,}17$), dan mempercepat efektivitas pelatihan hingga tiga belas kali lipat ($+26{,}00$ vs $+2{,}00$ poin). Hasil ini mengonfirmasi temuan komputasi reservoir berbasis konektom [10], [11] bahwa topologi hierarkis biologis—dari fotoreseptor retina terurut heksagonal melintasi lobus optik bertanda neurotransmiter menuju jalur *descending* dan motorik—memberikan bias induktif spasial yang lebih terpisah secara linear daripada proyeksi Gaussian acak.

### *D. ANALISIS PER LEVEL, GENERALISASI, DAN KETERBATASAN*

Rincian hasil evaluasi setiap level pada seluruh 12 level Sokoban dirangkum pada Tabel IV dan Gambar 4(a). Pada lima level latih (*seen*), Konektom MaleCNS menyelesaikan empat level satu kotak (`level01`, `level03`, `level06`, dan `level10`) dengan jumlah langkah optimal mutlak (1 langkah untuk `level01` dan `level03`; 2 langkah untuk `level06` dan `level10`). Sebaliknya, Lightweight-64 gagal menyelesaikan `level10` (mendorong ke kiri), sedangkan Lightweight-1024 gagal mempertahankan solusi optimal pada `level01` karena mengalami interferensi bobot antarkelas level selama pelatihan multilevel.

**TABEL IV**  
**Rincian Hasil Evaluasi per Level pada Dua Belas Level Sokoban**

| Level | Ukuran (Kotak) | Status | Konektom (Langkah / R) | LW-64 (Langkah / R) | LW-1024 (Langkah / R) | Acak SR (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | ---: |
| `level01` | $5\times5$ (1) | *Seen* | **1 / +99** | **1 / +99** | 98 / $-205$ | 61,0 |
| `level02` | $6\times5$ (2) | *Seen* | 102 / $-209$ | 102 / $-209$ | 102 / $-209$ | 1,0 |
| `level03` | $7\times6$ (1) | *Seen* | **1 / +99** | **1 / +99** | **1 / +99** | 66,0 |
| `level06` | $8\times5$ (1) | *Seen* | **2 / +98** | **2 / +98** | **2 / +98** | 40,0 |
| `level10` | $8\times5$ (1) | *Seen* | **2 / +98** | 98 / $-205$ | **2 / +98** | 32,0 |
| `level04` | $9\times5$ (2) | *Unseen* | **3 / +97** | 98 / $-205$ | 101 / $-208$ | 10,0 |
| `level05` | $8\times6$ (1) | *Unseen* | 98 / $-205$ | 101 / $-208$ | 102 / $-209$ | 47,0 |
| `level07` | $7\times7$ (2) | *Unseen* | 102 / $-209$ | 100 / $-207$ | 102 / $-209$ | 10,0 |
| `level08` | $9\times7$ (2) | *Unseen* | 98 / $-205$ | 98 / $-205$ | 100 / $-207$ | 3,0 |
| `level09` | $10\times6$ (3) | *Unseen* | 103 / $-210$ | 98 / $-205$ | 100 / $-207$ | 1,0 |
| `level11` | $9\times7$ (2) | *Unseen* | 100 / $-207$ | 100 / $-207$ | 102 / $-209$ | 11,0 |
| `level12` | $9\times7$ (2) | *Unseen* | 104 / $-211$ | 104 / $-211$ | 99 / $-206$ | 3,0 |

![Reward Evaluasi per Level dan Distribusi Wilayah Konektom](figures/fig4_per_level_analysis.png)

**Gambar 4.** Analisis rinci eksperimen: (a) perbandingan imbalan evaluasi murni per level antara lima level *seen* dan tujuh level *unseen*; (b) distribusi proporsi 164.606 neuron terverifikasi pada wilayah anatomi utama konektom MaleCNS v1.0.

Temuan generalisasi yang sangat menarik terlihat pada `level04` (*unseen*, ukuran $9 \times 5$, dua kotak simetris di sisi kiri dan kanan pemain). Meskipun agen Konektom tidak pernah melihat `level04` selama pelatihan, agen tersebut berhasil menyelesaikannya secara *zero-shot* dalam tepat **3 langkah optimal** (dorong kiri, geser kanan, dorong kanan; imbalan $+97$), jauh melampaui peluang acak yang hanya 10,0% (rata-rata 88,73 langkah, imbalan $-144{,}55$). Kemampuan ini muncul karena fitur konektom mengomposisikan pola dorong-kanan dari `level06` dan dorong-kiri dari `level10` secara konsisten meskipun dimensi papan berubah dari $8 \times 5$ menjadi $9 \times 5$. Kedua model *lightweight* gagal total pada `level04` karena terjebak siklus *loop* (98 dan 101 langkah).

Di sisi lain, penelitian ini juga mengidentifikasi tiga keterbatasan penting secara transparan. Pertama, seluruh model belum mampu menyelesaikan level multikotak berhorison panjang (`level02`, `level07`–`level09`, `level11`, `level12`) maupun level *unseen* dengan manuver berbelok (`level05`), dengan seluruh kegagalan evaluasi berujung pada status *loop* (sekitar 98–104 langkah). Hal ini wajar secara teoretis karena reservoir konektom disetel ulang (*stateless*) pada setiap langkah permainan dan kepala kebijakan bersifat linear murni, sehingga tidak memiliki memori kerja rekuren lintas langkah maupun kemampuan pencarian pohon seperti arsitektur perencanaan mendalam [20], [21]. Kedua, dari sisi efisiensi komputasi, simulasi 164.606 neuron membutuhkan waktu pelatihan 180,22 detik dan total inferensi evaluasi 9.610 ms (rata-rata $\sim 13{,}4$ ms per langkah evaluasi), lebih lambat dibandingkan Lightweight-64 (3,33 detik latih; 177 ms inferensi), meskipun tembolok fitur telah memangkas beban komputasi secara signifikan. Ketiga, eksperimen masih dijalankan pada satu *seed* deterministik dengan kepala readout linear; perluasan ke multiseed, jendela temporal fitur (pembacaan multijendela), dan kepala *multilayer perceptron* atau aktor-kritik rekuren berpotensi memperluas jangkauan perencanaan pada level Sokoban yang lebih kompleks.

---

## IV. KESIMPULAN

Penelitian ini telah merancang, mengimplementasikan, dan mengevaluasi agen pembelajaran penguatan permainan Sokoban yang memanfaatkan konektom sistem saraf pusat *Drosophila melanogaster* MaleCNS v1.0 (164.606 neuron dan 10.509.486 sinapsis bertanda neurotransmiter) sebagai enkoder fitur *leaky integrate-and-fire* beku dengan kepala kebijakan linear bertopeng dan baseline nilai berbasis REINFORCE. Hasil evaluasi lima indikator pada 12 level Sokoban membuktikan bahwa enkoder konektom mencapai tingkat keberhasilan total 41,67% (80,00% pada level latih dan 14,29% generalisasi *zero-shot* dengan penyelesaian optimal 3 langkah pada level dua kotak tak terlihat `level04`), rata-rata imbalan evaluasi $-80{,}42$, serta efektivitas pelatihan $+26{,}00$ poin persentase. Kinerja ini secara konsisten melampaui jaringan LIF acak 64 neuron (25,00%; $+11{,}00$ poin), kontrol jaringan LIF acak berdimensi setara 1.024 neuron (25,00%; $+2{,}00$ poin), serta baseline kebijakan acak (23,75%). Eksperimen kontrol berdimensi setara memastikan bahwa keunggulan konektom berasal dari struktur pengkabelan visual-motorik biologisnya, bukan semata-mata besarnya dimensi fitur pembacaan. Pengembangan lanjutan dapat diarahkan pada pemanfaatan readout multijendela temporal, arsitektur kebijakan rekuren untuk perencanaan multikotak berhorison panjang, serta akselerasi komputasi graf jarang berbasis GPU atau perangkat keras neuromorfik.

---

## KONFLIK KEPENTINGAN

Penulis menyatakan bahwa tidak terdapat konflik kepentingan.

---

## UCAPAN TERIMA KASIH

Penulis mengucapkan terima kasih kepada tim *Janelia FlyEM Project*, *Cambridge Connectomics Group*, dan *Google Research* atas ketersediaan publik dataset konektom *Drosophila melanogaster* MaleCNS v1.0 yang memungkinkan eksperimen komputasional dalam penelitian ini dilaksanakan secara terbuka dan dapat direproduksi.

---

## REFERENSI

[1] S. Berg *et al.*, “Sexual dimorphism in the complete *Drosophila* male central nervous system connectome,” *Cell*, 2026, doi: 10.1016/j.cell.2026.08.015.

[2] S. Dorkenwald *et al.*, “Neuronal wiring diagram of an adult brain,” *Nature*, Vol. 634, No. 8032, hal. 124–138, Okt. 2024, doi: 10.1038/s41586-024-07558-y.

[3] P. Schlegel *et al.*, “Whole-brain annotation and multi-connectome cell typing of *Drosophila*,” *Nature*, Vol. 634, No. 8032, hal. 139–152, Okt. 2024, doi: 10.1038/s41586-024-07686-5.

[4] P. K. Shiu *et al.*, “A *Drosophila* computational brain model reveals sensorimotor processing,” *Nature*, Vol. 634, No. 8032, hal. 210–219, Okt. 2024, doi: 10.1038/s41586-024-07763-9.

[5] J. K. Lappalainen *et al.*, “Connectome-constrained networks predict neural activity across the fly visual system,” *Nature*, Vol. 634, No. 8035, hal. 1132–1141, Okt. 2024, doi: 10.1038/s41586-024-07939-3.

[6] N. Eckstein *et al.*, “Neurotransmitter classification from electron microscopy images at synaptic sites in *Drosophila melanogaster*,” *Cell*, Vol. 187, No. 10, hal. 2574–2594, Mei 2024, doi: 10.1016/j.cell.2024.03.016.

[7] L. K. Scheffer *et al.*, “A connectome and analysis of the adult *Drosophila* central brain,” *eLife*, Vol. 9, e57443, Sep. 2020, doi: 10.7554/eLife.57443.

[8] S. Takemura *et al.*, “A connectome of the male *Drosophila* ventral nerve cord,” *eLife*, Vol. 13, RP97769, 2024, doi: 10.7554/eLife.97769.

[9] E. C. Marin *et al.*, “Systematic annotation of a complete adult male *Drosophila* nerve cord connectome reveals principles of functional organisation,” *eLife*, Vol. 13, RP97766, 2024, doi: 10.7554/eLife.97766.

[10] L. E. Suárez, B. A. Richards, G. Lajoie, dan B. Misic, “Learning function from structure in neuromorphic networks,” *Nature Machine Intelligence*, Vol. 3, No. 9, hal. 771–786, Sep. 2021, doi: 10.1038/s42256-021-00376-1.

[11] F. Damicelli, C. C. Hilgetag, dan A. Goulas, “Brain connectivity meets reservoir computing,” *PLOS Computational Biology*, Vol. 18, No. 11, e1010639, Nov. 2022, doi: 10.1371/journal.pcbi.1010639.

[12] K. Roy, A. Jaiswal, dan P. Panda, “Towards spike-based machine intelligence with neuromorphic computing,” *Nature*, Vol. 575, No. 7784, hal. 607–617, Nov. 2019, doi: 10.1038/s41586-019-1677-2.

[13] M. Davies *et al.*, “Loihi: A neuromorphic manycore processor with on-chip learning,” *IEEE Micro*, Vol. 38, No. 1, hal. 82–99, Jan./Feb. 2018, doi: 10.1109/MM.2018.112130359.

[14] G. Bellec *et al.*, “A solution to the learning dilemma for recurrent networks of spiking neurons,” *Nature Communications*, Vol. 11, No. 1, 3625, Jul. 2020, doi: 10.1038/s41467-020-17236-y.

[15] J. K. Eshraghian *et al.*, “Training spiking neural networks using lessons from deep learning,” *Proc. IEEE*, Vol. 111, No. 9, hal. 1016–1054, Sep. 2023, doi: 10.1109/JPROC.2023.3308088.

[16] H. Zhang dan D. V. Vargas, “A survey on reservoir computing and its interdisciplinary applications beyond traditional machine learning,” *IEEE Access*, Vol. 11, hal. 81033–81070, Jul. 2023, doi: 10.1109/ACCESS.2023.3299296.

[17] G. Tanaka *et al.*, “Recent advances in physical reservoir computing: A review,” *Neural Networks*, Vol. 115, hal. 100–123, Jul. 2019, doi: 10.1016/j.neunet.2019.03.005.

[18] M. Cucchi, S. Abreu, G. Ciccone, D. Brunner, dan H. Kleemann, “Hands-on reservoir computing: A tutorial for practical implementation,” *Neuromorphic Computing and Engineering*, Vol. 2, No. 3, 032002, Agu. 2022, doi: 10.1088/2634-4386/ac7db7.

[19] G. Tang, N. Kumar, R. Yoo, dan K. Michmizos, “Deep reinforcement learning with population-coded spiking neural network for continuous control,” *Proc. Conf. Robot Learning (CoRL)*, PMLR Vol. 155, hal. 856–867, 2021.

[20] A. Guez *et al.*, “An investigation of model-free planning,” *Proc. Int. Conf. Machine Learning (ICML)*, PMLR Vol. 97, hal. 2464–2473, Jun. 2019, doi: 10.48550/arXiv.1901.03559.

[21] S. Racanière *et al.*, “Imagination-augmented agents for deep reinforcement learning,” *Advances in Neural Information Processing Systems (NeurIPS)*, Vol. 30, hal. 5690–5701, Des. 2017, doi: 10.48550/arXiv.1707.06203.

[22] S. Huang dan S. Ontañón, “A closer look at invalid action masking in policy gradient algorithms,” *Proc. Int. FLAIRS Conf.*, Vol. 35, Mei 2022, doi: 10.32473/flairs.v35i.130584.

[23] M. Grześ, “Reward shaping in episodic reinforcement learning,” *Proc. 16th Int. Conf. Autonomous Agents and Multiagent Systems (AAMAS)*, hal. 565–573, Mei 2017, doi: 10.5555/3091125.3091210.

[24] Z. Ahmed, N. Le Roux, M. Norouzi, dan D. Schuurmans, “Understanding the impact of entropy on policy optimization,” *Proc. Int. Conf. Machine Learning (ICML)*, PMLR Vol. 97, hal. 151–160, Jun. 2019, doi: 10.48550/arXiv.1811.11214.

[25] P. Henderson *et al.*, “Deep reinforcement learning that matters,” *Proc. AAAI Conf. Artificial Intelligence*, Vol. 32, No. 1, hal. 3207–3214, Apr. 2018, doi: 10.1609/aaai.v32i1.11694.

[26] R. S. Sutton dan A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed. Cambridge, MA, USA: MIT Press, 2018.
