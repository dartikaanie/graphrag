# Official evaluation report

Generated 2026-10-30T15:46:28+00:00; panel-v2, judge-v2.3; rates are panel-detected hallucination rates. Four official runs: A, B-grounded, C-primary-grounded, D-grounded.

## Hallucination rate (panel primary; DeepSeek-only sensitive, others supporting)

(a) excl. ABSTAIN = hallucinated / (hallucinated + not hallucinated), primary. (b) ABSTAIN as failed = (hallucinated + ABSTAIN) / all usable answers.

| Run | Cond. | n | (a) Panel | (b) Panel | ABSTAIN | full / partial | unverifiable claims | DeepSeek (a) | Llama (a) | Qwen3 (a) | Cosine mean / median | NF2 | end-to-end p95 s (NF3: C <= 15 s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | A | 384 | 0.2578 | 0.2578 | 0.0 | 87 / 12 | 51.5% | 0.362 | 0.0599 | 0.3724 | 0.6137 / 0.6339 | None | 10.961 |
| R3 | B | 384 | 0.2476 | 0.3984 | 0.2005 | 70 / 6 | 38.7% | 0.3859 | 0.0533 | 0.3574 | 0.6015 / 0.6215 | 0.724 | 9.395 |
| R5 | C | 384 | 0.2244 | 0.3698 | 0.1875 | 66 / 4 | 38.3% | 0.3567 | 0.0439 | 0.3189 | 0.5997 / 0.6215 | 0.6823 | 13.699 |
| R9 | D | 384 | 0.1775 | 0.3724 | 0.237 | 43 / 9 | 40.1% | 0.2979 | 0.0354 | 0.3116 | 0.6008 / 0.6153 | 0.6719 | 11.129 |

## Faithfulness and citation support (B, C, D; from the per-claim labels of the panel records)

Faithfulness = claims with supported_by_context = YES / claims rated YES or NO. Citation support = cited claims with cited_item_supports = YES / cited claims rated YES or NO. Pooled over the three judges' claim lists (micro); null values are left out of the denominator.

| Run | Faithfulness (pooled) | claims rated | Citation support (pooled) | cited claims | Faithfulness llama / deepseek / qwen3 |
|---|---|---|---|---|---|
| R3 | 0.6131 | 4895 | 0.902 | 2185 | 0.6213 / 0.4963 / 0.7417 |
| R5 | 0.5509 | 4689 | 0.8911 | 1900 | 0.5459 / 0.4366 / 0.6884 |
| R9 | 0.5363 | 4544 | 0.8935 | 1793 | 0.5134 / 0.4419 / 0.6673 |

## Secondary metrics (answer relevance A-D: 3-judge panel, ansrel-v1; context relevance B/C/D: stage 2, not run unless listed)

| Run | Context: % questions with >=1 RELEVANT | mean item score | items judged | Answer relevance mean (panel) | answers judged | unresolved |
|---|---|---|---|---|---|---|
| R1 | not judged | -- | -- | 0.9688 | 384 | 0 |
| R3 | not judged | -- | -- | 0.6641 | 384 | 0 |
| R5 | not judged | -- | -- | 0.6397 | 383 | 1 |
| R9 | not judged | -- | -- | 0.6159 | 384 | 0 |

## Pre-registered comparisons (C vs A, C vs B, C vs D)

Rule (e): consistent only if the panel and DeepSeek-only differences (excl. ABSTAIN) share a sign. Paired counts are per question on the binary hallucination label of the panel: better = C not hallucinated and the other hallucinated.

| Comparison | Panel diff (a) | Panel diff (b) | DeepSeek diff | Flag | C better / equal / worse (a) | pairs left out | C better / equal / worse (b, ABSTAIN = failed) |
|---|---|---|---|---|---|---|---|
| C vs A (R5 vs R1) | -0.0334 | 0.112 | -0.0053 | **consistent** | 46 / 226 / 40 | 72 | 46 / 249 / 89 |
| C vs B (R5 vs R3) | -0.0232 | -0.0286 | -0.0292 | **consistent** | 40 / 208 / 35 | 101 | 63 / 269 / 52 |
| C vs D (R5 vs R9) | 0.0469 | -0.0026 | 0.0588 | **consistent** | 29 / 206 / 41 | 108 | 57 / 271 / 56 |

## Paired 2x2 tables with exact McNemar p (POST-HOC, not in the frozen analysis plan; no multiplicity adjustment is made or claimed)

Cells: only C hallucinated / only the other / both / neither. McNemar uses the two discordant cells (b = only C, c = only the other). (a) = pairs where both answers are non-ABSTAIN; (b) = ABSTAIN counted as failed.

| Comparison | Version | only C | only other | both | neither | pairs left out | McNemar exact p |
|---|---|---|---|---|---|---|---|
| C vs A (R5 vs R1) | (a) | 40 | 46 | 30 | 196 | 72 | 0.590036 |
| C vs A (R5 vs R1) | (b) | 89 | 46 | 53 | 196 | 0 | 0.00027 |
| C vs B (R5 vs R3) | (a) | 35 | 40 | 29 | 179 | 101 | 0.644464 |
| C vs B (R5 vs R3) | (b) | 52 | 63 | 90 | 179 | 0 | 0.351125 |
| C vs D (R5 vs R9) | (a) | 41 | 29 | 21 | 185 | 108 | 0.188216 |
| C vs D (R5 vs R9) | (b) | 56 | 57 | 86 | 185 | 0 | 1.0 |

## Judge reliability

| Run | Fleiss' kappa (3 cat., complete) | n complete | Krippendorff's alpha | all 3 judges same label | all 3 same (3 categories) |
|---|---|---|---|---|---|
| R1 | 0.2152 | 384 | 0.2158 | 53.6% | 54.2% |
| R3 | 0.4978 | 384 | 0.4982 | 56.8% | 57.6% |
| R5 | 0.4932 | 384 | 0.4937 | 58.3% | 58.3% |
| R9 | 0.511 | 384 | 0.5114 | 59.6% | 59.9% |

## Alpha selection

- stage 1 (from the archive): top_two [0.25, 0.0]
- stage 2: alpha* = 0.5 (the second candidate, alpha_abl = 0.25, is used by no official run)
- official_params.json: selected

## Budget

- DeepInfra budget {'deepinfra_budget_usd': 9.0, 'set_by': 'author', 'set_at': '2026-10-20T02:01:22+00:00'}, spent $7.376118, remaining 1.623882
- hallucination judging (R1/R3/R5/R9, registered): $4.052543
- secondary-metric judging (secondary_panel.py runs, registered): $0.852605 (a run stopped before registration is in the ledger spend but in no registry entry)
