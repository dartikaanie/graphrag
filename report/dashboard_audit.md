# Dashboard audit against the thesis specification (read-only)

Audit date: 2026-12-01. Branch `master`, HEAD `b35b631`, working tree dirty (10 modified, ~30 untracked files).
This version replaces the earlier draft. Source of truth for design, labels, formulas and reported numbers is the **Thesis specification (S1-S11)** in the task. Repo run files show what was executed. Where they differ both are reported.

Read-only guarantees kept: nothing edited except this file; no pipeline or judge process touched (the repetition `--run 2` was live throughout and only its files were read); no paid API call; Neo4j accessed **only** with `READ_ACCESS` count queries (no secrets printed); the backend was **not** started (§2.6).

Legend: `UNVERIFIED` = not checked. `NOT IN SPEC` = needs your decision, also listed in §8.2.

---

## 1. Summary

1. **Every S9 reference number is reproduced from the run files.** Primary HR/FR, S273/S278, all seven HR differences (all 384 and S273), per-judge HR/full/partial/ABSTAIN, faithfulness (pooled and per judge), citation support, context relevance, answer relevance, NF2, citation precision, retrieval and total latency (within 0.01 s), accepted-item shares and identical-context counts all match. All S3 fingerprints match. All S5 counts match, **except** that the live graph contains 715,604 `AUTHOR_TRUST` edges that the spec says do not exist (§4).
2. **One rounding mismatch is real.** C-Acc+Vote FR is exactly 120/384 = 31.25. The spec shows 31.3 (round half up). The dashboard shows **31.2** because the backend rounds to 3 decimals with Python `round` (0.3125 → 0.312) before the frontend multiplies (`panel_results_service.py:186-190`; verified `round(120/384,3)=0.312`). P0.
3. **HR/FR formulas in the dashboard lack U.** It computes H/(N−A) and (H+A)/N; the spec uses H/(N−A−U) and (H+A)/(N−U). Same numbers today only because U=0 in all five official files. P0.
4. **The dashboard's idea of "official" is the old design.** Registry `official` = A, B-grounded, **C α=0.5 (`95d2f39d2c`)**, **D / LightRAG (`5ae879c9c0`)**; B-Acc, C-Acc and C-Acc+Vote are status `main`. `/api/registry`, `/api/report`, `/api/config/defaults` (`official_run_matrix`) and the panel endpoint present α=0.5 C and D as official. P0.
5. **Common set S is wrong in the dashboard:** `LABELS = (A, B, C-Acc, C-Acc+Vote)` gives S = 278 (saved JSON), not S273; B-Acc is absent. The spec requires both S273 and S278 to be known. P0.
6. **B-Acc is not recognised anywhere** in `backend/app` or `frontend/src`. One more run (`97dfa0498c`, B rerank-acc-vote) exists and is registered `main` but is not in the thesis. P0/P1.
7. **Dev-set conflict:** the spec's dev numbers (α=0.10: 29/124, 55/150; α=0.25: 22/129, 43/150) match the `devlarge` runs `1dad73ab32`/`a1c5494fee`, but those ran with `answer_weight = accepted=1.0 else trustScore` and the net-score **filter + refill ON** (`config.v5.filter`), not C-Acc as defined in S4. The spec calls them C-Acc. Reported, not resolved (§8.1).
8. **Run labelling does not exist yet.** 71 generation/judge files under `llm/` plus ~15 result folders; I found **no label mechanism**, and many runs are invisible (retrieval-only folders, `graph_variants`, `variant_eval`, `judge_consistency`, exploratory panels). §5 lists every run with a proposed label and a registry design.
9. **Repetition ("3x") = official run + run_2 + run_3.** Run 2 is partial (C-Acc ~163/384, C-Acc+Vote ~236/384), run 3 not started. All 4,666 usable run_2 records so far have message hashes and request parameters identical to official. Official files untouched. Gaps: no panel aggregation for `run_N`, no spend ledger, failed calls re-paid on resume (§6).
10. **The existing job model cannot host repetitions** (daemon threads, lost on restart). Recommended: detached worker + job directory + lock (§6).

---

## 2. Current architecture inventory

### 2.1 Git state
Modified: `backend/app/services/panel_results_service.py`, `llm/b_rag/b_condition_b_rag.py`, `llm/c_graphrag/c_graphrag.py`, `llm/c_graphrag/official_params.py`, `llm/evaluation/main_cell_gate.py`, `llm/run_registry.py`, `llm/sample_ids/build_sample_ids.py`, `llm/sample_split.py`, two `*run_history.jsonl`. Untracked includes `llm/evaluation/judge_consistency.py`, `variant_eval.py`, `graph_variants*.py`, `filter_cell_*.py`, `c0_seed_from_b.py`, `six_cell_table.py`, `llm/sample_ids/confirm_ids_v1.json`, `listings/`, `lampiran/`, `panel_lampiran*.json`.
Recent commits: `b35b631` docs lampiran; `1286769` add log - report; `ea2cbcc` runbook C-Acc+Vote; `1c8372a` per-cell secondary-panel files; `3fb62b1` main C cells (Amendment 20).
Consequence: the code that produced current results (and `run_2`) is not pinned by a commit.

### 2.2 Backend (`backend/app/`)
`main.py:1-42`: 15 routers, CORS `http://localhost:5173`, only a `shutdown` hook. `config.py:20-37`: `.env` (parquet paths, Neo4j; values not read here).

| Router (prefix) | Endpoints | Paid / write? |
|---|---|---|
| master_data | questions, answers, tags, `stats/summary` | read (Neo4j/DuckDB) |
| graph | `/api/graph/partial`, `/node/...` | read |
| runs `/api/runs` | POST (starts generation), GET, cancel, stream | **paid** (thread, `runs.py:101`) |
| judge `/api/judge` | POST launch (single-judge faithfulness) | **paid** |
| judge_v1, judge_v2 `/api/judge-v1`, `-v2` | plan, **launch**, status, cancel, results/agreement/disagreements; v1 `human-export`, `human-kappa` | **paid** (thread, `judge_v2.py:46-52`) |
| context_relevance | plan, **launch**, status, cancel, results | **paid** |
| panel `/api/panel` | `/hallucination`, `/hallucination/{run_id}`, `/secondary`, `/evaluation?ids=` | read-only |
| history `/api/history` | list, detail, compare, **`DELETE /{id}`** | rewrites `run_history.jsonl` (`history_service.py:475-500`) |
| compare | `/api/compare/common-denominator` | read (may recompute in memory) |
| settings | GET/PUT, `archive`, `test-connection` | PUT persists settings |
| config | `/defaults`, `check-official-c-lock`, `release-faiss-cache` | read |
| process | steps, parameters, decisions, runs, logs, live; `POST /live/refresh` | read |
| registry | `GET /api/registry` (default `official` only) | read |
| report | `/api/report`, `export.md`, `items`, `item` | read |

