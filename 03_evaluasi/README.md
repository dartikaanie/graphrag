# 03 Evaluasi

Penilaian jawaban: LLM-as-Judge, metrik utama, dan validasi judge.
Isi folder ini adalah **symlink** ke lokasi asli.

| Isi | Lokasi asli |
|---|---|
| `llm_as_judge/` | `llm/evaluation/` |
| `judge_claude/` | `claude_judge/` |
| `validasi_judge/` | `llm_validation/` |
| `docs/` | revisi judge, prompt judge, pedoman anotasi |

## LLM-as-Judge (panel-v2, judge-v2.3)

| Komponen | File di `llm/evaluation/` |
|---|---|
| Runner panel 3 judge | `judge_panel.py` |
| Model, harga, parameter | `judge_panel_config.py`, `judge_clients.py` |
| Prompt dan parser (final) | `judge_prompt_v2_3.py`; versi lama `judge_prompt_v1/v2/v2_1/v2_2.py` masih diimpor, jadi tetap ada |
| Blinding input | `judge_blinding.py`, `build_blind_judge_files.py` |
| Agregasi 2-dari-3 | `judge_panel_aggregate.py` |
| Context relevance, answer relevance | `llm_judge_context_relevance.py`, `llm_judge_answer_relevance.py`, `secondary_panel.py` |
| Judge Claude (subset) | `build_claude_judge_inputs.py`, `ingest_claude_judge.py`, `compare_claude_partial.py`; data di `claude_judge/` |

Prompt verbatim: `docs/judge_prompts_panel-v2_judge-v2.3.md` dan `lampiran/judge_prompts_verbatim.md`.

## Metrik utama

| Metrik | File | Output |
|---|---|---|
| Hallucination rate (ABSTAIN dikeluarkan), faithfulness, citation support | `main_cells_report.py` (A, B, C-Acc, C-Acc+Vote) | `results/main_cells_report.md` |
| Tabel enam sel | `six_cell_table.py` | `results/six_cell_table/` |
| Metrik sekunder | `secondary_metrics.py` | `results/official_secondary_panel/` |
| Uji berpasangan (McNemar, Wilcoxon cosine) | `results/bab5_fill_in_v2.py` | `results/bab5_fill_in_v2.md` |

## Konsistensi dan validasi judge

| Analisis | Lokasi | Laporan |
|---|---|---|
| Konsistensi run ulang | `llm/evaluation/judge_consistency*.py` | `results/judge_consistency/LAPORAN_KONSISTENSI_JUDGE.md` |
| Agreement antar judge | `judge_agreement.py`, `judge_panel_agreement.py`, `judge_interjudge_analysis.py` | `results/judge_consistency/` |
| Controlled injection | `llm_validation/controlled_injection/` | `llm_validation/reports/validation_summary_100q_3runs.md` |
| Inter-judge, sensitivitas, test-retest | `llm_validation/{inter_judge_agreement,judge_sensitivity,test_retest_consistency}/` | `llm_validation/reports/*_100q_3runs.md` |
| Entry point validasi | `llm_validation/run_validation.py` | `llm_validation/PLAN.md`, `CHECKPOINT.md` |
