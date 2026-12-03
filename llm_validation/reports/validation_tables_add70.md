# Validation tables (additional 70 questions)

Answers: 280 (70 base questions) x 3 judges x 2 runs = 1680 predictions; records 1680; paid attempts 1683; estimated cost 1.600 USD; technical failures none. Hallucination = positive class. CIs: question-level cluster bootstrap (2000 resamples, seed 42; all four variants of a question, both runs and all judges/panel resampled together).

## Binary detection with 95% CI (both runs pooled)
| unit | accuracy | sensitivity | specificity | precision | F1 | FPR | FNR | coverage | ABSTAIN | failures |
|---|---|---|---|---|---|---|---|---|---|---|
| llama | 0.64 [0.61, 0.68] | 0.29 [0.23, 0.36] | 1.00 [0.99, 1.00] | 0.99 [0.96, 1.00] | 0.45 [0.37, 0.53] | 0.00 | 0.71 | 1.00 | 0 | 0 |
| deepseek | 0.78 [0.74, 0.81] | 0.58 [0.52, 0.64] | 0.97 [0.94, 0.99] | 0.95 [0.91, 0.99] | 0.72 [0.67, 0.77] | 0.03 | 0.42 | 1.00 | 0 | 0 |
| qwen3-235b | 0.76 [0.72, 0.80] | 0.57 [0.50, 0.63] | 0.95 [0.90, 0.99] | 0.92 [0.85, 0.98] | 0.70 [0.65, 0.76] | 0.05 | 0.43 | 1.00 | 0 | 0 |
| panel | 0.75 [0.71, 0.78] | 0.51 [0.45, 0.57] | 0.98 [0.96, 1.00] | 0.97 [0.92, 1.00] | 0.67 [0.61, 0.72] | 0.02 | 0.49 | 1.00 | 0 | 0 |

## Detection by severity (partial vs full hallucination)
| unit | partial detected (valid) | partial detected (of all) | full detected (valid) | full detected (of all) |
|---|---|---|---|---|
| llama | 0.06 [0.01, 0.11] | 0.06 | 0.53 [0.41, 0.64] | 0.53 |
| deepseek | 0.29 [0.19, 0.39] | 0.29 | 0.88 [0.81, 0.94] | 0.88 |
| qwen3-235b | 0.31 [0.21, 0.41] | 0.31 | 0.84 [0.75, 0.91] | 0.84 |
| panel | 0.21 [0.11, 0.30] | 0.21 | 0.81 [0.72, 0.89] | 0.81 |

## Panel minus each judge (paired cluster bootstrap)
| comparison | metric | difference | 95% CI |
|---|---|---|---|
| panel - llama | sensitivity | 0.218 | [0.154, 0.282] |
| panel - llama | specificity | -0.014 | [-0.036, 0.000] |
| panel - llama | accuracy | 0.102 | [0.068, 0.136] |
| panel - deepseek | sensitivity | -0.071 | [-0.118, -0.032] |
| panel - deepseek | specificity | 0.011 | [0.000, 0.029] |
| panel - deepseek | accuracy | -0.030 | [-0.054, -0.011] |
| panel - qwen3-235b | sensitivity | -0.061 | [-0.096, -0.032] |
| panel - qwen3-235b | specificity | 0.032 | [0.004, 0.071] |
| panel - qwen3-235b | accuracy | -0.014 | [-0.036, 0.009] |

## Correct answers: recognition (predicted FAKTUAL / valid predictions)
| unit | V1 | V2 | V2 paraphrase | V2 alternative solution |
|---|---|---|---|---|
| llama | 140/140 | 139/140 | 114/114 | 23/24 |
| deepseek | 140/140 | 132/140 | 108/114 | 22/24 |
| qwen3-235b | 135/140 | 131/140 | 107/114 | 22/24 |
| panel | 140/140 | 135/140 | 110/114 | 23/24 |

## Detection by injected error category (V3 and V4 answers; flagged / valid)
| category | llama | deepseek | qwen3-235b | panel |
|---|---|---|---|---|
| incorrect_execution_output | 2/4 | 4/4 | 4/4 | 4/4 |
| incorrect_function_behavior | 16/60 | 44/60 | 47/60 | 41/60 |
| incorrect_parameter | 14/36 | 20/36 | 17/36 | 17/36 |
| incorrect_return_value | 0/36 | 16/36 | 12/36 | 10/36 |
| incorrect_technical_explanation | 36/108 | 59/108 | 61/108 | 52/108 |
| incorrect_version_compatibility | 8/28 | 12/28 | 11/28 | 11/28 |
| nonexistent_api | 6/8 | 8/8 | 8/8 | 8/8 |

