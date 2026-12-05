# Chapter V export: REPORT

Everything here is computed from stored files by `results/ch5/build_ch5.py` (no generation, no judging, no API call).
Re-run: `python3 results/ch5/build_ch5.py`. Outputs: `*.csv`, `summary.json` (all numbers + provenance), `latex_rows.tex`
(paste-ready rows, Indonesian decimal comma), `cases_success.json`, `cases_failure_C.csv`.
Panel label, 3-category mapping, severity, claim statistics, kappa/alpha and the paired 2x2 are imported from the repo
(`official_report.py`, `judge_panel_aggregate.py`, `judge_binary.py`). Rates are recomputed from counts to avoid the
double rounding in `official_report._ratio`; without it D would read 17,8% instead of the 17,7% in the R9 commit.

## Blockers you need to know first

1. **The single-judge relevance runs (context relevance, context sufficiency, answer relevance) were never executed.**
   `results/official_secondary/` does not exist, there is no `ctxrel_official.jsonl` / `ansrel_official.jsonl`, and the
   registry has no such judge run. Only commit `cf59e43`/`d9790b5` (safeguards for `secondary_metrics.py --run`) exists.
   So **not computable**: 1d (answer relevance + ABSTAIN cross-tab), 1g (relevance distribution, mean score, %>=1 RELEVANT,
   sufficiency), 3b "context sufficiency" column, 3c sufficiency half. The tables `hasil-answer-relevance`,
   `hasil-context-relevance` and the sufficiency column of `hasil-kecukupan-konteks` are emitted as `--`.
   The planned command is in `secondary_metrics.py` (plan/dry-run default; cap suggested `--max-cost-usd 1.2528`). I did not run it.
2. **Per-question zero-out-degree is not stored anywhere.** The 23,10% is a corpus-wide statistic (620.542 of 2.685.814 Questions,
   `IMPLEMENTATION_STATUS.md:228`). 3b's "anchor had zero out-edges" column and 3c are therefore not computable from stored data
   (would need a read-only Neo4j query on the anchors; "anchor" is also ambiguous because C has 3 anchors per question).
   A labelled proxy is in `summary.json` (`part3c`): every C question has exactly 5 context items (0 empty, 0 short), so there is
   no empty/short-context cell to correlate with; 76/384 have no hop-2 item.
3. **Machine/index/network are not in the manifests.** Manifests hold python/package versions, git state and an index fingerprint
   (sizes + partial sha256). The only record of the measurement environment is prose: `IMPLEMENTATION_STATUS.md:263`
   (Apple M2, 8 GB RAM, local Neo4j, question embeddings on external SSD T7 Shield, FAISS index loaded once into RAM). Network is not recorded.

## PART 0

**0.1 Official runs** (registry status `official`; all generated 2026-10-26, gpt-4o-mini-2024-07-18, n = 384, 0 failed, 0 empty answers, all `finish_reason=stop`)

| Cond | Registry run id | Generated (UTC) | Config hash | Alpha |
|---|---|---|---|---|
| A | `condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b` | 08:16 to 09:07 | 24bf2a629b | n/a |
| B | `condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578` | 09:08 to 09:50 | 4313f6c578 | n/a |
| C | `condition_c_openai_gpt-4o-mini_n384_seed42_fw0-7-0-3_v4-alpha0-5_v3_95d2f39d2c` | 09:50 to 10:45 | 95d2f39d2c | 0.5 |
| D | `condition_d_openai_gpt-4o-mini_n384_seed42_grounded_v3_5ae879c9c0` | 10:46 to 11:31 | 5ae879c9c0 | n/a |

Output files and manifests: `llm/{a_pure_llm,b_rag,c_graphrag,d_lightrag}/results/`. Checks (all pass, see `summary.json: part0_generation_runs`):
- sample hash: all four manifests give `file_ids_sha256 == checked_ids_sha256 == 49c61fe3...a1461` = `ids_sha256` of `llm/sample_ids/test_ids_v1.json`; the 384 question ids of each output equal the frozen set.
- frozen-parameter table hash: `fcbee86cbb25` in every manifest invocation == `results/frozen_parameters.json` `table_hash`.
  **Inconsistency to fix in docs:** `IMPLEMENTATION_STATUS.md:15` still says `3e29586bf910` (stale); `docs/FROZEN_PARAMETERS.md:3`, the JSON, the manifests and `IMPLEMENTATION_STATUS.md:248` say `fcbee86cbb25`.
