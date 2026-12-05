# Profil konteks akhir pada α* = 0,25 (hitung ulang, retrieval saja)

Semua angka dihitung dari rekaman retrieval yang sudah ada. Tidak ada retrieval ulang, tidak ada panggilan API generator/judge, Neo4j tidak disentuh. Skrip analisis ada di scratchpad sesi (an.py, an2.py, an3.py); logikanya hanya membaca field JSONL.

## Q1. Lokasi rekaman

Semua: 150 baris (satu per pertanyaan), `config.c_retrieval_version = v5`, `sample_split = devlarge`, `top_k=5`, `n_anchor=3`, `n_semantic_expansion=3`, `seed=42`, `leakage=thread`. Urutan dan himpunan `question_id` identik di keempat berkas. Semua kunci `config` identik selain `alpha`.

| α | Path | Baris | SHA-256 berkas (16 awal) | config_hash |
|---|---|---|---|---|
| 0 | results/c_v5_devlarge_retrieval_alpha0/condition_c_…_v5-alpha0-0_devlarge_v3_beace0ecd0.jsonl | 150 | 64a99398de5758e5 | beace0ecd0 |
| 0,1 | results/c_v5_devlarge_retrieval_alpha01/…_v5-alpha0-1_devlarge_v3_1dad73ab32.jsonl | 150 | 24a1a408a67b5ae3 | 1dad73ab32 |
| 0,25 | results/c_v5_devlarge_retrieval_alpha025/…_v5-alpha0-25_devlarge_v3_a1c5494fee.jsonl | 150 | 8fd65d2e6362b308 | a1c5494fee |
| 0,5 | results/c_v5_devlarge_retrieval/…_v5-alpha0-5_devlarge_v3_631df5c858.jsonl | 150 | 2af4c13bb8de5cf7 | 631df5c858 |
| 0,25 (uji) | results/c_v2_posthoc_test/…_n384_…_v5-alpha0-25_v3_dc94ff58f6.jsonl | 384 | c585a9a8fb7127be | dc94ff58f6 |

Hash sampel (`provenance.sample_ids.file_ids_sha256`, manifest α=0,25): `60def1ae71606159860f5df0264dbe5e0fe1636f82e51f93f3ea82c67b071642` (`llm/sample_ids/devlarge_ids_v1.json`, n_checked=150). Hash ini hanya saya baca dari manifest α=0,25; manifest α=0 dan α=0,1 tidak saya periksa hash-nya satu per satu, dan berkas α=0,5 **tidak punya manifest** (hanya `config` di dalam tiap baris yang identik). Berkas uji berbeda dari dev hanya pada `n_sample` (384) dan tidak mengandung `sample_split`.

## Q2. Profil (750 item akhir = 5 × 150 per α)

Definisi di kode (`llm/c_graphrag/c_graphrag.py` ~baris 1094–1134): `trust = c["combined_score"]` (bobot jalur; accepted = 1,0, selain itu trustScore; `use_author_trust` tidak dipakai di sini), `sim` = kosinus mentah, `sim_norm` = min-max atas pool, `final_score = (1-α)·sim_norm + α·trust`. Pola agregasi di `llm/c_graphrag/stage1_sweep.py` ~baris 863: rata-rata `sim` dan `trust` atas **semua** item terpilih.

| Ukuran (pembilang/penyebut) | α=0,25 | α=0 | α=0,5 |
|---|---|---|---|
| Item *accepted* (`is_accepted`) | 72,7% (545/750) | 40,0% (300/750) | 78,3% (587/750) |
| Non-*accepted* dengan `trust` < 0,3, penyebut 750 | 14,5% (109/750) | 45,5% (341/750) | 6,3% (47/750) |
| (info) idem, penyebut hanya non-accepted | 53,2% (109/205) | 75,8% (341/450) | 28,8% (47/163) |
| Rata-rata `trust`, semua 750 item | 0,807 | 0,542 | 0,840 |
| (info) rata-rata `trust`, hanya non-accepted | 0,306 (205) | 0,237 (450) | 0,378 (163) |
| Rata-rata `sim` (kosinus mentah) | 0,653 | 0,663 | 0,644 |
| Rata-rata `sim_norm` (min-max) | 0,908 | 0,930 | 0,888 |

(Nilai α=0,1 sebagai tambahan: accepted 64,8% (486/750); non-accepted trust<0,3 23,1% (173/750); trust 0,742; sim 0,658; sim_norm 0,921.)

Tidak ada `trust`/`sim` bernilai null.

