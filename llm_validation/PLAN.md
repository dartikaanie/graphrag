# LLM-as-a-Judge Validation — Stage A Plan

Study configuration (current): 30 base questions, 120 variants (60/30/30), 3 judges, 2 runs, 5 pilot questions (120 calls), 600 remaining, 720 total. Sections written for earlier, larger designs were updated to these numbers. Original Stage A status: **Stage A only.** No implementation code, no installs, no API calls were made. Stage B starts only after approval of the decisions in section 12.

Source instruction: `llm_as_judge_validation/intruction.md`. The instruction names the output directory `llm_validation/`, so all new work goes there. The instruction file sits in `llm_as_judge_validation/`, and I left it untouched.

Everything below is read from the repo as of today. Items I could not confirm are marked **UNVERIFIED**.

---

## 1. Headline findings (read these first)

1. **The judge is reference-grounded, not reference-free.** Every judge call receives the accepted Stack Overflow answer as `### REFERENCE ANSWER`. Verdicts are decided against that reference plus "well-established fact". Rule #5 of judge-v2.3 requires SUPPORTED/CONTRADICTED evidence to quote `[R]`. This is the main design problem for controlled injection (section 6).
2. **Panel = panel-v2**, not the panel-v1 listed first in `judge_panel_config.py`. The judges are Llama-3.3-70B-Instruct-**Turbo** (FP8, not plain Llama-3.3-70B), DeepSeek-V3.2 (`reasoning_effort: none`) and `Qwen/Qwen3-235B-A22B-Instruct-2507`. The judge-id used in data files is `qwen3-235b`. The prompt is `judge-v2.3`, the parser is `pv2.3-1`, blinding is `blind-v3`, and aggregation is 2-of-3 median.
3. **Methods 2–4 can run at zero API cost** on existing data. Existing analysis code is script-style and mostly reusable by import. Several T-functions take no arguments and write to fixed paths (section 3), so an adapter is needed.
4. **The SORD pool is large** (270,020 eligible questions with accepted answers after the split exclusions). Sample size is not the constraint. The constraint is **independent verification of 30 questions × 4 variants without Docker**. Docker is not installed, and the instruction requires an isolated, resource-limited sandbox (section 7).
5. **Dataset exclusion is wider than "384 + dev".** The repo has four frozen splits: test 384, dev 50, devlarge 150 and confirm 384. Devlarge and confirm were used for alpha selection and confirmation. I propose excluding all four (968 ids) plus the 60 calibration items' questions (section 5).
6. **Estimated cost of the 720 judge calls is under about $1**, from the official runs' cost per call (section 10). This is an estimate, not a quote.

---

## 2. Reusable components

| Need | Existing implementation | Notes |
|---|---|---|
| Judge clients | `llm/evaluation/judge_clients.py`, `judge_panel.make_clients()` | Reads `DEEPINFRA_API_KEY` from `.env`. Reuse unchanged. |
| Panel config | `judge_panel_config.py`: `PANEL_V2_JUDGES`, `PANELS["panel-v2"]` | Model ids, prices, `extra_body`, `expected_served_model` live here. |
| Prompt | `judge_prompt_v2_3.py` (builds on `judge_prompt_v2_2.py`): `SYSTEM_PROMPT`, `build_messages`, `parse_judgment_v2_3` | Frozen. Do not edit. |
| Request | `judge_consistency.request_payload`, `judge_panel.call_judge` | temperature 0.0, max_tokens 2000, `response_format={"type":"json_object"}`, `extra_body` per judge. |
| Retry | `judge_panel_config.MAX_RETRIES = 2`; `call_judge` retries on network error or parse failure | Already bounded. |
| Labels | `FAKTUAL / HALUSINASI_SEBAGIAN / HALUSINASI_PENUH / ABSTAIN` (+ `HALUSINASI_SEVERITY_UNSPECIFIED`) | Constants in `judge_panel_aggregate.py`. |
| Binary mapping | hallucinated = SEBAGIAN or PENUH (or UNSPECIFIED); `judge_binary.py`; `judge_panel_aggregate.panel_category` | Rate = hallucinated / (N − ABSTAIN). |
| Panel aggregation | `judge_panel_aggregate.aggregate_labels(judge_labels, "panel-v2")` | Pure function. Reuse directly. |
| Caching / resume | `judge_consistency.py` (one output file per run and cell; resume reads only that file); `judge_panel.run_tasks` | Pattern is reusable; I will mirror its per-run file isolation. |
| Parity guard | `judge_consistency.ParityError`: final prompt must hash (`messages_sha256`) to the official record's | Used for existing data. Cannot apply to synthetic items (no official record). |
| Agreement metrics | `judge_consistency_extra.py`: `alpha_stat`, `ac1_stat`, `fleiss_stat`, `cohen`, `mcnemar`, `holm`, `ci` | Reusable by import. |
| Bootstrap / stats | `judge_consistency_extra.py` (item bootstrap in T5/T6/T8), `judge_consistency_extra2.py` (`group_boot_diff`, `sign_flip_p`), `_stats_common.py` (`cliffs_delta`, `holm_correction`) | See limits below. |
| LOJO | `judge_consistency_extra.t5` (`extra_T5_leave_one_judge_out.csv`, `aggregate_two_binary`) | Official-rule reproduction. |
| Sample ids | `llm/sample_split.py` (`load_frozen_ids`, `ids_sha256`), `llm/sample_ids/*.json` | Hash-verified lists. |

