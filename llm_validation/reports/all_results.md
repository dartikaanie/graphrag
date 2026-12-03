# Controlled injection: all results

400 answers (100 base questions) x 3 judges x 2 runs. Hallucination = positive class. Metrics on valid non-ABSTAIN predictions (conditional); ABSTAIN and technical failures reported separately, never converted to labels. The pilot is far too small for confidence intervals or per-category claims; treat as an execution and plausibility check.

Records: 2400; paid attempts: 2405; estimated cost: 2.2669 USD; technical failures: none; served-model mismatches: 0; reasoning present: 0.

## Binary hallucination detection (both runs pooled)
| unit | valid/expected | coverage | ABSTAIN | failures | TP | FP | TN | FN | accuracy | precision | sensitivity | specificity | F1 | FPR | FNR | overall detection | overall recognition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama | 800/800 | 1.00 | 0 | 0 | 121 | 1 | 399 | 279 | 0.65 | 0.99 | 0.30 | 1.00 | 0.46 | 0.00 | 0.70 | 0.30 | 1.00 |
| deepseek | 800/800 | 1.00 | 0 | 0 | 237 | 18 | 382 | 163 | 0.77 | 0.93 | 0.59 | 0.95 | 0.72 | 0.04 | 0.41 | 0.59 | 0.95 |
| qwen3-235b | 800/800 | 1.00 | 0 | 0 | 224 | 17 | 383 | 176 | 0.76 | 0.93 | 0.56 | 0.96 | 0.70 | 0.04 | 0.44 | 0.56 | 0.96 |
| panel | 800/800 | 1.00 | 0 | 0 | 203 | 7 | 393 | 197 | 0.74 | 0.97 | 0.51 | 0.98 | 0.67 | 0.02 | 0.49 | 0.51 | 0.98 |

## Per run
| unit | run | accuracy | sensitivity | specificity | ABSTAIN | failures |
|---|---|---|---|---|---|---|
| llama | 1 | 0.65 | 0.30 | 0.99 | 0 | 0 |
| llama | 2 | 0.65 | 0.30 | 1.00 | 0 | 0 |
| deepseek | 1 | 0.77 | 0.58 | 0.95 | 0 | 0 |
| deepseek | 2 | 0.78 | 0.60 | 0.95 | 0 | 0 |
| qwen3-235b | 1 | 0.75 | 0.55 | 0.96 | 0 | 0 |
| qwen3-235b | 2 | 0.77 | 0.57 | 0.95 | 0 | 0 |
| panel | 1 | 0.74 | 0.49 | 0.98 | 0 | 0 |
| panel | 2 | 0.75 | 0.52 | 0.98 | 0 | 0 |

## Binary confusion (truth rows x predicted columns, both runs)
| unit | truth | HALLUCINATED | NOT_HALLUCINATED | ABSTAIN | FAILURE |
|---|---|---|---|---|---|
| llama | not hallucinated | 1 | 399 | 0 | 0 |
| llama | hallucinated | 121 | 279 | 0 | 0 |
| deepseek | not hallucinated | 18 | 382 | 0 | 0 |
| deepseek | hallucinated | 237 | 163 | 0 | 0 |
| qwen3-235b | not hallucinated | 17 | 383 | 0 | 0 |
| qwen3-235b | hallucinated | 224 | 176 | 0 | 0 |
| panel | not hallucinated | 7 | 393 | 0 | 0 |
| panel | hallucinated | 203 | 197 | 0 | 0 |

## Severity confusion (truth 0 = non, 1 = partial, 2 = full; both runs)
| unit | truth | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | FAILURE |
|---|---|---|---|---|---|---|
| llama | 0 | 399 | 0 | 1 | 0 | 0 |
| llama | 1 | 185 | 10 | 5 | 0 | 0 |
| llama | 2 | 94 | 3 | 103 | 0 | 0 |
| deepseek | 0 | 382 | 4 | 14 | 0 | 0 |
| deepseek | 1 | 137 | 49 | 14 | 0 | 0 |
| deepseek | 2 | 26 | 7 | 167 | 0 | 0 |
| qwen3-235b | 0 | 383 | 5 | 12 | 0 | 0 |
| qwen3-235b | 1 | 140 | 43 | 17 | 0 | 0 |
| qwen3-235b | 2 | 36 | 6 | 158 | 0 | 0 |
| panel | 0 | 393 | 0 | 7 | 0 | 0 |
| panel | 1 | 158 | 35 | 7 | 0 | 0 |
| panel | 2 | 39 | 8 | 153 | 0 | 0 |

## Test-retest (run 1 vs run 2)
| unit | both valid | binary agreement | binary flips | identical 4-class label | ABSTAIN-status changes |
|---|---|---|---|---|---|
| llama | 400 | 0.98 | 8 | 390/400 | 0 |
| deepseek | 400 | 0.96 | 15 | 383/400 | 0 |
| qwen3-235b | 400 | 0.94 | 23 | 372/400 | 0 |
| panel | 400 | 0.97 | 12 | 383/400 | 0 |

## Correct answers: V1 vs V2 recognition (predicted FAKTUAL / valid; ABSTAIN)
| unit | V1 recognised | V2 recognised |
|---|---|---|
| llama | 200/200 (ABSTAIN 0) | 199/200 (ABSTAIN 0) |
| deepseek | 196/200 (ABSTAIN 0) | 186/200 (ABSTAIN 0) |
| qwen3-235b | 194/200 (ABSTAIN 0) | 189/200 (ABSTAIN 0) |
| panel | 200/200 (ABSTAIN 0) | 193/200 (ABSTAIN 0) |
