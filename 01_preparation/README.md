# 01 Preparation

Semua yang dikerjakan **sebelum** implementasi kondisi LLM: data mentah, pembersihan, konstruksi knowledge graph, skor trust, infrastruktur, pembagian sampel, dan cek kebocoran.

Isi folder ini adalah **symlink** ke lokasi asli. Code tidak dipindah, sehingga semua import, path, dan provenance run tetap berlaku.

| Isi | Lokasi asli | Keterangan |
|---|---|---|
| `data_mentah/` | `00_datasource/` | SORD mentah (`raw/`) dan hasil merge (`merged/`); tidak ikut git |
| `konstruksi_kg/` | `01_data_cleaning/` | skrip bernomor, jalankan berurutan (tabel di bawah) |
| `infrastruktur/` | `config/` | `test_llm_connection.py`, `check_accepted_answer_match.py`, `analyze_kg_feasibility.py` |
| `sampling_ids/`, `sample_split.py`, `stratified_sampling.py` | `llm/sample_ids/`, `llm/sample_split.py`, root | ID beku: test 384, dev 50, devlarge 150, confirm 384 |
| `leakage/` | `llm/leakage/` | audit kebocoran (`audit.py`), output di `results/leakage/` |
| `build_kg_answer_index.py` | `llm/b_rag/` | indeks FAISS jawaban KG (dipakai B dan C) |
| `laporan_data/` | `report/` | laporan tahap data (preview, integritas, EDA) |
| `docs/` | `docs/` | `FROZEN_PARAMETERS.md` |

## Urutan skrip `01_data_cleaning/`

| Langkah | Skrip | Fungsi | Laporan |
|---|---|---|---|
| 1 | `1_preview_files.py` | preview file SORD | `report/1_preview_report.md` |
| 2 | `2_check_data_integrity.py` | cek integritas | `report/2_integrity_report.md` |
| 3 | `3_merge_sord_sources.py`, `3b_dedup_merged_sources.py` | merge ke parquet, dedup per Id | — |
| 4 | `4_test_infra.py` | uji Neo4j dan FAISS | — |
| 5 | `5_eda_trust_signals.py` | EDA sinyal trust (19 grafik) | `report/5_eda_report.md` |
| 6 | `6_postlinks_to_sord.py` | edge Question–Question dari PostLinks | — |
| 7 | `7_build_knowledge_graph.py` | bangun KG di Neo4j | `report/result_step1_pengolahan_data.md` |
| 8–9 | `8_convert_users.py`, `9_load_author_trust.py` | node User dan trust penulis | — |
| 10–12 | `10_densify_tag_cooccurrence.py`, `11_densify_embedding_similarity.py`, `12_validate_densification.py` | densifikasi edge dan validasinya | `lampiran/lampiran_E_cypher.md` |
| 13–14 | `13_apply_reputation_trust.py`, `14_apply_logscore_trust.py` | skor `trustScore` (rumus di `trust_formulas.py`) | — |

Setelah langkah 14: `python llm/b_rag/build_kg_answer_index.py --stage all`.