- alpha = 0.5 for C (manifest `config.alpha`). Generator gpt-4o-mini; `request_params.temperature = null` and `max_tokens` not sent on 384/384 records of each run (API defaults).
- Caveat for reproducibility wording: manifests of B, C, D show `git.dirty = true` (untracked outputs and `run_history.jsonl` only; code unchanged, as noted in `IMPLEMENTATION_STATUS.md:266`); A's invocation shows a clean tree. The invocation commit is `e1dd047` (tag `official-run-start2`).

**0.2 Judging.** Panel (Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2, Qwen3-235B-A22B-Instruct-2507, judge-v2.3, panel-v2): complete on all four runs, 384/384 questions with 3/3 valid judges, 0 incomplete (2-of-3), 0 UNRESOLVED, 0 duplicate records. Cells R1 (A), R3 (B), R5 (C), R9 (D), judged 2026-10-26 to 2026-10-27. The panel labels I recompute equal the stored `_panel.jsonl` labels (0 mismatches).
**Single-judge relevance runs: NOT run** (see blocker 1).

**0.3 Failures.** Generation: none (manifest `failed = 0`, 384/384 each). Judging: one transient failure in the whole panel: R3 (B), question **1345677**, judge `qwen3-235b`, `parse_error` after 3 attempts (`panel_official_R3_judge-v2.3_failures.jsonl`); it was re-judged and a valid record exists in the main file (resolved), so no panel is incomplete. The pipeline writes call failures/parse errors to `*_failures.jsonl`, re-runs them on resume, and an item is never dropped (`judge_panel_aggregate.py` docstring: 2 valid judges give a conditional label, else UNRESOLVED).