Services: `engine_service.py` (2511 lines: A/B/C/D runs, judge launches, plans), `panel_results_service.py` (631), `history_service.py` (633), `common_denominator_service.py`, `run_registry.py` (in-memory + `backend/.runs/*.json`, 1000 files), judge lookup services, `graph_service.py`. Schemas: `models/schemas.py` (311 lines, includes D fields). Settings: `settings_service.py` (single `gpt-4o-mini` judge, `gpt-4o` secondary, l.45-53).

### 2.3 Frontend (`frontend/src/`)
- Routes (`App.tsx:33-69`): `/`, `/methodology`, `/process`, `/report`, `/docs/metrics`, `/questions|answers|tags`, `/experiment/all(/runs)`, `/experiment/factorial/runs`, `/experiment/:condition(/runs/:run_id(/q/:id))`, `/evaluation/judge`, `/evaluation/judge-v1(/results/:batchId)`, `/evaluation/secondary-panel`, `/history(/compare|/:id|/:id/q/:qid)`, `/settings`.
- Nav (`layouts/DashboardLayout.tsx:26-52`): "Run All (A + B + C + D)", "D — Dual-Level Retrieval (LightRAG-adapted)", "Faithfulness Judge (legacy)".
- API: `api/client.ts` (51), `api/hooks.ts` (1208, ~80 TanStack-style hooks). Types in `types/*.ts`. No state-store library seen (UNVERIFIED).
- Hard-coded labels/numbers: `lib/format.ts:13-41` (C-Acc suffix logic), `HomePage.tsx:10-15`, `RunConditionPage.tsx:12`, `RunAllResultsPage.tsx:10`, `MethodologyPage.tsx:96-116`, `content/evaluationMetrics.ts`. Percent formatting: `PanelEvaluationSection.tsx:16` (`(v*100).toFixed(1)` on a 3-decimal rounded input), `lib/commonDenominator.ts:96` (2 decimals). Colours: `lib/graphColors.ts` (content UNVERIFIED).

### 2.4 How runs and judge results are discovered
- Generation: `history_service.py` reads `llm/{a,b,c,d}_*/logs/run_history.jsonl`, derives `run_label` (l.130-172) and `derive_variant` (l.86-95, **only C-Acc / C-Acc+Vote**); hides dev runs (`default_visibility`), retrieval-only dirs (`_is_retrieval_only`, folders ending `_retrieval`).
- Registry: `results/run_registry.json`, status counts: archived 133, main 27, official 16, dev-stage2 15, post-hoc 7. `/api/registry` default shows `official` only; `main` is not in `DEFAULT_VIEW` (`llm/run_registry.py:34`).
- Judge results: `panel_results_service._hall_panel_files()` (l.30-35) globs `llm/evaluation/results/panel_official_*_judge-v2.3_panel.jsonl`, `results/posthoc_cv2_panel`, `results/ablation_cv2_panel`, `results/main_cells_panel`, and (uncommitted) `results/exploratory_panel` (folder does not exist). Not globbed: `results/variant_eval`, `results/graph_variants`, `results/judge_consistency`, `results/panel_devlarge_stage2*`, `results/overlap_*`, `results/alpha0_sanity*`.

### 2.5 How scripts are launched
| Mechanism | Evidence | Survives restart | Resume |
|---|---|---|---|
| Dashboard generation/judge/ctxrel | `threading.Thread(daemon=True)`; state `backend/.runs/<id>.json` | no (`services/run_registry.py:1-5`) | no |
| CLI generation | `llm/{a,b,c}_*` with `--n-sample 384 --seed 42 --sample-split test`, main cells need `--allow-main-cell`, filter cells `--allow-filter-cell` (`official_params.py`) | n/a | by output file |
| CLI panel judge | `llm/evaluation/judge_panel.py --out <jsonl>`; resume key `(item_id, judge_model, prompt_version)` (`judge_panel.py:69`); append-only | n/a | yes |
| Repetition | `caffeinate -i python3 -u llm/evaluation/judge_consistency.py --run 2 --max-cost-usd 3.5 >> results/judge_consistency/run_2.log` (tmux `judge2` also exists) | OS process | yes, own file only |

### 2.6 Why the backend was not started
No startup hook in `main.py`, but importing it pulls `llm.c_graphrag.c_graphrag`, `llm.d_lightrag.d_lightrag` (`routers/config.py:20-21`), the engine and `official_report`; several GETs recompute caches and open Neo4j. I could not rule out writes or model loads from a static read. All numbers were computed directly from files.

---

## 3. Gap table

P0 wrong numbers or labels, P1 missing feature, P2 cosmetic. Effort S/M/L.

