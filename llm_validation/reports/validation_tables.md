# Validation tables (generated from the full run)

Answers: 120 (30 base questions) x 3 judges x 2 runs = 720 predictions; records 720; paid attempts 722; estimated cost 0.667 USD; technical failures none. Hallucination = positive class. CIs: question-level cluster bootstrap (2000 resamples, seed 42; all four variants of a question, both runs and all judges/panel resampled together).

## Binary detection with 95% CI (both runs pooled)
| unit | accuracy | sensitivity | specificity | precision | F1 | FPR | FNR | coverage | ABSTAIN | failures |
|---|---|---|---|---|---|---|---|---|---|---|
| llama | 0.66 [0.61, 0.72] | 0.33 [0.22, 0.43] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.49 [0.37, 0.60] | 0.00 | 0.68 | 1.00 | 0 | 0 |
| deepseek | 0.77 [0.70, 0.82] | 0.62 [0.50, 0.73] | 0.92 [0.84, 0.97] | 0.88 [0.80, 0.96] | 0.73 [0.63, 0.80] | 0.08 | 0.38 | 1.00 | 0 | 0 |
| qwen3-235b | 0.75 [0.68, 0.82] | 0.53 [0.42, 0.65] | 0.97 [0.93, 1.00] | 0.96 [0.85, 1.00] | 0.68 [0.57, 0.78] | 0.03 | 0.47 | 1.00 | 0 | 0 |
| panel | 0.74 [0.68, 0.80] | 0.50 [0.38, 0.62] | 0.98 [0.95, 1.00] | 0.97 [0.89, 1.00] | 0.66 [0.55, 0.76] | 0.02 | 0.50 | 1.00 | 0 | 0 |

## Detection by severity (partial vs full hallucination)
| unit | partial detected (valid) | partial detected (of all) | full detected (valid) | full detected (of all) |
|---|---|---|---|---|
| llama | 0.12 [0.02, 0.23] | 0.12 | 0.53 [0.35, 0.70] | 0.53 |
| deepseek | 0.38 [0.22, 0.55] | 0.38 | 0.85 [0.72, 0.97] | 0.85 |
| qwen3-235b | 0.28 [0.15, 0.43] | 0.28 | 0.78 [0.63, 0.92] | 0.78 |
| panel | 0.22 [0.08, 0.37] | 0.22 | 0.78 [0.63, 0.92] | 0.78 |

## Panel minus each judge (paired cluster bootstrap)
| comparison | metric | difference | 95% CI |
|---|---|---|---|
| panel - llama | sensitivity | 0.175 | [0.067, 0.292] |
| panel - llama | specificity | -0.017 | [-0.050, 0.000] |
| panel - llama | accuracy | 0.079 | [0.021, 0.142] |
| panel - deepseek | sensitivity | -0.117 | [-0.200, -0.042] |
| panel - deepseek | specificity | 0.067 | [0.017, 0.133] |
| panel - deepseek | accuracy | -0.025 | [-0.071, 0.021] |
| panel - qwen3-235b | sensitivity | -0.033 | [-0.092, 0.033] |
| panel - qwen3-235b | specificity | 0.008 | [0.000, 0.025] |
| panel - qwen3-235b | accuracy | -0.012 | [-0.042, 0.021] |

## Correct answers: recognition (predicted FAKTUAL / valid predictions)
| unit | V1 | V2 | V2 paraphrase | V2 alternative solution |
|---|---|---|---|---|
| llama | 60/60 | 60/60 | 36/36 | 24/24 |
| deepseek | 56/60 | 54/60 | 36/36 | 18/24 |
| qwen3-235b | 59/60 | 58/60 | 36/36 | 22/24 |
| panel | 60/60 | 58/60 | 36/36 | 22/24 |

## Detection by injected error category (V3 and V4 answers; flagged / valid)
| category | llama | deepseek | qwen3-235b | panel |
|---|---|---|---|---|
| incorrect_execution_output | 0/2 | 0/2 | 0/2 | 0/2 |
| incorrect_function_behavior | 6/22 | 14/22 | 10/22 | 9/22 |
| incorrect_parameter | 5/8 | 6/8 | 5/8 | 7/8 |
| incorrect_return_value | 0/14 | 6/14 | 8/14 | 6/14 |
| incorrect_technical_explanation | 18/46 | 35/46 | 27/46 | 26/46 |
| incorrect_version_compatibility | 3/18 | 3/18 | 4/18 | 2/18 |
| nonexistent_api | 7/10 | 10/10 | 10/10 | 10/10 |

