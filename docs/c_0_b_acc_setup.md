# C-0, B-Acc, B-Acc+Vote and the six-cell table: setup, assumptions, run order

Written 2026-11-18. Nothing here has generated an answer or called a judge. Code and offline tests only; not committed.

|            | no trust | Acc | Acc+vote |
|---|---|---|---|
| **vector** | B | B-Acc (`--rerank acc`) | B-Acc+Vote (`--rerank acc_vote`) |
| **graph**  | C-0 (`--uniform-trust`) | C-Acc (`--binary-trust`) | C-Acc+Vote (`--vote-trust`) |

A stays a separate reference row. All cells: same 384 test questions, KG answer corpus, k = 5, 400-token chunk limit, gpt-4o-mini,
generation temperature not set (API default; run files record `temperature: None`), sampling seed 42 for the question sample, grounded prompt v3, leakage `thread`.

## What changed (existing behaviour and every existing config hash unchanged)

| File | Change |
|---|---|
| `llm/c_graphrag/c_graphrag.py` | `--uniform-trust`: answer weight `1.0` for every answer in all four weight queries (1-hop, 2-hop product and its `LIMIT 50` ordering, B-pool fetch, expansion). Same pattern as `--vote-trust`. Config key `uniform_trust`, file suffix `_uniformtrust`. |
| `llm/c_graphrag/official_params.py` | `check_main_cell_run` accepts exactly one of the three switches; returns `"C-0"`. |
| `llm/b_rag/b_condition_b_rag.py` | `--rerank {acc,acc_vote}`: B's top-10 answers, reranked by the C v5 formula, top-5 kept. Off by default. |
| `llm/evaluation/overlap_b_vs_c.py` (new) | Task 1: Jaccard@k, % new items, % of new items that are accepted. |
| `llm/evaluation/c0_seed_from_b.py` (new) | Task 2: copy B's generation where C-0's context equals B's. |
| `llm/evaluation/six_cell_table.py` (new) | The result table with paired-bootstrap differences to B. |
| `llm/c_graphrag/tests/test_c0_bacc.py` (new) | 15 offline tests. |

Full suite: 1818 passed, 3 failed. The 3 failures are the ones already recorded at commit `3fb62b1`
(`test_frozen_parameters`, two `test_stage1_sweep`); none is related to this work.

## Assumptions (please check)

1. **C-0 = the C-Acc cell with every answer weight set to 1.0.** v5 retrieval, alpha 0.25, fusion pins 1.0 / 0.0 / 0.4, net-score
   filter off, expansion n = 3. The question-to-question edge weight `r2.weight` stays as stored in the graph (it is traversal, not
   the answer trust). Consequence: for pool and 1-hop items the trust term is the constant 1, so the final ranking is driven by
   similarity (plus `r2.weight` for 2-hop items and the 0.4 cap for expansion-only items). That is what "uniform trust" means here.
2. **B-Acc pool = B's top-10** (`N_B_ANSWERS`, the pool C v5 takes from B). Score = `0.75 * sim_norm + 0.25 * w`; `sim_norm` is the
   min-max of B's cosine over the 10; ties by answer id; `w` is fetched with C's own `fetch_answer_pool` Cypher, so it is the
   same weight query as C-Acc / C-Acc+Vote (accepted 1/0, or `0.7*accepted + 0.3*norm_log(score; P99=46)`).
3. **B-Acc reads the weights from Neo4j.** B proper never touches Neo4j (`test_b_no_neo4j_runtime`); only the `--rerank` path does,
   and that test still passes. Reason: the KG answer parquet has `is_accepted` but no vote score, and re-implementing the weight
   outside Cypher risks a different formula.
4. **`sim_norm` for B-Acc uses the index cosine** that B already stores. C recomputes the cosine of the same text (same model), so
   the two can differ at float level only.
5. **"Identical context" for the copy rule** = same answer ids in the same order and the same chunk text. B and C build the same
   prompt from that (prompt parity v3). The seeded record is C-0's own retrieval record plus B's generation fields, marked
   `copied_from_b`. The generator runs at the API default temperature (not 0), so a repeated call would give a different answer, and copying is a methodological choice,
   not a statement that C-0 would have generated the same text.
6. **Overlap** compares the first k = 5 items. "New" = in C-0's top-5 and not in B's top-5. "% new accepted" is averaged over the
   questions that have at least one new item (the number of such questions is in the summary); pooled values are reported too.
7. **Paired bootstrap**: questions are resampled jointly for the cell and B, 10 000 resamples, percentile 95 % interval, seed 42.
   Every metric is a ratio of sums over questions, so rates, claim-level micro rates and means share one code path.
8. **Amendment 20 says the main-cell report is descriptive only.** The new table is a separate script and does not touch
   `main_cells_report.py`; the intervals are an additional, requested analysis. Cells C-Acc and C-Acc+Vote were chosen after the
   C-v2 test results were seen (as already stated in Amendment 20), so the intervals do not turn them into pre-registered tests.

## Checked offline on existing data

