# C-Acc-filter and C-Acc+Vote-filter: net-score filter on, scenario A (exploratory, post hoc)

Written 2026-11-21. Code and offline tests only; nothing here has retrieved, generated or judged anything.

**Question.** C-Acc and C-Acc+Vote keep the net-score filter off, so non-accepted answers with an upvote score `a.score < 0` can stay in the
top-5 (C-Acc 5 items in 5 questions, C-Acc+Vote 4 items in 4 questions; from the stored runs). What happens to hallucination if the
C-v2 filter is switched on: drop non-accepted answers with `score < 0`, refill by similarity (`fuse_and_rank`, `_is_negative_unaccepted`)?

**Scope.** Only the questions whose final context changes are generated and judged; every other question copies the generation and the
panel label of the base cell (same prompt, same answer, same context). Alpha 0.25 as in the main cells; nothing is re-selected.
Status: exploratory, post hoc. Not an official run, not a main run, not registered in `results/run_registry.json`; the existing run,
history, manifest and panel files of C-Acc / C-Acc+Vote are only read.

## What changed (existing behaviour and every existing config hash unchanged)

| File | Change |
|---|---|
| `llm/c_graphrag/official_params.py` | `check_main_cell_run(..., filter_cell=True)`: same frozen setup as the main cells but the net-score filter must be ON; flag `--allow-filter-cell`; returns `C-Acc-filter` / `C-Acc+Vote-filter`. The main gate still refuses filter-on. |
| `llm/c_graphrag/c_graphrag.py` | `--allow-filter-cell` (needs exactly one of `--binary-trust` / `--vote-trust` and `--keep-net-score-filter`; excludes the other cell flags). File suffix `_binarytrust-filter` / `_votetrust-filter` already existed. |
| `llm/evaluation/filter_cell_seed.py` (new) | Splits the 384 questions into unchanged / changed from a retrieval-only run; seeds the output file with the unchanged ones (`copied_from_base`). |
| `llm/evaluation/filter_cell_panel.py` (new) | `plan`, `judge` (panel-v2 / judge-v2.3, changed questions only), `report` (hallucination rate and paired bootstrap against the base cell, list of changed questions). |
| `backend/app/services/panel_results_service.py` | also reads `results/exploratory_panel/panel_exploratory_*` (hallucination panel). |
| `llm/c_graphrag/tests/test_filter_cell.py` (new) | 6 offline tests. |

## Dashboard

- The generation run writes its own line to `llm/c_graphrag/logs/run_history.jsonl` (appended; no old line is edited). History shows it as
  `C-Acc (filter-on diagnostic)` / `C-Acc+Vote (filter-on diagnostic)`, in the dev/diagnostic group (tick "show dev/diagnostic").
- The hallucination panel appears through `results/exploratory_panel/`. Check once that the panel's `run_id` matches the History row.

## Run order (nothing has been run; steps 3 and 5 need your "go")

```bash
cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag"
export PY=~/.pyenv/versions/3.10.9/bin/python
export CACC='llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl'
export CVOTE='llm/c_graphrag/results/main_cells/cacc_vote/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl'
```
Do not edit code between steps 1 and 4 (the seeded file records the commit of its first invocation).

1. **Retrieval only (free; Neo4j + T7 volume needed).** Repeat with `--vote-trust` for C-Acc+Vote.
   ```bash
   ( cd llm/c_graphrag && $PY c_graphrag.py --provider openai --model gpt-4o-mini --sample-split test --n-sample 384 --seed 42 \
       --c-retrieval-version v5 --alpha 0.25 --require-grounding --binary-trust --keep-net-score-filter --allow-filter-cell \
       --retrieval-only --output-dir results/filter_cell_retrieval )
   ```
2. **Which questions change (free).** `<R>` = the file written in step 1 (the run prints "output auto-generated").
   ```bash
   mkdir -p results/exploratory_panel/work
   $PY llm/evaluation/filter_cell_seed.py --base "$CACC" --retrieval <R> --changed-json results/exploratory_panel/work/changed_cacc.json --dry-run
   $PY llm/evaluation/filter_cell_panel.py plan --cell C-Acc --run "$CACC" --changed-json results/exploratory_panel/work/changed_cacc.json
   ```
3. **Seed and generate (paid: OpenAI, a few cents; needs "go").** `<O>` = `llm/c_graphrag/results/filter_cell/` + the file name of `<R>`.
   ```bash
   $PY llm/evaluation/filter_cell_seed.py --base "$CACC" --retrieval <R> --out <O>
   ( cd llm/c_graphrag && caffeinate -i $PY c_graphrag.py --provider openai --model gpt-4o-mini --sample-split test --n-sample 384 \
       --seed 42 --c-retrieval-version v5 --alpha 0.25 --require-grounding --binary-trust --keep-net-score-filter \
       --allow-filter-cell --output <O> )
   ```
4. **Check:** `<O>` has 384 records, the changed ones with `llm_answer`, the others with `copied_from_base`.
5. **Judge (paid: DeepInfra; needs "go").** Projection first, then run. Check `python -m llm.run_registry show` (ledger remaining).
   ```bash
   $PY llm/evaluation/filter_cell_panel.py judge --cell C-Acc --run <O> --changed-json results/exploratory_panel/work/changed_cacc.json --max-cost-usd 0.15 --dry-run
   $PY llm/evaluation/filter_cell_panel.py judge --cell C-Acc --run <O> --changed-json results/exploratory_panel/work/changed_cacc.json --max-cost-usd 0.15
   ```
6. **Report (free):** `$PY llm/evaluation/filter_cell_panel.py report --cell C-Acc --run <O> --changed-json ...` ->
   `results/exploratory_panel/filter_cell_cacc.md`.

## Assumptions and risks (please check)

1. **Resume on a seeded file has not been exercised on the C path with generation.** `c0_seed_from_b.py` uses the same mechanism, but C-0 was
   never generated. Step 4 checks the result; if `c_graphrag.py` refuses to resume, nothing paid has happened yet except the changed questions.
2. **A changed context means a new generation at the API default temperature.** The difference to the base cell mixes the filter with
   generation noise, and with 4 to 5 questions per cell the difference is not measurable. Report the list of changed questions, not only the rate.
3. **Only the hallucination / faithfulness panel is judged.** No answer or context relevance for the new cells.
4. **`score < 0` only.** `score <= 0` would change 133 (C-Acc) and 107 (C-Acc+Vote) questions (scenario B, about $1.3 to $2).
5. The filter cells are not in `main_cells_report.py` / `six_cell_table.py`; nothing there is changed.
