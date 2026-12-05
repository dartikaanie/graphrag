# Dataset construction checkpoint

**STATUS: COMPLETE AND FROZEN. Ready for pilot evaluation; waiting for the user's explicit paid-execution approval.**

Configuration: 30 base questions, 120 answer variants (60 non-hallucinated, 30 partial, 30 full), 3 judges, 2 runs, 5 pilot questions = 120 pilot calls, 600 remaining calls, 720 total planned judge calls. Seed 42. No language or domain quotas.

- Frozen files and hashes: `datasets/controlled_injection/dataset_manifest.json` (files are read-only).
- Sampling: ranks 0-533 of the frozen seed-42 order were inspected strictly in rank order (ledger `candidate_ledger.jsonl`, 534 decisions, 30 accepted). Screening stopped at the 30th accepted question. Results in `work/` for ranks above 533 are surplus and not part of the dataset.
- Review log: `datasets/controlled_injection/review_log.jsonl`. Reports: `reports/dataset_progress.md`, `reports/shortcut_check.md`, `reports/api_usage.md`, `reports/regression_check.md`.
- No paid API call was made. `llm_validation/APPROVED_EXECUTION.txt` does not exist and must not be created without the user's approval.
- Next step, only after approval: the pilot commands in `reports/api_usage.md`.

**Decision (user): Option A.** The frozen dataset is retained unchanged (hash in the manifest). The pre-filter experiment is documentation only (`reports/sampling_review.md`); no rebuild or further sampling. Pilot approved with a maximum cost of $1 (120 calls, 5 questions x 4 variants x 3 judges x 2 runs); it runs only after the user manually creates `llm_validation/APPROVED_EXECUTION.txt` naming `pilot`. After the pilot: report and wait for explicit approval before the remaining 600 calls.

**Full evaluation completed (720 of 720 predictions, 0 failures, 0 ABSTAIN, est. 0.67 USD).** Final report: `reports/validation_summary.md`; tables: `reports/validation_tables.md`. `APPROVED_EXECUTION.txt` still contains `evaluate`; no further paid calls are planned or authorized.

---
## EXTENSION TO 100 QUESTIONS (Stage A in progress; started 2026-12-03)
Target fixed before collecting results: 100 base questions (30 existing + 70 new), 400 variants (200/100/100), 2 runs, 3 judges, 2400 predictions; 1680 new predictions; no paid call authorized until the user approves and creates `APPROVED_EXECUTION.txt` naming `extend`.
- Original frozen dataset (30 q) untouched: `datasets/controlled_injection/` (manifest hash 314ec7f6...). Original results snapshotted read-only: `results/controlled_injection_original_720/` (+ sha256 list). Original reports copied to `reports/*_v1_30q.md`.
- Extended dataset (writable, versioned): `datasets/controlled_injection_v2_100/` (starts as a copy of the 30-question files + 534-decision ledger).
- Run the merge for the extension with: `LLMVAL_DATASET=controlled_injection_v2_100 LLMVAL_TARGET=100 python -m llm_validation.controlled_injection.merge` (writes `checkpoint_ext.json`, `reports/dataset_progress_ext.md`). `work/COMMIT_LIMIT.txt` is the commit gate (do not raise it past ranks the coordinator has reviewed).
- Screening resumes at rank 534 of the frozen seed-42 order (same exclusions, duplicate checks, no metadata pre-filter). Agent brief: `work/AGENT_BRIEF.md` (section v4). Ranks 534-723 already have first-pass agent files (14 agent-accepted, unreviewed: 539, 541, 548, 559, 585, 590, 594, 613, 641, 648, 672, 674, 702, 711); 108 weak rejections to re-attempt are listed in `work/ext_reattempt_{0..3}.json` (output folders agent_18..21); new ranks 724-1023 (packets exported) go to agent_22..26.
- Nine agents were stopped by the account's 5-hour usage limit (resets 2:10am WIB) before saving anything.
- Evaluation of the new questions: `LLMVAL_DATASET=controlled_injection_v2_100 python -m llm_validation.run_validation --method controlled-injection --stage extend` (preview), approval value `extend`, only the new 70 questions are pending; the original 720 predictions are reused from cache.

## EXTENSION STAGE A COMPLETE (2026-12-03): extended dataset frozen
100 questions / 400 variants (200/100/100), hash in `datasets/controlled_injection_v2_100/dataset_manifest.json`. Reports: `reports/dataset_extension_summary_100q.md`, `reports/shortcut_check_ext_100q.md`, `reports/api_usage_ext_100q.md`. 720 predictions cached and reusable; 1680 pending. Waiting for the user's explicit approval and for the user to create `APPROVED_EXECUTION.txt` containing `extend`. Do not create it.

## STAGE B COMPLETE (2026-12-03): extension evaluation finished; execution approval file removed
2,400 of 2,400 predictions (720 reused, 1,680 new); 0 technical failures, 0 ABSTAIN; new-run cost 1.60 USD (cap 8). Final reports: `reports/validation_summary_100q.md` (consolidated), `reports/original_vs_additional_vs_combined_100q.md`, `reports/validation_tables_{orig30,add70,combined100}.md`, `reports/dataset_extension_summary_100q.md`, `reports/ringkasan_tesis_100q_id.md` (Indonesian thesis summary). The approval file was deleted; no further paid execution is planned or authorized.

## RUN 3 COMPLETE (2026-12-03): 3,600 of 3,600 predictions (2,400 reused, 1,200 new), 0 failures, 0 ABSTAIN, cost 1.13 USD (cap 6). Reports: reports/*_100q_3runs*.md, ringkasan_tesis_100q_3runs_id.md; code: controlled_injection/three_run.py, three_run_report.py. Approval file removed; run 3 is final, no further runs or paid calls authorized.
