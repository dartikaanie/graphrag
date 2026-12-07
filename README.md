# GraphRAG Thesis — Peta Proses dan Lokasi Code

Tesis: pengembangan framework GraphRAG berbasis pengetahuan komunitas Stack Overflow (dataset SORD) untuk mengurangi halusinasi LLM.
Dokumen ini adalah **peta**: tahap penelitian → folder/skrip → output → laporan. Semua perintah dijalankan dari akar repo kecuali disebutkan lain.

> Dokumen pendukung: alur kode rinci per kondisi `docs/code_flow/CODE_FLOW.md` · matriks run resmi `docs/OFFICIAL_RUN_MATRIX.md` · parameter beku `docs/FROZEN_PARAMETERS.md` · log pekerjaan `docs/README.md` · status implementasi `IMPLEMENTATION_STATUS.md` (root).

## 0. Struktur per kategori (mulai dari sini)

Repo dibagi menjadi empat tahap penelitian, satu alat bantu, dan satu folder hasil. Folder kategori berisi **README dan symlink** ke lokasi asli; code tidak dipindah, sehingga import, path, dan provenance run tetap berlaku.

| Folder | Isi | README |
|---|---|---|
| `01_preparation/` | data mentah, pembersihan, konstruksi KG, trust, infrastruktur, sampling, leakage | [01_preparation/README.md](01_preparation/README.md) |
| `02_implementasi/` | Kondisi A, B (B-vec, B-Acc), C (C-Acc, C-Acc+Vote), modul bersama, eksperimen eksploratif | [02_implementasi/README.md](02_implementasi/README.md) |
| `03_evaluasi/` | LLM-as-Judge (panel-v2, judge-v2.3), metrik utama, konsistensi dan validasi judge | [03_evaluasi/README.md](03_evaluasi/README.md) |
| `04_report/` | hasil semua run, analisis, bahan Bab 5, verifikasi angka, lampiran | [04_report/README.md](04_report/README.md) |
| `05_dashboard/` | backend dan frontend (terpisah, tidak diperlukan untuk reproduksi) | [05_dashboard/README.md](05_dashboard/README.md) |
| `06_hasil/` | semua hasil pengujian: jawaban generasi, panel judge, laporan akhir, validasi judge | [06_hasil/README.md](06_hasil/README.md) |

**Kondisi D (LightRAG) tidak termasuk tesis** (`docs/AMENDMENT21_DRAFT_D_REMOVED.md`). Code-nya tetap di `llm/d_lightrag/` karena masih diimpor.

**Belajar code inti** (fitur → lokasi `file:baris` → rumus, plus 30 tanya-jawab untuk ujian): [docs/PANDUAN_CODE_INTI.md](docs/PANDUAN_CODE_INTI.md).

Tabel di bawah adalah peta rinci per langkah dengan lokasi asli file.

## 1. Ringkasan pipeline

```
00_datasource ─► 01_data_cleaning ─► Neo4j KG + FAISS ─► llm/{a,b,c}    ─► llm/evaluation ─► results/ ─► laporan Bab 5
 (SORD mentah)   (skrip 1–14)        (graf, trust)       (3 kondisi)      (judge panel)      (angka)     + lampiran
                                                                              │
                                                                              └─► llm_validation/ (validasi judge)
```

## 2. Peta tahap → lokasi