**Penentuan definisi tabel lama:** "kemiripan" = `sim` mentah (0,644 dan 0,663 cocok; `sim_norm` memberi 0,888 dan 0,930, tidak cocok). "Kepercayaan" = rata-rata `trust` atas semua 750 item. "Non-accepted dengan trust < 0,3" memakai penyebut 750 (bukan jumlah non-accepted).

**Kecocokan dengan tabel lama:** semua delapan angka α=0,5 dan α=0 cocok pada ketelitian tabel lama (78,3 / 6,3 / 0,840 / 0,644 dan 40,0 / 45,5 / 0,542 / 0,663). Tidak ada selisih.

## Q3. Asal item pada α = 0,25

| | Dev (150 pertanyaan, 750 item) | Uji (384 pertanyaan, 1920 item) |
|---|---|---|
| hop 1 (`hop=1`) | 746 (99,5%) | 1910 (99,5%) |
| hop 2 (`hop=2`) | 2 (0,3%) | 8 (0,4%) |
| ekspansi semantik (`hop=semantic`) | 2 (0,3%) | 2 (0,1%) |
| hasil refill | 0 (`v5_n_refilled`, jumlah 0) | 0 |
| Dibuang filter net-score per pertanyaan (`v5_n_filtered`): rata-rata / min / maks | 0,48 / 0 / 4 (total 72) | 0,50 / 0 / 5 (total 192) |
| Pertanyaan dengan ≥1 item hop-2 atau semantik | 3/150 (hop-2: 1, semantik: 2) | 10/384 (hop-2: 8, semantik: 2) |

Catatan: item refill tidak punya penanda khusus pada item; kesimpulan "0" berasal dari `v5_n_refilled` per baris. `v5_n_filtered` menghitung jawaban yang dibuang dari pool kandidat (ukuran pool 20–32 pada kasus umum), bukan dari 5 item akhir.

## Q4. Angka "catatan terdahulu" (dev, α=0,25)

| Butir | Hasil | Status |
|---|---|---|
| (a) ketiga *seed* ditemukan | `anchors_found`=3 pada 150/150 (`anchors_requested`=3); uji: 384/384 | Terkonfirmasi |
| (b) pencarian awal mengembalikan 10 jawaban | `n_b_answers`=10 pada 150/150; uji 384/384 | Terkonfirmasi |
| (c) refill tidak pernah diperlukan | `v5_n_refilled`=0 pada 150/150 (juga pada 384/384 uji) | Terkonfirmasi |
| (d) penyaringan membuang rata-rata 0,48/pertanyaan | 72/150 = 0,48; sebaran: 0→93, 1→48, 2→4, 3→4, 4→1 | Terkonfirmasi |

Nilai `v5_n_filtered` (0,48) dan `v5_n_refilled` (0) juga identik pada α = 0, 0,1, 0,5, jadi angka-angka ini tidak bergantung pada α (filter bekerja pada pool sebelum peringkat). Uji pada α=0,25: rata-rata 192/384 = 0,50.

## Q5. Sensitivitas terhadap α (dev; perbandingan himpunan `answer_id` lima item akhir dengan α=0)

| α | Pertanyaan dengan 5 item identik dengan α=0 (dari 150) | Rata-rata item berbeda dari α=0 per pertanyaan |
|---|---|---|
| 0 | 150 | 0,00 |
| 0,1 | 25 | 1,31 (197/150) |
| 0,25 | 7 | 1,83 (274/150) |
| 0,5 | 4 | 2,33 (350/150) |

Setiap pertanyaan punya tepat 5 item pada semua α.

## Selisih dengan tabel lama

Tidak ada selisih pada kolom α=0,5 dan α=0 (cocok semua). Kolom baru yang menggantikan α=0,5 sebagai nilai terpilih: **α=0,25** (72,7% accepted; 14,5% non-accepted dengan trust<0,3; trust 0,807; sim 0,653). Bila tabel Bab IV memakai kata "kemiripan", sebaiknya ditulis "kosinus mentah" agar tidak ambigu dengan `sim_norm`.

## Tidak dapat dikerjakan

- Hash sampel per-berkas hanya diambil dari manifest α=0,25; berkas α=0,5 tidak punya manifest, sehingga kesamaan sampel α=0,5 dibuktikan lewat `question_id` identik dan `config` identik, bukan lewat hash di manifest.
- Penanda eksplisit item hasil refill tidak ada di rekaman; hanya hitungan per pertanyaan (`v5_n_refilled`).
- Tidak ada rekaman development set α=0,25 versi "uji" (`c_v2_posthoc_test` adalah sampel uji 384, bukan dev); kolom uji pada Q3 dipakai sesuai permintaan.
