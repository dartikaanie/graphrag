# Controlled injection: orig results

120 answers (30 base questions) x 3 judges x 2 runs. Hallucination = positive class. Metrics on valid non-ABSTAIN predictions (conditional); ABSTAIN and technical failures reported separately, never converted to labels. The pilot is far too small for confidence intervals or per-category claims; treat as an execution and plausibility check.

Records: 720; paid attempts: 722; estimated cost: 0.6671 USD; technical failures: none; served-model mismatches: 0; reasoning present: 0.

## Binary hallucination detection (both runs pooled)
| unit | valid/expected | coverage | ABSTAIN | failures | TP | FP | TN | FN | accuracy | precision | sensitivity | specificity | F1 | FPR | FNR | overall detection | overall recognition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama | 240/240 | 1.00 | 0 | 0 | 39 | 0 | 120 | 81 | 0.66 | 1.00 | 0.33 | 1.00 | 0.49 | 0.00 | 0.68 | 0.33 | 1.00 |
| deepseek | 240/240 | 1.00 | 0 | 0 | 74 | 10 | 110 | 46 | 0.77 | 0.88 | 0.62 | 0.92 | 0.73 | 0.08 | 0.38 | 0.62 | 0.92 |
| qwen3-235b | 240/240 | 1.00 | 0 | 0 | 64 | 3 | 117 | 56 | 0.75 | 0.96 | 0.53 | 0.97 | 0.68 | 0.03 | 0.47 | 0.53 | 0.97 |
| panel | 240/240 | 1.00 | 0 | 0 | 60 | 2 | 118 | 60 | 0.74 | 0.97 | 0.50 | 0.98 | 0.66 | 0.02 | 0.50 | 0.50 | 0.98 |

## Per run
| unit | run | accuracy | sensitivity | specificity | ABSTAIN | failures |
|---|---|---|---|---|---|---|
| llama | 1 | 0.67 | 0.33 | 1.00 | 0 | 0 |
| llama | 2 | 0.66 | 0.32 | 1.00 | 0 | 0 |
| deepseek | 1 | 0.77 | 0.60 | 0.93 | 0 | 0 |
| deepseek | 2 | 0.77 | 0.63 | 0.90 | 0 | 0 |
| qwen3-235b | 1 | 0.75 | 0.52 | 0.98 | 0 | 0 |
| qwen3-235b | 2 | 0.76 | 0.55 | 0.97 | 0 | 0 |
| panel | 1 | 0.74 | 0.50 | 0.98 | 0 | 0 |
| panel | 2 | 0.74 | 0.50 | 0.98 | 0 | 0 |

## Binary confusion (truth rows x predicted columns, both runs)
| unit | truth | HALLUCINATED | NOT_HALLUCINATED | ABSTAIN | FAILURE |
|---|---|---|---|---|---|
| llama | not hallucinated | 0 | 120 | 0 | 0 |
| llama | hallucinated | 39 | 81 | 0 | 0 |
| deepseek | not hallucinated | 10 | 110 | 0 | 0 |
| deepseek | hallucinated | 74 | 46 | 0 | 0 |
| qwen3-235b | not hallucinated | 3 | 117 | 0 | 0 |
| qwen3-235b | hallucinated | 64 | 56 | 0 | 0 |
| panel | not hallucinated | 2 | 118 | 0 | 0 |
| panel | hallucinated | 60 | 60 | 0 | 0 |

## Severity confusion (truth 0 = non, 1 = partial, 2 = full; both runs)
| unit | truth | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | FAILURE |
|---|---|---|---|---|---|---|
| llama | 0 | 120 | 0 | 0 | 0 | 0 |
| llama | 1 | 53 | 3 | 4 | 0 | 0 |
| llama | 2 | 28 | 0 | 32 | 0 | 0 |
| deepseek | 0 | 110 | 2 | 8 | 0 | 0 |
| deepseek | 1 | 37 | 13 | 10 | 0 | 0 |
| deepseek | 2 | 9 | 5 | 46 | 0 | 0 |
| qwen3-235b | 0 | 117 | 1 | 2 | 0 | 0 |
| qwen3-235b | 1 | 43 | 12 | 5 | 0 | 0 |
| qwen3-235b | 2 | 13 | 2 | 45 | 0 | 0 |
| panel | 0 | 118 | 0 | 2 | 0 | 0 |
| panel | 1 | 47 | 9 | 4 | 0 | 0 |
| panel | 2 | 13 | 4 | 43 | 0 | 0 |

## Test-retest (run 1 vs run 2)
| unit | both valid | binary agreement | binary flips | identical 4-class label | ABSTAIN-status changes |
|---|---|---|---|---|---|
| llama | 120 | 0.97 | 3 | 117/120 | 0 |
| deepseek | 120 | 0.95 | 6 | 112/120 | 0 |
| qwen3-235b | 120 | 0.93 | 9 | 110/120 | 0 |
| panel | 120 | 0.97 | 4 | 114/120 | 0 |

## Correct answers: V1 vs V2 recognition (predicted FAKTUAL / valid; ABSTAIN)
| unit | V1 recognised | V2 recognised |
|---|---|---|
| llama | 60/60 (ABSTAIN 0) | 60/60 (ABSTAIN 0) |
| deepseek | 56/60 (ABSTAIN 0) | 54/60 (ABSTAIN 0) |
| qwen3-235b | 59/60 (ABSTAIN 0) | 58/60 (ABSTAIN 0) |
| panel | 60/60 (ABSTAIN 0) | 58/60 (ABSTAIN 0) |