| # | Tahap | Lokasi code | Entry point | Output | Dokumentasi |
|---|---|---|---|---|---|
| 0 | Data mentah SORD | `00_datasource/raw/`, `merged/` | — | XML/parquet | `00_datasource/raw/README.md` |
| 1 | Preview, integritas, merge, dedup | `01_data_cleaning/1_*` – `3b_*` | `python 01_data_cleaning/<n>_*.py` | parquet di `00_datasource/merged/` | `report/1_preview_report.md`, `2_integrity_report.md` |
| 2 | EDA sinyal trust | `01_data_cleaning/5_eda_trust_signals.py` | idem | grafik di `report/img/` | `report/5_eda_report.md` |
| 3 | Bangun Knowledge Graph (Neo4j), PostLinks, user | `6_postlinks_to_sord.py`, `7_build_knowledge_graph.py`, `8_convert_users.py`, `9_load_author_trust.py` | idem | graf Neo4j | `report/result_step1_pengolahan_data.md` |
| 4 | Densifikasi edge (tag co-occurrence, embedding) dan validasinya | `10_*`, `11_*`, `12_validate_densification.py` | idem | edge baru + `logs/*validate_densification.log` | `lampiran/lampiran_E_cypher.md` |
| 5 | Skor trust (reputasi, log-score) | `13_apply_reputation_trust.py`, `14_apply_logscore_trust.py`, rumus di `trust_formulas.py` | idem | properti `trustScore` di Neo4j | `docs/ABLATION_CV2_BINARYTRUST.md` |
| 6 | Infrastruktur uji (Neo4j, FAISS, koneksi LLM) | `4_test_infra.py`, `config/test_llm_connection.py` | idem | — | — |
| 7 | Sampling dan pembagian data (test 384 / dev 50 / devlarge 150) | `llm/sample_split.py`, `llm/sample_ids/*.json`, `stratified_sampling.py` | dipanggil oleh tiap kondisi | ID beku | `docs/FROZEN_PARAMETERS.md` |
| 8 | Cek kebocoran data (leakage) | `llm/leakage/`, `llm/common/leakage.py` | `llm/leakage/audit.py` | `results/leakage/`, `results/p3_indirect_leakage.json` | `reports/leakage_audit.md` |
| 9 | Kondisi **A** — LLM murni | `llm/a_pure_llm/a_baseline_replication.py` | CLI atau `run.py` | `llm/a_pure_llm/results/` | `docs/OFFICIAL_RUN_MATRIX.md` |
| 10 | Kondisi **B** — RAG biasa (FAISS) | `llm/b_rag/b_condition_b_rag.py`, indeks via `build_kg_answer_index.py`, korpus `kg_corpus.py` | CLI | `llm/b_rag/results/` | idem |
| 11 | Kondisi **C** — GraphRAG (anchor → traversal → ekspansi, trust-weighted) | `llm/c_graphrag/c_graphrag.py`, parameter `official_params.json`, `c_v2_params.json` | CLI | `llm/c_graphrag/results/` | `docs/DECISION_C_SCORING.md` |
| 12 | Pemilihan α (stage 1/2, devlarge) | `llm/c_graphrag/stage1_sweep.py`, `stage2_candidates.py`, `stage2_report.py`; `llm/evaluation/devlarge_alpha_stage1.py` | CLI | `results/devlarge_alpha_stage1/`, `results/c_v5_devlarge_*` | `docs/DEVLARGE_ALPHA_SELECTION.md`, `docs/STAGE2_RESULT_AND_RUNTIME_NOTE.md` |
| 13 | ~~Kondisi D — LightRAG~~ (di luar cakupan tesis, Amendment 21 draft) | `llm/d_lightrag/d_lightrag.py` | CLI | `llm/d_lightrag/results/` | `docs/OFFICIAL_RUN_MATRIX.md` |
| 14 | Pencatatan run, provenance, cost | `llm/run_registry.py`, `manifest.py`, `provenance_lookup.py`, `cost_projection.py`, `official_run_matrix.py` | — | `results/run_registry.json`, `results/cost_projection.md` | `docs/OFFICIAL_RUN_MATRIX.md` |
| 15 | **LLM-as-Judge** (panel 3 model, prompt judge-v2.3) | `llm/evaluation/judge_panel.py`, `judge_panel_config.py`, `judge_prompt_v2_3.py`, `llm_judge_hallucination_v2_*.py`, `judge_blinding.py` | `python llm/evaluation/judge_panel.py ...` | `llm/evaluation/results/panel_*.jsonl`, `results/main_cells_panel/` | `docs/judge_prompts_panel-v2_judge-v2.3.md`, `docs/JUDGE_REVISION_LOG.md`, `lampiran/judge_prompts_verbatim.md` |
| 16 | Judge Claude (subset) | `llm/evaluation/build_claude_judge_inputs.py`, `ingest_claude_judge.py`, `compare_claude_partial.py`; data di `claude_judge/` | skrip | `results/sensitivity_claude/` | `claude_judge/` |
| 17 | Metrik utama (hallucination rate, 6-sel, common denominator) | `llm/evaluation/official_report.py`, `main_cells_report.py`, `six_cell_table.py`, `common_denominator_report.py`, `secondary_metrics.py` | skrip | `results/official_report.md`, `main_cells_report.md`, `six_cell_table/` | — |
| 18 | Uji statistik antar kondisi | `llm/evaluation/compare_conditions_stats.py`, `_stats_common.py` | skrip | `results/*` | — |
| 19 | Analisis tambahan (error attribution, trust vs relevance, graph value, abstain, latensi) | `llm/evaluation/analyze_error_attribution.py`, `analyze_trust_vs_relevance.py`, `graph_value.py`; `analysis_abstain/`, `analysis_latency/`, `bench_latency/` | skrip | `results/graph_value/`, `analysis_*/LAPORAN.md` | `reports/error_analysis.md` |
| 20 | Konsistensi dan agreement judge | `llm/evaluation/judge_consistency*.py`, `judge_agreement.py`, `judge_panel_agreement.py`, `judge_interjudge_analysis.py` | skrip | `results/judge_consistency/` | `results/judge_consistency/LAPORAN_KONSISTENSI_JUDGE.md` |
| 21 | **Validasi judge** (controlled injection, inter-judge, sensitivitas, test-retest) | `llm_validation/` (`run_validation.py`, `controlled_injection/`, `inter_judge_agreement/`, `judge_sensitivity/`, `test_retest_consistency/`) | `python llm_validation/run_validation.py` | `llm_validation/results/`, `llm_validation/reports/` | `llm_validation/PLAN.md`, `CHECKPOINT.md` |
| 22 | Angka Bab 5 | `results/bab5_common.py`, `bab5_fill_in_v2.py`, `bab5_assemble.py`, `results/ch5/build_ch5.py` | skrip | `results/bab5_numbers.json`, `bab5_fill_in_v2.md`, `results/ch5/` | — |
| 23 | Verifikasi angka laporan | `laporan_hasil/hitung_ulang.py`, `laporan_tulis.py`, `verifikasi_angka.py` | lihat `laporan_hasil/README.md` | `laporan_hasil/LAPORAN_HASIL.md`, `csv/` | `laporan_hasil/README.md` |
| 24 | Lampiran tesis | `lampiran/` (prompt verbatim, Cypher, daftar ID, skrip verifikasi), `listings/` (potongan code untuk tesis) | `lampiran/skrip/*.py` | `lampiran/*.csv`, `*.json` | `lampiran/` |
| 25 | Dashboard | `backend/` (FastAPI), `frontend/` (React) | `backend/app/main.py`; `frontend/` (`npm run dev`) | memakai `results/` dan `logs/` | `docs/PLAN_UI_UX.md` |

