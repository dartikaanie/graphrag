# C-noTrust: C-v2 without the continuous trustScore (exploratory ablation)

Pre-registration written 2026-11-03 at commit `435373c`, **before any C-noTrust retrieval, generation or judge output
existed**. Everything below the "Results" heading is added later; nothing above it is edited after the first
C-noTrust output except to fix typos (any such fix is listed at the end, with its date).

## Status and limitations

- **Exploratory / post-hoc.** The variant was chosen after the C-v2 test results (Amendment 19 post-hoc cell) were
  seen. It is not an official run, is registered with status `ablation`, and never enters the official report.
- **What the contrast measures:** only the added value of upvotes + author reputation (both inside `a.trustScore`, and
  the net score `a.score`) *over the binary accepted status*, inside the C-v2 pipeline. It does **not** measure the total
  effect of trust (accepted status stays), nor the effect of the graph.
- **KG coverage still carries community curation** (which questions/answers exist in the KG at all, and which answer
  is accepted, are community decisions).
- **Pool-size shifts.** The 2-hop query keeps its `ORDER BY edge_weight DESC, a.id ASC LIMIT 50`, now on the binary
  weight. Where that limit binds, the set of 2-hop candidates can change, and since `sim_norm` is min-max over the
  whole pool, scores of unchanged candidates can shift too. "Identical context" is therefore only an approximate lower
  bound on generator + judge noise. Pool-size changes are counted (`candidate_pool_size`) and reported.

## Variant definition (only this factor differs from C-v2)

| | C-v2 (`dc94ff58f6`) | C-noTrust (`--binary-trust`) |
|---|---|---|
| answer weight, `HAS_ACCEPTED_ANSWER` | 1.0 | 1.0 |
| answer weight, `HAS_ANSWER` (not accepted) | `a.trustScore` | 0.0 (constant; still a candidate) |
| used in | B pool, 1-hop, 2-hop product + its LIMIT-50 ordering, expansion proxy (cap 0.4) | same places, binary weight |
| net-score filter (not accepted and `a.score < 0`, refill by similarity) | on | **off** (`a.score` not read) |

Unchanged: v5, alpha = 0.25, n_anchor = 3, B pool 10, top_k = 5, hop-1/hop-2 incl. `r2.weight`, semantic expansion
(n = 3, cap 0.4, require-answer), fusion pins 1.0 / 0.0 / 0.4, grounding on, prompt v3, gpt-4o-mini, seed 42,
leakage `thread`, `use_author_trust` off, `accepted_only` off, test sample n = 384 (frozen sample-ID list).

A **filter-on diagnostic** (binary weight, net-score filter kept) is run retrieval-only, never generated or judged.

## Definitions

- **Context** of a question = the ordered list of `answer_id`s in `retrieved_context` (what the generator sees; the
  chunk text of an answer id is fixed).
- **Identical (ordered)** = the C-noTrust list equals the C-v2 list element by element. **Identical (set)** = same
  set of answer ids. **Differing** = not identical (ordered); order-only changes count as differing because the
  prompt changes.

## Hypotheses and expected direction (written before any output)

Retrieval (cheap gate):

- **R1.** Share of accepted answers in the top-5 rises above C-v2's 72.9 %. Reason: accepted scores are unchanged and
  every non-accepted score drops by 0.25 * trustScore.
- **R2.** The 128 C-v2 questions whose top-5 is all accepted keep an identical (ordered) context, except where the pool
  changed (2-hop limit) -- expected to be rare (C-v2 has 8 hop-2 items in 1,920).
- **R3.** Differing questions come from the 256 questions with >= 1 non-accepted item; expected ~120 or fewer.
- **R4.** Mean `a.trustScore` and mean `a.score` of the selected answers drop; some negative-score answers enter the
  top-5 (they were filtered in C-v2).
- **R5.** Jaccard vs B changes little (the B pool is the same; non-accepted items are now ranked by similarity only).
- **R6.** Retrieval latency within noise of C-v2.

End-to-end (only after confirmation; on the judged subset, see below):

- **E1 (main).** Hallucination rate of C-noTrust is **not lower** than C-v2's (trust-weighting theory: upvotes and
  reputation help); expected difference small. Tested two-sided.
- **E2.** Faithfulness and answer relevance: no clear difference expected. Context relevance: no clear difference
  expected (non-accepted items are now chosen by similarity, accepted items unchanged).
- **E3.** The discordance rate in the noise stratum (identical context) is the reference for how large a
  differing-stratum difference must be to mean anything.

## Judging scope (fixed now)

- The generator runs on all 384 questions (the registry requires a complete file; cost ~ $0.21).
- Judged (hallucination panel, answer relevance, context relevance): every **differing** question plus a **noise
  stratum** of identical (ordered) questions.
- **Noise stratum rule:** take the identical (ordered) question ids, sort ascending, draw
  `random.Random(20261103).sample(ids, min(60, len(ids)))` (Python standard library). Seed `20261103` is fixed here.
- Context relevance reuses every (question, answer, text) triple already judged by the official or the post-hoc C-v2
  ctxrel panel.
- **Stop rule:** if more than **180** questions differ (1.5 x the expected ~120), stop and report before any generator
  or judge call. In any case nothing is generated or judged before explicit confirmation.

## Analysis plan (exploratory)

Paired C-v2 vs C-noTrust, on the judged questions, reported separately for the differing set, the noise stratum, and
both pooled:

- hallucination, two versions: ABSTAIN excluded (pairs where either side abstains dropped) and ABSTAIN counted as a
  failure; ABSTAIN rate as its own outcome;
- exact McNemar (two-sided) on the paired binary outcomes;
- paired bootstrap, 10,000 resamples, seed 20261103, 95 % percentile interval, for faithfulness, answer relevance and
  context relevance (question-level means);
- no multiplicity correction; all p-values are descriptive.

## Amendment 1 (2026-11-04): stop rule triggered, scope changed

Retrieval-only on the test sample (commit `5a1076a`, C-noTrust `7048606315`, filter diagnostic `3a1de71feb`) gave
**190 differing questions (> 180)**: the stop rule above triggered and generation/judging was held until the owner
decided. Decision (2026-11-04), which **supersedes the "Judging scope" section above**:

- Generate all 384 questions.
- Judge **all 384** with the **hallucination panel only** (3 judges). **No noise stratum** (the seed `20261103` /
  60-question draw is dropped; the differing / identical split of the retrieval comparison is instead used as a
  *post-hoc analysis stratum* on the full 384).
- **Answer relevance and context relevance are not run** for now; the bootstrap analyses of answer relevance and
  context relevance in the analysis plan are therefore not performed. Faithfulness comes from the hallucination panel.
- Stages: generation, then (after confirmation of the generation result) the panel. DeepInfra budget for this ablation: $3.
- Report after the panel: hallucination (ABSTAIN excluded and counted as failure), ABSTAIN rate, exact McNemar vs C-v2,
  paired bootstrap for faithfulness, identical-vs-different-context strata.
- Hypotheses R1-R6 and E1 are unchanged; they were written before any output. R3 (~120 or fewer differing) was wrong
  (observed 190).

## Results

(not yet available)