- `overlap_b_vs_c.py` on B vs C-Acc (384 questions): mean Jaccard@5 0.4625, 39.8 % of C-Acc's items are new, and 100 % of the new
  ones are accepted (expected for the 1/0 weight). C-0 will be the interesting case; no C-0 retrieval exists yet.
- `six_cell_table.py` on A, B, C-Acc, C-Acc+Vote reproduces `results/main_cells_report.json` (B hallucination 0.2476 / 0.3984,
  faithfulness 0.6131, citation support 0.902, answer relevance 0.6641, context relevance 0.5104; C-Acc 0.1881 / 0.3255 ...).
  The three new cells show `n/a` until their runs and panels exist.

## Not done, and why

- **The T7 Shield volume is not mounted** in this session, so there is no FAISS index, KG workspace or Neo4j, and no retrieval could run.
- **Judge side for the new cells.** `judge_panel.py` and `secondary_panel.py` gate on the main C cells (`--allow-main-cell`); C-0 passes
  the generation gate now, but B-Acc / B-Acc+Vote runs, and the judge gates for all three, still need a small extension, plus a run
  registry status. That touches core judge files, so I left it for your decision. The registry, the dashboard and archiving are untouched.
- **Cost.** The setup report of 2026-11-04 estimates about $1.9 of DeepInfra per judged cell (hallucination + faithfulness panel $1.36,
  answer and context relevance the rest), so about $5 to $6 for the three new cells, against a ledger that was $3.555 at that time. Generation is about
  $0.21 per cell (less for C-0, which copies the identical questions). Check `python -m llm.run_registry show` before any judge run.

## Run order (nothing below has been run; each step after 2 needs your "go")

```bash
cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag"
export PY=~/.pyenv/versions/3.10.9/bin/python
export RUN_B='llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl'
```

1. Mount T7 Shield, start Neo4j `graphrag` (checklist in `docs/runbook_cacc_vote.md`, section 0).
2. **C-0 retrieval only (free) and the overlap (task 1):**
   ```bash
   ( cd llm/c_graphrag && $PY c_graphrag.py --provider openai --model gpt-4o-mini --sample-split test --n-sample 384 --seed 42 \
       --c-retrieval-version v5 --alpha 0.25 --require-grounding --uniform-trust --allow-main-cell --retrieval-only \
       --output-dir results/c0_retrieval )
   $PY llm/evaluation/overlap_b_vs_c.py --b "$RUN_B" --c llm/c_graphrag/results/c0_retrieval/<the C-0 file>.jsonl --k 5 \
       --out-dir results/overlap_b_vs_c0
   $PY llm/evaluation/c0_seed_from_b.py --b "$RUN_B" --c0-retrieval llm/c_graphrag/results/c0_retrieval/<the C-0 file>.jsonl --dry-run
   ```
3. **Generation (paid, OpenAI, needs "go").** Seed, then C-0 for the remaining questions, then B-Acc and B-Acc+Vote:
   ```bash
   # C-0: --output must be the path the full run would name itself (the run prints it as "[config] output auto-generated -> ...")
   $PY llm/evaluation/c0_seed_from_b.py --b "$RUN_B" --c0-retrieval <C-0 retrieval file> --out <C-0 output path>
   ( cd llm/c_graphrag && caffeinate -i $PY c_graphrag.py --provider openai --model gpt-4o-mini --sample-split test --n-sample 384 \
       --seed 42 --c-retrieval-version v5 --alpha 0.25 --require-grounding --uniform-trust --allow-main-cell \
       --output <C-0 output path> )
   ( cd llm/b_rag && caffeinate -i $PY b_condition_b_rag.py --n-sample 384 --seed 42 --oversample-pool 1536 --sample-split test \
       --provider openai --model gpt-4o-mini --top-k 5 --token-chunk-limit 400 --corpus kg_answers --require-citation \
       --require-grounding --leakage-mode thread --embed-model all-MiniLM-L6-v2 --rerank acc )          # then --rerank acc_vote
   ```
4. Judge panels (hallucination + faithfulness, answer relevance, context relevance) for the three new runs: needs the judge-gate extension above.
5. **Table:** write `specs.json` for the three new cells (run file and the judge files), then
   `$PY llm/evaluation/six_cell_table.py --spec specs.json` -> `results/six_cell_table/six_cell_table.md`.

## Result of step 2 (run 2026-11-18): C-0 is identical to B

C-0 retrieval-only (384 questions, `llm/c_graphrag/results/c0_retrieval/..._uniformtrust_v3_b36d6a2a50.jsonl`) vs B, k = 5:
Jaccard@5 = 1.0, 0 % new items, identical ordered context on 384 of 384 questions (`results/overlap_b_vs_c0/`).
Likely reason (from the formula, not checked in the data): with w = 1 for every answer the trust term is a constant 0.25 on B's pool items, while graph
(hop 2) and expansion candidates carry edge weights / the 0.4 cap below 1, so none of them outranks B's top-10.
Decision (2026-11-18): accept. C-0 is reported as identical to B; no generation, no judging. In the table the C-0 cell uses B's run and panels
(`results/six_cell_table/specs_c0.json`), so its difference to B is 0 by construction. `c0_seed_from_b.py` is not needed.