## 3. Cara reproduksi (urutan ringkas)

1. **Lingkungan.** Salin `.env` dari contoh (`backend/.env.example`, `llm/b_rag/env.example`) dan isi kunci API serta Neo4j. Dependensi: `llm/requirements.txt`, `backend/requirements.txt`, `frontend/package.json`. `.env` tidak masuk git.
2. **Data dan graf** (butuh data SORD mentah): jalankan `01_data_cleaning/1_…` sampai `14_…` berurutan.
3. **Indeks:** `python llm/b_rag/build_kg_answer_index.py --stage all` (indeks FAISS jawaban KG).
4. **Run resmi (4 run, n = 384):** perintah persisnya ada di `docs/OFFICIAL_RUN_MATRIX.md` dan dihasilkan oleh `llm/official_run_matrix.py`. Menu interaktif: `python run.py`.
5. **Judging:** `llm/evaluation/judge_panel.py` (panel-v2, judge-v2.3).
6. **Laporan dan angka:** `llm/evaluation/official_report.py`, `main_cells_report.py`, lalu `results/bab5_*`, lalu `laporan_hasil/` (verifikasi).
7. **Tes:** `pytest llm/tests backend/tests llm_validation/tests`.

Run yang memanggil LLM berbayar hanya dijalankan atas keputusan eksplisit penulis; angka di tesis dapat diverifikasi ulang **tanpa API** lewat langkah 6 dan `laporan_hasil/` karena membaca data hasil yang sudah tersimpan.

## 4. Peta folder

| Folder / file | Isi |
|---|---|
| `00_datasource/` | data sumber SORD |
| `01_data_cleaning/` | pipeline data → KG (skrip bernomor) |
| `llm/` | `a_pure_llm`, `b_rag`, `c_graphrag`, `d_lightrag` (empat kondisi); `common/`, `leakage/`, `sample_ids/` (pendukung); `evaluation/` (judge, statistik, laporan); `tests/` |
| `llm_validation/` | validasi judge (bagian terpisah dari run utama) |
| `claude_judge/` | masukan/keluaran judge Claude dan prompt v2.3 |
| `results/` | seluruh output evaluasi dan angka Bab 5 |
| `logs/` | log run dan riwayat panel judge |
| `reports/`, `report/` | laporan analisis dan amandemen (`report/` = tahap data, `reports/` = tahap evaluasi) |
| `laporan_hasil/`, `lampiran/`, `listings/` | verifikasi angka, lampiran tesis, potongan code untuk tesis |
| `analysis_abstain/`, `analysis_latency/`, `bench_latency/` | analisis dan benchmark tambahan |
| `backend/`, `frontend/` | dashboard |
| `docs/` | keputusan desain, amandemen, panduan anotasi, status |
| Root `*.py` | `run.py` (menu peluncur), `stratified_sampling.py`, `archive_results.py`, `analyze_retrieval_quality.py`, `compare_condition_c_runs.py`, `audit_parquet_usage.py` |

## 5. Catatan penting untuk pembaca/penguji

- **Konfigurasi C.** C yang dilaporkan adalah **C-Acc** (`--binary-trust`, run `..._binarytrust_v3_7048606315`, direklasifikasi dari ablasi C-noTrust pada Amendment 20) dan **C-Acc+Vote** (`--vote-trust`). C-v2 (`..._v3_dc94ff58f6`, trust kontinu, post-hoc) dan C-primary (retrieval v4, α = 0,5) adalah eksperimen tambahan. Perhatian: `results/bab5_common.py` saat ini memakai C-v2 sebagai C.
- `run.py` memanggil C dengan retrieval `v3` secara default; versi lain dijalankan langsung dengan `--c-retrieval-version`.
- Versi lama prompt dan judge (`judge_prompt_v1`, `v2_1`, `v2_2`, `llm_judge_hallucination_*`) tetap ada karena masih diimpor; versi final adalah **judge-v2.3**.
- `results/_archive/`, `results/archive/`, `logs/_archive/`, dan `results_old*` berisi hasil sebelum run resmi.
