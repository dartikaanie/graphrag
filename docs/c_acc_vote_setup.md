# C-Acc+Vote: setup report (before any generation or judge run)

Written 2026-11-04. Nothing in this report generated answers or called a judge. Not committed.
**C-Acc** = run `C-92b3dad87c` (formerly C-noTrust, binary answer weight). **C-Acc+Vote** = new mode, not yet run.

## 1. C-Acc manifest (`C-92b3dad87c`, config hash `7048606315`)

Source: `llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_..._binarytrust_v3_7048606315.jsonl.manifest.json`.

| | |
|---|---|
| alpha | 0.25 (inherited from the C-v2 dev-large selection; never selected for the binary weight) |
| retrieval version | v5 (anchors from B's answer search, B pool 10, hop-1/2, expansion n=3 cap 0.4, fusion pins 1.0 / 0.0 / 0.4) |
| net-score filter | off (`v5.filter = "none"`, `a.score` not read) |
| answer weight | `accepted = 1.0 else 0.0` |
| tie-break | final ranking `(-final_score, answer_id asc)` (`c_graphrag.py` ~1131); queries `ORDER BY a.id ASC`; 2-hop `ORDER BY edge_weight DESC, a.id ASC LIMIT 50` |
| n / seed / sample | 384 / 42 / frozen test list; leakage `thread`; grounding on; prompt v3; gpt-4o-mini |
| git commit | `72d385d85e9efd802fd49c7e19d986e63ed2f3af`, `dirty = true` (only the run-history append and the run's log file) |
| registry status | `ablation` (not official) |

## 2. New mode `--vote-trust` (C-Acc+Vote)

Weight: `w = 0.7 * [accepted] + 0.3 * norm_log(a.score; P99_A)`, `norm_log = clip(log1p(max(score, 0)) / log1p(P99), 0, 1)`,
`P99_A = 46.0` (Amendment 6). No reputation / author term; `a.trustScore` is not read; net-score filter off, as in C-Acc.

Files changed (existing modes unchanged; all new parameters default off):
- `llm/c_graphrag/c_graphrag.py`: constants `VOTE_P99_A`, `VOTE_W_ACCEPTED`, `VOTE_W_VOTES`; `_vote_norm_cypher`; `_qa_weight_cypher(rel_var, binary, vote)`;
  `vote_trust` threaded through `traverse_graph` (1-hop and the 2-hop product `r2.weight * w`, incl. its `LIMIT 50` ordering), `fetch_answer_pool`,
  `semantic_expansion`, `process_sample`, `build_config` (adds `vote_trust: true` and the `v5` weight text only when on), `build_output_path` (`_votetrust`),
  CLI `--vote-trust`, manifest and run-history keys. Mutually exclusive with `--binary-trust`; v5 only. **The test-split gate is not wired**
  (the CLI refuses `--vote-trust` with `--sample-split test`; see section 6).
- `llm/c_graphrag/tests/test_cvote.py` (new): 8 tests.

Checks (all pass):
- C-v2 hashes `dc94ff58f6` / `a1c5494fee` and the C-Acc hash `7048606315` are unchanged; the existing weight queries are byte-identical.
- The Cypher weight equals `01_data_cleaning/trust_formulas.norm_log` numerically on 24,000 sampled answers (max abs diff < 1e-9), including scores -26, 0, 45, 46, 47, 6095.
  The log-normalisation is reproduced inside the Cypher query and tested against the Amendment 6 function; it is not imported at run time.
- Over the whole KG: accepted weights lie in [0.7, 1.0], non-accepted in [0.0, 0.3], all within [0, 1]. So **an accepted answer always outranks a
  non-accepted one in weight**. In the final score (`0.75 * sim_norm + 0.25 * w`) similarity can still reorder them, exactly as in C-Acc.
- No query in vote mode contains `trustScore`, `reputation` or `AUTHOR_TRUST`.
- Regression: the earlier live default-equivalence tests (C-v2 retrieval equals stored records; C-Acc weights 0/1) and the offline C tests still pass
  (`19 passed`); the two `test_stage1_sweep` failures are pre-existing (controls-summary gate), unrelated.

## 3. Alpha selection on dev positions 385-434 (retrieval-only runs done; judged metric NOT run)

Runs: `--sample-split dev --n-sample 50` (positions 385-434), v5, alpha 0 / 0.1 / 0.25 / 0.5, both arms, retrieval-only, leakage `thread`,
outputs under `llm/c_graphrag/results/cacc_vote_alpha_select/{cacc,cacc_vote}/` (16 files incl. manifests). **Alpha-0 sanity check: both arms
identical on 50 of 50 questions (ordered).**

Free metrics (no judge):

| alpha | C-Acc % accepted items | C-Acc+Vote % accepted items | top-5 overlap Acc vs Acc+Vote | identical contexts (of 50) |
|---|---|---|---|---|
| 0 | 40.4 | 40.4 | 1.000 | 50 |
| 0.1 | 67.6 | 65.2 | 0.956 | 11 |
| 0.25 | 76.4 | 72.4 | 0.920 | 8 |
| 0.5 | 93.6 | 82.8 | 0.852 | 5 |

**The pre-registered metric cannot be computed without judge calls.** Stage 1 of the rule (Amendment 19, `docs/DEVLARGE_ALPHA_SELECTION.md`) is
context relevance (ctxrel-v2, panel-v2, 2-of-3): primary = share of questions with >= 1 RELEVANT item, margin 2 pp; secondary = mean panel score,
margin 0.02; alpha 0 is a reference and not eligible; **ties go to the smaller alpha**; the two best eligible alphas advance. No panel labels exist for
these dev positions (the stored panel labels are for dev-large 435-584), so the 8 runs need judging of **405 unique (question, answer, text) triples**
(about $0.22 on DeepInfra, see section 5). The existing entry point `llm/evaluation/devlarge_alpha_stage1.py` is hard-wired to dev-large / 150 questions /
one arm per call, so I would add a small separate runner for this dev set (new file; the existing script stays untouched).

Two things you should know before approving that spend:
1. In Amendment 19 stage 1 only *advances two alphas*; the final alpha (0.25) was then chosen in **stage 2** (generation + hallucination panel on
   150 answers per alpha). A retrieval-only run can apply stage 1 only. I propose to read "the alpha picked by the pre-registered rule" as the stage-1
   winner, with the tie-break to the smaller alpha, and to report the runner-up. Tell me if you want stage 2 (paid generation + panel) instead.
2. The older dev-set rule (Amendment 10, positions 385-434, single judge) breaks ties toward the **larger** alpha; Amendment 19 toward the smaller.
   I used the Amendment 19 rule (it is the one written for v5).

Stop rule (your task 4): not yet evaluable (needs the judged table). If the shared alpha is not 0.25, or any code path used by C-Acc changes, I stop.
So far no C-Acc code path changed.

## 4. C-Acc evaluation parts that are incomplete

- **Answer relevance: not run** (planned cost about $0.20: 384 answers x 3 judges; C-v2's ansrel cost $0.203).
- **Context relevance: 53 of 1,920 items have no panel vote** (1,867 judged). They show up on the dashboard only because 1,867 triples were
  already judged for C-v2; the 53 missing triples cost about $0.03 (about $0.00055 per triple for 3 judges).
- Hallucination panel and faithfulness/citation: done (cost $1.3637).

## 5. Estimated API cost

| item | provider | estimate |
|---|---|---|
| finish C-Acc: answer relevance (384 x 3) | DeepInfra | $0.20 |
| finish C-Acc: 53 missing ctxrel triples | DeepInfra | $0.03 |
| ~~alpha selection: 405 triples x 3 judges~~ | | skipped by decision (alpha = 0.25 inherited from the C-v2 dev-large selection) |
| C-Acc+Vote generation (384) | OpenAI | $0.21 |
| C-Acc+Vote hallucination + faithfulness panel | DeepInfra | $1.36 (C-Acc actual $1.3637) |
| C-Acc+Vote answer relevance | DeepInfra | $0.20 |
| C-Acc+Vote context relevance, new triples only | DeepInfra | about $0.10 (about 10% new triples vs triples already judged; worst case, all 1,920 new, $1.05) |
| **DeepInfra total** | | **about $1.9** (about $2.1 with a 10% buffer); remaining ledger $3.555 |
| **OpenAI total** | | **about $0.21** |

Estimates come from stored per-call costs of the C-v2 and C-Acc panels, not from `cost_projection.py` (no ablation row for these parts yet);
exact figures come from `judge_panel.py --dry-run` once the run file exists, as before.

## 6. Housekeeping: not done yet, and why

I did not change the registry or archive anything.
- **Registering C-Acc+Vote as "official" and reclassifying C-Acc as official is a design decision, not housekeeping.** The official design
  (Amendments 14/16: A, B-grounded, one C, D-grounded) is frozen with retrieval v4 and `official_params.json`; `run_registry.expected_generation_config("official")`
  would refuse a v5 run. C-Acc was also chosen after the C-v2 test results were seen (its own pre-registration says "exploratory, never official"). Calling
  both "official" needs a written amendment in `docs/DECISION_C_SCORING.md` (what changes in the official matrix, and a note that the variants
  were chosen after seeing test results), plus a code change to the registry gate and a gate for `--vote-trust` on the test split. I can prepare that
  amendment text for your approval, or keep both as non-official labelled cells. Please decide.
- **Archiving C-v2 (`C-086646808d`)**: `archive_results.py` moves files (not deletes) and rewrites path maps used by the History and Panel pages; the
  C-v2 post-hoc report and the dashboard point to its current paths. I would do it with you present, after the new run is registered.
- **Dashboard paths**: `panel_results_service.py` already reads only explicit directories (`HALL_PANEL_DIR`, `SECONDARY_DIR`, `POSTHOC_DIR`,
  `ABLATION_DIR`). C-Acc+Vote would need its own explicit directory entry. No recursive globs were added.

## 7. Update (decision after this report)

Alpha-selection judging is skipped; alpha = 0.25 for both conditions, inherited from the C-v2 dev-large selection. The amendment draft is
`docs/AMENDMENT_CACC_CACCVOTE_DRAFT.md`. Sections 3 and 6 above are superseded accordingly; the dev retrieval-only runs are kept but unused.

## 8. Waiting for you (original)

1. Approve the alpha-selection judging (about $0.22, 405 triples, panel-v2 ctxrel-v2, new runner file) and the reading of "pick" in section 3.
2. Decide the "official" question in section 6.
3. Only then: explicit "go" for generation + panel on n = 384.