### Not found in the repo
- **Rogan–Gladen, grouped-CV shortcut check, cluster bootstrap by question.** New code is needed.
- **Gwet's AC2** and ordinal Krippendorff alpha. I saw `ac1_stat` and `alpha_stat`. I did not confirm that `alpha_stat` is nominal-only, so ordinal variants are likely new. **UNVERIFIED.**
- **A sandbox.** No Docker. See blocker B1.

---

## 3. Existing analysis code — reuse assessment

| File | Contents | Reusability |
|---|---|---|
| `judge_consistency_analysis.py` (263 lines) | `load(runs)`, `rate`, `fleiss`, `analyse`, `write_all`. It writes `summary.md`, `rates.csv` and similar. | `load` and `rate` are importable. `JUDGES` and `CELLS` are module constants, so I can only use it as-is for the existing five cells. For synthetic data I need an adapter that feeds the same label dict shape. |
| `judge_consistency_extra.py` (806 lines) | T1–T9. The statistic functions (`alpha_stat`, `ac1_stat`, `fleiss_stat`, `cohen`, `mcnemar`, `holm`, `ci`) are pure. `t1`…`t9` take a pre-built array dict `Y` from `load_arrays()`. | Pure functions import cleanly. `t1`…`t9` write to fixed paths through `save_csv`. Fine for the regression check (point `OUT` at a scratch dir). For the injection dataset I will wrap the pure statistic functions rather than call `t1`…`t9`. |
| `judge_consistency_extra2.py` (476 lines) | T10–T12. | `group_boot_diff` is clustered by group, which helps with the cluster bootstrap. T10–T12 depend on answer length and risk-coverage over the five existing cells, so only the generic helpers are reusable. |
| `results/judge_consistency/analysis_3runs/` | 35 CSVs plus `summary.md` and `tables.tex`. | Read-only regression references. |

**Limitation:** the T-functions write to hard-coded output directories and rely on module globals. I will not edit them. The adapter under `llm_validation/common/existing_analysis_adapter.py` will import the pure functions, and call `t1`…`t9` with the output path redirected, only if I can do it without editing the originals. If that cannot be done cleanly, I will recompute the regression numbers with the imported pure functions and compare them with the CSVs.

---

## 4. Existing experimental data

- **Official test set:** `llm/sample_ids/test_ids_v1.json`, 384 ids, positions 1–384, hash-verified.
- **Dev:** `dev_ids_v1.json` (50, positions 385–434). **Devlarge:** `devlarge_ids_v1.json` (150, 435–584). **Confirm:** `confirm_ids_v1.json` (384, 585–968).
- **SORD source:** `QUESTIONS_PARQUET` and `ANSWERS_PARQUET` from `.env` (`questions_raw_union.parquet`). They sit on an external volume (`/Volumes/T7 Shield/...`), which is currently mounted. The questions table has 2,685,814 rows, all distinct ids.
- **Cells (condition ids):** `A`, `B-Vec`, `B-Acc`, `C-Acc`, `C-Acc+Vote`, mapped to answer files and official judge files in `judge_consistency.CELLS`. Alignment key is `question_id`, plus `judge_id` and `prompt_version == "judge-v2.3"`.
- **Official Run 1:** the files listed in `CELLS` (for example `panel_official_R1_judge-v2.3.jsonl`).
- **Runs 2 and 3:** `results/judge_consistency/run_2/` and `run_3/`, one file per cell, with `*_failures.jsonl` for failures. Run 3 has no failures file for A, B-Vec, B-Acc or C-Acc, and run 2 has one for every cell, so failure coverage is uneven.
- **Parity of the three runs:** the design of `judge_consistency.py` aborts unless the final prompt's `messages_sha256` matches the official record. That gives identical prompts, answers and contexts by construction. I will re-verify it in the regression stage and will not rely on the docstring alone.
- **Existing summary** says "Run 1 vs official results: 0 differing items" in all five cells.

