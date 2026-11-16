# Laporan hasil evaluasi: A, B, C-Acc, C-Acc+Vote

Tanggal hitung ulang: 2026-11-15. Versi kode: git `ea2cbcc` (perubahan belum di-commit pada kode metrik: ?? llm/evaluation/common_denominator_report.py). Skrip: `laporan_hasil/hitung_ulang.py` (CSV) dan `laporan_hasil/laporan_tulis.py` (laporan). Semua angka dihitung ulang dari file jawaban, label per juri, klaim per juri, konteks dan latensi mentah; tanpa panggilan LLM. Angka desimal memakai koma; selisih dalam poin persentase (pp) atau satuan asli. Tidak ada uji signifikansi.

## Run yang dipakai

| kondisi | path run | N | model | seed | mulai (UTC) | selesai (UTC) | config_hash | gagal |
|---|---|---|---|---|---|---|---|---|
| A | llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl | 384 | gpt-4o-mini | 42 | 2026-10-26T08:16:20.166303+00:00 | 2026-10-26T09:07:36.112515+00:00 | 24bf2a629b | 0 |
| B | llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl | 384 | gpt-4o-mini | 42 | 2026-10-26T09:08:07.163192+00:00 | 2026-10-26T09:50:22.102627+00:00 | 4313f6c578 | 0 |
| C-Acc | llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl | 384 | gpt-4o-mini | 42 | 2026-11-04T03:06:05.540049+00:00 | 2026-11-04T03:42:06.600170+00:00 | 7048606315 | 0 |
| C-Acc+Vote | llm/c_graphrag/results/main_cells/cacc_vote/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl | 384 | gpt-4o-mini | 42 | 2026-11-04T15:13:23.399447+00:00 | 2026-11-04T15:54:27.135517+00:00 | b71a886f71 | 0 |

Sumber: `csv/00_daftar_run.csv`; registri `results/run_registry.json` lewat `main_cells_report.specs_from_registry`. Juri: DeepSeek-V3.2, Llama-3.3-70B, Qwen3-235B (panel-v2, prompt judge-v2.3).

## Ringkasan konfirmasi (angka acuan vs hitung ulang)

| bagian | COCOK | BEDA | TIDAK DAPAT DIHITUNG | total |
|---|---|---|---|---|
| 1. Hallucination rate | 62 | 0 | 0 | 62 |
| 2. Faithfulness dan citation support | 18 | 0 | 0 | 18 |
| 3. Answer dan context relevance | 13 | 0 | 0 | 13 |
| 4. Metrik pendukung | 33 | 0 | 0 | 33 |
| 5. Hasil lain (NF5) | 3 | 0 | 0 | 3 |
| Total | 129 | 0 | 0 | 129 |

Status COCOK = selisih hanya dalam pembulatan tampilan angka acuan. Daftar per angka: `konfirmasi_angka.csv`. Tidak ada angka BEDA. Kasus tepat di batas pembulatan (selisih persis setengah satuan digit terakhir, mis. 31,25% dibaca 31,2% pada acuan): halu incl. ABSTAIN (%) C-Acc+Vote (acuan 31,2, hitung ulang 31,250); unanimous (%) C-Acc+Vote (acuan 56,2, hitung ulang 56,250).

---
## Bagian 1. Hallucination rate

**Definisi (kode).** Label per juri: `answer_attempted` salah → ABSTAIN; selain itu halusinasi bila klaim berlabel salah (`judge_binary.py:46-53`). Label panel (`judge_panel_aggregate.py:9-14`, `:60-65`): bila ≥2 juri ABSTAIN → ABSTAIN; selain itu median skor ordinal (FAKTUAL 0, SEBAGIAN 1, PENUH 2); setara mayoritas 2-dari-3 pada halusinasi ya/tidak. Unit: jawaban (384 per kondisi). Halusinasi = panel SEBAGIAN + PENUH. *Excl. ABSTAIN* = halusinasi ÷ (halusinasi + FAKTUAL); *incl. ABSTAIN* = (halusinasi + ABSTAIN) ÷ semua jawaban dengan label panel (`official_report.py:81-92`). Unanimous = ketiga label juri (4 kelas) sama ÷ jawaban dengan tiga label (`official_report.py` `run_section`). Dihitung per panel (1a-1c, 1e-1f) dan per juri (1d, 1g).

### 1a. Per kondisi (384 pertanyaan)

| kondisi | N | halusinasi | halu excl. ABSTAIN | halu incl. ABSTAIN | ABSTAIN (n) | ABSTAIN (%) | unanimous (%) |
|---|---|---|---|---|---|---|---|
| A | 384 | 99 | 25,78% (99/384) | 25,78% | 0 | 0,00% | 53,65% (206/384) |
| B | 384 | 76 | 24,76% (76/307) | 39,84% | 77 | 20,05% | 56,77% (218/384) |
| C-Acc | 384 | 60 | 18,81% (60/319) | 32,55% | 65 | 16,93% | 57,03% (219/384) |
| C-Acc+Vote | 384 | 54 | 16,98% (54/318) | 31,25% | 66 | 17,19% | 56,25% (216/384) |

Sumber: `csv/1a_hallucination_per_kondisi.csv`. Pertanyaan tanpa label panel (UNRESOLVED): 0 pada semua kondisi.

### 1b. Himpunan S

**Definisi S** (`llm/evaluation/common_denominator_report.py:6-8`, `build`): pertanyaan yang label panelnya BUKAN ABSTAIN pada B, C-Acc dan C-Acc+Vote (A tidak memiliki ABSTAIN: 0; label UNRESOLVED: 0). Perhitungan: ABSTAIN B ∪ C-Acc ∪ C-Acc+Vote = 106 pertanyaan (hanya B 20; hanya C-Acc 10; hanya C-Acc+Vote 9; B&C-Acc saja 10; B&C-Acc+Vote saja 12; C-Acc&C-Acc+Vote saja 10; ketiganya 35). |S| = 384 − 106 = 278. Laju pada S = halusinasi ÷ |S| (penyebut sama untuk semua kondisi).

| kondisi | |S| | halusinasi pada S | laju pada S |
|---|---|---|---|
| A | 278 | 62 | 22,30% |
| B | 278 | 69 | 24,82% |
| C-Acc | 278 | 55 | 19,78% |
| C-Acc+Vote | 278 | 49 | 17,63% |

Data grafik batang (tiga seri; `csv/1b_data_grafik.csv`):

| kondisi | excl. ABSTAIN | incl. ABSTAIN | pada S (|S| = 278) |
|---|---|---|---|
| A | 38400,00% | 9900,00% | 22,30% |
| B | 38400,00% | 7600,00% | 24,82% |
| C-Acc | 38400,00% | 6000,00% | 19,78% |
| C-Acc+Vote | 38400,00% | 5400,00% | 17,63% |