| # | Item | Spec expects | Code now (evidence) | Backend change | Frontend change | Pri | Eff |
|---|---|---|---|---|---|---|---|
| G1 | HR formula | S8: H/(N−A−U) | H/(N−A): `panel_results_service.py:85-100,182-191`; UNRESOLVED counted as `INCOMPLETE` inside denominator | compute U; return `hr`, `fr`, `n_unresolved`, `unresolved_share` | show U | P0 | S |
| G2 | FR formula | (H+A)/(N−U) | (H+A)/N, key `hall_rate_incl_abstain` | rename to `failure_rate`, keep alias | label "Failure rate (b)" | P0 | S |
| G3 | Rounding | unrounded math, 1 decimal, half up (31.25→31.3) | `round(x,3)` server side (`:96-99,186-190`); JS `toFixed(1)` → 31.2 for C-Acc+Vote FR | return unrounded floats; shared half-up formatter; formatter used for tables, charts, exports | one `fmtPct` helper | P0 | S |
| G4 | Official set | A, B-Vec, B-Acc, C-Acc, C-Acc+Vote | `official_run_matrix.py:1-46,69-78`: R1/R3/R5/R9 (A, B-grounded, C α=0.5, D); `config.py:96` serves it; registry `official` = same | new `spec` + label registry (§5.3); do not rewrite `results/run_registry.json` | thesis pages use label `Resmi (Tesis)` | P0 | M |
| G5 | Old C α=0.5, D shown as results | not in spec | `panel_official_R5` (`C-c522f523c9`, HR 22.4/FR 37.0), `R9` (`D-e9c4125742`, HR 17.7/FR 37.2) returned by `/api/panel/hallucination` (glob l.31) | label-aware filtering | badge `Non-resmi` | P0 | M |
| G6 | Common set | S273 (4 configs) and S278 (B-Vec, C-Acc, C-Acc+Vote) | `common_denominator_report.py:35` `LABELS=(A,B,C-Acc,C-Acc+Vote)`; saved JSON `n_S`=278 dated 2026-11-05; abstain counts only B/C-Acc/C-Acc+Vote | add B-Acc, parametrise set; report both | columns, S selector | P0 | M |
| G7 | B-Acc recognition | B-Acc = K_B=10 rerank, w=1[accepted] | no hit for `rerank`/`B-Acc`/`bacc` in `backend/app`, `frontend/src`; run record has `config.rerank={mode:acc,pool:10,...}` | `derive_variant` for B from `config.rerank` | label/suffix | P0 | M |
| G8 | Condition D / LightRAG | absent | `DashboardLayout.tsx:40,44`, `HomePage.tsx:14`, `RunConditionPage.tsx:12`, `RunAllResultsPage.tsx:10`, `MethodologyPage.tsx:96-116`, `FactorialBatchPage.tsx:229,592`, `engine_service.py`, `config.py:20` | stop serving D defaults; keep data | move behind "Non-resmi" | P0 | M |
| G9 | Launchers for non-thesis cells | five configs, one run each | `/experiment/all`, `FactorialBatchPage.tsx` (691 lines), grounding toggle `RunConditionPage.tsx:67-78` | refuse paid launches for non-thesis cells | hide/legacy | P1 | M |
| G10 | α constants | α=0.25 | `official_params.json`: `alpha_primary 0.5`, `alpha_ablation 0.25`; records of C cells say 0.25 | serve spec values; flag legacy | `/process` | P0 | S |
| G11 | Judge config | 3 DeepInfra judges, T=0, 2000, JSON | Settings: single judge `gpt-4o-mini`, secondary `gpt-4o` (`settings_service.py:45-53`); judge-v1/v2 pages single-judge | read panel config | replace Settings judge block with read-only panel card | P0 | M |
| G12 | Prompt version/hash | S7: "report prompt version and hash (v2.1/v2.2 families)" | Actual: `judge-v2.3`, parser `pv2.3-1`, `blind-v3`, request params T=0.0/2000/json_object, `reasoning_effort: none` for DeepSeek; system-prompt hash `ebb57a47a973beba9ed4091ce491c5e53019e114987a5cbd960edeead5a4ce2f` (recomputed from `judge_prompt_v2_3.SYSTEM_PROMPT`). **Spec says v2.1/v2.2; data says v2.3 → conflict (§8.1)** | expose in `/api/panel` | show on detail | P0 | S |
| G13 | Label rules | S7 (UNSPECIFIED, median, 2-valid) | `judge_panel_aggregate.py:329-363` implements ≥2 ABSTAIN→ABSTAIN, else median, 2-valid rule, UNRESOLVED. UNSPECIFIED handling UNVERIFIED | reuse, never re-implement | – | P1 | S |
| G14 | Severity/UNRESOLVED/per-judge | descriptive | per-judge rates exist (`:200-215`); UNRESOLVED hidden inside `INCOMPLETE` | add | show | P1 | S |
| G15 | Faithfulness / citation support | micro-pooled over the three judges, null excluded | `panel_results_service.py:418-555`, `FaithfulnessBlock.tsx`; method UNVERIFIED in code, but values equal spec when I pool the same way (§4) | verify method equals pooled | – | P1 | S |
| G16 | Context/answer relevance | 1/0.5/0 | `CTX_SCORE` `:288`; per-config mapping for B-Acc UNVERIFIED | check | – | P1 | S |
| G17 | NF2 and latency | all and non-ABSTAIN; 15 s | `nf2_excl_abstain` `:600`; latency fields: spec "total" equals **`end_to_end_latency_sec`**, not `total_latency_sec` (7.55 vs 7.64 for A). Which field the UI uses: UNVERIFIED | use e2e | label | P1 | S |
| G18 | Statistical/agreement views | none | `official_report.py` imports `fleiss_kappa`/`krippendorff_alpha_nominal` (l.158,169); judge-v1 `/results/agreement`, `/human-kappa`; no Wilcoxon/Cliff/CI in UI | hide for thesis views | remove cards | P1 | M |
| G19 | AUTHOR_TRUST | "No AUTHOR_TRUST" in graph | **Live graph has 715,604 `AUTHOR_TRUST` edges** (total 32,100,676); code default `DEFAULT_USE_AUTHOR_TRUST=False` (`c_graphrag.py:301`); also in `process/registry.py`, `graph_service.py`, `graphColors.ts` | do not expose as an edge type for thesis views | legend | P1 | S |
| G20 | `net_score_filter` | disabled everywhere | function default is **True** (`c_graphrag.py:568,657,783,986,1242`); official records for C-Acc/C-Acc+Vote carry `config.v5.filter="none"`, sum `v5_n_filtered`=0, `v5_n_refilled`=0, history `net_score_filter:false`; when False the code "skips the filter and its refill" (`:1034,1152`). Only filter-on run: `3a1de71feb` (retrieval-only diagnostic) | – | show "filter: off" | P1 | S |
| G21 | Parameters page | K_B 10, K_scan 50, N_trav 50, N_anchor 3, N_exp 3, n_nb 3, w_exp 0.4, edge weights, nprobe 32, 3276 clusters | run records confirm `n_b_answers=10`, `answer_scan_max=50`, `n_anchor=3`, `n_semantic_expansion=3`, `semantic_expansion_trust_cap=0.4`, α=0.25, top_k=5, leakage `thread`. N_trav, n_nb, edge weights, IVFFlat/nprobe: UNVERIFIED. `results/frozen_parameters.json` is dated 2026-10-30 (pre-main cells) | read from label registry detail | `ParametersTab.tsx` | P1 | M |
| G22 | Generation params | temp, max tokens not sent | records: `request_params: {model, temperature: None}`, `response_model gpt-4o-mini-2024-07-18` | show | show | P2 | S |
| G23 | Leakage | thread; 384 q / 498 a excluded; 0 leaks | records: `leakage {mode:thread}`, sums 384/498 in all four retrieval configs. 0-leak check over 1,920 items: UNVERIFIED (needs answer-thread data) | – | show | P1 | S |
| G24 | Exploratory (S10) | Join, 2-hop no expansion, C-0, α=0 | no UI; files exist, unglobbed (§5) | add sources | section | P1 | M |
| G25 | Delete history | official read-only | `DELETE /api/history/{id}` | refuse for `Resmi (Tesis)` | hide | P1 | S |
| G26 | Dev-set naming | dev = positions 435-584 (150) | code: `devlarge_ids_v1.json` = 435..584 (fingerprint matches spec dev); a different 50-question `dev_ids_v1.json` (385..434) and `confirm_ids_v1.json` (585..968, 384 ids) also exist | name in spec file | show split | P2 | S |
| G27 | Home | five configs | cards for A, B, C, D | – | five-config summary | P0 | S |

