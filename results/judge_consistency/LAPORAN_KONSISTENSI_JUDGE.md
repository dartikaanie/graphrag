# Hasil uji konsistensi LLM-as-a-Judge: tingkat halusinasi pada run resmi dengan 3 kali pengulangan

Tanggal analisis: 2026-12-04. Sumber angka: `results/judge_consistency/analysis_3runs/` (`summary.md` dan berkas CSV `rates`, `summary`, `fixed_set`, `ordering`, `extra_T*`). Skrip: `llm/evaluation/judge_consistency.py` (pengulangan), `judge_consistency_analysis.py`, `judge_consistency_extra.py`, `judge_consistency_extra2.py`, `judge_consistency_extra3.py` (analisis).

## 1. Tujuan dan desain

Pertanyaan: seberapa stabil tingkat halusinasi hasil penilaian panel LLM-as-a-Judge jika tahap penilaian saja diulang pada jawaban dan konteks yang dibekukan.

- **Konfigurasi (5):** A, B-Vec, B-Acc, C-Acc, C-Acc+Vote; masing-masing 384 pertanyaan.
- **Run:** run 1 = hasil resmi; run 2 dan run 3 = pengulangan penuh tahap juri (1.152 panggilan per konfigurasi per run: 384 item × 3 juri).
- **Panel (`panel-v2`):** Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2, Qwen3-235B-A22B-Instruct-2507 (DeepInfra); label panel = agregasi 2 dari 3 resmi (`aggregate_labels`).
- **Paritas dengan run resmi:** prompt `judge-v2.3`, parser `pv2.3-1`, temperature 0,0, `max_tokens` 2000, `response_format` json_object, DeepSeek `reasoning_effort` none, tanpa top_p/seed/stop, maksimal 2 percobaan ulang. Hash prompt akhir diperiksa terhadap catatan resmi: 5.760 dari 5.760 identik. Perhitungan ulang run 1 dari catatan resmi cocok dengan file panel resmi (0 item berbeda pada kelima konfigurasi).
- **Kelengkapan:** semua 5 konfigurasi × 2 run pengulangan lengkap (1.152/1.152 record berlabel). Panggilan yang gagal (galat koneksi, parse_error, `finish=length`) tidak pernah dijadikan label; dicatat di berkas `*_failures.jsonl` dan diulang sesuai aturan resmi sampai berhasil. Biaya sekitar $1,3–1,4 per konfigurasi per run.
- **Definisi:** halusinasi = HALUSINASI_SEBAGIAN atau HALUSINASI_PENUH; ABSTAIN dikeluarkan dari penyebut; tingkat = (SEBAGIAN + PENUH) / (N − ABSTAIN), definisi repo. Penyebut berbeda per konfigurasi karena jumlah ABSTAIN berbeda (A tidak punya ABSTAIN pada panel).
- **Himpunan S (eksploratif):** item yang bukan ABSTAIN pada semua konfigurasi dan semua run, per unit. |S| = 265 (panel), 280 (Llama), 253 (DeepSeek), 261 (Qwen). S dipilih setelah melihat data, sehingga dilaporkan terpisah dari definisi repo.
- **Cakupan analisis:** deskriptif; interval kepercayaan dan uji hanya pada bagian 6 dan lampiran T1–T13 di `summary.md`, ditandai eksploratif.

## 2. Tingkat halusinasi per run, per konfigurasi

### 2.1 Panel (penyebut: item non-ABSTAIN tiap konfigurasi, definisi repo)

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Min–maks |
|---|---|---|---|---|---|
| A | 25,8% (99/384) | 27,1% (104/384) | 26,6% (102/384) | **26,5%** | 25,8%–27,1% |
| B-Vec | 24,8% (76/307) | 23,7% (73/308) | 22,7% (70/309) | **23,7%** | 22,7%–24,8% |
| B-Acc | 19,4% (62/320) | 20,9% (66/316) | 21,7% (70/322) | **20,7%** | 19,4%–21,7% |
| C-Acc | 18,8% (60/319) | 22,3% (70/314) | 20,1% (63/314) | **20,4%** | 18,8%–22,3% |
| C-Acc+Vote | 17,0% (54/318) | 21,7% (67/309) | 21,2% (67/316) | **20,0%** | 17,0%–21,7% |

Angka dalam kurung: jumlah halusinasi / penyebut. Rata-rata adalah rata-rata aritmetika dari tiga tingkat.

