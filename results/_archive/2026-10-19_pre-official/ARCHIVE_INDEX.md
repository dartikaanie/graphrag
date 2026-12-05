# Archive index: 2026-10-19_pre-official

All pre-official result, log and diagnostic files were moved here on 2026-10-19 (Amendment 14, archive note), so that the dashboard and the summary scripts show official runs only. Nothing was deleted or edited: every file keeps its original repo-relative path below the archive root, and its SHA-256 was verified after the move.

- Run outputs, reports, job state: `results/_archive/2026-10-19_pre-official/<original path>`
- Run histories and run logs: `logs/_archive/2026-10-19_pre-official/<original path>`
- Map (original -> archived): `results/_archive/2026-10-19_pre-official/archive_map.json`, read by `llm/archive_paths.py` (`resolve()` opens a moved file by its original path; `canonical()` maps an archived path back). Frozen records (calibration_runs.json, freeze/export JSON, run histories) keep the original paths byte-for-byte.
- Run registry: `results/run_registry.json`, every archived run output registered with status `archived`.
- Git: tracked files moved with `git mv`; git-ignored files moved as files and stay ignored (.gitignore rules under `results/_archive/*` and `logs/_archive/*`).

Files: 317 (+ directory `backend/.runs/`, 5050 dashboard job-state files).

## Stage-2 inputs (2.0 check)

No archived run qualifies as an alpha stage-2 input. The Condition C dev runs with alpha 0.25 or 0 are all retrieval-only (no generated answer, no hallucination judging); stage 2 needs generated answers for alpha in {0.25, 0} x grounding on/off on the frozen dev list, started after TRUST_V3_APPLIED_AT with trustScore v3-logscore, answerable-only expansion and leakage mode dup+neardup0.95. All four stage-2 runs must therefore be generated. Table:

| File | Date (UTC) | Kind | trustScore | Expansion | Leakage | Judged (hallucination) |
|---|---|---|---|---|---|---|
| `condition_c_..._fw0-7-0-3_v3-alpha0-25_dev_v3_a60969e85a.jsonl` | 2026-10-07 | retrieval-only | v2 (before Amendment 6, 2026-10-14) | original (pre-Amendment 9) | none | no (ctxrel-v2 stage-1 only) |
| `condition_c_..._uniform_v3-alpha0-0_dev_v3_0a4af95a30.jsonl` | 2026-10-07 | retrieval-only | v2 | original | none | no (ctxrel-v2 stage-1 only) |
| `reputation_check/stage1_repfix_alpha0-{0,25}.jsonl` | 2026-10-10 | retrieval-only | v2 + reputation (Amendment 5) | original | none | no |
| `logscore_check/stage1_logscore_alpha0-{0,25}.jsonl` | 2026-10-14 | retrieval-only | v3-logscore (Amendment 6) | original | none | no |
| `expansion_check/stage1_expansion_old_alpha0-{0,25}.jsonl` | 2026-10-18 | retrieval-only | v3-logscore | original | dup+neardup0.95 | no |
| `expansion_check/stage1_expansion_new_alpha0-{0,25}.jsonl` | 2026-10-18 | retrieval-only | v3-logscore | answerable-only (Amendment 9) | dup+neardup0.95 | no; stage-1 result of record |

Grounding does not apply to retrieval-only runs (it is a generation-prompt setting).

## Kept in place (not archived)

- `results/leakage/exclusion_sets.parquet, results/leakage/exclusion_sets.meta.json`: input of the official runs (leakage exclusion, Amendment 8)
- `llm/evaluation/annotation/calibration/*`: annotation sheets, freeze / completion records, adjudicated reference -- frozen, unchanged
- `llm/evaluation/annotation/calibration/annotator1_v2.xlsx, annotator1_v2_export.json`: v2 sheet exported on 2026-10-19, not filled in, not used (annotation v2 paused; Amendment 14 reactivation plan)
- `llm/evaluation/calibration/calibration_runs.json, calibration_run_history.jsonl`: calibration run registry (frozen; original paths resolve through archive_map.json)
- `report/, reports/`: EDA reports and amendment drafts (documents; cited paths updated)
- `logs/20261013T145605Z_validate_densification.log`: KG validation log (graph statistics read by the Process page), not run data
- `01_data_cleaning/logs/`: KG build logs, not run data