---

## 4. Reference value check

"Recomputed" = from files in this repo at audit time. All percentages use half-up rounding to 1 decimal on unrounded values.

### 4.1 S3 sample
| Item | Spec | Repo | Result |
|---|---|---|---|
| seed / oversample pool / token limit / pool after filter | 42 / 1,536 / 2,048 / 1,471 | `test_ids_v1.json`: seed 42, 1536, 2048, `n_pool_after_token_filter` 1471 | match |
| Test positions | 1-384 | `positions "1..384"`, n=384 | match |
| Dev positions | 435-584 (150) | `devlarge_ids_v1.json` `"435..584"`, n=150 (file called *devlarge*) | match (naming, G26) |
| Test fingerprint | `0de7a205…e9ee1` | `sha256("\n".join(sorted ids))` = `0de7a205028539e2d604ccea8ca4415b3d5945285a65ab888e429002a4aee9e1` | **match** |
| Dev fingerprint | `4f021563…f4c` | `4f0215632defd2f91daf0d357998b7893f6e0c0b5b9ffe68e414ae52b2979f4c` (devlarge) | **match** |
| Test first by position / last | 38118194, 76224221, 20443560 / 52558999 | same | match |
| Dev first / last | 31400425, 70563825, 708584 / 37279424 | same | match |
| `ids_sha256` in the JSON files | – | differ from the spec fingerprint (e.g. test `49c61fe3…`: hash of positional order, not sorted) | NOT IN SPEC which one the dashboard should display; show spec definition |

### 4.2 S5 graph (read-only counts, Neo4j `graphrag`)
| Item | Spec | Live | Result |
|---|---|---|---|
| Question / Answer / Tag | 2,685,814 / 725,795 / 56,435 | same | match |
| HAS_ACCEPTED_ANSWER / HAS_ANSWER | 270,988 / 454,807 | same | match |
| TAGGED_WITH | 8,525,257 | same | match |
| IS_RELATED_TO (Linked / Duplicate) | 151,094 (145,021 / 6,073) | same (`link_type`) | match |
| TAG_COOCCUR / EMBED_SIM | 11,841,429 / 10,141,497 | same | match |
| Total edges | 31,385,072 | 32,100,676 including `AUTHOR_TRUST`; 31,385,072 **without** it | **mismatch**: spec says "No AUTHOR_TRUST", graph has 715,604 (G19). Official configs do not use it |
| Max_df 200, Jaccard ≥0.6, top_k 20; top_k 10, cosine ≥0.7 | as given | not checkable by counts | not checkable |
| Out-degree-0: 94.88% before / 23.10% after densification | as given | not computed (full scan, avoided) | not checked |
| Answer index IndexFlatIP 725,795; IVFFlat 3276/nprobe 32; MiniLM L2-normalised | as given | FAISS files not opened | not checked |

### 4.3 S9 primary results (panel; HR(a), FR(b))
| Config | H (full/partial) | A | HR | FR | HR on S273 | Result |
|---|---|---|---|---|---|---|
| A | 99 (87/12) | 0 | 25.8 | 25.8 | 22.0 | match |
| B-Vec | 76 (70/6) | 77 | 24.8 | 39.8 | 25.3 | match |
| B-Acc | 62 (49/13) | 64 | 19.4 | 32.8 | 20.9 | match |
| C-Acc | 60 (45/15) | 65 | 18.8 | 32.6 | 20.1 | match |
| C-Acc+Vote | 54 (47/7) | 66 | 17.0 | **31.3** (120/384=31.25) | 17.9 | match (dashboard shows 31.2, G3) |

|S273| = 273 match. S278 = 278 match: HR C-Acc+Vote 17.6, C-Acc 19.8 (−2.2), B-Acc 20.9 (C-Acc − B-Acc −1.1) all match. U = 0 for all five.

### 4.4 Differences (HR (a), points, unrounded subtraction)
| Comparison | all 384 (spec → got) | S273 (spec → got) |
|---|---|---|
| C-Acc − A | −7.0 → −7.0 | −1.8 → −1.8 |
| C-Acc+Vote − A | −8.8 → −8.8 | −4.0 → −4.0 |
| C-Acc − B-Vec | −5.9 → −5.9 | −5.1 → −5.1 |
| C-Acc+Vote − B-Vec | −7.8 → −7.8 | −7.3 → −7.3 |
| B-Acc − B-Vec | −5.4 → −5.4 | −4.4 → −4.4 |
| C-Acc − B-Acc | −0.6 → −0.6 | −0.7 → −0.7 |
| C-Acc+Vote − C-Acc | −1.8 → −1.8 | −2.2 → −2.2 |
Version (b): C-Acc − A +6.8, C-Acc+Vote − A +5.5; A − B-Vec +1.0: all match.

### 4.5 Per judge (HR(a) % ; full/partial/ABSTAIN % of 384; Llama | DeepSeek | Qwen)
All 15 rows × 3 judges match the spec (checked every cell, e.g. A: 6.0/36.2/37.2, 4.9/1.0/0.0, 33.6/2.6/0.0, 30.2/7.0/0.0; C-Acc+Vote: 3.6/29.4/32.7, 2.9/0.3/12.5, 21.4/1.8/21.1, 23.7/3.4/17.2). Match.

