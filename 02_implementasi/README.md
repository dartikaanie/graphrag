# 02 Implementasi

Kondisi LLM yang dibandingkan di tesis: **A**, **B (B-vec, B-Acc)**, dan **C (C-Acc, C-Acc+Vote)**.
Isi folder ini adalah **symlink** ke lokasi asli di `llm/`.

| Isi | Lokasi asli |
|---|---|
| `kondisi_a/` | `llm/a_pure_llm/` |
| `kondisi_b/` | `llm/b_rag/` |
| `kondisi_c/` | `llm/c_graphrag/` |
| `shared/` | `llm/common/` (anchor, leakage, provenance, resume, teks) |
| `shared_modules/` | `llm/prompts.py`, `citations.py`, `client_factory.py`, `official_run_matrix.py`, `frozen_parameters.py`, `run_registry.py`, `manifest.py` |
| `run.py` | menu peluncur di root |
| `docs/` | keputusan desain dan setup tiap sel |

Penjelasan code inti per tahap (anchoring, traversal berbobot, ekspansi, fusi) beserta tanya-jawab: [docs/PANDUAN_CODE_INTI.md](../docs/PANDUAN_CODE_INTI.md).

## Kondisi dan varian yang dilaporkan

Varian B dan C **bukan file terpisah**: satu skrip per kondisi, varian dipilih dengan flag.

| Varian | Skrip | Pembeda | Status registry | Dokumen |
|---|---|---|---|---|
| **A** (LLM murni) | `llm/a_pure_llm/a_baseline_replication.py` | — | `official` (R1) | `docs/OFFICIAL_RUN_MATRIX.md` |
| **B-vec** (RAG vektor, B-grounded) | `llm/b_rag/b_condition_b_rag.py` | tanpa `--rerank` | `official` (R3) | `docs/OFFICIAL_RUN_MATRIX.md` |
| **B-Acc** | `llm/b_rag/b_condition_b_rag.py` | `--rerank acc` (top-10 B di-rerank dengan bobot accepted, ambil top-5); run `..._rerank-acc_v3_66824f10e9` | `main` | `docs/c_0_b_acc_setup.md` |
| **C-Acc** | `llm/c_graphrag/c_graphrag.py` | `--c-retrieval-version v5 --alpha 0.25 --binary-trust` (bobot accepted biner 1/0 menggantikan `trustScore` kontinu). Run `..._binarytrust_v3_7048606315` di `llm/c_graphrag/results/ablation_cv2_binarytrust_test/`; semula dicatat sebagai ablasi C-noTrust, direklasifikasi menjadi C-Acc pada Amendment 20 | `main` | `docs/ABLATION_CV2_BINARYTRUST.md`, `docs/runbook_cacc_vote.md` (langkah 1), Amendment 20 di `docs/DECISION_C_SCORING.md` |
| **C-Acc+Vote** | `llm/c_graphrag/c_graphrag.py` | `--c-retrieval-version v5 --alpha 0.25 --vote-trust --allow-main-cell` (output `llm/c_graphrag/results/main_cells/cacc_vote/`) | `main` | `docs/c_acc_vote_setup.md`, `docs/runbook_cacc_vote.md` |

Perintah lengkap ada di dokumen pada kolom terakhir. Pengecekan bahwa sebuah run cocok dengan pin varian: `llm/run_registry.py` (fungsi untuk Amendment 20) dan `llm/evaluation/main_cell_gate.py`.

Output generasi: `llm/<kondisi>/results/`. Laporan perbandingan (deskriptif): `results/main_cells_report.md`, dibuat oleh `llm/evaluation/main_cells_report.py`.

## Eksperimen tambahan / eksploratif

Tidak termasuk perbandingan utama. Code dan hasilnya tetap ada untuk keterlacakan.

| Sel | Pembeda | Dokumen |
|---|---|---|
| B-Acc+Vote | `--rerank acc_vote` | `docs/c_0_b_acc_setup.md` |
| C-0 | `--uniform-trust` (bobot jawaban 1,0) | `docs/c_0_b_acc_setup.md` |
| C-v2 (R10) | `--c-retrieval-version v5 --alpha 0.25` dengan `trustScore` kontinu; run `..._v3_dc94ff58f6` di `results/c_v2_posthoc_test/`, status `post-hoc`. Saat ini dipakai sebagai C oleh `results/bab5_common.py` | `docs/DEVLARGE_ALPHA_SELECTION.md`, Amendment 19 |
| C-Acc-filter, C-Acc+Vote-filter | filter net-score | `docs/filter_cell_setup.md` |
| C v3/v4 (C-primary, α = 0,5) dan pemilihan α | `stage1_sweep.py`, `stage2_candidates.py`, `stage2_report.py` | `docs/DECISION_C_SCORING.md`, `docs/STAGE2_RESULT_AND_RUNTIME_NOTE.md` |

## Di luar cakupan tesis

**Kondisi D (LightRAG)**, `llm/d_lightrag/`, tidak termasuk tesis (lihat `docs/AMENDMENT21_DRAFT_D_REMOVED.md`). Code-nya dibiarkan di tempat karena masih diimpor oleh modul bersama, dashboard, dan test.
