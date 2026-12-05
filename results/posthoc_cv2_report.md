# Post-hoc C-v2 report: row R10 next to the official rows

Generated 2026-10-31T14:42:17+00:00; panel-v2, judge-v2.3. R1, R3, R5, R9 are the official rows of results/official_report.json, copied unchanged (sha256 of the four rows b3282e0647accce3). R10 is the post-hoc C-v2 cell (registry status `post-hoc`, Amendment 19, alpha 0.25, n 384, leakage thread): it is NOT an official run. Everything below is exploratory. The pre-registered comparisons stay defined for R5 only.

## Hallucination rate (panel primary; DeepSeek-only sensitive, others supporting)

(a) excl. ABSTAIN = hallucinated / (hallucinated + not hallucinated), primary. (b) ABSTAIN as failed = (hallucinated + ABSTAIN) / all usable answers.

| Run | Cond. | n | (a) Panel | (b) Panel | ABSTAIN | full / partial | unverifiable claims | DeepSeek (a) | Llama (a) | Qwen3 (a) | Cosine mean / median | NF2 | end-to-end p95 s (NF3: C <= 15 s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | A | 384 | 0.2578 | 0.2578 | 0.0 | 87 / 12 | 51.5% | 0.362 | 0.0599 | 0.3724 | 0.6137 / 0.6339 | None | 10.961 |
| R3 | B | 384 | 0.2476 | 0.3984 | 0.2005 | 70 / 6 | 38.7% | 0.3859 | 0.0533 | 0.3574 | 0.6015 / 0.6215 | 0.724 | 9.395 |
| R5 | C | 384 | 0.2244 | 0.3698 | 0.1875 | 66 / 4 | 38.3% | 0.3567 | 0.0439 | 0.3189 | 0.5997 / 0.6215 | 0.6823 | 13.699 |
| R9 | D | 384 | 0.1775 | 0.3724 | 0.237 | 43 / 9 | 40.1% | 0.2979 | 0.0354 | 0.3116 | 0.6008 / 0.6153 | 0.6719 | 11.129 |
| R10 C-v2 (post-hoc, Amendment 19) | C | 384 | 0.1916 | 0.3516 | 0.1979 | 53 / 6 | 38.4% | 0.31 | 0.037 | 0.3399 | 0.5999 / 0.615 | 0.7109 | 8.321 |

## Faithfulness and citation support (B, C, D; from the per-claim labels of the panel records)

Faithfulness = claims with supported_by_context = YES / claims rated YES or NO. Citation support = cited claims with cited_item_supports = YES / cited claims rated YES or NO. Pooled over the three judges' claim lists (micro); null values are left out of the denominator.

| Run | Faithfulness (pooled) | claims rated | Citation support (pooled) | cited claims | Faithfulness llama / deepseek / qwen3 |
|---|---|---|---|---|---|
| R3 | 0.6131 | 4895 | 0.902 | 2185 | 0.6213 / 0.4963 / 0.7417 |
| R5 | 0.5509 | 4689 | 0.8911 | 1900 | 0.5459 / 0.4366 / 0.6884 |
| R9 | 0.5363 | 4544 | 0.8935 | 1793 | 0.5134 / 0.4419 / 0.6673 |
| R10 C-v2 (post-hoc, Amendment 19) | 0.5799 | 4873 | 0.9021 | 2114 | 0.5752 / 0.4506 / 0.735 |

## Secondary metrics (answer relevance A-D: 3-judge panel, ansrel-v1; context relevance B/C/D: stage 2, not run unless listed)

| Run | Context: % questions with >=1 RELEVANT | mean item score | items judged | Answer relevance mean (panel) | answers judged | unresolved |
|---|---|---|---|---|---|---|
| R1 | not judged | -- | -- | 0.9688 | 384 | 0 |
| R3 | not judged | -- | -- | 0.6641 | 384 | 0 |
| R5 | not judged | -- | -- | 0.6397 | 383 | 1 |
| R9 | not judged | -- | -- | 0.6159 | 384 | 0 |
| R10 C-v2 (post-hoc, Amendment 19) | 48.44 | 0.319 | 1920 | 0.6406 | 384 | 0 |

## Judge reliability

| Run | Fleiss' kappa (3 cat., complete) | n complete | Krippendorff's alpha | all 3 judges same label | all 3 same (3 categories) |
|---|---|---|---|---|---|
| R1 | 0.2152 | 384 | 0.2158 | 53.6% | 54.2% |
| R3 | 0.4978 | 384 | 0.4982 | 56.8% | 57.6% |
| R5 | 0.4932 | 384 | 0.4937 | 58.3% | 58.3% |
| R9 | 0.511 | 384 | 0.5114 | 59.6% | 59.9% |
| R10 C-v2 (post-hoc, Amendment 19) | 0.4725 | 384 | 0.4729 | 57.6% | 57.8% |

## Post-hoc comparisons for R10 (exploratory)

POST-HOC, not in the frozen analysis plan. Paired per question on the 384 shared questions; exact two-sided McNemar test on the discordant cells; NO multiplicity adjustment is made or claimed. (a) = pairs where both answers are non-ABSTAIN by the panel label; (b) = ABSTAIN counted as failed. Cells: only C-v2 hallucinated / only the other / both / neither.

| Comparison | Version | shared q | pairs left out | only C-v2 | only other | both | neither | C-v2 better / equal / worse | rate C-v2 vs other (paired, a) | McNemar exact p |
|---|---|---|---|---|---|---|---|---|---|---|
| C-v2 vs A | (a) | 384 | 76 | 33 | 47 | 26 | 202 | 47 / 228 / 33 | 0.1916 vs 0.237 (diff -0.0455) | 0.145635 |
| C-v2 vs A | (b) | 384 | 0 | 83 | 47 | 52 | 202 | 47 / 254 / 83 | -- | 0.002024 |
| C-v2 vs B | (a) | 384 | 99 | 23 | 40 | 33 | 189 | 40 / 222 / 23 | 0.1965 vs 0.2561 (diff -0.0596) | 0.042957 |
| C-v2 vs B | (b) | 384 | 0 | 42 | 60 | 93 | 189 | 60 / 282 / 42 | -- | 0.091838 |
| C-v2 vs C (v4) | (a) | 384 | 98 | 25 | 38 | 30 | 193 | 38 / 223 / 25 | 0.1923 vs 0.2378 (diff -0.0455) | 0.129918 |
| C-v2 vs C (v4) | (b) | 384 | 0 | 49 | 56 | 86 | 193 | 56 / 279 / 49 | -- | 0.558394 |
| C-v2 vs D | (a) | 384 | 116 | 30 | 31 | 18 | 189 | 31 / 207 / 30 | 0.1791 vs 0.1828 (diff -0.0037) | 1.0 |
| C-v2 vs D | (b) | 384 | 0 | 52 | 60 | 83 | 189 | 60 / 272 / 52 | -- | 0.508513 |

### Direction per judge (hallucination rate excl. ABSTAIN, paired; descriptive, no p-values)

| Comparison | llama rate C-v2 vs other (diff), direction | deepseek rate C-v2 vs other (diff), direction | qwen3-235b rate C-v2 vs other (diff), direction |
|---|---|---|---|
| C-v2 vs A | 0.037 vs 0.0586 (-0.0216), C-v2 lower | 0.31 vs 0.3433 (-0.0333), C-v2 lower | 0.3399 vs 0.363 (-0.0231), C-v2 lower |
| C-v2 vs B | 0.0367 vs 0.0533 (-0.0167), C-v2 lower | 0.3164 vs 0.3964 (-0.08), C-v2 lower | 0.3333 vs 0.3617 (-0.0284), C-v2 lower |
| C-v2 vs C (v4) | 0.0403 vs 0.047 (-0.0067), C-v2 lower | 0.3165 vs 0.3561 (-0.0396), C-v2 lower | 0.3297 vs 0.3333 (-0.0036), C-v2 lower |
| C-v2 vs D | 0.0277 vs 0.0346 (-0.0069), C-v2 lower | 0.2934 vs 0.305 (-0.0116), C-v2 lower | 0.3245 vs 0.3132 (0.0113), C-v2 higher |

### Side-by-side metrics (R10 and the official rows; exploratory)

NF2 = share of answers with a valid citation (B, C, D; A has no context). 'excl. ABSTAIN' drops the answers the hallucination panel labelled ABSTAIN. Context relevance and answer relevance: panel-v2 (ctxrel-v2, ansrel-v1); the context-relevance figures of R3/R5/R9 are read here from the official ctxrel panel file (the official report does not list them). End-to-end p95 = NF3 basis (end_to_end_latency_sec).

| Run | ABSTAIN rate | NF2 all | NF2 excl. ABSTAIN | Faithfulness | Citation support | Context rel. mean | Context: share q with >=1 RELEVANT | Answer rel. mean (all) | Answer rel. mean (excl. ABSTAIN) | end-to-end p95 s |
|---|---|---|---|---|---|---|---|---|---|---|
| R10 C-v2 (post-hoc) | 0.1979 | 0.7109 | 0.8182 | 0.5799 | 0.9021 | 0.319 | 48.44 | 0.6406 | 0.763 | 8.321 |
| R5 C (v4) | 0.1875 | 0.6823 | 0.8013 | 0.5509 | 0.8911 | 0.2846 | 42.71 | 0.6397 | 0.7637 | 13.699 |
| R3 B | 0.2005 | 0.724 | 0.8371 | 0.6131 | 0.902 | 0.3417 | 51.04 | 0.6641 | 0.798 | 9.395 |
| R9 D | 0.237 | 0.6719 | 0.802 | 0.5363 | 0.8935 | 0.284 | 39.58 | 0.6159 | 0.7594 | 11.129 |
| R1 A | 0.0 | -- | -- | -- | -- | -- | -- | 0.9688 | 0.9688 | 10.961 |

### Unusable rate per judge (completion rule: <= 2% per judge)

| Run / metric | llama | deepseek | qwen3-235b |
|---|---|---|---|
| R10 hallucination | 0.00% | 0.00% | 0.00% |
| R5 hallucination | 0.00% | 0.00% | 0.00% |
| R3 hallucination | 0.00% | 0.00% | 0.00% |
| R9 hallucination | 0.00% | 0.00% | 0.00% |
| R1 hallucination | 0.00% | 0.00% | 0.00% |
| R10 ansrel | 0.00% | 0.00% | 0.00% |
| R10 ctxrel | 0.00% | 0.00% | 0.00% |