### 4.6 Secondary metrics, citations, latency, retrieval profile
| Metric | Result |
|---|---|
| Faithfulness panel and per judge (B-Vec 61.3 (62.1/49.6/74.2), B-Acc 59.5, C-Acc 57.8, C-Acc+Vote 57.2 (55.6/46.2/71.3)) | match (micro-pooled over claims) |
| Citation support (90.2, 91.7, 90.9, 89.6; per judge) | match |
| Context relevance items R/P/I of 1,920 and q≥1 RELEVANT (B-Vec 414/484/1022, 196 ... C-Acc+Vote 377/484/1059, 185) and means 0.342/0.336/0.317/0.322 | match |
| Answer relevance, all 384 (A 360/24/0 =0.969; B-Vec 183/144/57; B-Acc 172/165/47; C-Acc 166/167/51; C-Acc+Vote 165/170/49) and non-ABSTAIN (n 307/320/319/318; scores 0.798/0.764/0.760/0.756) | match |
| NF2 all / non-ABSTAIN (278, 281, 270, 289 / 257/307, 265/320, 259/319, 263/318); citations 587/634/560/610; false 4/3/4/4; precision 0.9932/0.9953/0.9929/0.9934 | match |
| Latency mean/median/max (e2e total; retrieval) | match within 0.01 s (B-Vec median 4.80 vs 4.81; C-Acc retrieval max 4.18 vs 4.19; most likely rounding of my 2-decimal output, not investigated) |
| Accepted share in final context 38.1 / 56.6 / 77.9 / 74.3 % | match |
| Identical context sets (B-Acc/B-Vec 108, B-Acc/C-Acc 115, B-Acc/C-Acc+Vote 100, C-Acc/B-Vec 30, C-Acc+Vote/B-Vec 20, C-Acc/C-Acc+Vote 240) | match |
| NF status (NF1-NF6) | consistent with the numbers above; NF5 "0 leaks in 1,920 items" UNVERIFIED (only the exclusion counts 384/498 were verified) |

### 4.7 S10 exploratory and development numbers
| Item | Spec | Repo | Result |
|---|---|---|---|
| Dev α=0.10: ABSTAIN 26, HR 29/124 (23.4%), FR 55/150 (36.7%) | as given | `results/panel_devlarge_stage2_panel.jsonl`, run `C-cdecdd8695`: exactly these | numbers match; **config differs from C-Acc definition** (filter ON, `accepted=1.0 else trustScore`) |
| Dev α=0.25: ABSTAIN 21, HR 22/129 (17.1%), FR 43/150 (28.7%) | as given | run `C-1aeed19bd3`: exactly these | same note |
| Join HR 21.7/FR 35.2, 85 newly generated; 2-hop no expansion HR 18.0/FR 32.3, 51 newly generated | as given | `results/variant_eval/` has 124 generated answers, panel label column `B-grounded` for all, no variant column. 85+51=136 ≠ 124 | **not checkable** (§8.1) |
| C-0 context identical to B-Vec 384/384 | as given | retrieval-only run `b36d6a2a50` in `llm/c_graphrag/results/c0_retrieval/`; overlap files in `results/overlap_b_vs_c0/` | not recomputed (UNVERIFIED) |
| α=0 check, α=0.25 context changes on 354 / 364, 764 / 735 items | as given | `results/alpha0_sanity.json`, `c_v5_devlarge_retrieval_alpha0` (dev) | not recomputed (UNVERIFIED) |

---

## 5. Run inventory, labels, configuration view, registry design

### 5.1 Inventory (every run and experiment found)
"n" = records in the file. "Partial" is stated where known. Hash = `config_hash`.

**Proposed `Resmi (Tesis)`** (all complete n=384, seed 42, test split):
| Config | Hash | Generation file | Judge result files | Date | Evidence |
|---|---|---|---|---|---|
| A | `24bf2a629b` | `llm/a_pure_llm/results/condition_a_..._v3_24bf2a629b.jsonl` | `llm/evaluation/results/panel_official_R1_judge-v2.3(_panel).jsonl` | 2026-10-26 | HR/FR/H/A match §4.3; registry `official` |
| B-Vec | `4313f6c578` | `llm/b_rag/results/..._grounded_v3_4313f6c578.jsonl` | `panel_official_R3_...` (+ `_failures`, 1 line) | 2026-10-26 | matches; registry `official` |
| B-Acc | `66824f10e9` | `llm/b_rag/results/..._grounded_rerank-acc_v3_66824f10e9.jsonl` | `results/main_cells_panel/panel_main_bacc(_panel).jsonl` (+`_failures`) | 2026-11-17 | matches; registry `main`; two panel runs logged (2026-11-17, 2026-11-18) |
| C-Acc | `7048606315` | `llm/c_graphrag/results/ablation_cv2_binarytrust_test/..._binarytrust_v3_7048606315.jsonl` | `results/ablation_cv2_panel/panel_ablation_cv2_binarytrust(_panel).jsonl` | 2026-11-04 | matches; registry `main`; **lives in an "ablation" folder** |
| C-Acc+Vote | `b71a886f71` | `llm/c_graphrag/results/main_cells/cacc_vote/..._votetrust_v3_b71a886f71.jsonl` | `results/main_cells_panel/panel_main_cacc_vote(_panel).jsonl` | 2026-11-04 | matches; registry `main` |
Secondary results: `results/official_secondary_panel/{ansrel,ctxrel}_panel_official*.jsonl` (A, B-Vec) and `results/main_cells_panel/{ansrel,ctxrel}_panel_main_*.jsonl`. Note the panel records' `run_id` strings (`A-a347205f13`, `B-2790758ad0`, `B-25939ec912`, `C-92b3dad87c`, `C-9447062fb0`) are not the config hashes and `config_hash` is `None` there; linking is by source-file name. All four generation files are tracked by the registry, but their producing commits are marked dirty (thesis not reviewed here).

