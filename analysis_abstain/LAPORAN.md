# Daftar ABSTAIN pada faithfulness vs ABSTAIN panel hallucination

Hanya-baca; tanpa panggilan LLM. Skrip: `analisis_abstain.py`. CSV: `himpunan_id_per_kondisi.csv`, `selisih_bukan_abstain_panel.csv`, `hitung_ulang.csv`.

## 1. Sumber daftar di kode
- `llm/evaluation/official_report.py:115` (`claim_stats`): `if is_unusable(r) or not r.get("answer_attempted"): continue`. Record satu juri yang `answer_attempted` salah (= ABSTAIN juri itu, lihat `judge_binary.py:51`) dilewati dan klaimnya tidak dihitung.
- `llm/evaluation/main_cells_report.py:92`: `claim_stats` dipanggil **per juri** pada record juri itu; `official_report.py:142` (`pool_claim_stats`) menjumlahkan klaim ketiga juri.
- Jadi sumbernya adalah **label ABSTAIN satu juri, diterapkan terpisah pada tiap juri**. Label panel (`judge_panel_aggregate.py:60`, sedikitnya 2 juri) tidak dipakai di jalur ini.
- Angka 86/81/81 adalah ABSTAIN DeepSeek saja. Juri lain mengeluarkan jumlah berbeda: Llama 65/55/48, Qwen 79/71/66 (`himpunan_id_per_kondisi.csv`, baris `faith_excluded_*`). Tidak ada record tak-terpakai (`is_unusable`) pada ketiga run: himpunan `faith_excluded_j` sama dengan `ABSTAIN_j`.

## 2. Hubungan antar-himpunan (jumlah ID)
| Himpunan | B | C-Acc | C-Acc+Vote |
|---|---|---|---|
| ABSTAIN panel | 77 | 65 | 66 |
| ABSTAIN DeepSeek | 86 | 81 | 81 |
| ABSTAIN Llama | 65 | 55 | 48 |
| ABSTAIN Qwen | 79 | 71 | 66 |
| Union tiga juri | 88 | 88 | 83 |
| Irisan tiga juri | 65 | 54 | 46 |

ABSTAIN panel adalah himpunan bagian dari ABSTAIN DeepSeek dan dari union pada ketiga kondisi. Terhadap Qwen: himpunan bagian pada B dan C-Acc, bukan pada C-Acc+Vote (jumlah sama, 66, tetapi ID tidak identik). Terhadap Llama dan irisan: bukan himpunan bagian (kolom `panel_subset_of_this`).

## 3. Dikeluarkan pada faithfulness tetapi bukan ABSTAIN panel
Selisih DeepSeek − panel: 9 / 16 / 15 (B / C-Acc / C-Acc+Vote); ID dan label di `selisih_bukan_abstain_panel.csv` (baris `juri_sumber = deepseek`).
Pola yang teramati pada ke-40 jawaban itu: DeepSeek ABSTAIN, Llama dan Qwen tidak ABSTAIN; label panel FAKTUAL pada 38 jawaban (B 7, C-Acc 16, C-Acc+Vote 15) dan HALUSINASI_PENUH pada 2 jawaban B. Pada beberapa jawaban Qwen melabeli HALUSINASI_PENUH/SEBAGIAN. Penyebab DeepSeek ABSTAIN pada jawaban itu tidak dapat ditentukan dari data ini. (CSV juga memuat selisih Qwen: 2 / 6 / 2 dan Llama: 0 / 1 / 0, yang ikut dikeluarkan pada faithfulness juri masing-masing.)

## 4. Hitung ulang: hanya ABSTAIN panel dikeluarkan
Data klaim per jawaban per juri tersedia, jadi dapat dihitung. Micro = klaim YES / klaim dinilai, ketiga juri dijumlahkan. Macro = rata-rata dari macro tiap juri (cara ini mereproduksi 61,8 / 58,3 / 57,2). Rincian per juri di `hitung_ulang.csv`.

| Kondisi | Faithfulness micro lama → baru | Faithfulness macro lama → baru | Citation support micro lama → baru | Citation support macro lama → baru |
|---|---|---|---|---|
| B | 61,31% → 61,41% | 61,83% → 61,98% | 90,21% → 90,29% | 86,91% → 86,98% |
| C-Acc | 57,81% → 57,91% | 58,27% → 58,42% | 90,87% → 90,86% | 89,12% → 89,09% |
| C-Acc+Vote | 57,24% → 57,49% | 57,18% → 57,63% | 89,63% → 89,62% | 88,77% → 88,85% |

Klaim dinilai (faithfulness): B 4895 → 4853, C-Acc 4909 → 4878, C-Acc+Vote 5065 → 5003. Pengurangan berasal dari klaim juri yang menjawab (attempted) pada jawaban ABSTAIN panel; jawaban ABSTAIN-DeepSeek-saja tidak punya klaim DeepSeek sehingga tidak menambah apa pun.

## 5. Urutan
Faithfulness micro dan macro: B > C-Acc > C-Acc+Vote bertahan setelah hitung ulang. Citation support micro: urutan lama (C-Acc > B > C-Acc+Vote) tetap sama.

## Kesimpulan
Kedua definisi **berbeda**: faithfulness mengeluarkan ABSTAIN per juri (tiap juri memakai label ABSTAIN-nya sendiri), sedangkan hallucination dan penyebut sitasi memakai label panel (≥2 juri). Selisih jumlah (86/81/81 vs 77/65/66) hanya merujuk DeepSeek; juri lain mengeluarkan jumlah lain. Perbedaan definisi ini menggeser angka sebesar 0,01–0,45 poin persentase pada tabel di atas.