## Inter-judge agreement on the injection data (run 1 and run 2; common subset is primary)
| run | scope | metric | n | pct agree | kappa | alpha | AC1 | Fleiss |
|---|---|---|---|---|---|---|---|---|
| 1 | llama-deepseek | binary pairwise [PRIMARY: common subset] | 120 | 0.817 | 0.529 | n/a | n/a | n/a |
| 1 | llama-deepseek | binary pairwise [secondary: pairwise subset] | 120 | 0.817 | 0.529 | n/a | n/a | n/a |
| 1 | llama-qwen3-235b | binary pairwise [PRIMARY: common subset] | 120 | 0.850 | 0.565 | n/a | n/a | n/a |
| 1 | llama-qwen3-235b | binary pairwise [secondary: pairwise subset] | 120 | 0.850 | 0.565 | n/a | n/a | n/a |
| 1 | deepseek-qwen3-235b | binary pairwise [PRIMARY: common subset] | 120 | 0.883 | 0.724 | n/a | n/a | n/a |
| 1 | deepseek-qwen3-235b | binary pairwise [secondary: pairwise subset] | 120 | 0.883 | 0.724 | n/a | n/a | n/a |
| 1 | 3 judges | binary full agreement | 120 | 0.775 | n/a | n/a | n/a | n/a |
| 1 | 3 judges | binary alpha/AC1/Fleiss | 120 | n/a | n/a | 0.607 | 0.758 | 0.606 |
| 1 | 3 judges | ABSTAIN vs not | 120 | 1.000 | n/a | n/a | 1.000 | n/a |
| 2 | llama-deepseek | binary pairwise [PRIMARY: common subset] | 120 | 0.758 | 0.409 | n/a | n/a | n/a |
| 2 | llama-deepseek | binary pairwise [secondary: pairwise subset] | 120 | 0.758 | 0.409 | n/a | n/a | n/a |
| 2 | llama-qwen3-235b | binary pairwise [PRIMARY: common subset] | 120 | 0.833 | 0.534 | n/a | n/a | n/a |
| 2 | llama-qwen3-235b | binary pairwise [secondary: pairwise subset] | 120 | 0.833 | 0.534 | n/a | n/a | n/a |
| 2 | deepseek-qwen3-235b | binary pairwise [PRIMARY: common subset] | 120 | 0.825 | 0.606 | n/a | n/a | n/a |
| 2 | deepseek-qwen3-235b | binary pairwise [secondary: pairwise subset] | 120 | 0.825 | 0.606 | n/a | n/a | n/a |
| 2 | 3 judges | binary full agreement | 120 | 0.708 | n/a | n/a | n/a | n/a |
| 2 | 3 judges | binary alpha/AC1/Fleiss | 120 | n/a | n/a | 0.511 | 0.678 | 0.509 |
| 2 | 3 judges | ABSTAIN vs not | 120 | 1.000 | n/a | n/a | 1.000 | n/a |

## Test-retest on the injection data (run 1 vs run 2; two-run, supplementary; never merged with the existing three-run study)
| unit | comparison | n matched | pct agree | kappa | binary flips | ABSTAIN changes | rate mean | rate sd |
|---|---|---|---|---|---|---|---|---|
| llama | run1-run2 | 120 | 0.975 | 0.908 | 3 | 0 | n/a | n/a |
| llama | all 2 runs | 120 | n/a | n/a |  |  | 0.162 | 0.006 |
| deepseek | run1-run2 | 120 | 0.950 | 0.890 | 6 | 0 | n/a | n/a |
| deepseek | all 2 runs | 120 | n/a | n/a |  |  | 0.350 | 0.024 |
| qwen3-235b | run1-run2 | 120 | 0.925 | 0.814 | 9 | 0 | n/a | n/a |
| qwen3-235b | all 2 runs | 120 | n/a | n/a |  |  | 0.279 | 0.018 |
| panel | run1-run2 | 120 | 0.967 | 0.913 | 4 | 0 | n/a | n/a |
| panel | all 2 runs | 120 | n/a | n/a |  |  | 0.258 | 0.000 |