**Proposed `Eksploratif (Tesis)`:**
| Experiment | Path | n | Status |
|---|---|---|---|
| Join (no graph) | `results/graph_variants/test/join.jsonl` (retrieval); generation+judge in `results/variant_eval/{generated,judge_records,judge_panel}.jsonl` | 384 / 124 | judge file labelled `B-grounded` for all 124, variant unknown → ambiguous |
| 2-hop without expansion | `results/graph_variants/test/c_noexp.jsonl` (name suggests; UNVERIFIED) | 384 | ambiguous |
| Other graph variants | `graph_variants/test/{alpha50,alpha75,anchors10,c_1hop,c_acc,nopool}.jsonl`, `graph_variants_report.md` | 384 each | not in spec S10 → ask |
| C-0 (all weights 1, retrieval only) | `llm/c_graphrag/results/c0_retrieval/..._uniformtrust_v3_b36d6a2a50.jsonl` | 384 | retrieval only |
| α=0 check | `results/alpha0_sanity.json`, `results/alpha0_sanity_work/`, dev: `results/c_v5_devlarge_retrieval_alpha0/` (`beace0ecd0`) | – | which is the test-set check: ask |
| Overlap analyses | `results/overlap_b_vs_bacc`, `overlap_b_vs_c0`, `overlap_confirm_*` | – | derived, no run |

**Proposed `Pengembangan (Tesis)`:**
| Run | Hash | Path | n | Note |
|---|---|---|---|---|
| dev α=0.10 | `1dad73ab32` | `results/c_v5_devlarge_gen_alpha01/` | 150 | judged in `results/panel_devlarge_stage2*.jsonl` (`C-cdecdd8695`); numbers match S10; config = filter ON + trustScore |
| dev α=0.25 | `a1c5494fee` | `results/c_v5_devlarge_gen_alpha025/` | 150 | same (`C-1aeed19bd3`) |
| dev retrieval α=0 | `beace0ecd0` | `results/c_v5_devlarge_retrieval_alpha0/` | 150 | retrieval only |
| ctx-relevance stage 1 | – | `results/devlarge_alpha_stage1/` | – | selection evidence |

**Proposed `Ulangan Judge`** (not in thesis): `results/judge_consistency/run_2/*.jsonl` (+`*_failures.jsonl`, `run_2.log`), `run_3` not created. `results/judge_consistency/smoke/run_2/` (limit test, proposed `Non-resmi`).

**Proposed `Non-resmi`** (pilot, superseded, ablation, archived), all visible in the list, none deleted:
- Old official design: `95d2f39d2c` C α=0.5 (`fw0-7-0-3 v4`, n=384, judged R5), `5ae879c9c0` D grounded (judged R9), D dev `23d3fdbe62`, `457ff3bae0`.
- Dev stage-2 C runs n=50: `1b74d6f265, f23e8ff8ad, f13dfe7ccb, 34d2a7c358, 77652a1cdf, 8a67681917` (+ `panel_stage2_candidates`, `panel_stage2_exploratory`).
- Post-hoc `dc94ff58f6` (C-v2 test, n=384, `results/c_v2_posthoc_test`, judged in `posthoc_cv2_panel`).
- `97dfa0498c` B rerank-acc-vote (n=384, registry `main`, **no judge result found**; not in spec).
- Diagnostics: `3a1de71feb` (C-Acc filter-on, retrieval only), `7048606315` retrieval-only copy (`ablation_cv2_binarytrust_retrieval`), `c5e02fc33e` confirm split (`confirm_retrieval`, 384, α 0.25).
- Alpha selection n=50 (`llm/c_graphrag/results/cacc_vote_alpha_select/{cacc,cacc_vote}`, 8 runs): `f8c41672c2, 18bc98d786, e0d66637fb, 1e48a26390, bffc16e13e, 3d66466fea, eca4922de8, 99e832fc3f`.
- Check folders: `anchors_check`, `expansion_check(_thread)`, `controls`, `logscore_check`, `reputation_check`, `stage2` (stage1_* files, n=50 each).
- Archived: 133 registry entries (status `archived`), plus `llm/*/results` older files and `results/_archive`, `results/archive`; screening files `screening_a14_*` (n=60).
- `.invocations.jsonl` sidecars (1 line each) and `*.manifest.json` are metadata, not runs.

### 5.2 Why runs are hidden today
| Run group | Hidden by | Evidence |
|---|---|---|
| B-Acc, C-Acc, C-Acc+Vote in default registry | status `main` not in `DEFAULT_VIEW` | `llm/run_registry.py:34,38` |
| `*_retrieval` folders | `_is_retrieval_only` | `history_service.py:99-104` |
| dev / devlarge | `default_visibility` | `history_service.py:111-136` |
| graph_variants, variant_eval, judge_consistency | no discovery path | not referenced in backend (grep) |
| `results/exploratory_panel` | folder absent | `panel_results_service.py:27` |
| archived 133 | `include_archive` off | `routers/registry.py` |

### 5.3 Proposed design

**Files (version-controlled, one source of truth).**
- `dashboard/spec/thesis_spec.json`: S1-S11 values the dashboard compares against (config table, S3 fingerprints and sizes, S5 counts, S9 reference tables with their `ref` ("Table V.2"), formulas, rounding rule `half_up_1dp`, requirement targets NF1-NF6, judge IDs/model strings, α, k, K_B…). The app never reads a thesis document. Each value carries `source: "spec S9"`. Needs your approval (§8).
- `dashboard/registry/run_labels.json`: array of `{run_id, config_hash, kind (generation | judge | retrieval | repetition), label, custom_labels[], files: {generation, judge[], panel[]}, sha256 per file, n, created, config (snapshot extracted from the file's own `config` block), thesis_ref ("Table V.2" / "Subbab …"), note, history: [{ts, user, action, from, to}]}`. Atomic write, append to a sibling `run_labels.history.jsonl`. Run files are never edited.
- Existing `results/run_registry.json` stays untouched (pipeline-owned; has the budget ledger).

**Rules enforced by the backend:**
- New or unknown runs default to `Non-resmi`. Nothing becomes official automatically.
- Exactly one `Resmi (Tesis)` run per configuration (A, B-Vec, B-Acc, C-Acc, C-Acc+Vote). Setting/removing needs a confirm dialog that shows old/new run, hash, n, HR, and whether the numbers equal the spec.
- Official runs: no delete (`DELETE /api/history/{id}` refused), no overwrite, no re-judge in place (launch endpoints refuse a run whose label is `Resmi (Tesis)`).
- Integrity warnings on load: official file missing, `n` ≠ 384, last write newer than the registered sha256 ("changed"), panel incomplete (U>0), recomputed HR/FR/ABSTAIN ≠ spec S9 (shown with both values), fingerprint ≠ spec.
- Mixing labels in a compare view requires a visible warning banner.

