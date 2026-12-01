# Summary: vector vs graph x trust comparison (B, B-Acc, C-0, C-Acc, C-Acc+Vote)

Written 2026-11-18 as input for the thesis text. All numbers come from files in this repository (listed at the end). Nothing here is committed.

## 1. What was asked and why

Condition C (GraphRAG) beat B (vector RAG) on hallucination. The open question was **where the gain comes from**: from the graph
(traversal and expansion), or only from the trust signal (preferring accepted / highly voted answers)? To separate the two, trust
was added to B without any graph, and C was run with no trust at all. This gives a 2 x 3 grid plus the reference A.

|            | no trust | Acc (accepted 1/0) | Acc+Vote |
|---|---|---|---|
| **vector** (no graph) | B | **B-Acc** (new) | B-Acc+Vote (new, generated, not judged) |
| **graph**  | **C-0** (new) | C-Acc | C-Acc+Vote |

A (no retrieval, the model alone) is a separate reference row.

## 2. Fixed across all cells (fairness controls)

Same 384 test questions (seed 42, sample split `test`), same KG answer corpus, 400-token chunk limit, top-k = 5, same LLM
(gpt-4o-mini, generation temperature NOT set: the run records show `temperature: None`, i.e. the API default; the judges run at temperature 0), grounded prompt v3, leakage mode `thread` (the question's own thread is excluded), same
judge setup (panel-v2, judge-v2.3, three judges: llama, deepseek, qwen3-235b; the panel label is the 2-of-3 majority), same
secondary-metric prompts (answer relevance `ansrel-v1`, context relevance `ctxrel-v2`).

## 3. How B and C differ (detail for the report)

| Aspect | B (vector RAG) | C (GraphRAG, v5) |
|---|---|---|
| Retrieval | FAISS cosine search over answer chunks (MiniLM, 400 tokens); top-5 of the search | Starts from B's search: anchors from B's answer search, B's top-10 answers as the candidate pool, then adds graph candidates, then re-ranks and keeps top-5 |
| Graph use | None. B never touches Neo4j at run time (enforced by a test) | 1-hop and 2-hop traversal over question-question and question-answer edges; semantic expansion (3 extra answers) |
| Ranking score | cosine similarity only | `(1 - alpha) * sim_norm + alpha * w`, alpha = 0.25; `sim_norm` = min-max of similarity over the pool; ties by answer id |
| Trust `w` | none | C-Acc: accepted = 1, else 0. C-Acc+Vote: `0.7 * accepted + 0.3 * norm_log(score; P99 = 46)`. C-0: constant 1 |
| Candidate weights | n/a | Graph candidates carry edge weights; expansion-only candidates are capped at 0.4; B-pool items keep their own weight |
| Neo4j | not used | required at run time |
| Cost / latency | cheapest | extra graph queries per question |

Prompt, generation settings and judging are the same for both (prompt parity v3 is tested), so differences come from the retrieved context only.

## 4. What was built (small, no refactor)

- `llm/c_graphrag/c_graphrag.py`: flag `--uniform-trust` (C-0, every answer weight = 1). Same pattern as `--vote-trust`.
- `llm/b_rag/b_condition_b_rag.py`: flag `--rerank {acc,acc_vote}` (B-Acc, B-Acc+Vote). B's top-10 search results are re-ranked with the **same formula and the same weight query** as C-Acc / C-Acc+Vote (weights fetched with C's own Cypher), and the top-5 are kept. The flag is off by default; all existing config hashes are unchanged.
- Gates and registry extended so the new runs are registered as `main` and judged through the same panels (`llm/run_registry.py`, `official_params.py`, `main_cell_gate.py`).
- New analysis scripts: `overlap_b_vs_c.py`, `b_rerank_overlap.py`, `six_cell_table.py` (paired bootstrap), `c0_seed_from_b.py` (not needed in the end).
- 15 offline tests in `llm/c_graphrag/tests/test_c0_bacc.py`.
- Assumptions are recorded in `docs/c_0_b_acc_setup.md`.

## 5. Findings

### 5.1 C-0 is identical to B

With uniform trust the trust term is a constant on B's pool items, while graph and expansion candidates have weights below 1, so none of
them enters the top-5. Result on all 384 questions: Jaccard@5 = 1.0, 0 % new items, identical ordered context. Therefore C-0 was **not
generated or judged**; it is reported as equal to B (difference 0 by construction). The mechanism is an inference from the formula;
the identity itself is measured. Consequence: with this ranking formula, **the graph by itself adds nothing; it only matters when trust is present.**

### 5.2 How different are the retrieved contexts (top-5, overlap with B)

| Cell | mean Jaccard@5 | new items vs B | share of new items that are accepted | questions with the identical set |
|---|---|---|---|---|
| C-0 | 1.000 | 0 % | n/a | 384 / 384 |
| B-Acc | 0.713 | 18.4 % | 100 % | 108 / 384 |
| B-Acc+Vote | 0.763 | 14.9 % | 97 % | 145 / 384 |
| C-Acc | 0.463 | 39.8 % | 100 % | not computed here |

B-Acc takes 18.4 % of its items from B's pool ranks 6-10 (mean pool rank of selected items 3.5). C-Acc changes about twice as much of
the context as B-Acc because it also brings in graph candidates.

### 5.3 Quality metrics (difference to B, paired bootstrap 95 % CI)

Bootstrap: questions resampled jointly for the cell and B, each metric a ratio of sums over questions, 10 000 resamples, seed 42.