**0.4 Leakage.** ID-level per-question check from stored records (question id and accepted-answer id against every context item's ids and every path node): **B 0, C 0, D 0 violations** (1920/1920/1884 items checked). Scope limit: the other (non-accepted) answers of the eval thread are not stored in the records, so they are covered only by the retrieval-time `thread` filter (manifest `leakage.mode = thread`); I did not re-verify them.

## PART 1 headline numbers (full tables in the CSVs and `latex_rows.tex`)

| | A | B | C | D |
|---|---|---|---|---|
| cosine mean / median / SD | 0,614 / 0,634 / 0,139 | 0,602 / 0,622 / 0,142 | 0,600 / 0,622 / 0,145 | 0,601 / 0,615 / 0,143 |
| halluc. / not / ABSTAIN / unjudgeable | 99 / 285 / 0 / 0 | 76 / 231 / 77 / 0 | 70 / 242 / 72 / 0 | 52 / 241 / 91 / 0 |
| primary rate (ABSTAIN excluded) | 25,8% | 24,8% | 22,4% | 17,7% |
| complementary (ABSTAIN failed, n=384) | 25,8% | 39,8% | 37,0% | 37,2% |
| severity full / partial | 87 / 12 | 70 / 6 | 66 / 4 | 43 / 9 |
| unverifiable-claim share | 51,5% | 38,7% | 38,3% | 40,1% |
| faithfulness micro / macro | n/a | 61,3 / 61,8% | 55,1 / 56,0% | 53,6 / 53,8% |
| citation support micro / macro | n/a | 90,2 / 86,9% | 89,1 / 87,4% | 89,3 / 87,8% |
| NF2 (n=384) | n/a | 72,4% | 68,2% | 67,2% |
| NF2 among non-ABSTAIN answers | n/a | 83,7% | 80,1% | 80,2% |
| answers with fabricated cited id | 0 `[SO...]` patterns | 4 | 4 (+2 invalid-only) | 1 |
| empty context / <5 items / mean items | n/a | 0 / 0 / 5,00 | 0 / 0 / 5,00 | 0 / 26 / 4,91 |
| retrieval mean / median / p95 (s) | n/a | 1,53 / 0,34 / 2,17 | 2,82 / 2,60 / 4,73 | 1,05 / 0,95 / 1,85 |
| end-to-end mean / median / p95 (s) | 7,55 / 7,26 / 10,96 | 5,97 / 4,80 / 9,39 | 8,09 / 7,78 / **13,70** | 6,50 / 6,23 / 11,13 |

Definitions I chose (state them in the text):
- Cosine: sample SD (n-1); A share > 0,5 = **81,8%** (314/384), i.e. below Da Silva's ~85%. Cosine is computed for every answer including ABSTAIN; `cosine.csv` also gives the means excluding panel-ABSTAIN (0,614 / 0,611 / 0,612 / 0,610).
- Hallucination: panel label from `aggregate_labels` (not a literal 2-of-3 vote; equal for the binary outcome, see Part 4.2). Unverifiable share = UNVERIFIABLE claims / all claims of attempted answers, pooled over the three judges' own claim lists (per-judge shares in `summary.json`).
- Faithfulness and citation support: **micro** = claim-level, pooled over the three judges; **macro** = answer-level, mean of the three judges' macro values. Both are in `grounding.csv`; per judge in `grounding_per_judge.csv`. ABSTAIN answers are out of both (no claims).
- Context-empty: none exist in B/C/D, so the question "excluded or separate" does not arise (count reported = 0).
- p95: nearest-rank, same as `official_report._pcts` (matches the NF3 13,70 s in `IMPLEMENTATION_STATUS.md`); linear-interpolation p95 is also in `latency.csv`. `end_to_end_latency_sec` is the NF3 field; `total_latency_sec` is also reported. B's retrieval mean (1,53) is far above its median (0,34): a few slow retrievals, worth one sentence.

**Judge reliability (1c), what stands out.** Per-judge primary rates differ a lot: Llama 3,5 to 6,0%, DeepSeek 29,8 to 38,6%, Qwen 31,2 to 37,2%. The panel label is effectively decided by DeepSeek and Qwen. Fleiss kappa (3 categories): A 0,215, B 0,498, C 0,493, D 0,511, overall 0,461; all three judges give the same 3-category label on 54,2 / 57,6 / 58,3 / 59,9% (overall 57,5%). A's low kappa is a result you should discuss.

## PART 2 paired hallucination (C minus comparator; ABSTAIN rule in `paired_hallucination.csv`)

| | n pairs | only C | only other | both | neither | diff (pp) | exact McNemar p |
|---|---|---|---|---|---|---|---|
| C vs A, primary | 312 | 40 | 46 | 30 | 196 | -1,9 | 0,590 |
| C vs B, primary | 283 | 35 | 40 | 29 | 179 | -1,8 | 0,644 |
| C vs D, primary | 276 | 41 | 29 | 21 | 185 | **+4,3** | 0,188 |
| C vs A, ABSTAIN failed | 384 | 89 | 46 | 53 | 196 | +11,2 | <0,001 |
| C vs B, ABSTAIN failed | 384 | 52 | 63 | 90 | 179 | -2,9 | 0,351 |
| C vs D, ABSTAIN failed | 384 | 56 | 57 | 86 | 185 | -0,3 | 1,000 |

Read plainly: on the primary metric C is lower than A and B by under 2 pp (not significant) and **higher than D** by 4,3 pp (not significant). The NF1 success criterion ("Hallucination rate Kondisi C lebih rendah dari Kondisi lainnya") is therefore **not met against D**, and only nominally met against A and B. McNemar p-values are my addition (supplementary, not in your spec; drop if unwanted).

## PART 3

- 3a: rule fixed before looking: C = not hallucinated, (A or B) hallucinated, C context has >= 1 `hop == 2` item (the stored two-hop items; "semantic" expansion items are not counted as two-hop); lowest question ids. **63 eligible**; chosen **2279646, 2617170, 4167718** (A hallucinated in all three; B also ABSTAIN in the last two). Full provenance, cited labels with validation, and A/B/D answers in `cases_success.json`.
- 3b: C has **70** hallucinated answers, which is above 30, so `random.Random(42).sample(sorted_ids, 30)` is flagged in column `selected_for_qualitative` of `cases_failure_C.csv` (all 70 rows are listed). Columns include panel severity label, context item count, hop-1/hop-2/semantic counts, A/B/D labels, and an empty `cause_manual` column. Context-sufficiency and zero-out-edge columns are filled with `NOT_AVAILABLE` / `NOT_STORED` (blockers 1 and 2).
- 3c: not computable as asked (blocker 2). Proxy only, see above.

## PART 4 definitions (file:line)

1. **Cosine for ABSTAIN / "no relevant sources" answers.** Included, no special case. `compute_similarity` (`llm/a_pure_llm/a_baseline_replication.py:329`) embeds the full answer text and the accepted answer body (`all-MiniLM-L6-v2`) and is called unconditionally for every answer: `a_baseline_replication.py:388`, `b_condition_b_rag.py:649`, `c_graphrag.py:1326`, `d_lightrag.py:1001`. The only exclusion path is a failed API call (`c_graphrag.py:~1315`, the item is skipped, and there were 0).
2. **Panel label and severity.** `llm/evaluation/judge_panel_aggregate.py:59-62` (`_aggregate_three`): if >= 2 of the 3 judges say ABSTAIN the panel is ABSTAIN; otherwise the panel label is the **median of the ordinal scores** (ABSTAIN=0, FAKTUAL=0, SEBAGIAN=1, PENUH=2, `SCORE` at line ~50). A single ABSTAIN dissenter is scored 0 (= FAKTUAL-equivalent) and so can only pull the median down. Hallucinated = SEBAGIAN or PENUH, which equals a 2-of-3 vote on hallucinated yes/no among non-ABSTAIN-majority items. Two valid judges: `_aggregate_two` at `:65` (ABSTAIN status or binary disagreement gives UNRESOLVED; severity = the lower of the two). Mapping to ABSTAIN / NOT / HAL: `panel_category`, `:116`. Per-judge severity: `judge_binary.py:56-69` (`severity_of`: any CORE error is PENUH, all MINOR is SEBAGIAN).
3. **Zero extracted claims.** Faithfulness: `judge_prompt_v2_3.py:133-139` returns `None` if the answer is not attempted, there is no context, or no claim has a non-null `supported_by_context`. Citation support: `judge_prompt_v2_2.py:277-284` returns `None` if no claim carries a citation. Aggregation: `official_report.py:112` skips unusable and non-attempted (ABSTAIN) records; `:127` and `:129` (`if fn:` / `if cn:`) drop an answer with no rated/cited claim from the macro mean, and it adds nothing to the micro numerator or denominator. Such answers are left out, never counted as 0 or 1.
4. **Valid citation rate and empty context.** Denominator is every answer with a non-null `has_valid_citation`, ABSTAIN answers and empty-context answers included: `official_report.py:401` (list) and `:439` (ratio). The flag comes from `llm/citations.py:59-60` (`extract_citations`: valid = a cited digit id that is in the retrieved context), set at `c_graphrag.py:1320` (B: `b_condition_b_rag.py:652`, D: `d_lightrag.py:995`). In the official runs no context is empty, so including or excluding them changes nothing; the non-ABSTAIN variant is in the table above.
5. **NF1 / NF2 verbatim** (`thesis_v3/tables/bab3_kebutuhan_nonfungsional.tex`, the copy in `/Users/dartikaanie/SMART SYSTEM/THESIS_2/thesis_v3`):
   - NF1 (Akurasi), Deskripsi: "Jawaban lebih faktual dari kondisi \emph{baseline}"; Kriteria Sukses: "\emph{Hallucination rate} Kondisi C lebih rendah dari Kondisi lainnya".
   - NF2 (Keterlacakan), Deskripsi: "Setiap jawaban memiliki referensi yang valid ke \emph{thread} Stack Overflow"; Kriteria Sukses: "Jawaban Kondisi C memuat $\geq 1$ kutipan yang labelnya terdapat dalam konteks".
   - Neither states a numeric threshold; NF2 as written has no required percentage and is stated for C only, and NF1 does not say which hallucination version (primary or complementary). NF3 for reference: "$\leq 15$ detik per kueri (persentil ke-95, ujung ke ujung) pada Kondisi C dalam konfigurasi pengujian standar" (met: 13,70 s).

## PART 5 LaTeX label audit (`dartikaanie/Thesis_sord`, local clone `/Users/dartikaanie/SMART SYSTEM/THESIS_2/thesis_v3`; Bab IV has uncommitted edits on top of HEAD `9265210`)

| Label | Defined now? | History | Current reference |
|---|---|---|---|
| `subsec:implementasi-latensi` | **No, and never defined in any commit** | `git log --all -S` finds it only as a `\ref` (since `738e85b`, 2026-10-26) | Bab IV l.845 (NF3 row of the fulfilment table) |
| `subsec:implementasi-matriks-run` | **No** | `\label` added in `d558cc6` (2026-10-19, Bab IV), removed in `738e85b` (2026-10-26, "secara garis besar bab 4 selesai", which rewrote Bab IV) | Bab IV l.847 (NF4 row) |
| `sec:implementasi-evaluasi` | **No** | `\label` added in `d20168e` (2026-10-14), removed in `738e85b` | **No `\ref` left in the current Bab IV** (the F6 row that used it was reworded); it was still referenced at `738e85b` l.827 |

So two labels are undefined and still referenced (`implementasi-latensi`, `implementasi-matriks-run`, both in the Bab IV non-functional table, lines 845 and 847); `sec:implementasi-evaluasi` is undefined but no longer referenced in the text I have. For `implementasi-matriks-run`, the matrix content now lives in Bab III as `subsubsec:matriks-run` / `tab:table-matriks-run` (`Bab III - Analisis dan Desain.tex:459,465`); repoint to that, or restore a subsection in Bab IV. For latency there is no matching heading in Bab IV at all; either add one or point NF3 to Bab V `sec:hasil-latensi`. Not edited: I changed nothing in the thesis repo.