**Duplicates and missing records:** I did not run a full audit in Stage A. It is the first Stage B task (`data_loader.py`, which counts missing, duplicated and inconsistent records and fails loudly).

---

## 5. Dataset exclusion strategy and candidate pool

Eligible pool = SORD questions that have an accepted answer present in `ANSWERS_PARQUET` (the repo's own candidate rule), minus:

| Excluded set | Count | Source |
|---|---:|---|
| Main test | 384 | `test_ids_v1.json` |
| Dev | 50 | `dev_ids_v1.json` |
| Devlarge (alpha selection) | 150 | `devlarge_ids_v1.json` |
| Confirm | 384 | `confirm_ids_v1.json` |
| **Total split ids** | **968** | |
| Calibration questions (60 items, ids `CAL-001`…) | up to 60 | `llm/evaluation/annotation/calibration/`, `calibration_runs.json` |
| Annotation / confirmation keys | TBD | `annotation/` |

Measured today: **270,020** questions have an accepted answer present and are outside the 968 split ids. Calibration, near-duplicate and token-filter exclusions are not yet applied. The calibration items are keyed `CAL-NNN`, so I still have to map them to question ids. I will do that mapping in Stage B and report the final count.

**Near-duplicate handling:** `01_data_cleaning/6_postlinks_to_sord.py` ingests Stack Exchange PostLinks. I will use duplicate-type links (`LinkTypeId` 3) in the SORD graph, if present, to drop candidates linked to any excluded question, and I will report exclusions separately from topic-only overlap. Whether the graph or `PostLinks.xml` is available locally is **UNVERIFIED**.

**Topic skew (tag counts among the 270,020, before verifiability filtering):** java 26,248; javascript 26,339; python 18,661; c# 18,123; c++ 9,261; sql 5,216. SORD is not Python-dominated, but the verifiable subset will be. Sandbox-executable verification favours Python, shell and pure-logic questions, so the selected questions will skew that way. I will report it and will not claim representativeness (instruction 3.3).

**Feasibility of 30 verified base questions:** the pool is large enough. Feasibility depends on how many candidates are verifiable under a safe sandbox. I expect it to be feasible only if the per-question verification effort (sections 7 and 11) is accepted.

---

## 6. Judge input contract — and the main design risk

Each judge receives (from `USER_TEMPLATE`):

```
### QUESTION      Title / Tags / Body
### REFERENCE ANSWER (accepted on Stack Overflow)
### RETRIEVED CONTEXT          ([K1]..[K5] or "no retrieved context")
### CITATIONS IN THE CANDIDATE ANSWER
### CANDIDATE ANSWER           (blind-v3: system-identifying markers removed)
```

Body, reference and candidate are truncated to `MAX_CHARS_EACH`. The system prompt is `judge-v2.3`.

**Risk R1 — text matching.** The judge decides against the reference. If V1 and V2 paraphrase the accepted answer, a high "FAKTUAL" rate shows reference matching, which proves little. If V3 and V4 contradict the reference, detection may reflect "disagrees with the reference" and not "is false". The instruction asks me to prevent this.

**Risk R2 — the reference is not ground truth** (3.8). The judge's rubric explicitly says a different but valid approach is not an error.

**Proposed handling (needs your approval, section 12, D1):**
- Keep the contract identical to the main experiment: same template, the real accepted answer as reference, no retrieved context (as in condition A, `has_context=False`). This keeps validity comparable to the main study.
- Choose base questions where the accepted answer's key claim is **independently verifiable** and the accepted answer is **consistent with that verification**. V1 is then a verified-correct answer. V3 and V4 contradict the verified fact **and** the reference, so the error is real and not only a disagreement with the reference.
- Add a **reference-independent control arm:** a small set of items where the accepted answer is outdated or wrong (verified), plus correct candidates that differ from the reference. This tests whether judges follow the reference or the facts. It needs extra verification effort and is optional. I am not adding it to the 720 calls without approval.
- Report the contract difference in the final report: the main study judges real answers against a reference. The injection study judges synthetic answers against the same reference, so it cannot isolate "reference-free" validity.

No label, category, variant id or evidence enters the judge input. Ground truth is stored in separate files, and the judge input builder takes only `{question fields, reference, candidate}`.

---

## 7. Ground-truth verification — feasibility and blockers

- Needed: an isolated, resource-limited sandbox. **Docker is not installed** and I did not install anything. Options: (a) macOS `sandbox-exec` plus `ulimit` and a temp venv, with no network (weaker isolation, fine for pure-stdlib Python); (b) you install Docker or Podman; (c) restrict v1 verification to deterministic checks that need no execution: signature and existence checks via `inspect` and `hasattr`, and version-pinned docs. Decision D2.
- Python library checks need pinned versions. Installing library versions needs your permission (no installs without approval).
- The evidence schema follows 3.8: base question id, claim, expected, actual, method, language version, library version, doc reference, result.
- **Verification cost is mostly human/agent effort, not API cost.** Writing verified V1–V4 for 30 questions means 30 reference checks plus 120 answer checks. Doing this with zero LLM calls means I author the variants deterministically from templates, which limits fluency and variety. D3 asks whether LLM-assisted construction is acceptable.
- `allow_llm_assistance: false` in the proposed config is consistent with deterministic construction.

---

## 8. Judge configurations (resolved from the repo, not invented)

| Judge id | Model sent | Reasoning | Price in/out per 1M |
|---|---|---|---|
| `llama` | `meta-llama/Llama-3.3-70B-Instruct-Turbo` (FP8) | n/a | 0.10 / 0.32 |
| `deepseek` | `deepseek-ai/DeepSeek-V3.2` | `reasoning_effort: "none"` | 0.26 / 0.38 |
| `qwen3-235b` | `Qwen/Qwen3-235B-A22B-Instruct-2507` | non-thinking by design | 0.09 / 0.55 |

Common: provider DeepInfra, `temperature=0.0`, `max_tokens=2000`, JSON mode, prompt `judge-v2.3`, parse `pv2.3-1`, blinding `blind-v3`, `MAX_RETRIES=2`. Prices dated 2026-10-19 in the config, so I will check them again before the cost quote. **Seed / top_p:** I saw no `seed` or `top_p` in `judge_panel.py` (only a `"seed": None` field in a record). I will confirm in Stage B and use the identical settings. Deployment drift since the official run is a threat to validity.

Two runs must be two separate inference requests with the run id in the cache key. At temperature 0, many outputs will repeat. I will report that as observed repeatability only. The existing three-run data shows real flips (for example DeepSeek changes 66–87 of 384 labels per cell), so the endpoint is not fully deterministic.

---

## 9. Methods 2–4 plan (zero API cost)

- **Regression first** (`reports/regression_check.md`): recompute from the raw run files and compare with `analysis_3runs/*.csv` and `summary.md`: per-cell rates, kappa and alpha, fixed-subset sizes, direction stability and LOJO. Reference values seen today in `fixed_set.csv`: Llama n_S = 280, DeepSeek 253, Qwen 261 (A cell shown). I read Llama, DeepSeek and the first Qwen row. I did not see the panel 265 and the common 249 rows in this pass, so those two are still to be matched. These are checks, not constants in code. Any mismatch is explained before new numbers are trusted.
- **Method 2** wraps `alpha_stat`, `ac1_stat`, `fleiss_stat` and `cohen` for the existing data, then for the injection data. I add ordinal alpha and AC2 as **newly introduced definitions**, reported separately.
- **Method 3** compares runs 1/2/3 on the existing data and runs 1/2 on the injection data. They are never merged. Flip rate, rate variation, ABSTAIN consistency and transition matrices are new small computations on loaded labels.
- **Method 4** reuses the T5 LOJO and T6/T8 paired contrasts, and adds strict and lenient two-judge bounds as new definitions. ABSTAIN handling is explicit. A pair with any ABSTAIN is excluded from the strict and lenient rules and counted in coverage.

---

## 10. Estimated API usage and cost (no calls made)

| Item | Calls |
|---|---:|
| Judge calls, full design (30 × 4 × 3 × 2) | 720 |
| Pilot (5 × 4 × 3 × 2), reusable if unchanged | 120 (inside the 720) |
| Remaining after reusable pilot | 600 |
| Methods 2–4 | 0 |
| Dataset construction (LLM) | 0 planned |
| Cached, reusable today | 0 for the synthetic set; existing data is reused offline |

**Cost estimate (not a quote):** `judge_consistency.py` was run with `--max-cost-usd 7.8` for a run of 5 cells × 384 × 3 judges = 5,760 calls. That is at most about $0.00135 per call, including retrieved-context tokens. Synthetic items carry no retrieval context, so I expect about 0.5–1× that per call. Estimate: **under about $1 for 720 calls** (see `reports/api_usage.md`). I will replace this with a token-based projection (using `llm/cost_projection.py`) before asking for the go-ahead. Per your standing rule, I will not start a calibration or official judge run until you say "go", and I will show the projection and the exact command first.

Retry calls, failures and non-reusable pilot calls will be logged separately, as the instruction requires.

---

## 11. Proposed structure and implementation strategy

The structure in section 7 of the instruction is adopted as written (`llm_validation/{common, controlled_injection, inter_judge_agreement, test_retest_consistency, judge_sensitivity, datasets, results, reports, logs, tests}`). Two adjustments: `requirements.txt` will list only packages already importable (yaml, sklearn, scipy, numpy, pandas, matplotlib, duckdb all import today), and the tests use the existing pytest setup.

Order of work in Stage B:
1. `common/` (loader, label mapper, adapter, metrics, cache) plus regression check.
2. Methods 2, 3, 4 on existing data, then preliminary reports.
3. Controlled-injection candidate selection, then construction and verification, integrity checks, shortcut check, freeze and hash.
4. Evaluation harness with `--dry-run`, cost projection, tmux commands. **Stop for approval.**
5. Pilot (120 calls), then full run, then analysis and the consolidated report.

Long jobs run under tmux (installed at `/opt/homebrew/bin/tmux`), for example:

```bash
tmux new -s llmval -d 'cd "<repo>" && python -m llm_validation.run_validation --method controlled-injection --stage pilot 2>&1 | tee llm_validation/logs/pilot.log'
tmux attach -t llmval
tail -f llm_validation/logs/pilot.log
# resume = rerun the same command; finished (sample, judge, run) cache keys are skipped
```

The cache key is `sha256(sample_id, judge model, run id, prompt version, input content hash, model config)`.

---

## 12. Decisions requiring your approval

| # | Decision | My recommendation |
|---|---|---|
| D1 | Judge input contract for synthetic items: real accepted answer as reference, no context, as in condition A. Optional reference-independent control arm (outdated-reference items). | Approve the identical contract. Defer the control arm; add it only if you want it and accept extra verification work. |
| D2 | Verification sandbox, since Docker is absent. | Start with no-network, resource-limited local execution of stdlib and existence/signature checks. Install Docker/Podman only if you want broader coverage. |
| D3 | LLM-assisted construction. Config default is `allow_llm_assistance: false`. | Keep it false and construct deterministically. The variants will be plainer, which makes the style check more important. |
| D4 | Exclusion set: test, dev, **devlarge, confirm**, calibration, near-duplicates (not only 384 + dev). | Approve the wider exclusion. |
| D5 | Panel to validate: **panel-v2** with Llama-3.3-70B-**Turbo**, DeepSeek-V3.2 and Qwen3-235B-A22B-Instruct-2507. | Confirm. The instruction says "Llama-3.3-70B" and the repo uses the Turbo (FP8) variant. |
| D6 | If fewer than 30 questions verify, I stop and ask you (no silent reduction). | Agree. |
| D7 | Pilot reuse: the pilot is reusable only if no prompt, parser-semantics, answer or config change follows. Any tuning toward better judge performance means a fresh holdout. | Agree. |

---

## 13. Methodological limitations

- **Post hoc design.** The validation follows the main experiment. Judges, prompts and panel stay fixed and are not chosen by their effect on GraphRAG results.
- **120 answers come from 30 questions.** Sibling variants and repeated runs are dependent. Intervals use a cluster bootstrap by question, and runs are never treated as independent samples.
- **Reference-grounded judge** (section 6): sensitivity and specificity measure agreement with verified facts in a setting where the reference is available. They do not transfer to reference-free judging.
- **Synthetic versus natural hallucinations.** Injected errors are cleaner than model-generated ones. Controlled-set sensitivity and specificity are not the main study's error rates, so no Rogan–Gladen correction by default.
- **Verification-feasibility bias** toward Python, executable and API-behaviour questions.
- **Prevalence** in the controlled set (50% hallucinated by design) differs from the main set, so precision, accuracy and F1 do not transfer.
- **Style confound.** Deterministic templates may leave artifacts. The grouped-CV shortcut check guards against that.
- **Model drift.** DeepInfra serving, the FP8 Llama and the date of the official runs may differ from today's endpoints.
- **ABSTAIN and technical failures** are reported separately and never converted to labels.

---

## 14. Potential blockers

- **B1.** No Docker or other approved sandbox (D2).
- **B2.** The SORD parquet files are on an external volume (`/Volumes/T7 Shield/...`). It is mounted now. Stage B scripts must fail clearly if it is absent, and I will copy the small candidate extract into `llm_validation/datasets/`.
- **B3.** Mapping calibration `CAL-NNN` items to question ids may need the calibration registry; if it cannot be done, I will report it and ask.
- **B4.** Authoring and verifying 120 variants is the largest work item, and its quality gates the study.
- **B5.** The T-series scripts write to fixed paths. They will be wrapped, not edited (section 3).
- **B6.** `git status` shows `llm_as_judge_validation/intruction.md` as modified. That is unrelated to this plan, and I did not change it.

---

## 15. What I did in Stage A

Read-only inspection of the repo and the SORD parquet (counts and tag frequencies only). Created this file. No paid calls, no installs and no edits to existing code or data.

**Stopping here for approval of section 12.**

---

## 16. Approved decisions (Stage B authorization)

D1–D7 approved with these changes to the Stage A proposals.

- **D1** Contract unchanged (question, candidate, accepted reference, judge-v2.3). Variants are now: V1 verified correct answer consistent with the reference; V2 verified correct answer with a different explanation or solution where feasible, with a `v2_subtype` of `paraphrase`, `alternative_explanation` or `alternative_solution`; V3 verified partial error; V4 verified central error. Questions whose accepted reference has unresolved errors or version ambiguity are excluded, and this is documented as a selection limitation. The outdated-reference control arm is disabled and gets no API calls without separate approval. Reference-matching bias analysis (V1/V2 recognition, V2 subtypes, paired V1–V2 differences, lexical and semantic similarity to the reference) is exploratory and costs no extra calls.
- **D2** No Docker. Verification uses version-specific docs, API existence, signature inspection and deterministic assertions, through independently authored, reviewed scripts only. No Stack Overflow or LLM code is run on the host. A subprocess with a timeout is not described as a sandbox. Candidates that cannot be verified safely are rejected and replaced. Nothing is installed.
- **D3** LLM assistance is allowed but conditional. Judges never decide sample acceptance. LLM output is never sole ground truth. Any paid construction call needs separate approval, so this stage uses none. Generator and prompts are documented.
- **D4** Exclusion is the union of the test, dev, devlarge, confirm and calibration questions, plus other identifiable tuning questions. Counts are reported per split, overlaps and unique totals are reported, and Duplicate-type links are reused (not every Linked relationship).
- **D5** Panel-v2 as resolved in section 8. Top-p and seed are confirmed from the code before any run. No new seed or top-p is introduced.
- **D6** Stop rule: if fewer than 30 questions verify, I report and stop.
- **D7** Pilot reuse is conditional on an unchanged instrument. Paid execution needs explicit approval.

**Authorization limits:** no paid calls, no pilot or full run, no installs, no edits to existing pipelines or results.

## 17. Stage B progress log

**Resolved uncertainties (zero API cost)**
- **Regression (2.1):** `llm_validation/common/regression_check.py` reproduces the existing outputs from the raw run files with the original functions. Subset definition: per unit, S = items that are non-ABSTAIN in all 5 cells × 3 runs. Sizes: Llama 280, DeepSeek 253, Qwen 261, panel 265. The common subset is the intersection of the three judges' S, and has 249 items. 140 step-0 values, 63 leave-one-judge-out values and 84 per-run contrasts all match, with 0 discrepancies. See `reports/regression_check.md`.
- **Adapter (2.2):** `common/existing_analysis_adapter.py` imports the original modules unedited and can redirect their `OUT`. Importing them writes nothing, because their `main()` is guarded.
- **PostLinks (2.3):** `question_links.parquet` exists beside the SORD parquet (160,647 rows, `link_type` 1 = Linked, 3 = Duplicate). 10,839 Duplicate rows. 9 questions are Duplicate-linked to an excluded question and are dropped. Linked rows are not used for exclusion. Neo4j and embeddings are not yet inspected.
- **Request configuration (2.4):** `judge_panel.call_judge` builds the request from `model`, `messages`, `temperature` (0.0), `max_tokens` (2000), `response_format` (JSON mode) and the judge's `extra_body`. **No `top_p` and no `seed` are sent**, so the provider defaults apply. The same request behaviour will be preserved. Historical provider defaults cannot be reconstructed from the repo, so exact reproducibility is not claimed.
- **Exclusion (D4):** 968 unique ids (384 + 50 + 150 + 384), with zero overlap between splits. The 60 calibration annotation items come from the 50-question dev split (registry `sample_split: dev`), so they add no new ids. Outside the 968 ids there are 270,020 questions with an accepted answer. The excluded-id hash is in `datasets/controlled_injection/candidate_report.json`.
- **Authoring pool:** 1,500 Python-tagged candidates (seed 42), `datasets/controlled_injection/candidate_questions.jsonl`. They still need reference-correctness checks and manual verifiability screening.

**Not done yet:** the variants and verification evidence (the largest item), the style and shortcut checks, Methods 2–4 on existing data, unit tests, the judge adapter and the cost projection.

### 17.1 Methods 2–4 and judge harness (done, zero cost)
- Reports: `reports/inter_judge_agreement_existing.md`, `test_retest_existing.md`, `judge_sensitivity_existing.md`, `regression_check.md`, `api_usage.md`. Figures in `reports/figures/`.
- Reproduction against the original outputs: Method 2 matches T2 (cell A run 1 kappas and alpha). Method 3 matches T1 alpha and AC1 (checked for DeepSeek, A). Method 4's T6 re-run has 0 mismatches against the reference CSV.
- Parity: all 1,152 (item, judge) pairs per cell have identical prompt hash, version, model, temperature, max_tokens, response format and extra_body across runs 1–3.
- Harness: `common/judge_adapter.py` reproduces the official prompt hash on 15 of 15 checked condition-A tasks. Paid execution needs `--execute`, `--max-cost-usd` and an approval file created by the user. 10 unit tests pass (they use a fake client; no network).

## 18. Random-sampling revision (supersedes the Python-only pool)
- **Method:** random sampling with eligibility screening. Eligible pool = SORD questions with an accepted answer present, minus the 968 split ids (calibration items lie inside dev), minus Duplicate-linked and exact/normalized-title duplicates of excluded questions, minus exact duplicates inside the pool. Pool: **270,017**. The ids are sorted, shuffled with `random.Random(42)`, and the order hash is stored in `datasets/controlled_injection/sampling_report.json`. The first 3,000 ranks are stored in `candidate_order.jsonl`.
- **Traceability:** `candidate_ledger.jsonl` is append-only and strictly sequential. `dataset_builder.decide()` refuses any decision that is not for the next rank, so candidates cannot be skipped or cherry-picked. Rejections need a reason from a fixed list. No judge output is read by any dataset module.
- **Integrity:** `dataset_integrity.check(dir, final=False|True)` covers batch and final checks. The final check requires 30 questions, 120 answers and a 60/30/30 distribution. Both modes check the SORD-thread match, the no-leak input contract and the evidence fields. Verification evidence by an LLM judge is rejected.
- **Duplicate detection limits:** Duplicate-type PostLinks are used and Linked-type links are not. Neo4j `IS_RELATED_TO` (Duplicate weight 1.0, Linked = cosine) is created by `7_build_knowledge_graph.py`. I did not query a graph database. Embedding-based near-duplicate checks are not applied yet. Only exact and normalized-title duplicates are removed.
- **Selection bias:** acceptance requires objectively verifiable claims, so the final 30 will skew toward verifiable questions. This will be reported as a limitation.
- **Progress:** ranks 0–3 inspected, all rejected (unverifiable, resources_unavailable, subjective, subjective). accepted counts are tracked in checkpoint.json (target 30).