| Metric | B | B-Acc | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| Hallucination, ABSTAIN excluded (lower is better) | 24.8 % | 19.4 % (-5.4; -10.4..-0.4) | 18.8 % (-5.9; -11.3..-0.8) | 17.0 % (-7.8; -13.1..-2.4) |
| Hallucination, ABSTAIN = failure (lower is better) | 39.8 % | 32.8 % (-7.0; -12.0..-2.1) | 32.6 % (-7.3; -12.5..-2.1) | 31.2 % (-8.6; -13.8..-3.4) |
| ABSTAIN rate | 20.1 % | 16.7 % (-3.4; -6.8..0.0) | 16.9 % (-3.1; -6.8..+0.5) | 17.2 % (-2.9; -6.5..+0.8) |
| Faithfulness (micro) | 61.3 % | 59.5 % (-1.8; -4.5..+1.0) | 57.8 % (-3.5; -6.5..-0.5) | 57.2 % (-4.1; -7.0..-1.1) |
| Citation support (micro) | 90.2 % | 91.7 % (+1.5; -0.9..+3.9) | 90.9 % (+0.7; -1.6..+3.0) | 89.6 % (-0.6; -3.3..+2.1) |
| Answer relevance (mean score) | 0.664 | 0.663 (-0.001; -0.029..+0.025) | 0.650 (-0.014; -0.044..+0.014) | 0.651 (-0.013; -0.042..+0.016) |
| Questions with >= 1 relevant context item | 51.0 % | 51.6 % (+0.5; -1.8..+2.9) | 48.7 % (-2.3; -5.7..+1.0) | 48.2 % (-2.9; -6.3..+0.5) |
| Context relevance (mean item score) | 0.342 | 0.336 (-0.005; -0.014..+0.003) | 0.317 (-0.024; -0.037..-0.011) | 0.322 (-0.019; -0.032..-0.007) |
| Cosine to the accepted answer (mean) | 0.602 | 0.601 (-0.001; -0.007..+0.006) | 0.603 (+0.002; -0.006..+0.009) | 0.602 (0.000; -0.007..+0.007) |

