# Alpha selection for C-v2 on dev-large (Amendment 19)

**Status: post-hoc, exploratory.** Recorded 2026-10-31 under Amendment 19 of `docs/DECISION_C_SCORING.md`. alpha is chosen on
dev-large (positions 435-584 of the frozen permutation, 150 questions, `llm/sample_ids/devlarge_ids_v1.json`), with v5 retrieval
(`c_retrieval_version = "v5"`). No test-sample question was used. The selection is **not evidence of an effect of trust** (as in
Amendment 10): it picks the better of two values on a development set.

## Stage 1: context relevance (ctxrel-v2, panel-v2, 2-of-3)
Retrieval-only runs for alpha 0, 0.1, 0.25, 0.5; 1,104 unique (question, answer, text) triples judged once and shared.
Source: `results/devlarge_alpha_stage1/stage1_report.md` (+ `.json`). Unusable records: 0.0% for each judge.

| alpha | questions with >= 1 RELEVANT | primary | mean ctxrel score | items |
|---|---|---|---|---|
| 0 (reference, not eligible) | 75/150 | 50.0% | 0.345 | 750 |
| 0.1 | 76/150 | 50.7% | 0.345 | 750 |
| 0.25 | 75/150 | 50.0% | 0.335 | 750 |
| 0.5 | 74/150 | 49.3% | 0.323 | 750 |

Rule (Amendment 19): alpha 0 is not eligible; primary margin 2 percentage points, secondary margin 0.02; ties go to the smaller
alpha; the two best eligible alphas advance. All eligible alphas are within 2 pp on the primary and within 0.02 on the secondary,
so **0.1 and 0.25 advance by tie -> smaller alpha** (alpha 0.5 is the one left out). The per-judge detail in the report is
descriptive and did not affect the selection.

## Stage 2: hallucination (panel-v2, grounding on, 150 answers each)
Source: `results/panel_devlarge_stage2.jsonl` and `results/panel_devlarge_stage2_panel.jsonl`.

| alpha | hallucinated, ABSTAIN excluded (primary) | hallucinated, ABSTAIN counted as failed (secondary) | ABSTAIN |
|---|---|---|---|
| 0.1 | 29/124 | 55/150 | 26 |
| 0.25 | 22/129 | 43/150 | 21 |

Difference: 7 answers on the primary and 12 on the secondary; both exceed the margin of 3. **alpha\* = 0.25** by the primary
criterion (fewer hallucinated answers), so the tie-break to the smaller alpha does not apply. Recorded as `alpha_c_v2 = 0.25` in
`llm/c_graphrag/c_v2_params.json` and in the `c_v2_params` block of Amendment 19.

## Interpretation
- Selected on dev-large; no test-sample question was used.
- Not evidence of an effect of trust or of C-v2 being better than B or C: it chooses between two alphas.
- The C-v2 test cell (n = 384, frozen test ids, v5, alpha 0.25, grounded, leakage thread) is a post-hoc, exploratory cell
  (Amendment 19, "Evaluation on the test sample"); it is registered as status `post-hoc` and is never part of the official report.

## Cost (as booked)
- DeepInfra ledger, `dev-stage2` entries: stage 1 `ctxrel_panel_devlarge_stage1.jsonl` **$0.622373**; stage 2
  `panel_devlarge_stage2.jsonl` **$1.084334**; total $1.706707.
- Generation (OpenAI gpt-4o-mini, not in the DeepInfra ledger), from `usage_full` at list price: alpha 0.1 $0.0851, alpha 0.25 $0.0863.