### 1c. Distribusi label panel

| kondisi | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | jumlah |
|---|---|---|---|---|---|
| A | 285 (74,2%) | 12 (3,1%) | 87 (22,7%) | 0 (0,0%) | 384 |
| B | 231 (60,2%) | 6 (1,6%) | 70 (18,2%) | 77 (20,1%) | 384 |
| C-Acc | 259 (67,4%) | 15 (3,9%) | 45 (11,7%) | 65 (16,9%) | 384 |
| C-Acc+Vote | 264 (68,8%) | 7 (1,8%) | 47 (12,2%) | 66 (17,2%) | 384 |

Sumber: `csv/1c_distribusi_label_panel.csv`.

### 1d. Label per juri

| kondisi | juri | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | halusinasi | halu excl. | halu incl. | jumlah |
|---|---|---|---|---|---|---|---|---|---|
| A | DeepSeek-V3.2 | 245 (63,8%) | 10 (2,6%) | 129 (33,6%) | 0 (0,0%) | 139 | 36,2% | 36,2% | 384 |
| A | Llama-3.3-70B | 361 (94,0%) | 4 (1,0%) | 19 (4,9%) | 0 (0,0%) | 23 | 6,0% | 6,0% | 384 |
| A | Qwen3-235B | 241 (62,8%) | 27 (7,0%) | 116 (30,2%) | 0 (0,0%) | 143 | 37,2% | 37,2% | 384 |
| B | DeepSeek-V3.2 | 183 (47,7%) | 10 (2,6%) | 105 (27,3%) | 86 (22,4%) | 115 | 38,6% | 52,3% | 384 |
| B | Llama-3.3-70B | 302 (78,6%) | 3 (0,8%) | 14 (3,6%) | 65 (16,9%) | 17 | 5,3% | 21,4% | 384 |
| B | Qwen3-235B | 196 (51,0%) | 16 (4,2%) | 93 (24,2%) | 79 (20,6%) | 109 | 35,7% | 49,0% | 384 |
| C-Acc | DeepSeek-V3.2 | 207 (53,9%) | 11 (2,9%) | 85 (22,1%) | 81 (21,1%) | 96 | 31,7% | 46,1% | 384 |
| C-Acc | Llama-3.3-70B | 319 (83,1%) | 2 (0,5%) | 8 (2,1%) | 55 (14,3%) | 10 | 3,0% | 16,9% | 384 |
| C-Acc | Qwen3-235B | 217 (56,5%) | 21 (5,5%) | 75 (19,5%) | 71 (18,5%) | 96 | 30,7% | 43,5% | 384 |
| C-Acc+Vote | DeepSeek-V3.2 | 214 (55,7%) | 7 (1,8%) | 82 (21,4%) | 81 (21,1%) | 89 | 29,4% | 44,3% | 384 |
| C-Acc+Vote | Llama-3.3-70B | 324 (84,4%) | 1 (0,3%) | 11 (2,9%) | 48 (12,5%) | 12 | 3,6% | 15,6% | 384 |
| C-Acc+Vote | Qwen3-235B | 214 (55,7%) | 13 (3,4%) | 91 (23,7%) | 66 (17,2%) | 104 | 32,7% | 44,3% | 384 |

Sumber: `csv/1d_label_per_juri.csv` (record juri tak terpakai: 0).

### 1e. Kesepakatan antar-juri

| kondisi | pertanyaan dengan 3 label | 3 sama | 2-1 | 1-1-1 | unanimous (%) |
|---|---|---|---|---|---|
| A | 384 | 206 | 168 | 10 | 53,6% |
| B | 384 | 218 | 161 | 5 | 56,8% |
| C-Acc | 384 | 219 | 147 | 18 | 57,0% |
| C-Acc+Vote | 384 | 216 | 156 | 12 | 56,2% |