Reference A (no retrieval): hallucination 25.8 % (ABSTAIN excluded), 0 % ABSTAIN, answer relevance 0.969, cosine 0.614.
B-Acc+Vote was generated and registered but **not judged** (not needed per the author's decision), so it has retrieval overlap only.

### 5.4 Reading

1. **Hallucination:** B-Acc recovers almost all of C-Acc's gain (-5.4 vs -5.9 points; same sign, CIs overlap widely). Most of the C advantage comes from the trust re-ranking, not from the graph. Both are clearly below B (CI excludes 0).
2. **Graph without trust gives nothing** (C-0 = B).
3. **Context relevance:** only the graph cells fall clearly below B (C-Acc -0.024, C-Acc+Vote -0.019, CIs exclude 0); B-Acc does not. The graph adds candidates that are accepted but less topical to the question. This is a cost of the graph path that trust-only re-ranking avoids.
4. **Faithfulness:** falls most with the graph (C-Acc -3.5, C-Acc+Vote -4.1, significant), less with B-Acc (-1.8, CI includes 0).
5. **Answer relevance and citation support:** no cell differs from B beyond noise.
6. **Vote term:** C-Acc+Vote is the lowest hallucination cell (17.0 %), but its CI overlaps C-Acc's; no separate claim is made.

### 5.5 Limits to state in the thesis

- B-Acc vs C-Acc was **not tested directly** (only each cell vs B, as requested). Statements such as "about the same" are a reading of overlapping intervals, not a test.
- C-Acc and C-Acc+Vote were chosen after the C-v2 test results were seen (Amendment 20), so the intervals are descriptive, not pre-registered tests. `main_cells_report.py` stays descriptive-only; `six_cell_table.py` is an additional analysis.
- One run per cell. The generator is called without a temperature (API default, recorded as `temperature: None` in every run file), so the generated answers are sampled and would differ on a repeat; the differences between cells therefore include sampling noise of the generator. The judges run at temperature 0.
- The C-0 explanation (constant trust term) is inferred from the formula, not shown in the data.
- The judge ledger was reconciled by recording a deposit of $2.854 to match the real DeepInfra credit ($4.56) before the B-Acc judging; spend of the B-Acc cell was about $1.59.

## 6. Further comparisons that could add evidence (ideas 1-5 were run, see section 8; the rest are not run)

Ordered by value for the "where does the gain come from" question.

1. **Direct paired test B-Acc vs C-Acc** on hallucination, faithfulness and context relevance. Same bootstrap code, no new judging. This is the cleanest answer to "does the graph add anything beyond trust".
2. **Per-question win / loss / tie table** (B vs B-Acc vs C-Acc) with the number of questions that flip from hallucinated to supported and back. Shows whether the gain is broad or driven by a few questions.
3. **Accepted share of the final top-5** per cell (and rank of the accepted answer when present). Directly measures what the trust term does to the context; free from existing run files.
4. **Contribution of the graph candidates in C-Acc:** share of the top-5 that comes from the B pool vs hop-1 / hop-2 vs expansion (the `source_stage` field exists), and hallucination rate split by whether the context contains a graph-only item.
5. **Breakdown by question strata** (tag, question length, number of answers in the thread, whether the accepted answer exists in the corpus). Tests for which questions trust or graph helps.
6. **ABSTAIN behaviour:** trust cells abstain less (20.1 % -> about 17 %). Report hallucination among the answered questions and the "hallucination or abstain" rate together, to show the gain is not just fewer abstentions (the ABSTAIN-as-failure row already points the same way).
7. **Alpha sensitivity on B-Acc** (alpha 0, 0.25, 0.5, 1.0): retrieval-only, free, shows how much trust weight is needed; run generation only for one extra alpha if it looks interesting.
8. **Context-size and cost:** tokens in the prompt, generation latency, graph query latency and judge cost per cell; important for a cost/benefit argument (B-Acc needs a Neo4j read, C needs full traversal).
9. **Judge agreement per cell** (Fleiss kappa, unanimous share) to show the panel is as reliable on B-Acc as on the other cells.
10. **B-Acc+Vote judging** (about $1.6) would complete the grid; skipped for now.

## 7. Files and reproduction

| What | Where |
|---|---|
| Setup, assumptions, run order | `docs/c_0_b_acc_setup.md` |
| Final table (markdown) | `results/six_cell_table/six_cell_table.md` (+ json, `specs_bacc.json`, `specs_c0.json`) |
| Overlap B vs C-0 | `results/overlap_b_vs_c0/` |
| Overlap B vs B-Acc / B-Acc+Vote | `results/overlap_b_vs_bacc/{acc,acc_vote}/` |
| B-Acc run | `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_rerank-acc_v3_66824f10e9.jsonl` |
| B-Acc+Vote run | `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_rerank-acc-vote_v3_97dfa0498c.jsonl` |
| B-Acc judge panels | `results/main_cells_panel/panel_main_bacc*.jsonl`, `ansrel_panel_main_bacc*.jsonl`, `ctxrel_panel_main_bacc*.jsonl` |
| Tests | `llm/c_graphrag/tests/test_c0_bacc.py` |

Rebuild the table: `python llm/evaluation/six_cell_table.py --spec results/six_cell_table/specs_bacc.json --allow-missing`.

## 8. Deep-dive results (ideas 1-5, no new API calls)

Script: `llm/evaluation/cell_deep_dive.py`; full output: `results/cell_deep_dive/cell_deep_dive.md`. Descriptive, same bootstrap (10 000 resamples, seed 42). "n" below counts questions with a judged, non-abstained answer.

### 8.1 Direct paired test, C-Acc minus B-Acc (idea 1)

| Metric | C-Acc - B-Acc (95 % CI) |
|---|---|
| Hallucination, ABSTAIN excluded | -0.6 points (-5.5 .. +4.2) |
| Hallucination, ABSTAIN = failure | -0.3 (-5.2 .. +4.7) |
| Faithfulness | -1.7 (-4.2 .. +0.9) |
| Citation support | -0.8 (-3.1 .. +1.5) |
| Answer relevance | -0.013 (-0.039 .. +0.013) |
| Questions with >= 1 relevant context item | -2.9 (-5.7 .. 0.0) |
| Context relevance | **-0.019 (-0.028 .. -0.010)** |

The graph adds no measurable hallucination benefit over B-Acc (difference -0.6 points, CI spans zero). The only metric where C-Acc is clearly different from B-Acc is context relevance, and it is lower. C-Acc+Vote minus C-Acc is also within noise on hallucination (-1.8, -6.8 .. +3.2); the vote term only differs on valid-citation rate (+4.9 points, CI +0.8 .. +9.1).

### 8.2 Per-question transitions (idea 2)

| Change | hallucinated -> not hallucinated or abstain | supported or abstain -> hallucinated | hallucinated in both | net |
|---|---|---|---|---|
| B -> B-Acc | 40 | 26 | 36 | +14 |
| B -> C-Acc | 43 | 27 | 33 | +16 |
| B-Acc -> C-Acc | 32 | 30 | 30 | +2 |

The gain is not a one-way shift: for each cell about 26-27 questions move into hallucination while 40-43 move out. B-Acc and C-Acc differ on about 60 questions, and the moves nearly cancel (+2 net). The two cells are not interchangeable question by question, but they land on about the same rate.

### 8.3 Accepted answers in the final top-5 (idea 3)

| Cell | mean accepted items / 5 | questions with >= 1 accepted | questions with 0 accepted |
|---|---|---|---|
| B | 1.91 | 91.1 % | 8.9 % |
| B-Acc | 2.83 | 98.2 % | 1.8 % |
| C-Acc | 3.90 | 99.5 % | 0.5 % |
| C-Acc+Vote | 3.71 | 99.2 % | 0.8 % |

C-Acc puts clearly more accepted answers into the context than B-Acc (3.9 vs 2.8 of 5), yet its hallucination rate is the same. Within each cell the hallucination rate barely changes with the number of accepted items (B: 25.0 % with 0, 22.8 % with 3+; C-Acc: 19.0 % with 3+, the 0-2 groups have n <= 33). So **more accepted answers in the context does not explain further improvement beyond B-Acc**; the first step (B to B-Acc, 1.9 to 2.8) already carries the effect, or the accepted flag is not the only thing that matters.

### 8.4 Source of the new items (idea 4)

The `source_stage` field does not separate B-pool items from newly added ones (98 % of C-Acc's top-5 is labelled `graph_traversal`, 2 % `semantic_expansion`, because B-pool items are also reached by traversal). The split was therefore made on "the top-5 holds at least one answer that is not in B's top-5 for that question".

| Cell | top-5 set identical to B's (n) | hallucination | >= 1 new item (n) | hallucination |
|---|---|---|---|---|
| B-Acc | 93 | 19.4 % | 227 | 19.4 % |
| C-Acc | 28 | 25.0 % | 291 | 18.2 % |
| C-Acc+Vote | 17 | 11.8 % | 301 | 17.3 % |

On the questions where C-Acc changes the context (n = 279-294), B has 24.4 %, B-Acc 20.1 % and C-Acc 18.2 %. Only 28 questions keep B's exact top-5 set under C-Acc, so the unchanged group is too small to compare. Counts are lower than the 108 identical-set questions in section 5.2 because only judged, non-abstained answers are counted here.

### 8.5 Strata (idea 5)

Hallucination rate, ABSTAIN excluded (n per stratum 127-129; first-tag groups 19-52, noisy):

| Stratum | n | B | B-Acc | C-Acc | C-Acc+Vote |
|---|---|---|---|---|---|
| question length low (<= 275 tokens) | 129 | 22.1 % | 15.0 % | 15.6 % | 12.9 % |
| question length mid | 128 | 23.0 % | 20.6 % | 18.3 % | 16.0 % |
| question length high (> 479) | 127 | 28.6 % | 22.1 % | 21.9 % | 21.6 % |
| view count low (<= 439) | 129 | 28.6 % | 22.1 % | 14.6 % | 13.7 % |
| view count mid | 128 | 19.2 % | 15.7 % | 18.3 % | 18.1 % |
| view count high (> 1954) | 127 | 26.4 % | 20.2 % | 23.2 % | 18.9 % |

- Longer questions have higher hallucination in every cell, and trust lowers it at every length.
- The only stratum where C-Acc is visibly below B-Acc is **low view count** (14.6 % vs 22.1 %). On mid and high view counts C-Acc is higher than B-Acc (18.3 vs 15.7, 23.2 vs 20.2). No interval was computed for these subgroups, so this is a pattern to check, not a finding.
- By first tag the per-cell n is 19-52; the table is in `results/cell_deep_dive/cell_deep_dive.md` and should not be used for claims.

### 8.6 What this changes in the reading

Section 5.4 said most of C-Acc's gain comes from trust. The direct test supports this: B-Acc and C-Acc are not distinguishable on hallucination, faithfulness, citation support or answer relevance, and C-Acc is worse on context relevance. The graph's extra accepted answers (3.9 vs 2.8 of 5) did not add measurable benefit. Possible small graph effect: questions with few views, to be checked with more data.

## 9. Confirmation split (prepared, not used)

A split `confirm` was prepared as an option for more test questions and the decision was **not to add new samples**. All results in this document use the 384 test questions only. What exists, for completeness:

- `llm/sample_split.py`, `llm/c_graphrag/c_graphrag.py` and `llm/sample_ids/build_sample_ids.py` know a split `confirm` = positions 585-968 of the same fixed permutation (disjoint from test 1-384, dev 385-434, devlarge 435-584); frozen ids in `llm/sample_ids/confirm_ids_v1.json` (sha256 `38d4f9b4...`). The frozen lists for test, dev and devlarge are unchanged (`build_sample_ids.py --check`).
- Pool check: 1471 questions survive the token filter, so 887 were unused.
- Retrieval-only check (no generation, no judge, $0): C-Acc, B vs B-Acc and B vs B-Acc+Vote on `confirm` behave like test (anchors found 3.0 in both; C-Acc accepted items 3.76 vs 3.90 of 5; Jaccard@5 with B: C-Acc 0.485 vs 0.463, B-Acc 0.728 vs 0.713). Files: `llm/c_graphrag/results/confirm_retrieval/`, `results/overlap_confirm_b_vs_bacc/`, `results/overlap_confirm_b_vs_cacc/`.
- If the thesis mentions it: it is available as a pre-registered-style confirmation set because it was never used for tuning or cell choice. No generation or judging was run on it.

## 10. Per-condition profile: improvement, reason, evidence, strengths and weaknesses

All numbers: 384 test questions, differences to B with paired-bootstrap 95 % CI (section 5.3, 8). "ns" = interval contains zero. "Why" statements are marked **measured** (shown by data) or **inferred** (plausible mechanism, not tested).

### 10.1 Overview

| | A | B | B-Acc | C-0 | C-Acc | C-Acc+Vote |
|---|---|---|---|---|---|---|
| Retrieval | none | vector top-5 | vector top-10, trust re-rank, top-5 | graph, uniform trust | graph, accepted 1/0 | graph, accepted + votes |
| Hallucination (ABSTAIN excl.) | 25.8 % (+1.0 ns) | 24.8 % | 19.4 % (-5.4) | = B | 18.8 % (-5.9) | **17.0 % (-7.8)** |
| ABSTAIN rate | 0 % | 20.1 % | 16.7 % (-3.4, borderline) | = B | 16.9 % (-3.1 ns) | 17.2 % (-2.9 ns) |
| Faithfulness | n/a | 61.3 % | 59.5 % (-1.8 ns) | = B | 57.8 % (-3.5) | 57.2 % (-4.1) |
| Citation support | n/a | 90.2 % | 91.7 % (+1.5 ns) | = B | 90.9 % (+0.7 ns) | 89.6 % (-0.6 ns) |
| Answers with a valid citation | n/a | 72.4 % | 73.2 % | = B | 70.3 % | **75.3 %** |
| Answer relevance | **0.969** | 0.664 | 0.663 (ns) | = B | 0.650 (ns) | 0.651 (ns) |
| Context relevance | n/a | 0.342 | 0.336 (ns) | = B | **0.317 (-0.024)** | 0.322 (-0.019) |
| Accepted items in top-5 | n/a | 1.91 | 2.83 | = B | 3.90 | 3.71 |
| Prompt tokens per question (mean) | 541 | 2264 | 2280 | = B | 2306 | 2315 |
| Needs | LLM only | vector index | vector index + trust weights from Neo4j | full graph | full graph | full graph |

A's hallucination figure is not comparable on equal terms with the RAG cells: A never abstains and has no retrieved context, so faithfulness and citation metrics do not exist for it. In the ABSTAIN-as-failure row A (25.8 %) looks best because the other cells abstain 17-20 % of the time.
Latency was not compared: single runs on one machine; the retrieval latency of B (1.5 s) and B-Acc (0.2 s) differ because of run conditions (cold start, load), not because B-Acc is faster in principle.

### 10.2 A: no retrieval

- **Strengths:** highest answer relevance (0.969, +0.305 over B, CI +0.268..+0.341); never abstains; about four times fewer prompt tokens (541 vs about 2300); no infrastructure; cosine to the accepted answer highest (0.614, +0.012, CI +0.003..+0.022).
- **Weaknesses:** hallucination 25.8 % is not better than B (ns) although B can abstain and A cannot; no source, so answers cannot be checked (no citation or faithfulness evidence exists at all).
- **Why (inferred):** A answers every question from model memory, which gives fluent, on-topic answers (answer relevance) but nothing to verify them against. B-family cells give up (abstain) when the context does not support an answer, which lowers answer relevance but is the safer behaviour.

### 10.3 B: vector RAG (baseline)

- **Strengths:** simplest retrieval; citations are mostly sound (citation support 90.2 %); no Neo4j needed.
- **Weaknesses:** highest ABSTAIN rate (20.1 %) and highest hallucination among RAG cells (24.8 %); context holds only 1.91 accepted answers of 5 and 8.9 % of questions have none.
- **Why (measured and inferred):** B ranks by cosine only; an answer that is similar but not accepted gets the same standing as an accepted one. The data show the context quality is uneven (accepted share), but not that this alone causes the errors: inside B the hallucination rate is flat across the number of accepted items (25.0 %, 26.4 %, 25.0 %, 22.8 % for 0, 1, 2, 3+ accepted items). So the accepted share is a symptom or correlate, and the mechanism through which re-ranking helps is not isolated by this split.

### 10.4 B-Acc: vector search plus trust re-ranking (no graph)

- **Improvement:** hallucination -5.4 points (CI -10.4..-0.4); ABSTAIN-as-failure -7.0 (CI -12.0..-2.1).
- **Evidence for how it improves (measured):** per-question transitions B -> B-Acc: 35 hallucinated answers become supported and 5 become abstentions; 25 abstentions become supported answers; against that 23 supported answers become hallucinated and 10 become abstentions (net +14 questions better in hallucination alone). The context changes modestly: Jaccard@5 with B 0.713, 18.4 % of items new (all accepted by construction), mean pool rank of selected items 3.5, 18.4 % of items taken from pool ranks 6-10.
- **Strengths:** gets almost all of C-Acc's hallucination gain with no graph; context relevance, answer relevance, citation support unchanged (all ns); smallest change to B.
- **Weaknesses:** faithfulness not improved (-1.8, ns); still needs the trust weights from Neo4j (a lookup, not a traversal; could be stored as a column); answer relevance does not improve.
- **Why (inferred):** accepted answers are written to be correct for their own question and the re-rank only moves them into the top-5 from B's own top-10, so topical similarity is kept (context relevance unchanged) while accepted content rises (1.9 -> 2.8 items).

### 10.5 C-0: graph without trust

- **Result (measured):** identical to B on all 384 questions (Jaccard@5 = 1.0, same order). Not generated or judged; reported as equal to B.
- **Why (inferred from the formula):** with a constant trust weight the trust term is a constant on B's pool items, and graph and expansion candidates have edge weights or a 0.4 cap below 1, so none enters the top-5.
- **Meaning:** the graph does nothing by itself in this design. Everything C gains depends on the trust weight.

### 10.6 C-Acc: graph plus accepted-answer trust

- **Improvement:** hallucination -5.9 points (CI -11.3..-0.8); ABSTAIN-as-failure -7.3 (CI -12.5..-2.1).
- **Evidence (measured):** the context changes most (Jaccard@5 with B 0.463, 39.8 % new items, all accepted); accepted items 3.90 of 5 (B 1.91, B-Acc 2.83); only 0.5 % of questions have no accepted answer in the context.
- **Strengths:** richest accepted content; hallucination clearly below B; citation support 90.9 %.
- **Weaknesses (measured):** context relevance -0.024 (CI -0.037..-0.011); faithfulness -3.5 (CI -6.5..-0.5); valid-citation rate lowest of the RAG cells (70.3 %); needs full graph traversal and Neo4j at run time.
- **No gain over B-Acc (measured):** C-Acc minus B-Acc on hallucination -0.6 (CI -5.5..+4.2); the two cells flip about 60 questions in opposite directions and net +2 (section 8.2). More accepted items (3.9 vs 2.8) did not give lower hallucination.
- **Why (inferred):** the graph finds accepted answers linked to similar questions; they are authoritative but often less on topic, which shows in lower context relevance and faithfulness (claims in the answer are less often supported by the retrieved text).

### 10.7 C-Acc+Vote: graph plus accepted and vote trust

- **Improvement:** the lowest hallucination of all cells, 17.0 % (-7.8, CI -13.1..-2.4); ABSTAIN-as-failure 31.2 % (-8.6, CI -13.8..-3.4).
- **Evidence (measured):** accepted items 3.71 of 5; valid-citation rate 75.3 %, +4.9 points over C-Acc (CI +0.8..+9.1), the only metric where it differs significantly from C-Acc.
- **Strengths:** best hallucination rate and best valid-citation rate.
- **Weaknesses (measured):** faithfulness -4.1 (CI -7.0..-1.1); context relevance -0.019 (CI -0.032..-0.007); same graph cost as C-Acc.
- **Versus C-Acc (measured):** hallucination -1.8 (CI -6.8..+3.2), not distinguishable from C-Acc. The vote term helps citations, not demonstrably hallucination.
- **Why (inferred):** votes break ties among accepted answers, preferring well-received ones, which are easier for the model to cite correctly.

### 10.8 One-paragraph answer to "what does each condition buy"

Trust is what lowers hallucination (B -> B-Acc and C-Acc both about -5 to -6 points; C-0 without trust gains nothing). The graph itself adds accepted content (3.9 vs 2.8 accepted items) but not additional hallucination reduction, and costs context relevance and faithfulness. B-Acc is therefore the best trade-off between gain and complexity; C-Acc+Vote has the best absolute hallucination and citation rates but with the weaknesses of the graph and an interval that overlaps C-Acc and B-Acc. A is the best on answer relevance and cost, but gives unverifiable answers.

### 10.9 Caveats to carry into the thesis text

- One run per cell. The generator is called without a temperature (API default, recorded as `temperature: None` in every run file), so the generated answers are sampled and would differ on a repeat; the differences between cells therefore include sampling noise of the generator. The judges run at temperature 0.
- B-Acc vs C-Acc and C-Acc+Vote vs C-Acc are descriptive intervals; the cells C-Acc and C-Acc+Vote were selected after the test results of C-v2 were seen (Amendment 20).
- All "why" statements marked inferred are mechanisms consistent with the data, not tested; the within-cell split by accepted count (section 8.3) does not support "more accepted items means fewer hallucinations".
- Subgroup patterns (view count, tags, section 8.5) have no intervals and should not be cited as findings.
- A is not like-for-like with the RAG cells on hallucination and has no faithfulness or citation metrics.
- B-Acc+Vote was generated but never judged; only its retrieval overlap (Jaccard@5 0.763, 14.9 % new items) is reported.

## 11. Where does the graph add value? (C-Acc against B and B-Acc)

Script: `llm/evaluation/graph_value.py`; output `results/graph_value/graph_value.md`. Descriptive, existing run files and judge panels only ($0).

### 11.1 What the graph path actually contributes to C-Acc's top-5 (1920 items)

| Group | items | share |
|---|---|---|
| kept from B's top-5 | 1156 | 60.2 % |
| new, 1 hop (`HAS_ACCEPTED_ANSWER` of an anchor question) | 677 | 35.3 % |
| new, 2 hops (`EMBED_SIM`, `TAG_COOCCUR`, `IS_RELATED_TO` then accepted answer) | 48 | 2.5 % |
| new, semantic expansion | 39 | 2.0 % |

Of the 764 new items, **88.6 % are the 1-hop accepted answer of an anchor question**, and every one of these has the anchor itself as source. Real multi-hop traversal and semantic expansion together supply 11.4 % of the new items (2 and 4.5 % of all items).
The anchors are the questions that B's own search hits belong to, so the 1-hop step is "take the accepted answer of the question this hit sits under". **Inferred, not tested:** a relational lookup (answer -> parent question -> accepted answer) would give the same items without a graph database. No such variant was run.

### 11.2 Relevance of the items the graph adds (context-relevance panel, mean score 0-1)

| Items | n | mean relevance | share judged RELEVANT |
|---|---|---|---|
| B: all top-5 items | 1920 | 0.342 | 21.6 % |
| C-Acc, kept from B's top-5 | 1156 | 0.354 | 22.7 % |
| C-Acc, new 1-hop | 677 | **0.258** | 13.4 % |
| C-Acc, new 2-hop | 48 | 0.333 | 14.6 % |
| C-Acc, new semantic expansion | 39 | 0.244 | 12.8 % |
| B-Acc, new (pool ranks 6-10) | 354 | 0.271 | 15.3 % |

Measured: the items the graph adds are less topical than the items they replace (0.258 vs 0.354), by a similar amount as the items B-Acc pulls in from pool ranks 6-10 (0.271). This is the item-level source of C-Acc's lower mean context relevance (-0.024). The 2-hop items are the most relevant of the new ones (0.333), but there are only 48 of them.

### 11.3 Does the answer use the new items?

- 31.8 % of the sources cited in C-Acc answers (178 of 560) belong to a new item: the model does use the graph's additions.
- Hallucination rate (ABSTAIN excluded) when the answer cites a new item: 17.6 % (24 of 136); when it does not: 19.7 % (36 of 183). The groups are not matched (the second one contains most of the abstentions), so this is not a causal comparison.

### 11.4 Does the graph help where re-ranking cannot?

Questions grouped by how many accepted items B-Acc's top-5 holds. Hallucination rate, ABSTAIN excluded; paired C-Acc minus B-Acc (95 % CI):

| B-Acc accepted items | n | B | B-Acc | C-Acc | C-Acc minus B-Acc |
|---|---|---|---|---|---|
| 0-1 | 48 | 14.6 % | 22.0 % | 16.3 % | -5.7 (-17.5 .. +5.8) |
| 2 | 107 | 27.6 % | 15.9 % | 18.3 % | +2.4 (-6.2 .. +10.7) |
| 3 | 110 | 30.0 % | 23.3 % | 19.5 % | -3.8 (-13.6 .. +6.2) |
| 4-5 | 119 | 22.2 % | 17.8 % | 19.8 % | +2.0 (-7.1 .. +11.2) |

The graph is nominally ahead only in the group where re-ranking cannot supply accepted answers (0-1 accepted: -5.7 points) and behind or level elsewhere, but every interval contains zero and n is 48-119. Direction consistent with "the graph helps when B's pool has few accepted answers", not evidence for it.

### 11.5 Reading for the thesis

1. The graph's measurable contribution is **supplying accepted answers that B's top-5 lacks** (3.90 vs 2.83 accepted items in top-5), almost entirely through a one-hop parent-question step.
2. The cost of those items is lower topical relevance (0.258 vs 0.354 per item) and, at cell level, lower context relevance and faithfulness.
3. Real graph reasoning (2 hops, semantic expansion) is 4.5 % of the context; its value cannot be assessed from 87 items.
4. Net effect on hallucination over B-Acc: not distinguishable from zero (-0.6, CI -5.5 .. +4.2). The hypothesis that the graph helps specifically where B's pool has few accepted answers is plausible (-5.7 in the 0-1 group) but not supported statistically with 48 questions.
5. What could show a graph value if there is one: a variant in which the 2-hop and expansion paths get a larger share (for example a lower similarity weight or no B pool), a join-only baseline against the 1-hop step, and a larger sample for the subgroup where B's pool lacks accepted answers (the `confirm` split exists for this, section 9).

## 12. Retrieval-only variants: join baseline and graph-heavy settings

Scripts: `llm/evaluation/graph_variants.py`, `graph_variants_report.py`; output `results/graph_variants/test/` (per-variant top-5 JSONL and `graph_variants_report.md`). 384 test questions, no generation, no judge, no API; relevance values come only from judge panels that already existed. Hallucination was **not** measured for any variant.

Validation (measured): the full-graph variant reproduces the recorded C-Acc contexts on 384 of 384 questions, and the plain join (answers parquet, no graph database) equals the 1-hop graph variant on 384 of 384 questions (same ids, same order). So the join is a correct stand-in for the 1-hop step.

All variants use the C-Acc trust weight (accepted 1, else 0) and ranking `0.75*sim_norm + 0.25*w`, top-5.

| Variant | kept from B top-5 | new 1-hop | new 2-hop | new expansion | accepted / 5 | Jaccard with B |
|---|---|---|---|---|---|---|
| B-Acc (reference, section 5.2) | | | | | 2.83 | 0.713 |
| join only (no graph) | 75.6 % | 24.4 % | 0 | 0 | 3.13 | 0.640 |
| graph 2 hops, no expansion | 63.3 % | 34.1 % | 2.6 % | 0 | 3.74 | 0.497 |
| C-Acc (full) | 60.2 % | 35.3 % | 2.5 % | 2.0 % | 3.90 | 0.463 |
| C-Acc, alpha 0.5 | 45.2 % | 36.6 % | 10.4 % | 7.9 % | 4.65 | 0.317 |
| C-Acc, alpha 0.75 | 38.7 % | 36.6 % | 15.3 % | 9.4 % | 4.97 | 0.263 |
| no B pool | 64.6 % | 5.8 % | 14.8 % | 14.7 % | 2.69 | 0.491 |
| 10 anchors | 51.8 % | 42.8 % | 4.4 % | 1.1 % | 4.32 | 0.375 |

Mean context-relevance of the new items (panel score; only items already scored by an existing panel; "scored" = share covered):

| Variant | 1-hop | 2-hop | expansion |
|---|---|---|---|
| join only | 0.273 (469 of 469) | - | - |
| C-Acc (full) | 0.258 (677 of 677) | 0.333 (48 of 48) | 0.244 (39 of 39) |
| C-Acc, alpha 0.5 | 0.257 (684 of 703) | 0.256 (80 of 199) | 0.278 (63 of 151) |
| C-Acc, alpha 0.75 | 0.257 (684 of 703) | 0.224 (67 of 293) | 0.241 (54 of 181) |
| no B pool | 0.297 (69 of 112) | 0.329 (164 of 284) | 0.327 (113 of 283) |
| 10 anchors | 0.261 (705 of 821) | 0.300 (40 of 84) | 0.389 (9 of 21) |

Reference: B top-5 items 0.342; C-Acc kept items 0.354.

Findings:

1. **A join without any graph reproduces most of what the graph path does.** It supplies 24.4 % new items (all 1-hop, 3.13 accepted of 5). Full C-Acc has 35.3 % new 1-hop items and 3.90 accepted. The graph database is not needed for the 1-hop step itself (join = 1-hop graph on all 384 questions).
2. **C-Acc pulls in more 1-hop items than the join does, although only 2-5 % of its items are 2-hop or expansion.** Adding the 2-hop candidates (graph, 2 hops, no expansion) raises the new 1-hop items from 469 (join) to 655 (measured). **Inferred mechanism:** the similarity min-max in the ranking is computed over the whole pool; adding low-similarity candidates widens the range and shrinks the differences between the others, so the trust term weighs more. This would mean part of C-Acc's accepted-item gain is a side effect of the pool normalisation, not of useful graph content. It was not tested directly.
3. **Multi-hop and expansion items are as relevant as B's own items when B's pool is removed:** 0.329 (2-hop) and 0.327 (expansion) against 0.342 for B (no B pool, partly scored, 164 of 284 and 113 of 283). Without the B pool the context has the lowest accepted share of all variants (2.69 / 5, below B-Acc's 2.83). These items are relevant but come with fewer accepted answers: the graph's multi-hop reach is topical, the trust gain comes from the 1-hop accepted-answer lookup.
4. **Increasing the trust weight (alpha 0.5, 0.75) raises 2-hop and expansion shares to 10-15 % and 8-9 %, but those extra items are less relevant** (0.224-0.278) and the context drifts further from B (Jaccard 0.32-0.26). More accepted answers (4.65-4.97) are bought with less topical relevance.
5. **More anchors (10) increases 1-hop items (42.8 %) with the same relevance (0.261)**, again an accepted-answer supply effect.

What this does not show: whether any of these variants gives lower hallucination than B-Acc. That needs generation and a hallucination judge for the chosen variant (cost projection and an explicit go are needed first). The two most informative candidates are the join variant (does a graph-free join reach C-Acc's hallucination rate?) and the no-B-pool variant (do relevant multi-hop items change hallucination, even with fewer accepted answers?).

## 13. Hallucination of the join and 2-hop-no-expansion variants

Script: `llm/evaluation/variant_eval.py` (plan / generate / judge / report); output `results/variant_eval/` (generated answers, judge records, `variant_eval.md`). Exploratory, not registered as official or main runs.

Method: for each variant question, if its ordered top-5 answer ids equal the context of a cell that was already generated and judged (B, B-Acc, C-Acc, C-Acc+Vote), that cell's answer and panel label are reused (same prompt). Join: 299 of 384 reused (223 from B-Acc, 54 C-Acc, 19 B, 3 C-Acc+Vote), 85 new. 2 hops without expansion: 333 reused, 51 new. 124 unique new contexts were generated (gpt-4o-mini, same prompt builder and call as B, same model snapshot `gpt-4o-mini-2024-07-18`, no temperature set) and judged by the same three-judge panel-v2 / judge-v2.3 (372 calls, none failed, no incomplete panel). Cost: generation about $0.07 (estimate), judge $0.438 (booked in the ledger as `exploratory`); DeepInfra budget remaining $2.53.

Hallucination, ABSTAIN excluded, with the paired difference (95 % CI):

| Cell | rate | minus B | minus B-Acc | minus C-Acc |
|---|---|---|---|---|
| B | 24.8 % | - | +5.4 (+0.4 .. +10.4) | +5.9 (+0.8 .. +11.3) |
| B-Acc | 19.4 % | -5.4 (-10.4 .. -0.4) | - | +0.6 (-4.2 .. +5.5) |
| C-Acc | 18.8 % | -5.9 (-11.3 .. -0.8) | -0.6 (-5.5 .. +4.2) | - |
| **join (no graph)** | **21.7 %** | -3.1 (-8.2 .. +2.1) | +2.3 (-1.1 .. +5.8) | +2.9 (-2.0 .. +7.8) |
| **2 hops, no expansion** | **18.0 %** | **-6.8 (-12.1 .. -1.6)** | -1.4 (-6.1 .. +3.2) | -0.8 (-3.5 .. +1.7) |

Hallucination with ABSTAIN counted as failure: join 35.2 % (-4.7 vs B, CI -9.6 .. +0.3), 2 hops 32.3 % (-7.6, CI -13.0 .. -2.3), C-Acc 32.6 %, B-Acc 32.8 %, B 39.8 %. Faithfulness: join 58.5 %, 2 hops 59.0 % (B 61.3 %, C-Acc 57.8 %); citation support within noise for all cells.

Reading (descriptive; the join and 2-hop cells were chosen after seeing the other results, and the join/2-hop difference to each other was not tested):

1. **The join without a graph is between B and B-Acc** (21.7 %): lower than B but its interval contains zero (-3.1, CI -8.2 .. +2.1), unlike B-Acc and C-Acc. The trust-based re-ranking alone (B-Acc) lowers hallucination clearly; adding the parent-question's accepted answers through a join does not add to that (+2.3 vs B-Acc, ns).
2. **Adding the 2-hop candidates gives 18.0 %**, the same as C-Acc and B-Acc (all within 1.4 points) and significantly below B. Between the join and the 2-hop variant the point estimates differ by 3.7 points, but this was not tested and the intervals vs B-Acc and C-Acc overlap widely.
3. Combined with section 12 (the extra accepted items of C-Acc depend partly on the pool normalisation) this supports the cautious reading that **no variant is reliably better than B-Acc on hallucination**; the graph does not give a measurable advantage over trust re-ranking alone, and with 384 questions an advantage of 2-3 points could not be detected.
4. **Caveat on reuse:** most of the variant's questions carry the label of the identical context in another cell, so the variant rate is dominated by those cells' own sampling noise; the 85 / 51 new questions are what separates it from them. Generation has no fixed temperature, so a reused answer is one random draw for that context.

## 14. Noise of generator plus judge, estimated from identical contexts

Question: when two cells receive exactly the same top-5 (same answer ids, same order), generated separately, how often does the panel label differ? Any difference there cannot come from retrieval, so it estimates the sampling noise of the generator (no temperature set, section 9/13) plus the judge panel combined. They cannot be separated here.

**Check that the answers are separate generations (measured):** for every compared question the two answers come from different run files with different run ids and config hashes, different OpenAI response ids, no `copied_from_b` field, and the answer texts are never identical (0 identical texts in all compared pairs).

**Number of identical contexts (ordered ids), 384 questions per cell:**

| Pair | questions with identical context |
|---|---|
| B-Acc and C-Acc | **40** |
| B and B-Acc | 23 |
| B and C-Acc | 8 |
| B-Acc and C-Acc+Vote | 14 |
| B and C-Acc+Vote | 1 |
| C-Acc and C-Acc+Vote | 97 |

The figure 344 that appeared in section 13 is not the B-Acc / C-Acc overlap: it is the number of variant questions whose context matched C-Acc when cells were searched in the order B, B-Acc, C-Acc, so 344 of C-Acc's 384 contexts are different from B-Acc's.

**B-Acc vs C-Acc, 40 questions with identical context (requested pair; small sample):**

| | B-Acc | C-Acc | difference |
|---|---|---|---|
| Hallucination, ABSTAIN excluded | 8.8 % | 15.2 % | +6.3 points |
| Hallucination, ABSTAIN = failure | 22.5 % | 30.0 % | +7.5 points |

Label (hallucinated / not hallucinated / abstain) differs on **11 of 40 = 27.5 %**. Moves into hallucination (B-Acc not hallucinated -> C-Acc hallucinated): 3; out of hallucination: 1; hallucinated in both: 2; not hallucinated in both: 24; abstain in both: 3; abstain <-> supported: 3 and 4. A sign of noise, not of a cell effect: the context is identical, yet the rate differs by 6-7 points on 40 questions.

**C-Acc vs C-Acc+Vote, 97 questions with identical context (larger sample, same logic):**

| | C-Acc | C-Acc+Vote | difference |
|---|---|---|---|
| Hallucination, ABSTAIN excluded | 19.8 % | 16.9 % | -2.9 points |
| Hallucination, ABSTAIN = failure | 33.0 % | 28.9 % | -4.1 points |

Label differs on **22 of 97 = 22.7 %**; into hallucination 7, out of hallucination 9, hallucinated in both 7.

**Pooled over the six pairs (183 question-pairs):** label differs on 41 = **22.4 %**.

Reading (descriptive): with an identical context, about a fifth to a quarter of the questions get a different label when generated twice, and the hallucination rate of such a subset differs by about 3-7 points in either direction. The differences between cells reported earlier (B-Acc / C-Acc / join / 2-hop within 1-3 points; B to B-Acc about 5 points) are therefore of the same order as the noise on a subset of this size; the paired bootstrap over the 384 questions already includes this noise in its interval (it resamples questions, each carrying one random generation), but it does not remove it: a re-run of any cell would give a somewhat different rate. A direct measurement of the noise would need repeated generation of the same context and was not done.