### 2.2 Panel pada himpunan S tetap (|S| = 265)

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Rentang (pp) |
|---|---|---|---|---|---|
| A | 22,3% (59) | 23,4% (62) | 22,6% (60) | **22,8%** | 1,1 |
| B-Vec | 24,9% (66) | 25,3% (67) | 24,5% (65) | **24,9%** | 0,8 |
| B-Acc | 21,5% (57) | 23,4% (62) | 23,0% (61) | **22,6%** | 1,9 |
| C-Acc | 20,4% (54) | 23,8% (63) | 20,8% (55) | **21,6%** | 3,4 |
| C-Acc+Vote | 18,5% (49) | 22,3% (59) | 22,3% (59) | **21,0%** | 3,8 |

Angka dalam kurung: jumlah halusinasi dari 265 item.

### 2.3 Per juri (penyebut per konfigurasi)

**Llama-3.3-70B**

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Min–maks |
|---|---|---|---|---|---|
| A | 6,0% (23/384) | 5,7% (22/384) | 6,5% (25/384) | **6,1%** | 5,7%–6,5% |
| B-Vec | 5,3% (17/319) | 5,0% (16/320) | 3,8% (12/319) | **4,7%** | 3,8%–5,3% |
| B-Acc | 3,6% (12/331) | 2,7% (9/331) | 3,3% (11/332) | **3,2%** | 2,7%–3,6% |
| C-Acc | 3,0% (10/329) | 4,3% (14/328) | 2,8% (9/327) | **3,4%** | 2,8%–4,3% |
| C-Acc+Vote | 3,6% (12/336) | 2,7% (9/336) | 1,8% (6/338) | **2,7%** | 1,8%–3,6% |

**DeepSeek-V3.2**

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Min–maks |
|---|---|---|---|---|---|
| A | 36,2% (139/384) | 33,3% (128/384) | 37,0% (142/384) | **35,5%** | 33,3%–37,0% |
| B-Vec | 38,6% (115/298) | 36,0% (109/303) | 34,9% (104/298) | **36,5%** | 34,9%–38,6% |
| B-Acc | 30,0% (92/307) | 33,2% (103/310) | 35,4% (109/308) | **32,9%** | 30,0%–35,4% |
| C-Acc | 31,7% (96/303) | 31,3% (96/307) | 31,0% (94/303) | **31,3%** | 31,0%–31,7% |
| C-Acc+Vote | 29,4% (89/303) | 35,3% (106/300) | 33,7% (102/303) | **32,8%** | 29,4%–35,3% |

**Qwen3-235B**

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Min–maks |
|---|---|---|---|---|---|
| A | 37,2% (143/384) | 38,8% (149/384) | 36,2% (139/384) | **37,4%** | 36,2%–38,8% |
| B-Vec | 35,7% (109/305) | 35,4% (107/302) | 35,3% (109/309) | **35,5%** | 35,3%–35,7% |
| B-Acc | 32,8% (104/317) | 32,8% (102/311) | 30,0% (96/320) | **31,9%** | 30,0%–32,8% |
| C-Acc | 30,7% (96/313) | 36,3% (109/300) | 32,3% (100/310) | **33,1%** | 30,7%–36,3% |
| C-Acc+Vote | 32,7% (104/318) | 32,9% (101/307) | 32,1% (100/312) | **32,6%** | 32,1%–32,9% |

### 2.4 Per juri pada himpunan S

**Llama-3.3-70B** (|S| = 280)

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Rentang (pp) |
|---|---|---|---|---|---|
| A | 6,1% (17) | 5,7% (16) | 5,4% (15) | **5,7%** | 0,7 |
| B-Vec | 4,6% (13) | 4,3% (12) | 3,9% (11) | **4,3%** | 0,7 |
| B-Acc | 3,2% (9) | 2,9% (8) | 3,6% (10) | **3,2%** | 0,7 |
| C-Acc | 1,8% (5) | 2,9% (8) | 2,1% (6) | **2,3%** | 1,1 |
| C-Acc+Vote | 3,9% (11) | 2,5% (7) | 2,1% (6) | **2,9%** | 1,8 |

**DeepSeek-V3.2** (|S| = 253)

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Rentang (pp) |
|---|---|---|---|---|---|
| A | 32,8% (83) | 31,6% (80) | 34,4% (87) | **32,9%** | 2,8 |
| B-Vec | 39,5% (100) | 38,3% (97) | 36,4% (92) | **38,1%** | 3,2 |
| B-Acc | 33,6% (85) | 36,0% (91) | 37,5% (95) | **35,7%** | 4,0 |
| C-Acc | 33,2% (84) | 32,0% (81) | 32,0% (81) | **32,4%** | 1,2 |
| C-Acc+Vote | 31,6% (80) | 37,2% (94) | 36,0% (91) | **34,9%** | 5,5 |