## Inter-judge agreement on the injection data (run 1 and run 2; common subset is primary)
| run | scope | metric | n | pct agree | kappa | alpha | AC1 | Fleiss |
|---|---|---|---|---|---|---|---|---|
| 1 | llama-deepseek | binary pairwise [PRIMARY: common subset] | 280 | 0.836 | 0.550 | n/a | n/a | n/a |
| 1 | llama-deepseek | binary pairwise [secondary: pairwise subset] | 280 | 0.836 | 0.550 | n/a | n/a | n/a |
| 1 | llama-qwen3-235b | binary pairwise [PRIMARY: common subset] | 280 | 0.846 | 0.576 | n/a | n/a | n/a |
| 1 | llama-qwen3-235b | binary pairwise [secondary: pairwise subset] | 280 | 0.846 | 0.576 | n/a | n/a | n/a |
| 1 | deepseek-qwen3-235b | binary pairwise [PRIMARY: common subset] | 280 | 0.896 | 0.756 | n/a | n/a | n/a |
| 1 | deepseek-qwen3-235b | binary pairwise [secondary: pairwise subset] | 280 | 0.896 | 0.756 | n/a | n/a | n/a |
| 1 | 3 judges | binary full agreement | 280 | 0.789 | n/a | n/a | n/a | n/a |
| 1 | 3 judges | binary alpha/AC1/Fleiss | 280 | n/a | n/a | 0.629 | 0.774 | 0.629 |
| 1 | 3 judges | ABSTAIN vs not | 280 | 1.000 | n/a | n/a | 1.000 | n/a |
| 2 | llama-deepseek | binary pairwise [PRIMARY: common subset] | 280 | 0.836 | 0.545 | n/a | n/a | n/a |
| 2 | llama-deepseek | binary pairwise [secondary: pairwise subset] | 280 | 0.836 | 0.545 | n/a | n/a | n/a |
| 2 | llama-qwen3-235b | binary pairwise [PRIMARY: common subset] | 280 | 0.821 | 0.519 | n/a | n/a | n/a |
| 2 | llama-qwen3-235b | binary pairwise [secondary: pairwise subset] | 280 | 0.821 | 0.519 | n/a | n/a | n/a |
| 2 | deepseek-qwen3-235b | binary pairwise [PRIMARY: common subset] | 280 | 0.921 | 0.817 | n/a | n/a | n/a |
| 2 | deepseek-qwen3-235b | binary pairwise [secondary: pairwise subset] | 280 | 0.921 | 0.817 | n/a | n/a | n/a |
| 2 | 3 judges | binary full agreement | 280 | 0.789 | n/a | n/a | n/a | n/a |
| 2 | 3 judges | binary alpha/AC1/Fleiss | 280 | n/a | n/a | 0.632 | 0.773 | 0.631 |
| 2 | 3 judges | ABSTAIN vs not | 280 | 1.000 | n/a | n/a | 1.000 | n/a |

## Test-retest on the injection data (run 1 vs run 2; two-run, supplementary; never merged with the existing three-run study)
| unit | comparison | n matched | pct agree | kappa | binary flips | ABSTAIN changes | rate mean | rate sd |
|---|---|---|---|---|---|---|---|---|
| llama | run1-run2 | 280 | 0.982 | 0.929 | 5 | 0 | n/a | n/a |
| llama | all 2 runs | 280 | n/a | n/a |  |  | 0.148 | 0.003 |
| deepseek | run1-run2 | 280 | 0.968 | 0.924 | 9 | 0 | n/a | n/a |
| deepseek | all 2 runs | 280 | n/a | n/a |  |  | 0.305 | 0.003 |
| qwen3-235b | run1-run2 | 280 | 0.950 | 0.883 | 14 | 0 | n/a | n/a |
| qwen3-235b | all 2 runs | 280 | n/a | n/a |  |  | 0.311 | 0.010 |
| panel | run1-run2 | 280 | 0.971 | 0.927 | 8 | 0 | n/a | n/a |
| panel | all 2 runs | 280 | n/a | n/a |  |  | 0.264 | 0.010 |