## Older copies on the T7 drive (recorded, not touched)

- `/Volumes/T7 Shield/S2/THESIS GRAPHRAG/project/graphrag_old/00_datasource/archive/`: archive_results.py copy of 2026-10-05 (122 files + SHA256SUMS, 36 MB); older copy of llm/*/results and logs. Not touched.
- `/Volumes/T7 Shield/S2/THESIS GRAPHRAG/project/graphrag/backend/.runs/`: older dashboard job state (3.1 MB). Not touched.
- `/Volumes/T7 Shield/S2/THESIS GRAPHRAG/project/graphrag_old/00_datasource/merged/questions_raw_union.parquet`: source data (input of every run; 3.3 GB). Stays on T7.
- `/Volumes/T7 Shield/S2/THESIS GRAPHRAG/project/graphrag_old/00_datasource/merged/answers_raw_union.parquet`: source data (input of every run; 2.7 GB). Stays on T7.

## Files by group

Columns: original path (archived under the same path below the archive root); producing commit (the commit that added a tracked file, or the manifest commit of an untracked one); documents citing the file by name (nearest Amendment / section heading).

### G1 legacy results_old (41 files)

Legacy pilot outputs (Ollama phi3/qwen2.5 and early gpt-4o-mini, n1-n100); superseded before prompt v3.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/a_pure_llm/results_old/result_30data.txt` | `results/_archive` | b4f88f7 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_ollama_phi3-mini_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_ollama_qwen2-5-1-5b_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_n100_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_n10_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_n10_seed42.jsonl copy` | `results/_archive` | 59cffec | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_n1_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_n5_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_single_549.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/condition_a_openai_gpt-4o-mini_single_630453_93f3dda9a784.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/a_pure_llm/results_old_2/dev_ollama_condition_a_gpt4o.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_ollama_phi3-mini_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_ollama_qwen2-5-1-5b_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_n100_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_n10_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_n10_seed42.jsonl copy` | `results/_archive` | 59cffec | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_n1_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_n5_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_single_549.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/condition_b_openai_gpt-4o-mini_single_630453_f0eb44f9f675.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/dev_ollama_condition_b_gpt4o.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/b_rag/results_old_2/dev_ollama_condition_b_gpt4o_old.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_ollama_phi3-mini_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_ollama_phi3-mini_n30_seed42_old.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_ollama_phi3-mini_n5_seed42old.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_ollama_qwen2-5-1-5b_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_ollama_qwen2-5-1-5b_n5_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n100_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n10_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3.jsonl` | `results/_archive` | 59cffec | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n10_seed42_uniform.jsonl` | `results/_archive` | 59cffec | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n1_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n30_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n5_seed42.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_n5_seed42_old.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_single_549.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/condition_c_openai_gpt-4o-mini_single_630453_34717d8f73ba.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/c_graphrag/results_old_2/write_test_local.jsonl` | `results/_archive` | 3d73fd5 | -- |
| `llm/d_lightrag/results_old_2/condition_d_openai_gpt-4o-mini_n10_seed42_grounded.jsonl` | `results/_archive` | 59cffec | -- |

### G10 root audit logs (4 files)

Dashboard audit records: invalid / superseded runs and outputs.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `logs/invalid_context_relevance_outputs.jsonl` | `logs/_archive` | b541443 | -- |
| `logs/invalid_judge_runs.jsonl` | `logs/_archive` | 9755f41 | -- |
| `logs/invalid_runs.jsonl` | `logs/_archive` | 9755f41 | docs/agent_prompt_phase2_judge_ui.md (Current state (context)) |
| `logs/superseded_runs.jsonl` | `logs/_archive` | 9755f41 | docs/agent_prompt_phase2_judge_ui.md (Current state (context)) |

### G11a leakage audit (19 files)

Leakage audit retrieval dumps and summaries (Amendment 8; reports/leakage_audit.md).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `results/leakage/audit/B_dup+linked+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/B_dup+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/B_dup.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/B_off.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/B_thread.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.25_dup+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.25_thread.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.5_dup+linked+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.5_dup+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.5_dup.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.5_off.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/C_a0.5_thread.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/D_dup+linked+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/D_dup+neardup0.95.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/D_dup.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/D_off.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/D_thread.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `results/leakage/audit/devruns.json` | `results/_archive` | 6a3c956 | -- |
| `results/leakage/audit/summary.json` | `results/_archive` | 6a3c956 | docs/DECISION_C_SCORING.md (Record)<br>reports/evaluation_implementation_audit.md (Audit kesesuaian implementasi evaluasi dengan desain; 2. Pencegahan kebocoran; 10. Metrik dan analisis) |

### G2 n10 pilots (26 files)

n=10 pilot run on the test sample (2026-10-05 pilot; prompt v1-v3).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n10_seed42.jsonl` | `results/_archive` | e606b67 | -- |
| `llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n10_seed42_v3_caf85ba006.jsonl` | `results/_archive` | b541443 | reports/evaluation_implementation_audit.md (1. Pemisahan data (dev vs test)) |
| `llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n10_seed42_v3_caf85ba006.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n10_seed42.jsonl` | `results/_archive` | e606b67 | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n10_seed42_grounded_v3_b0f24482bd.jsonl` | `results/_archive` | b541443 | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n10_seed42_grounded_v3_b0f24482bd.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n10_seed42_plain_v3_37e6072d55.jsonl` | `results/_archive` | b541443 | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n10_seed42_plain_v3_37e6072d55.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3.jsonl` | `results/_archive` | e606b67 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3_ungrounded.jsonl` | `results/_archive` | b541443 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3_ungrounded_v3_b89b1d6ee7.jsonl` | `results/_archive` | b541443 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3_ungrounded_v3_b89b1d6ee7.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3_v3_902c383f8e.jsonl` | `results/_archive` | b541443 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_fw0-7-0-3_v3_902c383f8e.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_uniform.jsonl` | `results/_archive` | e606b67 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_uniform_ungrounded.jsonl` | `results/_archive` | b541443 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_uniform_ungrounded_v3_34343afffa.jsonl` | `results/_archive` | b541443 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_uniform_ungrounded_v3_34343afffa.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_uniform_v3_a150dff0ee.jsonl` | `results/_archive` | b541443 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n10_seed42_uniform_v3_a150dff0ee.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n10_seed42_grounded.jsonl` | `results/_archive` | e606b67 | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n10_seed42_grounded_v3_414c2f7c21.jsonl` | `results/_archive` | b541443 | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n10_seed42_grounded_v3_414c2f7c21.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n10_seed42_ungrounded.jsonl` | `results/_archive` | b541443 | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n10_seed42_ungrounded_v3_97578d82bb.jsonl` | `results/_archive` | b541443 | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n10_seed42_ungrounded_v3_97578d82bb.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |

### G3 dev runs (35 files)

Dev-split run (positions 385+): calibration generation (A/B n50), B/C/D n35 parity runs, or C retrieval-only stage-1 runs (n50).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n50_seed42_dev_v3_bbef0a3acc.jsonl` | `results/_archive` | c86f0ce | -- |
| `llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n50_seed42_dev_v3_bbef0a3acc.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n35_seed42_grounded_dev_v3_0e2be4937f.jsonl` | `results/_archive` | f88cdb5 | reports/b_corpus_parity.md (7. Dev run (n = 35, posisi 385–419, gpt-4o-mini, top_k = 5)) |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n35_seed42_grounded_dev_v3_0e2be4937f.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n35_seed42_plain_dev_v3_12fe4bd2bd.jsonl` | `results/_archive` | 6a3c956 | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n35_seed42_plain_dev_v3_12fe4bd2bd.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n35_seed42_plain_dev_v3_c8fb5cfbe0.jsonl` | `results/_archive` | f88cdb5 | reports/b_corpus_parity.md (7. Dev run (n = 35, posisi 385–419, gpt-4o-mini, top_k = 5)) |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n35_seed42_plain_dev_v3_c8fb5cfbe0.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n50_seed42_grounded_dev_v3_95e6c68b4d.jsonl` | `results/_archive` | c86f0ce | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n50_seed42_grounded_dev_v3_95e6c68b4d.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n50_seed42_plain_dev_v3_c59d3845bb.jsonl` | `results/_archive` | c86f0ce | -- |
| `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n50_seed42_plain_dev_v3_c59d3845bb.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n35_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_0900a9c562.jsonl` | `results/_archive` | 6a3c956 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n35_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_0900a9c562.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n35_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_b2e9be84c7.jsonl` | `results/_archive` | 6a3c956 | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n35_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_b2e9be84c7.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-25_dev_v3_a60969e85a.jsonl` | `results/_archive` | faf358e | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-25_dev_v3_a60969e85a.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-25_dev_v3_a60969e85a.jsonl.resume.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_66e8b2efdf.jsonl` | `results/_archive` | faf358e | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_66e8b2efdf.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-5_dev_v3_66e8b2efdf.jsonl.resume.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-75_dev_v3_4735f47803.jsonl` | `results/_archive` | faf358e | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-75_dev_v3_4735f47803.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha0-75_dev_v3_4735f47803.jsonl.resume.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha1-0_dev_v3_ec83e3159b.jsonl` | `results/_archive` | faf358e | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha1-0_dev_v3_ec83e3159b.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_fw0-7-0-3_v3-alpha1-0_dev_v3_ec83e3159b.jsonl.resume.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_uniform_v3-alpha0-0_dev_v3_0a4af95a30.jsonl` | `results/_archive` | faf358e | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_uniform_v3-alpha0-0_dev_v3_0a4af95a30.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/condition_c_openai_gpt-4o-mini_n50_seed42_uniform_v3-alpha0-0_dev_v3_0a4af95a30.jsonl.resume.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n35_seed42_grounded_dev_v3_405b8ba0f3.jsonl` | `results/_archive` | 6a3c956 | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n35_seed42_grounded_dev_v3_405b8ba0f3.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n35_seed42_grounded_dev_v3_5bce0893f4.jsonl` | `results/_archive` | 6a3c956 | -- |
| `llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n35_seed42_grounded_dev_v3_5bce0893f4.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |

### G4 C ctxrel controls/sweep (12 files)

Context-relevance control runs (Amendments 2-3) and the stage-1 sweep (ctxrel-v2).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/c_graphrag/results/controls/ctxrel_v1_controls_20261007T154329Z.jsonl` | `results/_archive` | 566f7b0 | docs/DECISION_C_SCORING.md (Record) |
| `llm/c_graphrag/results/controls/ctxrel_v1_controls_20261007T154329Z_summary.json` | `results/_archive` | 566f7b0 | -- |
| `llm/c_graphrag/results/controls/ctxrel_v1_controls_hard_negative_20261007T164814Z.jsonl` | `results/_archive` | 566f7b0 | docs/DECISION_C_SCORING.md (Record) |
| `llm/c_graphrag/results/controls/ctxrel_v1_controls_hard_negative_20261007T164814Z.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/controls/ctxrel_v1_controls_hard_negative_20261007T164814Z_summary.json` | `results/_archive` | 566f7b0 | -- |
| `llm/c_graphrag/results/controls/ctxrel_v1_controls_primary_first_1plus1_run.jsonl` | `results/_archive` | 566f7b0 | -- |
| `llm/c_graphrag/results/controls/ctxrel_v2_controls_positive-easy_negative-hard_negative_20261007T165007Z.jsonl` | `results/_archive` | 566f7b0 | docs/DECISION_C_SCORING.md (Record) |
| `llm/c_graphrag/results/controls/ctxrel_v2_controls_positive-easy_negative-hard_negative_20261007T165007Z.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/controls/ctxrel_v2_controls_positive-easy_negative-hard_negative_20261007T165007Z_summary.json` | `results/_archive` | 566f7b0 | -- |
| `llm/c_graphrag/results/ctxrel_v2_stage1_sweep_primary.jsonl` | `results/_archive` | c5a21d7 | -- |
| `llm/c_graphrag/results/ctxrel_v2_stage1_sweep_primary.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/results/stage1_report_ctxrel_v2_primary_n50_seed42.md` | `results/_archive` | c5a21d7 | -- |

### G5 C expansion check (14 files)

Stage-1 recheck with answerable-only expansion (Amendment 9); stage-1 result of record, top_two = [0.25, 0.0].

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/c_graphrag/results/expansion_check/ctxrel_v2_expansion_primary.jsonl` | `results/_archive` | 73eb590 | docs/DECISION_C_SCORING.md (Outcome)<br>reports/expansion_amendment9_draft.md (Hasil)<br>reports/expansion_amendment9_draft_en.md (Outcome)<br>reports/expansion_answered.md (3. Hasil cek ulang stage-1) |
| `llm/c_graphrag/results/expansion_check/judge_plan.json` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_new_alpha0-0.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_new_alpha0-25.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_new_alpha0-5.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_new_alpha0-75.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_new_alpha1-0.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_old_alpha0-0.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_old_alpha0-25.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_old_alpha0-5.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_old_alpha0-75.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_old_alpha1-0.jsonl` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_report_20261018T042953Z.json` | `results/_archive` | 73eb590 | -- |
| `llm/c_graphrag/results/expansion_check/stage1_expansion_report_20261018T042953Z.md` | `results/_archive` | 73eb590 | docs/DECISION_C_SCORING.md (Outcome)<br>reports/expansion_amendment9_draft.md (Hasil)<br>reports/expansion_amendment9_draft_en.md (Outcome) |

### G5 C logscore check (11 files)

Stage-1 recheck with trustScore v3-logscore (Amendment 6).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/c_graphrag/results/logscore_check/ctxrel_v2_logscore_primary.jsonl` | `results/_archive` | fb8c8f1 | docs/DECISION_C_SCORING.md (Record (fill in after apply)) |
| `llm/c_graphrag/results/logscore_check/logscore_top5_20261014T090618Z.csv` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/logscore_top5_20261014T090618Z.json` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/logscore_top5_20261014T090618Z.md` | `results/_archive` | e539423 | docs/DECISION_C_SCORING.md (Record (fill in after apply)) |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_alpha0-0.jsonl` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_alpha0-25.jsonl` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_alpha0-5.jsonl` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_alpha0-75.jsonl` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_alpha1-0.jsonl` | `results/_archive` | e539423 | -- |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_report_20261014T091601Z.json` | `results/_archive` | fb8c8f1 | -- |
| `llm/c_graphrag/results/logscore_check/stage1_logscore_report_20261014T091601Z.md` | `results/_archive` | fb8c8f1 | docs/DECISION_C_SCORING.md (Record (fill in after apply)) |

### G5 C reputation check (14 files)

Reputation ablation and stage-1 recheck (Amendment 5).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/c_graphrag/results/reputation_check/ctxrel_v2_repfix_primary.jsonl` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/reputation_check_20261010T013419Z.csv` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/reputation_check_20261010T013419Z.json` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/reputation_check_20261010T013419Z.md` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/reputation_check_20261010T014514Z.csv` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/reputation_check_20261010T014514Z.json` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/reputation_check_20261010T014514Z.md` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_alpha0-0.jsonl` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_alpha0-25.jsonl` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_alpha0-5.jsonl` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_alpha0-75.jsonl` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_alpha1-0.jsonl` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_report_20261010T022634Z.json` | `results/_archive` | aef9d3b | -- |
| `llm/c_graphrag/results/reputation_check/stage1_repfix_report_20261010T022634Z.md` | `results/_archive` | aef9d3b | -- |

### G6 answer relevance (2 files)

Answer-relevance smoke test (n1).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/results/ansrel__condition_b_openai_gpt-4o-mini_n1_seed42__openai-gpt-4o-mini_t0-1.jsonl` | `results/_archive` | b23e867 | -- |
| `llm/evaluation/results/ansrel__condition_c_openai_gpt-4o-mini_n1_seed42__openai-gpt-4o-mini_t0-1.jsonl` | `results/_archive` | b23e867 | -- |

### G6 ctxrel-v1 (5 files)

Context-relevance judge v1 runs and smoke test.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/results/ctxrel__condition_c_openai_gpt-4o-mini_n1_seed42__openai-gpt-4o-mini_t0-1.jsonl` | `results/_archive` | b23e867 | -- |
| `llm/evaluation/results/ctxrel_v1_primary_ctxrel-v1.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/ctxrel_v1_primary_ctxrel-v1.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/ctxrel_v1_smoke_test.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/ctxrel_v1_smoke_test.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |

### G6 judge-v1 (9 files)

judge-v1 hallucination judging of the n10 pilots (dashboard).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/results/judged__condition_c_openai_gpt-4o-mini_n1_seed42__openai-gpt-4o-mini_t0-1_mr1.jsonl` | `results/_archive` | b23e867 | -- |
| `llm/evaluation/results/jv1_dashboard_primary.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/jv1_dashboard_primary.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/jv1_dashboard_primary_judge-v1.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/jv1_dashboard_primary_judge-v1.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/jv1_dashboard_secondary.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/jv1_dashboard_secondary.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/jv1_dashboard_secondary_judge-v1.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/jv1_dashboard_secondary_judge-v1.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |

### G6 judge-v2 (6 files)

judge-v2 hallucination judging of the n10 pilots, with reparsed versions (pv2).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/results/jv2_dashboard_primary_judge-v2.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/jv2_dashboard_primary_judge-v2.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/jv2_dashboard_primary_judge-v2_reparsed.jsonl` | `results/_archive` | 03255a9 | -- |
| `llm/evaluation/results/jv2_dashboard_secondary_judge-v2.jsonl` | `results/_archive` | b541443 | -- |
| `llm/evaluation/results/jv2_dashboard_secondary_judge-v2.jsonl.manifest.json` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/jv2_dashboard_secondary_judge-v2_reparsed.jsonl` | `results/_archive` | 03255a9 | -- |

### G7 inter-judge diagnostics (8 files)

Inter-judge calibration diagnostics (judge-v2.2 / v2.3): reports, category-C patterns, hard-case review sheets.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/results/interjudge_calibration_judge-v2.2.json` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/interjudge_calibration_judge-v2.2.md` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/interjudge_calibration_judge-v2.3.json` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/interjudge_calibration_judge-v2.3.md` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/interjudge_patterns_C_calibration.md` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/interjudge_summary_calibration.md` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/review_hard_cases_judge-v2.2.xlsx` | `results/_archive` | 3519687 | -- |
| `llm/evaluation/results/review_hard_cases_judge-v2.3.xlsx` | `results/_archive` | 3519687 | -- |

### G7 panel calibration (13 files)

Judge-panel (panel-v1) calibration / smoke runs and agreement reports vs the frozen v1 labels.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/results/panel_agreement_calibration_judge-v2.2.json` | `results/_archive` | 35fab00 | -- |
| `llm/evaluation/results/panel_agreement_calibration_judge-v2.2.md` | `results/_archive` | 35fab00 | -- |
| `llm/evaluation/results/panel_agreement_calibration_judge-v2.3.json` | `results/_archive` | cc140db | -- |
| `llm/evaluation/results/panel_agreement_calibration_judge-v2.3.md` | `results/_archive` | cc140db | -- |
| `llm/evaluation/results/panel_calibration_judge-v2.2.jsonl` | `results/_archive` | 35fab00 | -- |
| `llm/evaluation/results/panel_calibration_judge-v2.2_failures.jsonl` | `results/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/results/panel_calibration_judge-v2.2_panel.jsonl` | `results/_archive` | 35fab00 | -- |
| `llm/evaluation/results/panel_calibration_judge-v2.3.jsonl` | `results/_archive` | cc140db | -- |
| `llm/evaluation/results/panel_calibration_judge-v2.3_panel.jsonl` | `results/_archive` | cc140db | -- |
| `llm/evaluation/results/panel_smoke_dev.jsonl` | `results/_archive` | 9c4bae1 | -- |
| `llm/evaluation/results/panel_smoke_dev_judge-v2.3.jsonl` | `results/_archive` | cc140db | -- |
| `llm/evaluation/results/panel_smoke_dev_judge-v2.3_panel.jsonl` | `results/_archive` | cc140db | -- |
| `llm/evaluation/results/panel_smoke_dev_panel.jsonl` | `results/_archive` | 9c4bae1 | -- |

### G8 panel console logs (2 files)

Console log of a judge-panel calibration run.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/evaluation/logs/panel_calibration_judge-v2.2_console.log` | `logs/_archive` | 35fab00 | -- |
| `llm/evaluation/logs/panel_calibration_judge-v2.3_console.log` | `logs/_archive` | cc140db | -- |

### G9 dashboard logs (14 files)

Per-dashboard-job log file.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/a_pure_llm/logs/dashboard_f3929bd00e10.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/dashboard_2597113e10d4.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/dashboard_5e1d6707ccac.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/logs/dashboard_12d5eefa37dc.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/logs/dashboard_3a9b037d6d50.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/logs/dashboard_d3bf619eab91.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/logs/dashboard_da685c6664b4.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/d_lightrag/logs/dashboard_7ee3619c3a21.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/d_lightrag/logs/dashboard_f7cac3f09ba4.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/logs/dashboard_ctxrel_v1_61224086f9ee.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/logs/dashboard_judge_v1_2ab8d93ae1f1.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/logs/dashboard_judge_v1_a93a51e22168.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/logs/dashboard_judge_v1_f7fb2354dd4e.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/evaluation/logs/dashboard_judge_v2_d7f11fb8ee41.log` | `logs/_archive` | untracked (git-ignored) | -- |

### G9 run histories (6 files)

Per-condition / per-judge run history (one JSON line per run).

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/a_pure_llm/logs/run_history.jsonl` | `logs/_archive` | untracked (git-ignored) | docs/Agent prompt grounding factor ui.md (Step 1: Grounding as a factor in the pipeline (backend + llm; Step 2: Dashboard: launching runs)<br>docs/Agent prompt llm judge.md (Context)<br>docs/NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md (6. Decision: prompt v3 (implemented))<br>docs/PLAN_UI_UX.md (1.3 Run Output Schema (from `c_graphrag.py`, `b_condition_b_; 1.5 Repo Audit Findings (Claude Code / VSCode audit) and The; 7.7 History (`/history`))<br>docs/PROMPT_PARITY_V3.md (2. Condition B now supports grounding, byte-identical to C/D)<br>docs/README.md (2. Repository layout; 5. The four experiment conditions; 6. Post-hoc evaluation: LLM-as-Judge & retrieval quality (`l; 7. Dashboard (`backend/` + `frontend/`))<br>reports/evaluation_implementation_audit.md (10. Metrik dan analisis) |
| `llm/a_pure_llm/logs/run_history_old.jsonl` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/run_history.jsonl` | `logs/_archive` | untracked (git-ignored) | docs/Agent prompt grounding factor ui.md (Step 1: Grounding as a factor in the pipeline (backend + llm; Step 2: Dashboard: launching runs)<br>docs/Agent prompt llm judge.md (Context)<br>docs/NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md (6. Decision: prompt v3 (implemented))<br>docs/PLAN_UI_UX.md (1.3 Run Output Schema (from `c_graphrag.py`, `b_condition_b_; 1.5 Repo Audit Findings (Claude Code / VSCode audit) and The; 7.7 History (`/history`))<br>docs/PROMPT_PARITY_V3.md (2. Condition B now supports grounding, byte-identical to C/D)<br>docs/README.md (2. Repository layout; 5. The four experiment conditions; 6. Post-hoc evaluation: LLM-as-Judge & retrieval quality (`l; 7. Dashboard (`backend/` + `frontend/`))<br>reports/evaluation_implementation_audit.md (10. Metrik dan analisis) |
| `llm/b_rag/logs/run_history_old.jsonl` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/logs/run_history.jsonl` | `logs/_archive` | b4f88f7 | docs/Agent prompt grounding factor ui.md (Step 1: Grounding as a factor in the pipeline (backend + llm; Step 2: Dashboard: launching runs)<br>docs/Agent prompt llm judge.md (Context)<br>docs/NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md (6. Decision: prompt v3 (implemented))<br>docs/PLAN_UI_UX.md (1.3 Run Output Schema (from `c_graphrag.py`, `b_condition_b_; 1.5 Repo Audit Findings (Claude Code / VSCode audit) and The; 7.7 History (`/history`))<br>docs/PROMPT_PARITY_V3.md (2. Condition B now supports grounding, byte-identical to C/D)<br>docs/README.md (2. Repository layout; 5. The four experiment conditions; 6. Post-hoc evaluation: LLM-as-Judge & retrieval quality (`l; 7. Dashboard (`backend/` + `frontend/`))<br>reports/evaluation_implementation_audit.md (10. Metrik dan analisis) |
| `llm/d_lightrag/logs/run_history.jsonl` | `logs/_archive` | e606b67 | docs/Agent prompt grounding factor ui.md (Step 1: Grounding as a factor in the pipeline (backend + llm; Step 2: Dashboard: launching runs)<br>docs/Agent prompt llm judge.md (Context)<br>docs/NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md (6. Decision: prompt v3 (implemented))<br>docs/PLAN_UI_UX.md (1.3 Run Output Schema (from `c_graphrag.py`, `b_condition_b_; 1.5 Repo Audit Findings (Claude Code / VSCode audit) and The; 7.7 History (`/history`))<br>docs/PROMPT_PARITY_V3.md (2. Condition B now supports grounding, byte-identical to C/D)<br>docs/README.md (2. Repository layout; 5. The four experiment conditions; 6. Post-hoc evaluation: LLM-as-Judge & retrieval quality (`l; 7. Dashboard (`backend/` + `frontend/`))<br>reports/evaluation_implementation_audit.md (10. Metrik dan analisis) |

### G9 run logs (76 files)

Per-run generation log.

| Original path | Archived under | Commit | Cited by |
|---|---|---|---|
| `llm/a_pure_llm/logs/20260816T041944Z_ollama_qwen2.5_1.5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260816T061102Z_ollama_qwen2.5_1.5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260816T062458Z_ollama_qwen2.5_1.5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260823T024503Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260823T024533Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260823T050625Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260823T054704Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260829T021536Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260905T060738Z_ollama_phi3_mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260906T023430Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260907T185858Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260907T190701Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260907T193303Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260907T201003Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260911T163007Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260911T163725Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20260911T172854Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/a_pure_llm/logs/20261013T132526Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260822T071137Z_ollama_qwen2.5_1.5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260823T025359Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260823T031311Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260829T023123Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260829T030950Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260829T041642Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260905T072728Z_ollama_phi3_mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260905T101131Z_ollama_phi3_mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260905T103214Z_ollama_phi3_mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260905T134138Z_ollama_phi3_mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260906T023801Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260907T190021Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260907T190920Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260907T193607Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260907T201920Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260911T163821Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260911T164149Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260911T174007Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260911T174152Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20260911T192739Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20261013T133235Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20261013T134046Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20261017T145128Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20261017T145517Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/b_rag/logs/20261018T001552Z_openai_gpt-4o-mini.log` | `logs/_archive` | untracked (git-ignored) | -- |
| `llm/c_graphrag/logs/20260905T031622Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T031950Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T043047Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T044506Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T051158Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T053110Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T054243Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T100345Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T141847Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260905T204846Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T004500Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T004532Z_ollama_qwen2_5_1_5b.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T014519Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T014708Z_ollama_phi3_mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T024626Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T031827Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T032013Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260906T032719Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260907T191537Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260907T194118Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260907T203146Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20260911T164528Z_openai_gpt-4o-mini.log` | `logs/_archive` | b4f88f7 | -- |
| `llm/c_graphrag/logs/20261018T002104Z_openai_gpt-4o-mini.log` | `logs/_archive` | 6a3c956 | -- |
| `llm/c_graphrag/logs/20261018T002512Z_openai_gpt-4o-mini.log` | `logs/_archive` | 6a3c956 | -- |
| `llm/d_lightrag/logs/20261018T002909Z_openai_gpt-4o-mini.log` | `logs/_archive` | 6a3c956 | -- |
| `llm/d_lightrag/logs/20261018T003212Z_openai_gpt-4o-mini.log` | `logs/_archive` | 6a3c956 | -- |
| `llm/evaluation/logs/answer_relevance_run_history.jsonl` | `logs/_archive` | b23e867 | -- |
| `llm/evaluation/logs/context_relevance_run_history.jsonl` | `logs/_archive` | b23e867 | docs/README.md (6. Post-hoc evaluation: LLM-as-Judge & retrieval quality (`l) |
| `llm/evaluation/logs/context_relevance_v1_run_history.jsonl` | `logs/_archive` | b541443 | -- |
| `llm/evaluation/logs/judge_panel_run_history.jsonl` | `logs/_archive` | 9c4bae1 | -- |
| `llm/evaluation/logs/judge_run_history.jsonl` | `logs/_archive` | b23e867 | docs/README.md (2. Repository layout; 6. Post-hoc evaluation: LLM-as-Judge & retrieval quality (`l)<br>reports/evaluation_implementation_audit.md (10. Metrik dan analisis) |
| `llm/evaluation/logs/judge_v1_run_history.jsonl` | `logs/_archive` | 59cffec | -- |
| `llm/evaluation/logs/judge_v2_run_history.jsonl` | `logs/_archive` | b541443 | -- |

### Dashboard job state

`backend/.runs/` -> `results/_archive/2026-10-19_pre-official/backend/.runs/` (git-ignored). The dashboard starts with an empty job list; archived jobs open only with `include_archive=true`.