**Qwen3-235B** (|S| = 261)

| Konfigurasi | Run 1 (resmi) | Run 2 | Run 3 | Rata-rata | Rentang (pp) |
|---|---|---|---|---|---|
| A | 33,0% (86) | 34,1% (89) | 32,2% (84) | **33,1%** | 1,9 |
| B-Vec | 35,2% (92) | 36,0% (94) | 34,5% (90) | **35,2%** | 1,5 |
| B-Acc | 34,1% (89) | 34,9% (91) | 30,3% (79) | **33,1%** | 4,6 |
| C-Acc | 31,8% (83) | 36,0% (94) | 33,0% (86) | **33,6%** | 4,2 |
| C-Acc+Vote | 33,7% (88) | 32,6% (85) | 31,4% (82) | **32,6%** | 2,3 |

## 3. Konsistensi antar run

Kesepakatan label antar tiga run per item, dihitung pada item yang punya label di ketiga run. κ adalah Fleiss' κ dengan 3 run sebagai penilai: 4 kelas (FAKTUAL / SEBAGIAN / PENUH / ABSTAIN) dan 3 kelas (tidak halusinasi / halusinasi / ABSTAIN).

### 3.1 Panel

| Konfigurasi | Item berlabel sama di 3 run | Item berubah | κ Fleiss 4 kelas | κ Fleiss 3 kelas |
|---|---|---|---|---|
| A | 311/384 (81,0%) | 73 | 0,678 | 0,728 |
| B-Vec | 318/384 (82,8%) | 66 | 0,791 | 0,804 |
| B-Acc | 319/384 (83,1%) | 65 | 0,778 | 0,805 |
| C-Acc | 308/384 (80,2%) | 76 | 0,740 | 0,769 |
| C-Acc+Vote | 326/384 (84,9%) | 58 | 0,800 | 0,813 |

### 3.2 Per juri

**Llama-3.3-70B**

| Konfigurasi | Item berlabel sama di 3 run | Item berubah | κ Fleiss 4 kelas | κ Fleiss 3 kelas |
|---|---|---|---|---|
| A | 362/384 (94,3%) | 22 | 0,668 | 0,665 |
| B-Vec | 366/384 (95,3%) | 18 | 0,906 | 0,914 |
| B-Acc | 369/384 (96,1%) | 15 | 0,905 | 0,911 |
| C-Acc | 369/384 (96,1%) | 15 | 0,912 | 0,912 |
| C-Acc+Vote | 362/384 (94,3%) | 22 | 0,851 | 0,851 |

**DeepSeek-V3.2**

| Konfigurasi | Item berlabel sama di 3 run | Item berubah | κ Fleiss 4 kelas | κ Fleiss 3 kelas |
|---|---|---|---|---|
| A | 306/384 (79,7%) | 78 | 0,714 | 0,731 |
| B-Vec | 297/384 (77,3%) | 87 | 0,756 | 0,783 |
| B-Acc | 300/384 (78,1%) | 84 | 0,762 | 0,789 |
| C-Acc | 317/384 (82,6%) | 67 | 0,806 | 0,826 |
| C-Acc+Vote | 318/384 (82,8%) | 66 | 0,809 | 0,837 |

**Qwen3-235B**

| Konfigurasi | Item berlabel sama di 3 run | Item berubah | κ Fleiss 4 kelas | κ Fleiss 3 kelas |
|---|---|---|---|---|
| A | 277/384 (72,1%) | 107 | 0,619 | 0,655 |
| B-Vec | 295/384 (76,8%) | 89 | 0,747 | 0,771 |
| B-Acc | 280/384 (72,9%) | 104 | 0,692 | 0,726 |
| C-Acc | 266/384 (69,3%) | 118 | 0,657 | 0,693 |
| C-Acc+Vote | 273/384 (71,1%) | 111 | 0,675 | 0,698 |

