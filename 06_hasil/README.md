# 06 Hasil

Semua hasil pengujian di satu tempat. Isi folder ini adalah **symlink** ke lokasi asli: file hasil tidak dipindah, karena path-nya tercatat di `results/run_registry.json` dan di manifest tiap run.
Daftar resmi semua run beserta statusnya: `3_laporan/run_registry.json`.

## 1_generasi: jawaban LLM (n = 384)

| Varian | Folder | File run | Status |
|---|---|---|---|
| A | `kondisi_a/` | `condition_a_..._v3_24bf2a629b.jsonl` | official |
| B-vec | `kondisi_b/` | `condition_b_..._grounded_v3_4313f6c578.jsonl` | official |
| B-Acc | `kondisi_b/` | `condition_b_..._grounded_rerank-acc_v3_66824f10e9.jsonl` | main |
| B-Acc+Vote (eksploratif) | `kondisi_b/` | `condition_b_..._grounded_rerank-acc-vote_v3_97dfa0498c.jsonl` | main |
| **C-Acc** | `kondisi_c/ablation_cv2_binarytrust_test/` | `condition_c_..._v5-alpha0-25_binarytrust_v3_7048606315.jsonl` | main |
| **C-Acc+Vote** | `kondisi_c/main_cells/cacc_vote/` | `condition_c_..._v5-alpha0-25_votetrust_v3_b71a886f71.jsonl` | main |
| C-v2 (eksploratif) | `c_v2_posthoc/` | `condition_c_..._v5-alpha0-25_v3_dc94ff58f6.jsonl` | post-hoc |
| C-primary (eksploratif) | `kondisi_c/` | `condition_c_..._v4-alpha0-5_v3_95d2f39d2c.jsonl` | official |
| D (di luar tesis) | `kondisi_d_di_luar_tesis/` | `condition_d_..._grounded_v3_5ae879c9c0.jsonl` | official |

Tiap file `.jsonl` disertai `.manifest.json` (konfigurasi dan provenance) dan `.invocations.jsonl` (perintah yang dijalankan).

## 2_judge: hasil penilaian

| Folder | Isi |
|---|---|
| `panel_official/` | panel halusinasi R1 (A), R3 (B-vec), R5 (C-primary), R9 (D) |
| `panel_main_cells/` | B-Acc, C-Acc, C-Acc+Vote: halusinasi, context relevance, answer relevance |
| `panel_c_acc/` | panel halusinasi C-Acc |
| `panel_c_v2/` | panel C-v2 |
| `panel_sekunder_official/` | context dan answer relevance run official |
| `judge_claude/`, `sensitivitas_claude/` | judge Claude (subset) |
| `konsistensi_judge/` | run ulang judge; laporan `LAPORAN_KONSISTENSI_JUDGE.md` |

## 3_laporan: angka akhir

| File | Isi |
|---|---|
| `main_cells_report.md` | **perbandingan utama A, B, C-Acc, C-Acc+Vote** |
| `bab5_fill_in_v2.md`, `bab5_numbers.json`, `ch5/` | angka dan uji Bab 5 (saat ini C = C-v2, lihat catatan) |
| `official_report.md`, `posthoc_cv2_report.md` | laporan run official dan C-v2 (masih memuat D) |
| `six_cell_table/`, `common_denominator_report.md` | tabel enam sel, penyebut bersama |
| `laporan_hasil/` | verifikasi setiap angka laporan |
| `semua_results/` | seluruh isi `results/` |

## 4_validasi_judge

`results/` dan `reports/` dari `llm_validation/` (controlled injection, inter-judge, sensitivitas, test-retest).

## Catatan

- `llm/b_rag/results/` dan `claude_judge/` masih diabaikan oleh git (`.gitignore`), jadi `kondisi_b/` dan `judge_claude/` hanya terisi di komputer lokal.
- `results/bab5_common.py` memakai C-v2 sebagai C, sedangkan perbandingan utama memakai C-Acc. Samakan sebelum Bab 5 final.