Kesepakatan berpasangan pada label 4 kelas (Cohen's kappa dihitung dari tabel kontingensi pasangan itu):

| kondisi | juri 1 | juri 2 | pasangan | sama (n) | sama (%) | kappa |
|---|---|---|---|---|---|---|
| A | DeepSeek-V3.2 | Llama-3.3-70B | 384 | 255 | 66,4% | 0,124 |
| A | DeepSeek-V3.2 | Qwen3-235B | 384 | 283 | 73,7% | 0,470 |
| A | Llama-3.3-70B | Qwen3-235B | 384 | 248 | 64,6% | 0,102 |
| B | DeepSeek-V3.2 | Llama-3.3-70B | 384 | 255 | 66,4% | 0,418 |
| B | DeepSeek-V3.2 | Qwen3-235B | 384 | 289 | 75,3% | 0,615 |
| B | Llama-3.3-70B | Qwen3-235B | 384 | 271 | 70,6% | 0,469 |
| C-Acc | DeepSeek-V3.2 | Llama-3.3-70B | 384 | 259 | 67,4% | 0,371 |
| C-Acc | DeepSeek-V3.2 | Qwen3-235B | 384 | 275 | 71,6% | 0,536 |
| C-Acc | Llama-3.3-70B | Qwen3-235B | 384 | 270 | 70,3% | 0,406 |
| C-Acc+Vote | DeepSeek-V3.2 | Llama-3.3-70B | 384 | 266 | 69,3% | 0,382 |
| C-Acc+Vote | DeepSeek-V3.2 | Qwen3-235B | 384 | 275 | 71,6% | 0,528 |
| C-Acc+Vote | Llama-3.3-70B | Qwen3-235B | 384 | 263 | 68,5% | 0,372 |

Sumber: `csv/1e_kesepakatan_3juri.csv`, `csv/1e_kesepakatan_berpasangan.csv`.

### 1f. Hitungan berpasangan per pertanyaan

Kondisi A-D memakai himpunan 384 ID yang sama (lihat 5d). Halusinasi = panel SEBAGIAN/PENUH. Perlakuan ABSTAIN: (i) *dikeluarkan*: pasangan dengan ABSTAIN pada salah satu kondisi tidak dihitung (kolom dikeluarkan); (ii) *dihitung halusinasi*: ABSTAIN diperlakukan sebagai gagal. Definisi paralel dengan `official_report.paired_counts` (`official_report.py:493`).

| kondisi 1 | kondisi 2 | perlakuan ABSTAIN | hanya kondisi 1 | hanya kondisi 2 | keduanya | tidak keduanya | dikeluarkan | jumlah |
|---|---|---|---|---|---|---|---|---|
| C-Acc+Vote | A | abstain dikeluarkan | 30 | 53 | 24 | 211 | 66 | 384 |
| C-Acc+Vote | A | abstain dihitung halusinasi | 74 | 53 | 46 | 211 | 0 | 384 |
| C-Acc+Vote | B | abstain dikeluarkan | 23 | 43 | 28 | 194 | 96 | 384 |
| C-Acc+Vote | B | abstain dihitung halusinasi | 37 | 70 | 83 | 194 | 0 | 384 |
| C-Acc | A | abstain dikeluarkan | 39 | 56 | 21 | 203 | 65 | 384 |
| C-Acc | A | abstain dihitung halusinasi | 82 | 56 | 43 | 203 | 0 | 384 |
| C-Acc | B | abstain dikeluarkan | 23 | 40 | 33 | 191 | 97 | 384 |
| C-Acc | B | abstain dihitung halusinasi | 40 | 68 | 85 | 191 | 0 | 384 |
| C-Acc+Vote | C-Acc | abstain dikeluarkan | 28 | 36 | 23 | 211 | 86 | 384 |
| C-Acc+Vote | C-Acc | abstain dihitung halusinasi | 48 | 53 | 72 | 211 | 0 | 384 |

Sumber: `csv/1f_berpasangan.csv`.

### 1g. Definisi ABSTAIN dan hubungan himpunan

ABSTAIN panel = label panel ABSTAIN (≥2 juri ABSTAIN; `judge_panel_aggregate.py:60`). ABSTAIN per juri = `answer_attempted` salah pada record juri itu. Dua definisi ini berbeda dan dipakai pada metrik berbeda (lihat Bagian 2).

| kondisi | himpunan | jumlah | ABSTAIN panel ⊆ himpunan ini | irisan dengan ABSTAIN panel |
|---|---|---|---|---|
| B | panel | 77 |  |  |
| B | DeepSeek-V3.2 | 86 | True | 77 |
| B | Llama-3.3-70B | 65 | False | 65 |
| B | Qwen3-235B | 79 | True | 77 |
| B | union_3juri | 88 | True | 77 |
| B | irisan_3juri | 65 | False | 65 |
| C-Acc | panel | 65 |  |  |
| C-Acc | DeepSeek-V3.2 | 81 | True | 65 |
| C-Acc | Llama-3.3-70B | 55 | False | 54 |
| C-Acc | Qwen3-235B | 71 | True | 65 |
| C-Acc | union_3juri | 88 | True | 65 |
| C-Acc | irisan_3juri | 54 | False | 54 |
| C-Acc+Vote | panel | 66 |  |  |
| C-Acc+Vote | DeepSeek-V3.2 | 81 | True | 66 |
| C-Acc+Vote | Llama-3.3-70B | 48 | False | 48 |
| C-Acc+Vote | Qwen3-235B | 66 | False | 64 |
| C-Acc+Vote | union_3juri | 83 | True | 66 |
| C-Acc+Vote | irisan_3juri | 46 | False | 46 |

Sumber: `csv/1g_abstain_himpunan.csv`; `csv/1g_abstain_panel_vs_2juri.csv` (himpunan 'ABSTAIN pada ≥2 juri' sama dengan ABSTAIN panel pada ketiga kondisi: B True, C-Acc True, C-Acc+Vote True).

### 1h. Temuan yang didukung data (deskriptif)

1. Halu excl. ABSTAIN (panel): A 25,8%, B 24,8%, C-Acc 18,8%, C-Acc+Vote 17,0% (deskriptif).
2. Halu incl. ABSTAIN: A 25,8%, B 39,8%, C-Acc 32,6%, C-Acc+Vote 31,2%; B memiliki ABSTAIN terbanyak (77) (deskriptif).
3. Pada S (|S| = 278): A 22,30%, B 24,82%, C-Acc 19,78%, C-Acc+Vote 17,63%; urutan B > C-Acc > C-Acc+Vote tampak pada ketiga ukuran, A berada di antara C-Acc dan B pada S (deskriptif).
4. Dari label panel, kasus PENUH: A 87, B 70, C-Acc 45, C-Acc+Vote 47; SEBAGIAN: 12, 6, 15, 7 (deskriptif).
5. Laju halu excl. berbeda tajam antar juri pada kondisi yang sama: B 38,6% (DeepSeek), 5,3% (Llama), 35,7% (Qwen) (deskriptif).
6. Unanimous 3 juri: A 53,6%, B 56,8%, C-Acc 57,0%, C-Acc+Vote 56,2% (deskriptif).
7. ABSTAIN per juri jauh berbeda (B: DeepSeek 86, Llama 65, Qwen 79; panel 77) (deskriptif).

---
## Bagian 2. Faithfulness dan citation support (B, C-Acc, C-Acc+Vote)

### 2a. Definisi eksak

- Unit: **klaim faktual** pada jawaban yang dicoba (`answer_attempted` benar) oleh juri itu; dinilai **per juri**, tiap juri memiliki daftar klaimnya sendiri (`official_report.py:104-139`, `claim_stats`).
- Konteks pembanding: hanya konteks yang diambil (retrieved_context) kondisi itu; A tidak punya konteks sehingga tidak dihitung.
- Faithfulness micro = klaim `supported_by_context == YES` ÷ klaim bernilai YES atau NO (nilai lain, mis. N/A atau kosong, keluar dari penyebut, tidak diimputasi). Faithfulness macro (per juri) = rata-rata dari rasio YES÷(YES+NO) per jawaban, pada jawaban dengan ≥1 klaim bernilai YES/NO.
- Citation support micro = klaim dengan `cited_item_supports == YES` ÷ klaim dengan nilai YES atau NO pada kolom itu; macro dengan cara sama per jawaban.
- Gabungan panel: micro = penjumlahan klaim ketiga juri (`official_report.py:142-151`, `pool_claim_stats`). **Macro gabungan tidak didefinisikan di kode**; skrip ini memakai rata-rata tiga macro juri (satu-satunya definisi yang mereproduksi angka acuan 61,8 / 58,3 / 57,2).
- **ABSTAIN dikeluarkan menurut ABSTAIN per juri**, bukan label panel: `official_report.py:115` (`if is_unusable(r) or not r.get("answer_attempted"): continue`), dipanggil per juri di `main_cells_report.py:92`. Jadi jawaban yang dikeluarkan berbeda per juri (kolom 2b), dan 86/81/81 hanya jumlah DeepSeek. Penyebut sitasi pada metrik sitasi (Bagian 4b) memakai ABSTAIN **panel** (77/65/66). Dua definisi itu berbeda (audit: `analysis_abstain/LAPORAN.md`). Dampak numerik pada 2e.

### 2b. Tabel panel

| kondisi | jawaban | ABSTAIN dikeluarkan (DeepSeek / Llama / Qwen) | klaim dinilai | YES | NO | faithfulness micro | faithfulness macro | klaim bersitasi dinilai | citation support micro | citation support macro |
|---|---|---|---|---|---|---|---|---|---|---|
| B | 384 | 86 / 65 / 79 | 4895 | 3001 | 1894 | 61,31% | 61,83% | 2185 | 90,21% | 86,91% |
| C-Acc | 384 | 81 / 55 / 71 | 4909 | 2838 | 2071 | 57,81% | 58,27% | 2082 | 90,87% | 89,12% |
| C-Acc+Vote | 384 | 81 / 48 / 66 | 5065 | 2899 | 2166 | 57,24% | 57,18% | 2132 | 89,63% | 88,77% |

Sumber: `csv/2b_panel_faithfulness.csv`.

### 2c. Per juri (pembilang ÷ penyebut = persentase)

| kondisi | juri | jawaban dinilai | faithfulness micro | faithfulness macro (jawaban) | citation support micro | citation support macro (jawaban) |
|---|---|---|---|---|---|---|
| B | DeepSeek-V3.2 | 298 | 935÷1884 = 49,6% | 50,5% (290) | 511÷619 = 82,6% | 78,7% (213) |
| B | Llama-3.3-70B | 319 | 863÷1389 = 62,1% | 60,9% (319) | 717÷769 = 93,2% | 90,5% (266) |
| B | Qwen3-235B | 305 | 1203÷1622 = 74,2% | 74,1% (300) | 743÷797 = 93,2% | 91,6% (246) |
| C-Acc | DeepSeek-V3.2 | 303 | 875÷1901 = 46,0% | 46,5% (297) | 472÷576 = 81,9% | 81,1% (204) |
| C-Acc | Llama-3.3-70B | 329 | 802÷1391 = 57,7% | 56,2% (329) | 696÷745 = 93,4% | 91,6% (262) |
| C-Acc | Qwen3-235B | 313 | 1161÷1617 = 71,8% | 72,1% (310) | 724÷761 = 95,1% | 94,7% (242) |
| C-Acc+Vote | DeepSeek-V3.2 | 303 | 884÷1915 = 46,2% | 47,3% (298) | 483÷575 = 84,0% | 84,8% (202) |
| C-Acc+Vote | Llama-3.3-70B | 336 | 819÷1472 = 55,6% | 53,5% (336) | 713÷784 = 90,9% | 90,4% (268) |
| C-Acc+Vote | Qwen3-235B | 318 | 1196÷1678 = 71,3% | 70,7% (315) | 715÷773 = 92,5% | 91,2% (248) |

Sumber: `csv/2c_per_juri.csv` (kolom `abstain_juri_dikeluarkan` dan `tak_terpakai` ada di CSV).

### 2d. Distribusi penilaian pada tingkat klaim

| kondisi | juri | klaim total | supported YES | supported NO | supported lain | klaim dg item sitasi | klaim tanpa item sitasi | sitasi YES | sitasi NO | sitasi lain | UNVERIFIABLE (n, %) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B | DeepSeek-V3.2 | 2021 | 935 | 949 | {'NULL': 137} | 619 | 1402 | 511 | 108 | {'NULL': 1402} | 913 (45,2%) |
| B | Llama-3.3-70B | 1400 | 863 | 526 | {'NULL': 11} | 769 | 631 | 717 | 52 | {'NULL': 631} | 599 (42,8%) |
| B | Qwen3-235B | 1687 | 1203 | 419 | {'NULL': 65} | 797 | 890 | 743 | 54 | {'NULL': 890} | 465 (27,6%) |
| C-Acc | DeepSeek-V3.2 | 1987 | 875 | 1026 | {'NULL': 86} | 576 | 1411 | 472 | 104 | {'NULL': 1411} | 850 (42,8%) |
| C-Acc | Llama-3.3-70B | 1406 | 802 | 589 | {'NULL': 15} | 745 | 661 | 696 | 49 | {'NULL': 661} | 622 (44,2%) |
| C-Acc | Qwen3-235B | 1648 | 1161 | 456 | {'NULL': 31} | 761 | 887 | 724 | 37 | {'NULL': 887} | 468 (28,4%) |
| C-Acc+Vote | DeepSeek-V3.2 | 2033 | 884 | 1031 | {'NULL': 118} | 575 | 1458 | 483 | 92 | {'NULL': 1458} | 906 (44,6%) |
| C-Acc+Vote | Llama-3.3-70B | 1482 | 819 | 653 | {'NULL': 10} | 784 | 698 | 713 | 71 | {'NULL': 698} | 620 (41,8%) |
| C-Acc+Vote | Qwen3-235B | 1721 | 1196 | 482 | {'NULL': 43} | 773 | 948 | 715 | 58 | {'NULL': 948} | 431 (25,0%) |

Sumber: `csv/2d_distribusi_klaim.csv` (kolom `verdict_semua` memuat seluruh nilai `verdict`). 'Lain' = nilai selain YES/NO (mis. N/A), yang keluar dari penyebut.

### 2e. Uji kepekaan: hanya ABSTAIN panel dikeluarkan

| kondisi | versi | klaim dinilai | faith. micro | faith. macro | cit. micro | cit. macro | Δ faith. micro (pp) | Δ faith. macro (pp) | Δ cit. micro (pp) | Δ cit. macro (pp) |
|---|---|---|---|---|---|---|---|---|---|---|
| B | utama (ABSTAIN per juri dikeluarkan) | 4895 | 61,31% | 61,83% | 90,21% | 86,91% |  |  |  |  |
| B | hanya ABSTAIN panel dikeluarkan | 4853 | 61,41% | 61,98% | 90,29% | 86,98% | 0,10 | 0,15 | 0,09 | 0,07 |
| C-Acc | utama (ABSTAIN per juri dikeluarkan) | 4909 | 57,81% | 58,27% | 90,87% | 89,12% |  |  |  |  |
| C-Acc | hanya ABSTAIN panel dikeluarkan | 4878 | 57,91% | 58,42% | 90,86% | 89,09% | 0,10 | 0,15 | -0,01 | -0,02 |
| C-Acc+Vote | utama (ABSTAIN per juri dikeluarkan) | 5065 | 57,24% | 57,18% | 89,63% | 88,77% |  |  |  |  |
| C-Acc+Vote | hanya ABSTAIN panel dikeluarkan | 5003 | 57,49% | 57,63% | 89,62% | 88,85% | 0,25 | 0,44 | -0,02 | 0,08 |

Selisih terkecil (nilai mutlak) 0,01 pp dan terbesar 0,44 pp (audit sebelumnya melaporkan 0,01-0,45 pp). Urutan faithfulness B > C-Acc > C-Acc+Vote tidak berubah pada micro maupun macro. Sumber: `csv/2e_kepekaan_abstain_panel.csv`.

### 2f. Temuan yang didukung data (deskriptif)

1. Faithfulness micro: B 61,3%, C-Acc 57,8%, C-Acc+Vote 57,2%; macro: 61,8%, 58,3%, 57,2% (deskriptif).
2. Citation support micro: 90,2%, 90,9%, 89,6% (deskriptif).
3. Faithfulness micro berbeda antar juri: B DeepSeek 49,6%, Llama 62,1%, Qwen 74,2% (deskriptif).
4. Penghitungan ulang dengan ABSTAIN panel mengubah angka kurang dari 0,5 pp tanpa mengubah urutan (deskriptif).
5. Faithfulness dan halusinasi tidak memakai daftar ABSTAIN yang sama (per juri vs panel); lihat 2a (deskriptif).

---
## Bagian 3. Answer relevance dan context relevance

**Definisi.** Answer relevance (`ansrel-v1`): satu label per jawaban per juri; skor MENJAWAB 1, MENJAWAB_SEBAGIAN 0,5, TIDAK_MENJAWAB 0. Context relevance (`ctxrel-v2`): satu label per item konteks per pertanyaan (5 item × 384 = 1920 per kondisi); skor RELEVANT 1, PARTIAL 0,5, IRRELEVANT 0. Aturan panel kedua metrik (`secondary_panel.py:357-369`): mayoritas ≥2 dari 3, bila ketiganya berbeda median pada skala ordinal. (Berbeda dari panel halusinasi, yang tidak memiliki mayoritas ABSTAIN-lalu-median seperti di sini.) Skor panel = rata-rata skor label panel; skor per juri = rata-rata skor label juri. Data juri dari berkas record sekunder terdaftar (`main_cells_report.specs_from_registry`).

### 3a. Answer relevance

| kondisi | sumber | dinilai | MENJAWAB | SEBAGIAN | TIDAK | skor rata-rata |
|---|---|---|---|---|---|---|
| A | panel | 384 | 360 (93,8%) | 24 (6,2%) | 0 (0,0%) | 0,969 |
| A | DeepSeek-V3.2 | 384 | 306 (79,7%) | 78 (20,3%) | 0 (0,0%) | 0,898 |
| A | Llama-3.3-70B | 384 | 382 (99,5%) | 2 (0,5%) | 0 (0,0%) | 0,997 |
| A | Qwen3-235B | 384 | 357 (93,0%) | 27 (7,0%) | 0 (0,0%) | 0,965 |
| B | panel | 384 | 183 (47,7%) | 144 (37,5%) | 57 (14,8%) | 0,664 |
| B | DeepSeek-V3.2 | 384 | 125 (32,6%) | 197 (51,3%) | 62 (16,1%) | 0,582 |
| B | Llama-3.3-70B | 384 | 247 (64,3%) | 91 (23,7%) | 46 (12,0%) | 0,762 |
| B | Qwen3-235B | 384 | 176 (45,8%) | 143 (37,2%) | 65 (16,9%) | 0,645 |
| C-Acc | panel | 384 | 166 (43,2%) | 167 (43,5%) | 51 (13,3%) | 0,650 |
| C-Acc | DeepSeek-V3.2 | 384 | 115 (29,9%) | 212 (55,2%) | 57 (14,8%) | 0,576 |
| C-Acc | Llama-3.3-70B | 384 | 238 (62,0%) | 104 (27,1%) | 42 (10,9%) | 0,755 |
| C-Acc | Qwen3-235B | 384 | 159 (41,4%) | 167 (43,5%) | 58 (15,1%) | 0,632 |
| C-Acc+Vote | panel | 384 | 165 (43,0%) | 170 (44,3%) | 49 (12,8%) | 0,651 |
| C-Acc+Vote | DeepSeek-V3.2 | 384 | 107 (27,9%) | 225 (58,6%) | 52 (13,5%) | 0,572 |
| C-Acc+Vote | Llama-3.3-70B | 384 | 237 (61,7%) | 113 (29,4%) | 34 (8,9%) | 0,764 |
| C-Acc+Vote | Qwen3-235B | 384 | 158 (41,1%) | 171 (44,5%) | 55 (14,3%) | 0,634 |

Sumber: `csv/3a_answer_relevance.csv`.

### 3b. Context relevance

| kondisi | sumber | dinilai | RELEVANT | PARTIAL | IRRELEVANT | skor rata-rata | pertanyaan ≥1 RELEVANT | skor peringkat 1 | skor peringkat 2+ |
|---|---|---|---|---|---|---|---|---|---|
| B | panel | 1920 | 414 (21,6%) | 484 (25,2%) | 1022 (53,2%) | 0,342 | 196/384 (51,0%) | 0,410 | 0,325 |
| B | DeepSeek-V3.2 | 1920 | 266 (13,9%) | 529 (27,6%) | 1125 (58,6%) | 0,276 |  |  |  |
| B | Llama-3.3-70B | 1920 | 517 (26,9%) | 527 (27,4%) | 876 (45,6%) | 0,407 |  |  |  |
| B | Qwen3-235B | 1920 | 452 (23,5%) | 456 (23,8%) | 1012 (52,7%) | 0,354 |  |  |  |
| C-Acc | panel | 1920 | 365 (19,0%) | 489 (25,5%) | 1066 (55,5%) | 0,317 | 187/384 (48,7%) | 0,371 | 0,304 |
| C-Acc | DeepSeek-V3.2 | 1920 | 233 (12,1%) | 517 (26,9%) | 1170 (60,9%) | 0,256 |  |  |  |
| C-Acc | Llama-3.3-70B | 1920 | 478 (24,9%) | 517 (26,9%) | 925 (48,2%) | 0,384 |  |  |  |
| C-Acc | Qwen3-235B | 1920 | 408 (21,2%) | 445 (23,2%) | 1067 (55,6%) | 0,328 |  |  |  |
| C-Acc+Vote | panel | 1920 | 377 (19,6%) | 484 (25,2%) | 1059 (55,2%) | 0,322 | 185/384 (48,2%) | 0,382 | 0,308 |
| C-Acc+Vote | DeepSeek-V3.2 | 1920 | 242 (12,6%) | 519 (27,0%) | 1159 (60,4%) | 0,261 |  |  |  |
| C-Acc+Vote | Llama-3.3-70B | 1920 | 485 (25,3%) | 518 (27,0%) | 917 (47,8%) | 0,388 |  |  |  |
| C-Acc+Vote | Qwen3-235B | 1920 | 420 (21,9%) | 438 (22,8%) | 1062 (55,3%) | 0,333 |  |  |  |

Sumber: `csv/3b_context_relevance.csv`. Peringkat = field `rank` pada `retrieved_context`.

### 3c. Kesepakatan antar-juri (unanimous)

| metrik | kondisi | unit dengan tiga label | unanimous (n) | unanimous (%) |
|---|---|---|---|---|
| answer_relevance | A | 384 | 303 | 78,9% |
| answer_relevance | B | 384 | 229 | 59,6% |
| answer_relevance | C-Acc | 384 | 228 | 59,4% |
| answer_relevance | C-Acc+Vote | 384 | 221 | 57,6% |
| context_relevance | B | 1920 | 1217 | 63,4% |
| context_relevance | C-Acc | 1920 | 1246 | 64,9% |
| context_relevance | C-Acc+Vote | 1920 | 1254 | 65,3% |

Sumber: `csv/3c_kesepakatan_sekunder.csv`.

### 3d. Temuan (deskriptif)

1. Skor answer relevance panel: A 0,969, B 0,664, C-Acc 0,650, C-Acc+Vote 0,651 (deskriptif).
2. Skor context relevance panel: B 0,342, C-Acc 0,317, C-Acc+Vote 0,322 (deskriptif).
3. Pertanyaan dengan ≥1 item RELEVANT: B 51,0%, C-Acc 48,7%, C-Acc+Vote 48,2% (deskriptif).
4. Skor peringkat 1 vs 2+: B 0,410 vs 0,325; C-Acc 0,371 vs 0,304; C-Acc+Vote 0,382 vs 0,308 (deskriptif).
5. Skor per juri berbeda jauh pada kedua metrik (lihat 3a, 3b); panel dan juri tidak menghasilkan skor yang sama (deskriptif).

---
## Bagian 4. Metrik pendukung (otomatis)

### 4a. Cosine similarity jawaban vs jawaban diterima

Definisi: cosine antara embedding jawaban LLM dan jawaban diterima (all-MiniLM-L6-v2), field `cosine_similarity` per jawaban; % > 0,5 = proporsi jawaban dengan nilai > 0,5 (ketat).

| kondisi | N | rata-rata | median | % > 0,5 |
|---|---|---|---|---|
| A | 384 | 0,6137 | 0,6339 | 81,8% (314/384) |
| B | 384 | 0,6015 | 0,6215 | 77,3% (297/384) |
| C-Acc | 384 | 0,6031 | 0,6323 | 77,9% (299/384) |
| C-Acc+Vote | 384 | 0,6016 | 0,6174 | 78,1% (300/384) |

Sumber: `csv/4a_cosine.csv`.

### 4b. Sitasi

Definisi (`llm/citations.py:101-175`): NF2 valid = jawaban dengan `has_valid_citation` benar ÷ 384 (ABSTAIN termasuk). *Tanpa ABSTAIN* = jawaban valid ÷ jawaban yang label panelnya bukan ABSTAIN (**ABSTAIN panel**, 384 − 77/65/66). NoCit = tanpa token sitasi; InvOnly = ada sitasi tetapi tidak ada yang valid; Fabric = jawaban dengan ≥1 token sitasi tidak valid; presisi = token valid ÷ semua token (micro, seluruh run).

| kondisi | valid (NF2) | valid tanpa ABSTAIN | NoCit | InvOnly | Fabric | presisi (token valid÷total) |
|---|---|---|---|---|---|---|
| B | 278/384 = 72,4% | 257/307 = 83,7% | 106 (27,6%) | 0 (0,0%) | 4 (1,0%) | 785/791 = 0,992 |
| C-Acc | 270/384 = 70,3% | 259/319 = 81,2% | 114 (29,7%) | 0 (0,0%) | 4 (1,0%) | 746/750 = 0,995 |
| C-Acc+Vote | 289/384 = 75,3% | 263/318 = 82,7% | 95 (24,7%) | 0 (0,0%) | 4 (1,0%) | 799/803 = 0,995 |

Sumber: `csv/4b_sitasi.csv`. Catatan: kolom `kode_fabric_pct` pada CSV bernilai 1,0 karena `compute_citation_report` membulatkan ke satu desimal; hitungan di sini memakai pembilang/penyebut mentah.

### 4c. Pemakaian konteks

Setiap kondisi: 5 item konteks per jawaban (rata-rata `len(retrieved_context)` dan `n_context_items_used`). Sumber item pada C dari field `source_stage` dan `hop`; kolom 'top-5 identik' membandingkan himpunan `answer_id` 5 item teratas C dengan B per pertanyaan.

| kondisi | jenis | keterangan | nilai | proporsi |
|---|---|---|---|---|
| B | sumber item | vector_only / hop None | 1920 | 100,0% |
| B | item per jawaban | rata2 len(retrieved_context) | 5,0 |  |
| B | item dipakai | rata2 n_context_items_used | 5,0 |  |
| C-Acc | sumber item | graph_traversal / hop 1 | 1833 | 95,5% |
| C-Acc | sumber item | graph_traversal / hop 2 | 48 | 2,5% |
| C-Acc | sumber item | semantic_expansion / hop semantic | 39 | 2,0% |
| C-Acc | item per jawaban | rata2 len(retrieved_context) | 5,0 |  |
| C-Acc | item dipakai | rata2 n_context_items_used | 5,0 |  |
| C-Acc+Vote | sumber item | graph_traversal / hop 1 | 1886 | 98,2% |
| C-Acc+Vote | sumber item | graph_traversal / hop 2 | 20 | 1,0% |
| C-Acc+Vote | sumber item | semantic_expansion / hop semantic | 14 | 0,7% |
| C-Acc+Vote | item per jawaban | rata2 len(retrieved_context) | 5,0 |  |
| C-Acc+Vote | item dipakai | rata2 n_context_items_used | 5,0 |  |
| C-Acc | top5 identik dengan B | pertanyaan dgn himpunan top-5 sama | 30 | 7,8% |
| C-Acc | top5 irisan rata2 dengan B | rata2 |irisan|/5 | 0,6021 |  |
| C-Acc+Vote | top5 identik dengan B | pertanyaan dgn himpunan top-5 sama | 20 | 5,2% |
| C-Acc+Vote | top5 irisan rata2 dengan B | rata2 |irisan|/5 | 0,6172 |  |

Sumber: `csv/4c_konteks.csv`. Kategori 'vector_only' pada B adalah pencarian vektor langsung. Untuk C, 'graph_traversal hop 1/2' = traversal 1 dan 2 hop, 'semantic_expansion' = ekspansi semantik; pencarian vektor sebagai kategori terpisah pada C: tidak ada pada data (tidak dapat ditentukan).

### 4d. Latensi

Definisi: `retrieval_latency_sec` dan `end_to_end_latency_sec` per jawaban (record schema r3); persentil dengan interpolasi linear. A tidak memiliki retrieval. Total waktu run = `finished_at_utc − started_at_utc` pada manifest.

| kondisi | metrik | n | rata-rata (s) | median (s) | P90 (s) | P95 (s) | maksimum (s) |
|---|---|---|---|---|---|---|---|
| A | retrieval | 0 | tidak ada | tidak ada | tidak ada | tidak ada | tidak ada |
| A | end_to_end | 384 | 7,547 | 7,259 | 9,924 | 10,960 | 20,452 |
| B | retrieval | 384 | 1,529 | 0,345 | 0,909 | 2,166 | 68,961 |
| B | end_to_end | 384 | 5,969 | 4,805 | 7,823 | 9,384 | 77,064 |
| C-Acc | retrieval | 384 | 1,242 | 1,196 | 1,581 | 1,685 | 4,185 |
| C-Acc | end_to_end | 384 | 5,100 | 5,067 | 7,041 | 7,788 | 10,328 |
| C-Acc+Vote | retrieval | 384 | 0,991 | 0,943 | 1,263 | 1,363 | 5,014 |
| C-Acc+Vote | end_to_end | 384 | 5,929 | 5,739 | 8,801 | 9,793 | 13,442 |

| kondisi | durasi (s) | keterangan |
|---|---|---|
| A | 3075,9 | 51m 16s |
| B | 2534,9 | 42m 15s |
| B_jendela_154_208 | 471,3 | n=55; total retrieval B=587,313; rata2 di luar jendela=0,352696 |
| C-Acc | 2161,1 | 36m 01s |
| C-Acc+Vote | 2463,7 | 41m 04s |

Sumber: `csv/4d_latensi.csv`, `csv/4d_total_waktu_run.csv`.

**Catatan audit latensi** (`analysis_latency/LAPORAN.md`, diperiksa ulang di sini): (1) rata-rata retrieval B terdistorsi satu episode lambat: pertanyaan ke-154 sampai ke-208 (n = 55) menyumbang 471,276 s dari total retrieval B 587,313 s; di luar jendela rata-rata 0,353 s; median B 0,345 s (rata-rata/median ≈ 4,4). Penyebab episode: tidak dapat ditentukan. (2) Cakupan timer B dan C berbeda (B memasukkan embedding kueri, `b_condition_b_rag.py:607`; C tidak, `c_graphrag.py:1322`), sehingga perbandingan retrieval B vs C bukan setara; ini dari pembacaan kode (dilaporkan audit), tidak dihitung ulang di sini. (3) Pengukuran ulang `bench_latency/`: **belum tersedia**; isi folder hanya dua sesi smoke 30 pertanyaan (`smoke`, `smoke2`) dan catatan kesiapan mesin, bukan benchmark penuh.

---
## Bagian 5. Hasil lain

### 5a. NF1-NF5

Teks Bab III (tabel kebutuhan nonfungsional) **tidak ada di repo**; hanya NF3 (p95 end-to-end C ≤ 15,0 s, `docs/FROZEN_PARAMETERS.md:116`, `official_report.py:58`) yang memiliki ambang tertulis. Untuk NF1, NF2 dan NF4 ambang tidak ditemukan; statusnya 'tidak dapat diuji' sampai ambang diberikan. Definisi NF2 = persentase jawaban dengan ≥1 sitasi valid (`docs/PLAN_UI_UX.md:357`).

| kriteria | ambang | nilai terukur | status |
|---|---|---|---|
| NF1 | tidak ditemukan di repo | tidak ada definisi di repo | tidak dapat diuji |
| NF2 (sitasi valid) | tidak ditemukan di repo | B 72,4%; C-Acc 70,3%; C-Acc+Vote 75,3% | tidak dapat diuji (ambang tidak ada) |
| NF3 (p95 end-to-end, kondisi C) ≤ 15,0 s | 15,0 s | C-Acc 7,788 s; C-Acc+Vote 9,793 s | memenuhi (kedua varian C) |
| NF4 | tidak ditemukan di repo | tidak ada definisi di repo | tidak dapat diuji |
| NF5 (integritas: irisan konteks dengan himpunan pengecualian kosong) | kosong per kueri | B: 0 pertanyaan beririsan (mode thread, 384 kueri); C-Acc: 0 pertanyaan beririsan (mode thread, 384 kueri); C-Acc+Vote: 0 pertanyaan beririsan (mode thread, 384 kueri) | memenuhi (mode thread yang dipakai run) |

NF5 per kueri: untuk tiap jawaban, `question_id`/`answer_id` setiap item `retrieved_context` dibandingkan dengan `excluded_q_ids`/`excluded_a_ids` pada `results/leakage/exclusion_sets.parquet` untuk kueri itu. Run memakai `leakage = thread` (config). Mode lain di tabel hanya informasi, bukan yang dipakai run:

| kondisi | mode himpunan pengecualian | pertanyaan | item konteks | pertanyaan dengan irisan |
|---|---|---|---|---|
| B | thread | 384 | 1920 | 0 |
| B | dup | 384 | 1920 | 0 |
| B | dup+neardup0.95 | 384 | 1920 | 1 |
| B | dup+linked+neardup0.95 | 384 | 1920 | 13 |
| C-Acc | thread | 384 | 1920 | 0 |
| C-Acc | dup | 384 | 1920 | 0 |
| C-Acc | dup+neardup0.95 | 384 | 1920 | 0 |
| C-Acc | dup+linked+neardup0.95 | 384 | 1920 | 13 |
| C-Acc+Vote | thread | 384 | 1920 | 0 |
| C-Acc+Vote | dup | 384 | 1920 | 0 |
| C-Acc+Vote | dup+neardup0.95 | 384 | 1920 | 0 |
| C-Acc+Vote | dup+linked+neardup0.95 | 384 | 1920 | 13 |

Sumber: `csv/5a_NF5_irisan_pengecualian.csv`, `csv/5a_NF_nilai.csv`. Pada mode lebih ketat (`dup+neardup0.95`, `dup+linked+neardup0.95`) terdapat irisan; run tidak memakai mode itu.

### 5b. Keparahan halusinasi dan klaim tidak dapat diverifikasi

| kondisi | sumber | halusinasi | SEBAGIAN | PENUH | tak ditentukan |
|---|---|---|---|---|---|
| A | DeepSeek-V3.2 | 139 | 10 | 129 | 0 |
| A | Llama-3.3-70B | 23 | 4 | 19 | 0 |
| A | Qwen3-235B | 143 | 27 | 116 | 0 |
| A | panel | 99 | 12 | 87 | 0 |
| B | DeepSeek-V3.2 | 115 | 10 | 105 | 0 |
| B | Llama-3.3-70B | 17 | 3 | 14 | 0 |
| B | Qwen3-235B | 109 | 16 | 93 | 0 |
| B | panel | 76 | 6 | 70 | 0 |
| C-Acc | DeepSeek-V3.2 | 96 | 11 | 85 | 0 |
| C-Acc | Llama-3.3-70B | 10 | 2 | 8 | 0 |
| C-Acc | Qwen3-235B | 96 | 21 | 75 | 0 |
| C-Acc | panel | 60 | 15 | 45 | 0 |
| C-Acc+Vote | DeepSeek-V3.2 | 89 | 7 | 82 | 0 |
| C-Acc+Vote | Llama-3.3-70B | 12 | 1 | 11 | 0 |
| C-Acc+Vote | Qwen3-235B | 104 | 13 | 91 | 0 |
| C-Acc+Vote | panel | 54 | 7 | 47 | 0 |

Keparahan per juri dari `judge_binary.severity_of`; panel dari label. Proporsi klaim UNVERIFIABLE per juri/kondisi ada pada tabel 2d (kolom UNVERIFIABLE). Sumber: `csv/5b_keparahan.csv`, `csv/2d_distribusi_klaim.csv`.

### 5c. Pertanyaan tidak dapat dinilai / gagal

Record juri hilang: 0; record juri tak terpakai: 0; panel UNRESOLVED: 0; generasi gagal (manifest): 0 dari 4 × 384 percobaan, di seluruh kondisi. Tidak ada perlakuan khusus yang diperlukan. Sumber: `csv/5c_tak_dapat_dinilai.csv`.

### 5d. Pemeriksaan data

| kondisi | baris | ID unik | himpunan ID sama dengan B | urutan sama dengan B |
|---|---|---|---|---|
| A | 384 | 384 | True | True |
| B | 384 | 384 | True | True |
| C-Acc | 384 | 384 | True | True |
| C-Acc+Vote | 384 | 384 | True | True |

Baris 'All runs evaluated the same N questions' berasal dari `frontend/src/pages/HistoryComparePage.tsx:169`, dengan N = jumlah ID yang dibaca backend (`history_service.compute_sample_consistency`, `n = len(qids)`). Pembacaan ulang `_read_question_ids_cached` pada keempat file run di sini memberi N = A 384, B 384, C-Acc 384, C-Acc+Vote 384. Bila UI menampilkan N = 0, penyebabnya tidak dapat ditentukan dari data ini (kemungkinan berkas hasil yang dirujuk riwayat tidak terbaca pada saat itu). Sumber: `csv/5d_id_pertanyaan.csv`, `csv/5d_cek_banner_history.csv`.

Parameter dari `config` tiap run (`csv/5d_parameter_run.csv`):

| parameter | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| model | "gpt-4o-mini" | "gpt-4o-mini" | "gpt-4o-mini" | "gpt-4o-mini" |
| seed | 42 | 42 | 42 | 42 |
| top_k | "tidak ada" | 5 | 5 | 5 |
| n_anchor | "tidak ada" | "tidak ada" | 3 | 3 |
| n_semantic_expansion | "tidak ada" | "tidak ada" | 3 | 3 |
| fusion_mode | "tidak ada" | "tidak ada" | "trust_weighted" | "trust_weighted" |
| fusion_w_path_trust | "tidak ada" | "tidak ada" | 1.0 | 1.0 |
| fusion_w_intrinsic | "tidak ada" | "tidak ada" | 0.0 | 0.0 |
| enable_semantic_expansion | "tidak ada" | "tidak ada" | true | true |
| leakage | "tidak ada" | "thread" | "thread" | "thread" |
| alpha | "tidak ada" | "tidak ada" | 0.25 | 0.25 |
| c_retrieval_version | "tidak ada" | "tidak ada" | "v5" | "v5" |
| binary_trust | "tidak ada" | "tidak ada" | true | "tidak ada" |
| vote_trust | "tidak ada" | "tidak ada" | "tidak ada" | true |
| v5.filter | tidak ada | tidak ada | "none" | "none" |

Parameter yang diminta dan tampak sama pada kedua C: model gpt-4o-mini, seed 42, K = 5, N anchor = 3, N semantic expansion = 3, fusion trust_weighted, bobot path 1 dan intrinsic 0; filter net-score pada `v5.filter` = "none" (nonaktif). 'tidak ada' pada A/B berarti parameter itu tidak ada pada config kondisi tersebut. Perbedaan C-Acc vs C-Acc+Vote: `binary_trust` vs `vote_trust` dan `v5.answer_weight` (accepted=1,0 vs 0,7·accepted+0,3·norm_log(score)); itu perbedaan yang disengaja antar kondisi.

### 5e. Perbedaan, inkonsistensi, dan hal tidak dapat dihitung (urut dari yang paling berpengaruh pada slide)

1. **Definisi ABSTAIN berbeda antar metrik**: faithfulness mengeluarkan ABSTAIN per juri (DeepSeek 86/81/81, Llama 65/55/48, Qwen 79/71/66), halusinasi dan penyebut sitasi memakai ABSTAIN panel (77/65/66). Dampak pada faithfulness/citation support kurang dari 0,5 pp tanpa mengubah urutan (2e). Slide perlu menyebut definisinya.
2. **Macro gabungan** (faithfulness dan citation support) tidak didefinisikan di kode; angka acuan direproduksi dengan rata-rata tiga macro juri. Definisi ini adalah pilihan skrip, bukan fungsi kode eksperimen.
3. **Latensi retrieval B** terdistorsi episode pertanyaan 154-208; urutan rata-rata B > C-Acc > C-Acc+Vote tidak mewakili median (B median lebih kecil dari kedua C). Cakupan timer B dan C berbeda. Pengukuran ulang belum tersedia.
4. **Sumber item konteks 'pencarian vektor' pada C** tidak ada sebagai kategori sendiri di data (semua item C bertanda graph_traversal atau semantic_expansion); distribusi 4 kategori yang diminta tidak dapat dibentuk persis.
5. **NF1, NF2 dan NF4**: ambang tidak ada di repo → tidak dapat diuji. NF3 dan NF5 diuji.
6. **Baris 'same 0 questions'**: tidak dapat direproduksi dari data (lihat 5d).
7. Pada himpunan S, A (22,30%) bukan yang tertinggi; urutan antar kondisi pada S dan pada laju excl. ABSTAIN tidak identik (1a vs 1b).
8. Tidak ada angka acuan yang BEDA; semua COCOK dalam pembulatan tampilan, termasuk 2 angka yang tepat di batas pembulatan (nilai hitung ulang 31,25%, acuan 31,2%; lihat ringkasan).