**Endpoints (new, `/api/labels`, `/api/runs-index`):** `GET /runs-index?label=&q=` (all runs, nothing hidden), `GET /runs-index/{id}` (detail), `GET /compare-config?ids=` (side-by-side), `PUT /labels/{id}` (set/remove, `confirm` token for `Resmi`), `GET /integrity`, `GET /spec`.

**UI.** Run list `/runs` with label filter chips (five proposed + custom), search, columns hash, config, n, date, complete/partial, badge. Detail `/runs/:id`: full configuration actually used (retrieval, α, weights, k, limits, models, prompt version and hash, seed, sample fingerprint, exclusion mode), spec differences highlighted, missing fields shown as **"not recorded"**, never defaults. `/runs/compare`: side-by-side configuration. Badge on list, detail, compare page, charts and exports. Thesis summary pages default to `Resmi (Tesis)` only.

**Configuration view: facts recorded per official run** (from the run files, not defaults): see `config` blocks. Example differences against the spec I can already highlight: B-Acc/B-Vec records lack `alpha` and `n_b_answers` (they have `config.rerank.pool`, B-Vec has none: show "not recorded"); C cells record `v5.filter="none"`; panel files have no `config_hash`; judge records carry `prompt_version`, `parse_version`, `blinding_version`, `messages_sha256`, `request_extra_body`; generation `request_params.temperature=None`.

---

## 6. Repetition findings and design

### 6.1 In use now
- Process: `python3 -u llm/evaluation/judge_consistency.py --run 2 --max-cost-usd 3.5` (under `caffeinate -i`), started 09:54, log `results/judge_consistency/run_2.log`; tmux session `judge2` also exists. Script untracked.
- Output: `results/judge_consistency/run_2/<cell>.jsonl` (usable), `<cell>_failures.jsonl` (append-only), `C-AccplusVote` for C-Acc+Vote. Schema = official judge record + `consistency_run`, `consistency_cell`, `official_run_label="run_1"`, `official_source_file`, `consistency_started_utc`, `messages_sha256`, `label`, `derived_label`, `parse_ok`, `call_failed`, `estimated_cost_usd`, `attempts[]`, `raw_response`, `usage_full`.

### 6.2 Progress (files only, ~11:20)
| Run | Cell | llama | deepseek | qwen3-235b | Status |
|---|---|---|---|---|---|
| 2 | A | 384 | 384 | **383** | 1 Qwen item missing (3 `parse_error` rows) |
| 2 | B-Vec | 384 | 384 | 384 | complete |
| 2 | B-Acc | 384 | 384 | 384 | complete |
| 2 | C-Acc | 163 | 162 | 162 | in progress (file grew during the audit) |
| 2 | C-Acc+Vote | 235 | 236 | 236 | partial (last write 06:15) |
| 3 | all | 0 | 0 | 0 | not started (folder absent) |
Failure rows: 3,280 (almost all `APIConnectionError`, 16 paid attempts); no torn lines. Cost so far ≈ $5.48 (sum of `estimated_cost_usd`).

### 6.3 "3x" means
Official run + 2: `judge_consistency.py:4-5` ("The official run is run 1; this script produces run_2 and run_3"), `--run` allows only 2 or 3, records carry `official_run_label: run_1`.

### 6.4 Identical to official?
For 4,666 usable run_2 records (A 1151, B-Vec 1152, B-Acc 1152, C-Acc 504, C-Acc+Vote 707): `messages_sha256` identical (0 mismatches, 0 missing official); `temperature`, `max_tokens`, `prompt_version` (judge-v2.3), `parse_version`, `request_response_format`, `request_extra_body`, `response_model`, `blinding_version` identical. System-prompt hash `ebb57a47…ce2f`. Models: Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2 (`reasoning_effort: none`), Qwen3-235B-A22B-Instruct-2507 (panel-v2). Per-judge label equals official in 86.9-88.7 % of records. No difference found. (Spec S7 mentions "v2.1/v2.2 families"; the records are v2.3, §8.1.)

### 6.5 Could old or official outputs be reused or overwritten?
- Official overwrite: no. `--out-root` must contain `judge_consistency` (`:121-124`); official files are only read; their mtimes ≤ 2026-11-18.
- Silent reuse of official outputs: no, resume reads only the run's own file and requires `consistency_run == run` (`:149`). The panel `cache_key` itself has no run component, so protection depends on the per-run file and that filter.
- Failures are never cached, so every restart re-calls and re-pays them.
- `BudgetGuard` is per invocation; no ledger write, so `deepinfra_remaining` on the dashboard is overstated; cumulative ≈ $5.48 vs a "3.5" cap.
- No aggregation script for `run_N`; use `judge_panel_aggregate.aggregate_labels`.

