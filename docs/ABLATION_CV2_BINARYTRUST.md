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

Added 2026-11-04 after the panel finished. **Exploratory / post-hoc; no multiplicity correction; all p-values are
descriptive.** Hallucination panel only (panel-v2, judge-v2.3, 3 judges); answer relevance and context relevance were
not run.

### Artifacts

- Generated file (C-noTrust, 384 records, config hash `7048606315`):
  `llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl`,
  SHA-256 `158cb12415c6147ca0cc3b04df73904047edb638158721d2a8b15754ad356586` (identical before and after the panel).
- Panel: `results/ablation_cv2_panel/panel_ablation_cv2_binarytrust.jsonl` (+ `_panel.jsonl`, `_failures.jsonl`);
  1,152 of 1,152 judge records after one resume (one Qwen3-235B call had timed out; resumed once, $0.0011).
  Actual cost $1.3637 (registry status `ablation`).
- Report JSON: `results/ablation_cv2_report/ablation_report.json` (script `llm/evaluation/ablation_cv2_report.py`;
  self-check: C-v2 panel vs itself gives zero deltas and McNemar p = 1 in all strata).
- Retrieval comparison: `llm/c_graphrag/results/ablation_cv2_binarytrust_report/retrieval_comparison.json`.

### Retrieval (cheap gate)

R1 confirmed (accepted share of the top-5 72.9 % -> 77.9 %). R2 confirmed (all 128 all-accepted C-v2 questions
identical). R3 was wrong: 190 questions differ (expected ~120 or fewer); the stop rule triggered, see Amendment 1.
Mean Jaccard vs C-v2 0.835; vs B 0.463. Candidate pool size changed for 5 questions only.

### Hallucination, C-noTrust vs C-v2 (all 384, paired)

| | C-noTrust | C-v2 |
|---|---|---|
| hallucinated / not hallucinated / ABSTAIN | 60 / 259 / 65 | 59 / 249 / 76 |
| hallucination, ABSTAIN excluded | 18.8 % | 19.2 % |
| hallucination, ABSTAIN counted as failure | 32.6 % | 35.2 % |
| ABSTAIN rate | 16.9 % | 19.8 % |

- Excluded version: 300 pairs; hallucinated only in C-noTrust 35, only in C-v2 36; exact McNemar p = 1.0.
- ABSTAIN-as-failure version: 384 pairs; 42 vs 52 discordant; exact McNemar p = 0.35.
- ABSTAIN as its own outcome: abstain only in C-noTrust 8, only in C-v2 19; exact McNemar p = 0.052. **This is an
  uncorrected, exploratory hint** (one of several looks, not pre-registered as a primary test, borderline); it points
  to C-noTrust abstaining less often and is not a finding.
- Faithfulness (headline, micro: sum YES / sum rated claims, 3 judges pooled): 0.5781 vs 0.5799. Paired bootstrap on
  the per-question pooled ratio (used for the bootstrap only; 311 questions, 10,000 resamples, seed 20261103):
  mean difference (C-noTrust - C-v2) -0.0019, 95 % interval [-0.025, +0.022].

### Strata (post-hoc, defined by the retrieval comparison)

| | identical context (194) | different context (190) |
|---|---|---|
| hallucination, ABSTAIN excluded (C-noTrust vs C-v2) | 20.6 % vs 18.6 % | 17.0 % vs 19.7 % |
| discordant pairs, excluded version | 19 vs 18 (McNemar p = 1.0) | 16 vs 18 (p = 0.86) |
| McNemar p, ABSTAIN as failure | 1.0 | 0.18 |
| ABSTAIN only in C-noTrust vs only in C-v2 | 5 vs 9 (p = 0.42) | 3 vs 10 (p = 0.09) |
| faithfulness bootstrap difference [95 % interval] | -0.013 [-0.046, +0.022] | +0.009 [-0.023, +0.042] |

**Noise-floor note.** The identical-context stratum received the same contexts in both runs, yet 37 of its 151 usable
pairs (about a quarter) disagree on hallucination between the runs: this is generator + judge variation alone. The
different-context stratum shows the same size of disagreement (34 of 149 pairs), and its 2-to-3-point rate difference is
smaller than that noise. Differences of this size cannot be attributed to the retrieval change.

### Reading against the hypotheses

- **E1** (hallucination of C-noTrust not lower than C-v2): the point estimate is nominally the opposite (18.8 % vs
  19.2 %; 32.6 % vs 35.2 % with ABSTAIN as failure), but not significant in either version and inside the noise floor.
  No evidence either way on the added value of upvotes + reputation.
- **E2** (faithfulness): no clear difference (interval contains zero). Answer relevance and context relevance: not run.
- **E3** (noise stratum as reference): not run as a sampled stratum; the full identical-context stratum (194) serves as
  the reference, see the noise-floor note.

### Limitations

- The contrast measures only the added value of upvotes + author reputation over the binary accepted status, inside the
  C-v2 pipeline. It is not the total effect of trust and not the effect of the graph.
- The variant was chosen after the C-v2 test results were seen: exploratory. KG coverage still carries community
  curation (which questions and answers exist, which answer is accepted).
- Low sensitivity: with this many pairs and this noise floor only large differences would be detectable.
- Pool-size shifts from the binary 2-hop LIMIT-50 ordering affected 5 questions; the net-score filter is off, so 5
  negative-score non-accepted items entered a top-5 (the filter-on diagnostic changes 5 of 384 questions).
- Hallucination panel only; strata are post-hoc; no multiplicity correction.
