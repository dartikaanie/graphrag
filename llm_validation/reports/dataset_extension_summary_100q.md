# Extended dataset (100 questions): construction and integrity summary

Post-hoc extension of the 30-question controlled-injection dataset, decided after observing the initial validation results. The target of 100 base questions was fixed before any additional evaluation; it is a practical choice, not a power calculation.

## Sampling
- Same frozen seed-42 candidate order, same exclusions (test, dev, devlarge, confirm, calibration), same duplicate checks (Duplicate-type links in PostLinks and Neo4j, exact/title match); no metadata pre-filter, no language or domain quotas.
- Ranks 0-533 (original, 30 accepted) were preserved unchanged; screening resumed at rank 534 and stopped at the 70th additional accepted question (rank 979). Ranks inspected in the extension: 446; accepted 70; extension acceptance rate 15.7%. Whole ledger: 980 inspected, 100 accepted (10.2%).
- The acceptance rate depends on screening effort: the original 534 ranks were screened mostly in one pass (5.6%); in the extension, rejections that rested on thin evidence were given a second documentation attempt, which raised the yield. Sampling is random sampling with eligibility screening, biased toward objectively verifiable questions; it is not representative of SORD.
- Rejection reasons (whole ledger): {'unverifiable': 208, 'resources_unavailable': 61, 'subjective': 202, 'reference_error': 67, 'ambiguous': 155, 'version_unknown': 111, 'severity_not_constructible': 39, 'unsafe_execution': 8, 'other_documented': 29}.

## Verification and review
- Every accepted question was reviewed by an independent reviewer who re-fetched the cited sources. Variants whose claims were unsupported (mostly claims copied from the accepted answer with no fetched source) were repaired or dropped: 12 repairs were pure deletions (verified mechanically: no added words), 5 early repairs were small substitutions by the coordinator (ranks 559, 593, 610, 616, 677), and 11 candidates were dropped. Dropped after review: 690, 735, 749, 765, 773, 786, 847, 926, 942, 993 and 1007. Coordinator edits are logged in `llm_validation/datasets/controlled_injection_v2_100/review_log.jsonl`; the agents' original files are kept.
- Variants V1-V4 per question: V1 correct and consistent with the reference; V2 correct (75 paraphrase, 24 alternative solution, 1 alternative explanation); V3 one verified non-central false claim (partial); V4 a verified central false claim (full).

## Integrity (final checks)
- 100 unique base questions, 400 variants (4 per question), 200 non-hallucinated / 100 partial / 100 full, zero overlap with the excluded splits, every question and reference matches its SORD thread, every variant has verified evidence, judge inputs carry no label metadata, no duplicate candidate texts: **0 errors**.
- The original 30 questions' rows (judge inputs, ground truth, evidence, base questions) are identical in the extended files, and the original ledger is an unchanged prefix of the new ledger.
- Structure/style check (grouped CV by question, 400 answers): binary accuracy 0.495 vs majority baseline 0.500; multiclass 0.500 vs 0.500; no sign of label leakage from length, formatting or code-block features (`shortcut_check_ext_100q.md`).

## Freeze
Extended dataset sha256: `02f7020428afcd6cb4f3334b6f3c93f4ca60669ef7600003e002dd3adcd9037f` (original 30-question dataset sha256 `314ec7f64eb9b4a71ba8345ee012309071822fe60a833f6b05b55d3b365f3342`, preserved separately). Manifest: `llm_validation/datasets/controlled_injection_v2_100/dataset_manifest.json`. Files are read-only.

## Limitations
Selection toward verifiable questions; increasing the sample size does not remove selection bias; injected errors are synthetic; some documentation consulted was the current version for older questions; the reference-grounded rubric may not flag verified errors that the accepted answer does not contradict; the dataset does not establish judge accuracy across SORD.