### 6.6 Design
**Process model.** In-process thread: no. tmux: survives but cannot be tracked. **Recommended: detached worker** (`subprocess.Popen(start_new_session=True)`), per-job directory `results/judge_consistency/jobs/<job_id>/{job.json, plan.json, worker.log}`, liveness by pid + command-line match, state truth = the output files.
**Adopt.** `POST /api/repetition/adopt` registers the running process/files (read-only, no call, no control) as `adopted`. Stop/resume allowed only after that process exits or for jobs started by the dashboard.
**Lock.** `results/judge_consistency/.lock` (`O_EXCL`, pid + job id) per run; start refused if lock live or any `judge_consistency.py --run N` process exists (this detects the current one). Concurrent runs refused by default.
**Endpoints** (`/api/repetition`): `GET /overview`, `GET /runs/{n}`, `POST /plan` (calls the script's `--dry-run`: parity, call count, projected and worst-case cost; no API call), `POST /start` (needs `plan_id` + typed confirmation of the cost; **paid**), `POST /stop/{job}`, `POST /resume/{job}` (**paid**, new plan + confirmation), `GET /jobs/{job}/log`, `POST /adopt`, `GET /results`, `GET /results/questions`.
**`job.json`:** `{job_id, run, cells, status, pid, argv, started_at, ended_at, max_cost_usd, projected_cost_usd, confirmed_at, confirmed_text, script_git_sha, script_sha256, adopted, parity}`.
**Pages:** `/evaluation/repetition` (monitor grid cell × judge: done/failed/remaining, cost, last write; Plan → Confirm → Start/Stop/Resume; log tail), `/evaluation/repetition/results` (HR(a) and FR(b) per configuration per repetition, panel and each judge, mean and min-max, ranking per run and "ranking unchanged" flag, U shown, half-up formatting, partial runs greyed, labelled **PARTIAL**, excluded by default), `/evaluation/repetition/questions` (per-question labels run 1/2/3, only changed, drill-down to the three judges' verdicts and claims).
**Partial rule:** any (item, judge) without a usable record, or any UNRESOLVED panel label.
**Labelling:** all repetition files appear in the run list as `Ulangan Judge`; run 1 is a link to the official `Resmi (Tesis)` result.

---

## 7. Phased implementation plan

**Phase 0 (no code):** answer §8; approve `thesis_spec.json`.
**Phase 1: correct numbers (P0, read-only).**
Files: `backend/app/services/panel_results_service.py`, `common_denominator_report.py` + `common_denominator_service.py`, `history_service.py`, new `backend/app/spec.py` (loads the spec file), `frontend/src/lib/format.ts` (`fmtPctHalfUp`), `PanelEvaluationSection.tsx`, `CommonDenominatorSection.tsx`.
Tests: HR/FR with U>0 fixtures; half-up (31.25→31.3); recompute every §4 value from the real files (skip if absent); S273 and S278 sizes; B-Acc label.
**Phase 2: spec file and integrity check.** `dashboard/spec/thesis_spec.json`, `GET /api/spec`, `GET /api/integrity` (fingerprints, expected vs recomputed, differences highlighted). Tests: spec-vs-files regression, "not recorded" for missing fields.
**Phase 3: label registry and run index.** `dashboard/registry/run_labels.json` seeded from §5.1 (all `Non-resmi` except the five and the listed exploratory/dev/repetition proposals, after your approval), `/api/labels*`, run list, detail, compare, badges, filters, official read-only enforcement (`history DELETE`, launchers). Tests: exactly-one-official, confirm token, default `Non-resmi`, hash-change warning, mixed-label warning, no run file modified.
**Phase 4: clean-up of stale UI.** D, Run-All, factorial, grounding toggle, α=0.5 defaults, single-judge Settings, agreement/kappa views (`DashboardLayout.tsx`, `HomePage.tsx`, `MethodologyPage.tsx`, `FactorialBatchPage.tsx`, `SettingsPage.tsx`, `config.py`, `official_run_matrix.py`). Tests: no `LightRAG`/`Condition D` string in thesis pages; launchers return 4xx for non-thesis cells.
**Phase 5: exploratory + dev sources.** Add `variant_eval`, `graph_variants`, `c0_retrieval`, `devlarge` panel files to discovery after §8 answers. Tests: S10 values (where checkable).
**Phase 6: repetition, read-only.** `/api/repetition/overview|runs|results|questions`, three pages, adopt. Tests: fixtures from `smoke/run_2`, torn-line tolerance, partial exclusion, ranking stability.
**Phase 7: repetition control (paid).** plan/start/stop/resume/lock/worker. Needs your explicit "go". First live test only `--dry-run`/`--limit`.

---

## 8. Risks, conflicts, questions

### 8.1 Thesis-spec vs repo conflicts (both reported, neither changed)
1. **AUTHOR_TRUST:** spec "no AUTHOR_TRUST"; graph has 715,604 such edges (total 32,100,676). Official configs do not use them (`use_author_trust false`, record `config` has no such key).
2. **Prompt version:** spec says v2.1/v2.2 families; official judge records say `judge-v2.3`, `pv2.3-1`, `blind-v3` (hash above).
3. **Dev runs called C-Acc:** the devlarge runs matching S10 used `accepted=1.0 else trustScore` + filter on. C-Acc (S2/S4) is binary and filter off.
4. **Rounding:** C-Acc+Vote FR 31.3 (spec) vs 31.2 (dashboard).
5. **Official/registry:** spec's five configs vs registry `official` = A, B-grounded, C α=0.5, D.
6. **`net_score_filter`:** function default True; official records say off and filtered=0 (spec warning confirmed to be satisfied for the five runs).
7. **Join/2-hop numbers** (85/51 new generations) vs `variant_eval` (124 answers, one label).
8. **Fingerprint definition:** spec uses sorted-ID SHA-256; the id-list files store a positional-order hash under `ids_sha256`.
9. **Panel `config_hash` empty;** `run_id` strings differ from hashes.

### 8.2 Questions (NOT IN SPEC)
1. Which run is "Join" and which is "2-hop without expansion" (`graph_variants/test/*`, `variant_eval/*`)? Which file holds their judge results?
2. Where are the C-0 and α=0-check results meant to live, and should `graph_variants` extras (alpha50, alpha75, anchors10, c_1hop, nopool) be `Eksploratif (Tesis)` or `Non-resmi`?
3. Dev runs: label `1dad73ab32` / `a1c5494fee` as `Pengembangan (Tesis)` despite the config difference (item 3 above)?
4. B-Acc+Vote `97dfa0498c`: `Non-resmi`? (generation only, no judge result.)
5. Which prompt version should the dashboard show as official, v2.3 (data) or v2.1/v2.2 (spec)? Please give the intended hash if different.
6. Spec file location and format: `dashboard/spec/thesis_spec.json` OK? Should it also carry the S1 requirement texts (RQ/H/NF)?
7. Label registry path and who commits it (the backend writes the file; you commit)?
8. Spec has no run IDs: confirm the five candidate hashes are the official runs (all five verified against S9 here).
9. Should the dashboard show S273 as default and S278 as an alternative, and how should "A scored on S" be labelled?
10. Repetition: monitor only (Phase 6) or also control (Phase 7)? Total budget for run 2 + run 3 (run 2 is already ≈ $5.48 against a per-invocation cap of 3.5)? Add the spend to the ledger, and by whom?
11. Which latency field defines "total" (spec matches `end_to_end_latency_sec`)?
12. Custom labels: free text, or a managed list?

### 8.3 Risks
- Old and exploratory runs appear next to the five official ones today, with no label (G4-G5).
- Paid launchers remain for non-thesis cells.
- Dashboard jobs are lost on restart; `DELETE /api/history` rewrites history files.
- Repetition code is untracked; failed calls are re-paid; no cumulative budget guard.
- Several parameters (N_trav, n_nb, edge weights, FAISS settings, 0-leak check, out-degree stats) are UNVERIFIED.

*Stopped after writing the report. No implementation started.*