Ringkasan: label panel sama di ketiga run pada 80–85% item (κ 4 kelas 0,68–0,80). Llama paling stabil (94–96% label sama) tetapi hanya menandai sekitar 2–6% item sebagai halusinasi, sehingga κ-nya turun pada pengukuran biner (α 0,43–0,71, AC1 0,95–0,99). DeepSeek (77–83% label sama) dan Qwen3-235B (69–76%) paling sering berganti label. Pada pengukuran biner (T1/T13, `summary.md`) panel mencapai α Krippendorff 0,61–0,73 (A, B-Vec, B-Acc, C-Acc, C-Acc+Vote pada penyebut masing-masing) dan 0,64–0,70 pada himpunan S; menurut konvensi α ini "tentative" atau di bawahnya, dan menurut konvensi κ "substantial". Konvensi bukan uji.

## 4. Urutan konfigurasi antar run

| Run | Urutan panel (rate terendah → tertinggi, penyebut tiap konfigurasi) |
|---|---|
| 1 | C-Acc+Vote < C-Acc < B-Acc < B-Vec < A |
| 2 | B-Acc < C-Acc+Vote < C-Acc < B-Vec < A |
| 3 | C-Acc < C-Acc+Vote < B-Acc < B-Vec < A |

Urutan konfigurasi berubah antar run: konfigurasi terendah adalah C-Acc+Vote pada run 1, B-Acc pada run 2 dan C-Acc pada run 3. A dan B-Vec selalu menjadi dua yang tertinggi (A tertinggi pada ketiga run, B-Vec kedua). Korelasi urutan antar run (Kendall τ, rata-rata tiga pasangan run) untuk panel 0,60 (penyebut sendiri) dan 0,56 (S).

## 5. Run 1 (resmi) dibandingkan dengan rata-rata tiga run (panel)

| Konfigurasi | Run 1 (resmi) | Rata-rata 3 run | Run 1 − rata-rata (pp) |
|---|---|---|---|
| A | 25,8% | 26,5% | -0,7 |
| B-Vec | 24,8% | 23,7% | +1,1 |
| B-Acc | 19,4% | 20,7% | -1,3 |
| C-Acc | 18,8% | 20,4% | -1,6 |
| C-Acc+Vote | 17,0% | 20,0% | -3,0 |

Run 1 lebih rendah daripada rata-rata tiga run pada 4 dari 5 konfigurasi (penyebut sendiri) dan pada kelima konfigurasi (himpunan S), paling besar pada C-Acc+Vote (−3,0 pp; DeepSeek −3,4 pp). Kontras panel B-Vec − C-Acc+Vote bernilai +7,8 pp pada run 1 dan +3,7 pp pada rata-rata tiga run (penyebut sendiri); pada S +6,4 dan +3,9 pp. Pada A selisih run 1 terhadap rata-rata −0,7 pp.

## 6. Kontras antar konfigurasi (eksploratif, panel pada S, |S| = 265)

Skor per item = rata-rata label biner 3 run; selisih rata-rata X − Y dengan CI 95% bootstrap berpasangan atas item (B = 10.000); p McNemar pada label mayoritas 3 run; koreksi Holm atas 7 kontras. Tidak ada kontras primer yang ditetapkan di repo (C-Acc dan C-Acc+Vote didefinisikan setelah hasil C-v2 dilihat), jadi ketujuh kontras diperlakukan sama.

| Kontras (X − Y) | Selisih rata-rata (pp) | CI 95% (pp) | P(selisih < 0) | p McNemar | p Holm (7) |
|---|---|---|---|---|---|
| A - C-Acc | +1,13 | [-4,53; +6,67] | 0,355 | 1,0 | 1,0 |
| A - C-Acc+Vote | +1,76 | [-4,03; +7,42] | 0,279 | 0,5 | 1,0 |
| B-Vec - B-Acc | +2,26 | [-1,89; +6,42] | 0,166 | 0,401 | 1,0 |
| B-Vec - C-Acc | +3,27 | [-1,64; +8,05] | 0,11 | 0,443 | 1,0 |
| B-Vec - C-Acc+Vote | +3,90 | [-0,88; +8,68] | 0,066 | 0,098 | 0,689 |
| B-Acc - C-Acc | +1,01 | [-3,40; +5,66] | 0,346 | 1,0 | 1,0 |
| C-Acc - C-Acc+Vote | +0,63 | [-3,90; +5,41] | 0,4 | 0,512 | 1,0 |

Semua CI panel memuat 0. B-Vec lebih tinggi daripada B-Acc, C-Acc dan C-Acc+Vote pada 11, 11 dan 12 dari 12 kombinasi unit × run, dan pada panel di setiap run (+1,5 sampai +6,4 pp); kontras lain berganti tanda antar run atau unit. Daya uji rendah: selisih minimum terdeteksi sekitar 7,5–9,4 pp untuk label biner panel pada S (4,3–5,8 pp pada skor lunak 249 item), sedangkan selisih yang teramati 0,6–3,9 pp.

