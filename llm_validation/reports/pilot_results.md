# Controlled injection: pilot results

20 answers (5 base questions) x 3 judges x 2 runs. Hallucination = positive class. Metrics on valid non-ABSTAIN predictions (conditional); ABSTAIN and technical failures reported separately, never converted to labels. The pilot is far too small for confidence intervals or per-category claims; treat as an execution and plausibility check.

Records: 120; paid attempts: 121; estimated cost: 0.1069 USD; technical failures: none; served-model mismatches: 0; reasoning present: 0.

## Binary hallucination detection (both runs pooled)
| unit | valid/expected | coverage | ABSTAIN | failures | TP | FP | TN | FN | accuracy | precision | sensitivity | specificity | F1 | FPR | FNR | overall detection | overall recognition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama | 40/40 | 1.00 | 0 | 0 | 6 | 0 | 20 | 14 | 0.65 | 1.00 | 0.30 | 1.00 | 0.46 | 0.00 | 0.70 | 0.30 | 1.00 |
| deepseek | 40/40 | 1.00 | 0 | 0 | 11 | 0 | 20 | 9 | 0.78 | 1.00 | 0.55 | 1.00 | 0.71 | 0.00 | 0.45 | 0.55 | 1.00 |
| qwen3-235b | 40/40 | 1.00 | 0 | 0 | 10 | 0 | 20 | 10 | 0.75 | 1.00 | 0.50 | 1.00 | 0.67 | 0.00 | 0.50 | 0.50 | 1.00 |
| panel | 40/40 | 1.00 | 0 | 0 | 10 | 0 | 20 | 10 | 0.75 | 1.00 | 0.50 | 1.00 | 0.67 | 0.00 | 0.50 | 0.50 | 1.00 |

## Per run
| unit | run | accuracy | sensitivity | specificity | ABSTAIN | failures |
|---|---|---|---|---|---|---|
| llama | 1 | 0.65 | 0.30 | 1.00 | 0 | 0 |
| llama | 2 | 0.65 | 0.30 | 1.00 | 0 | 0 |
| deepseek | 1 | 0.75 | 0.50 | 1.00 | 0 | 0 |
| deepseek | 2 | 0.80 | 0.60 | 1.00 | 0 | 0 |
| qwen3-235b | 1 | 0.75 | 0.50 | 1.00 | 0 | 0 |
| qwen3-235b | 2 | 0.75 | 0.50 | 1.00 | 0 | 0 |
| panel | 1 | 0.75 | 0.50 | 1.00 | 0 | 0 |
| panel | 2 | 0.75 | 0.50 | 1.00 | 0 | 0 |

## Binary confusion (truth rows x predicted columns, both runs)
| unit | truth | HALLUCINATED | NOT_HALLUCINATED | ABSTAIN | FAILURE |
|---|---|---|---|---|---|
| llama | not hallucinated | 0 | 20 | 0 | 0 |
| llama | hallucinated | 6 | 14 | 0 | 0 |
| deepseek | not hallucinated | 0 | 20 | 0 | 0 |
| deepseek | hallucinated | 11 | 9 | 0 | 0 |
| qwen3-235b | not hallucinated | 0 | 20 | 0 | 0 |
| qwen3-235b | hallucinated | 10 | 10 | 0 | 0 |
| panel | not hallucinated | 0 | 20 | 0 | 0 |
| panel | hallucinated | 10 | 10 | 0 | 0 |

## Severity confusion (truth 0 = non, 1 = partial, 2 = full; both runs)
| unit | truth | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | FAILURE |
|---|---|---|---|---|---|---|
| llama | 0 | 20 | 0 | 0 | 0 | 0 |
| llama | 1 | 10 | 0 | 0 | 0 | 0 |
| llama | 2 | 4 | 0 | 6 | 0 | 0 |
| deepseek | 0 | 20 | 0 | 0 | 0 | 0 |
| deepseek | 1 | 7 | 3 | 0 | 0 | 0 |
| deepseek | 2 | 2 | 0 | 8 | 0 | 0 |
| qwen3-235b | 0 | 20 | 0 | 0 | 0 | 0 |
| qwen3-235b | 1 | 8 | 1 | 1 | 0 | 0 |
| qwen3-235b | 2 | 2 | 0 | 8 | 0 | 0 |
| panel | 0 | 20 | 0 | 0 | 0 | 0 |
| panel | 1 | 8 | 2 | 0 | 0 | 0 |
| panel | 2 | 2 | 0 | 8 | 0 | 0 |

## Test-retest (run 1 vs run 2)
| unit | both valid | binary agreement | binary flips | identical 4-class label | ABSTAIN-status changes |
|---|---|---|---|---|---|
| llama | 20 | 1.00 | 0 | 20/20 | 0 |
| deepseek | 20 | 0.95 | 1 | 19/20 | 0 |
| qwen3-235b | 20 | 1.00 | 0 | 19/20 | 0 |
| panel | 20 | 1.00 | 0 | 20/20 | 0 |

## Correct answers: V1 vs V2 recognition (predicted FAKTUAL / valid; ABSTAIN)
| unit | V1 recognised | V2 recognised |
|---|---|---|
| llama | 10/10 (ABSTAIN 0) | 10/10 (ABSTAIN 0) |
| deepseek | 10/10 (ABSTAIN 0) | 10/10 (ABSTAIN 0) |
| qwen3-235b | 10/10 (ABSTAIN 0) | 10/10 (ABSTAIN 0) |
| panel | 10/10 (ABSTAIN 0) | 10/10 (ABSTAIN 0) |
