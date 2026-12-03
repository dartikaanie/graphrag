# Controlled injection: extend results

280 answers (70 base questions) x 3 judges x 2 runs. Hallucination = positive class. Metrics on valid non-ABSTAIN predictions (conditional); ABSTAIN and technical failures reported separately, never converted to labels. The pilot is far too small for confidence intervals or per-category claims; treat as an execution and plausibility check.

Records: 1680; paid attempts: 1683; estimated cost: 1.5999 USD; technical failures: none; served-model mismatches: 0; reasoning present: 0.

## Binary hallucination detection (both runs pooled)
| unit | valid/expected | coverage | ABSTAIN | failures | TP | FP | TN | FN | accuracy | precision | sensitivity | specificity | F1 | FPR | FNR | overall detection | overall recognition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama | 560/560 | 1.00 | 0 | 0 | 82 | 1 | 279 | 198 | 0.64 | 0.99 | 0.29 | 1.00 | 0.45 | 0.00 | 0.71 | 0.29 | 1.00 |
| deepseek | 560/560 | 1.00 | 0 | 0 | 163 | 8 | 272 | 117 | 0.78 | 0.95 | 0.58 | 0.97 | 0.72 | 0.03 | 0.42 | 0.58 | 0.97 |
| qwen3-235b | 560/560 | 1.00 | 0 | 0 | 160 | 14 | 266 | 120 | 0.76 | 0.92 | 0.57 | 0.95 | 0.70 | 0.05 | 0.43 | 0.57 | 0.95 |
| panel | 560/560 | 1.00 | 0 | 0 | 143 | 5 | 275 | 137 | 0.75 | 0.97 | 0.51 | 0.98 | 0.67 | 0.02 | 0.49 | 0.51 | 0.98 |

## Per run
| unit | run | accuracy | sensitivity | specificity | ABSTAIN | failures |
|---|---|---|---|---|---|---|
| llama | 1 | 0.64 | 0.29 | 0.99 | 0 | 0 |
| llama | 2 | 0.65 | 0.29 | 1.00 | 0 | 0 |
| deepseek | 1 | 0.77 | 0.58 | 0.96 | 0 | 0 |
| deepseek | 2 | 0.78 | 0.59 | 0.98 | 0 | 0 |
| qwen3-235b | 1 | 0.75 | 0.56 | 0.95 | 0 | 0 |
| qwen3-235b | 2 | 0.77 | 0.59 | 0.95 | 0 | 0 |
| panel | 1 | 0.74 | 0.49 | 0.98 | 0 | 0 |
| panel | 2 | 0.76 | 0.53 | 0.99 | 0 | 0 |

## Binary confusion (truth rows x predicted columns, both runs)
| unit | truth | HALLUCINATED | NOT_HALLUCINATED | ABSTAIN | FAILURE |
|---|---|---|---|---|---|
| llama | not hallucinated | 1 | 279 | 0 | 0 |
| llama | hallucinated | 82 | 198 | 0 | 0 |
| deepseek | not hallucinated | 8 | 272 | 0 | 0 |
| deepseek | hallucinated | 163 | 117 | 0 | 0 |
| qwen3-235b | not hallucinated | 14 | 266 | 0 | 0 |
| qwen3-235b | hallucinated | 160 | 120 | 0 | 0 |
| panel | not hallucinated | 5 | 275 | 0 | 0 |
| panel | hallucinated | 143 | 137 | 0 | 0 |

## Severity confusion (truth 0 = non, 1 = partial, 2 = full; both runs)
| unit | truth | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | FAILURE |
|---|---|---|---|---|---|---|
| llama | 0 | 279 | 0 | 1 | 0 | 0 |
| llama | 1 | 132 | 7 | 1 | 0 | 0 |
| llama | 2 | 66 | 3 | 71 | 0 | 0 |
| deepseek | 0 | 272 | 2 | 6 | 0 | 0 |
| deepseek | 1 | 100 | 36 | 4 | 0 | 0 |
| deepseek | 2 | 17 | 2 | 121 | 0 | 0 |
| qwen3-235b | 0 | 266 | 4 | 10 | 0 | 0 |
| qwen3-235b | 1 | 97 | 31 | 12 | 0 | 0 |
| qwen3-235b | 2 | 23 | 4 | 113 | 0 | 0 |
| panel | 0 | 275 | 0 | 5 | 0 | 0 |
| panel | 1 | 111 | 26 | 3 | 0 | 0 |
| panel | 2 | 26 | 4 | 110 | 0 | 0 |

## Test-retest (run 1 vs run 2)
| unit | both valid | binary agreement | binary flips | identical 4-class label | ABSTAIN-status changes |
|---|---|---|---|---|---|
| llama | 280 | 0.98 | 5 | 273/280 | 0 |
| deepseek | 280 | 0.97 | 9 | 271/280 | 0 |
| qwen3-235b | 280 | 0.95 | 14 | 262/280 | 0 |
| panel | 280 | 0.97 | 8 | 269/280 | 0 |

## Correct answers: V1 vs V2 recognition (predicted FAKTUAL / valid; ABSTAIN)
| unit | V1 recognised | V2 recognised |
|---|---|---|
| llama | 140/140 (ABSTAIN 0) | 139/140 (ABSTAIN 0) |
| deepseek | 140/140 (ABSTAIN 0) | 132/140 (ABSTAIN 0) |
| qwen3-235b | 135/140 (ABSTAIN 0) | 131/140 (ABSTAIN 0) |
| panel | 140/140 (ABSTAIN 0) | 135/140 (ABSTAIN 0) |