## 7. Temuan utama

1. **Angka agregat bergeser 1–5 poin antar run, label per item lebih tidak stabil.** Rentang tingkat halusinasi panel antar run 1,3–4,7 poin per konfigurasi, tetapi 15–20% item panel berganti label (dua arah, sebagian saling meniadakan).
2. **Dua kelompok bertahan di ketiga run.** A (26,5%) dan B-Vec (23,7%) lebih tinggi daripada B-Acc (20,7%), C-Acc (20,4%) dan C-Acc+Vote (20,0%). Selisih antar tiga sel terendah (0,3–0,7 poin pada rata-rata tiga run) lebih kecil daripada rentang antar run dalam satu sel (2,3–4,7 poin).
3. **Run resmi cenderung sedikit lebih menguntungkan konfigurasi C.** Terutama C-Acc+Vote (17,0% pada run 1, 21,7% dan 21,2% pada run 2 dan 3), sebagian besar melalui DeepSeek. Arah kenaikan tidak seragam: B-Vec turun (24,8 → 23,7 → 22,7%), A naik tipis.
4. **Ketidakstabilan lebih banyak berasal dari juri dan item daripada dari pergeseran satu run penuh.** Dekomposisi varians label juri individual: interaksi item × juri 33,5%, residual 28,7%, item 21,1%, juri 16,6%, pergeseran satu run dalam satu juri 0,0–0,1%.
5. **Item yang di-ABSTAIN konfigurasi retrieval memang lebih sulit bagi A.** Tingkat halusinasi A 36,5–41,0% pada item yang di-ABSTAIN di ketiga run, dan 23,3–24,8% pada item yang dijawab.
6. **Panjang jawaban berkaitan dengan skor halusinasi.** +9,7 pp per penggandaan panjang pada panel [CI +4,0; +15,5]; jawaban A rata-rata 436 kata, jawaban sel retrieval 281–288 kata, sehingga koreksi panjang terhadap A bergantung pada bentuk model.

## 8. Dugaan penyebab kenaikan pada run 2 dan 3 (belum terbukti)

(1) Regresi ke rata-rata: konfigurasi C dipilih setelah hasil run 1 baik; (2) perubahan di sisi penyedia layanan (kuantisasi/serving) antara 30 November dan setelahnya; (3) ketidakdeterministikan pada temperature 0 (batching, mixture-of-experts) yang diperbesar oleh pemungutan suara 2 dari 3 pada item perbatasan. Data tidak membedakan ketiganya; pergeseran antar run tidak mengarah seragam (B-Vec turun, A hampir tetap), dan komponen pergeseran satu run penuh dalam satu juri mendekati 0, yang tidak mendukung pergeseran seragam di sisi layanan sebagai penjelasan tunggal.

## 9. Keterbatasan

- Tiga run per konfigurasi, satu penyedia layanan, satu panel; tidak ada interval kepercayaan pada angka per run dan tidak ada uji signifikansi pada bagian 2–5.
- Himpunan S dan S_J (249 item, juri individual) dipilih setelah melihat data; menghilangkan item yang sering ABSTAIN. Perubahan κ/α antara T1 dan S dapat berasal dari perubahan himpunan item, bukan dari perubahan kualitas juri.
- Dekomposisi varians memakai metode momen pada label 0/1 (bukan GLMM logistik; R dan statsmodels tidak tersedia); komponen negatif dipotong ke 0.
- Panjang jawaban diukur dalam kata (token jawaban tidak tersimpan).
- Model juri tetap; hasil tidak mengevaluasi validitas juri terhadap anotasi manusia, hanya konsistensinya antar run.

## 10. Berkas

| Berkas | Isi |
|---|---|
| `results/judge_consistency/run_2/`, `run_3/` | catatan juri mentah tiap run (satu berkas per konfigurasi) dan `*_failures.jsonl` |
| `results/judge_consistency/analysis_3runs/summary.md` | semua tabel (laporan lengkap, termasuk T1–T13) |
| `results/judge_consistency/analysis_3runs/*.csv` | `rates`, `summary`, `fixed_set`, `ordering`, `common`, `verify`, `extra_T*` |
| `results/judge_consistency/analysis_3runs/tables.tex` | tabel LaTeX tingkat halusinasi panel |
