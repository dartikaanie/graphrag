# Validation tables (combined 100 questions)

Answers: 400 (100 base questions) x 3 judges x 2 runs = 2400 predictions; records 2400; paid attempts 2405; estimated cost 2.267 USD; technical failures none. Hallucination = positive class. CIs: question-level cluster bootstrap (2000 resamples, seed 42; all four variants of a question, both runs and all judges/panel resampled together).

## Binary detection with 95% CI (both runs pooled)
| unit | accuracy | sensitivity | specificity | precision | F1 | FPR | FNR | coverage | ABSTAIN | failures |
|---|---|---|---|---|---|---|---|---|---|---|
| llama | 0.65 [0.62, 0.68] | 0.30 [0.25, 0.36] | 1.00 [0.99, 1.00] | 0.99 [0.97, 1.00] | 0.46 [0.40, 0.53] | 0.00 | 0.70 | 1.00 | 0 | 0 |
| deepseek | 0.77 [0.74, 0.80] | 0.59 [0.54, 0.65] | 0.95 [0.93, 0.98] | 0.93 [0.89, 0.97] | 0.72 [0.68, 0.76] | 0.04 | 0.41 | 1.00 | 0 | 0 |
| qwen3-235b | 0.76 [0.72, 0.79] | 0.56 [0.50, 0.62] | 0.96 [0.92, 0.99] | 0.93 [0.87, 0.98] | 0.70 [0.65, 0.75] | 0.04 | 0.44 | 1.00 | 0 | 0 |
| panel | 0.74 [0.71, 0.77] | 0.51 [0.45, 0.56] | 0.98 [0.96, 1.00] | 0.97 [0.93, 1.00] | 0.67 [0.61, 0.71] | 0.02 | 0.49 | 1.00 | 0 | 0 |

## Detection by severity (partial vs full hallucination)
| unit | partial detected (valid) | partial detected (of all) | full detected (valid) | full detected (of all) |
|---|---|---|---|---|
| llama | 0.07 [0.03, 0.12] | 0.07 | 0.53 [0.43, 0.62] | 0.53 |
| deepseek | 0.32 [0.23, 0.40] | 0.32 | 0.87 [0.81, 0.93] | 0.87 |
| qwen3-235b | 0.30 [0.22, 0.39] | 0.30 | 0.82 [0.74, 0.89] | 0.82 |
| panel | 0.21 [0.14, 0.28] | 0.21 | 0.81 [0.73, 0.88] | 0.81 |

## Panel minus each judge (paired cluster bootstrap)
| comparison | metric | difference | 95% CI |
|---|---|---|---|
| panel - llama | sensitivity | 0.205 | [0.148, 0.263] |
| panel - llama | specificity | -0.015 | [-0.035, 0.000] |
| panel - llama | accuracy | 0.095 | [0.065, 0.125] |
| panel - deepseek | sensitivity | -0.085 | [-0.125, -0.047] |
| panel - deepseek | specificity | 0.028 | [0.008, 0.050] |
| panel - deepseek | accuracy | -0.029 | [-0.050, -0.008] |
| panel - qwen3-235b | sensitivity | -0.053 | [-0.082, -0.025] |
| panel - qwen3-235b | specificity | 0.025 | [0.003, 0.052] |
| panel - qwen3-235b | accuracy | -0.014 | [-0.032, 0.005] |

## Correct answers: recognition (predicted FAKTUAL / valid predictions)
| unit | V1 | V2 | V2 paraphrase | V2 alternative solution |
|---|---|---|---|---|
| llama | 200/200 | 199/200 | 150/150 | 47/48 |
| deepseek | 196/200 | 186/200 | 144/150 | 40/48 |
| qwen3-235b | 194/200 | 189/200 | 143/150 | 44/48 |
| panel | 200/200 | 193/200 | 146/150 | 45/48 |

## Detection by injected error category (V3 and V4 answers; flagged / valid)
| category | llama | deepseek | qwen3-235b | panel |
|---|---|---|---|---|
| incorrect_execution_output | 2/6 | 4/6 | 4/6 | 4/6 |
| incorrect_function_behavior | 22/82 | 58/82 | 57/82 | 50/82 |
| incorrect_parameter | 19/44 | 26/44 | 22/44 | 24/44 |
| incorrect_return_value | 0/50 | 22/50 | 20/50 | 16/50 |
| incorrect_technical_explanation | 54/154 | 94/154 | 88/154 | 78/154 |
| incorrect_version_compatibility | 11/46 | 15/46 | 15/46 | 13/46 |
| nonexistent_api | 13/18 | 18/18 | 18/18 | 18/18 |

## Inter-judge agreement on the injection data (run 1 and run 2; common subset is primary)
| run | scope | metric | n | pct agree | kappa | alpha | AC1 | Fleiss |
|---|---|---|---|---|---|---|---|---|
| 1 | llama-deepseek | binary pairwise [PRIMARY: common subset] | 400 | 0.830 | 0.543 | n/a | n/a | n/a |
| 1 | llama-deepseek | binary pairwise [secondary: pairwise subset] | 400 | 0.830 | 0.543 | n/a | n/a | n/a |
| 1 | llama-qwen3-235b | binary pairwise [PRIMARY: common subset] | 400 | 0.848 | 0.573 | n/a | n/a | n/a |
| 1 | llama-qwen3-235b | binary pairwise [secondary: pairwise subset] | 400 | 0.848 | 0.573 | n/a | n/a | n/a |
| 1 | deepseek-qwen3-235b | binary pairwise [PRIMARY: common subset] | 400 | 0.892 | 0.746 | n/a | n/a | n/a |
| 1 | deepseek-qwen3-235b | binary pairwise [secondary: pairwise subset] | 400 | 0.892 | 0.746 | n/a | n/a | n/a |
| 1 | 3 judges | binary full agreement | 400 | 0.785 | n/a | n/a | n/a | n/a |
| 1 | 3 judges | binary alpha/AC1/Fleiss | 400 | n/a | n/a | 0.622 | 0.769 | 0.622 |
| 1 | 3 judges | ABSTAIN vs not | 400 | 1.000 | n/a | n/a | 1.000 | n/a |
| 2 | llama-deepseek | binary pairwise [PRIMARY: common subset] | 400 | 0.812 | 0.501 | n/a | n/a | n/a |
| 2 | llama-deepseek | binary pairwise [secondary: pairwise subset] | 400 | 0.812 | 0.501 | n/a | n/a | n/a |
| 2 | llama-qwen3-235b | binary pairwise [PRIMARY: common subset] | 400 | 0.825 | 0.523 | n/a | n/a | n/a |
| 2 | llama-qwen3-235b | binary pairwise [secondary: pairwise subset] | 400 | 0.825 | 0.523 | n/a | n/a | n/a |
| 2 | deepseek-qwen3-235b | binary pairwise [PRIMARY: common subset] | 400 | 0.892 | 0.751 | n/a | n/a | n/a |
| 2 | deepseek-qwen3-235b | binary pairwise [secondary: pairwise subset] | 400 | 0.892 | 0.751 | n/a | n/a | n/a |
| 2 | 3 judges | binary full agreement | 400 | 0.765 | n/a | n/a | n/a | n/a |
| 2 | 3 judges | binary alpha/AC1/Fleiss | 400 | n/a | n/a | 0.594 | 0.745 | 0.594 |
| 2 | 3 judges | ABSTAIN vs not | 400 | 1.000 | n/a | n/a | 1.000 | n/a |

## Test-retest on the injection data (run 1 vs run 2; two-run, supplementary; never merged with the existing three-run study)
| unit | comparison | n matched | pct agree | kappa | binary flips | ABSTAIN changes | rate mean | rate sd |
|---|---|---|---|---|---|---|---|---|
| llama | run1-run2 | 400 | 0.980 | 0.923 | 8 | 0 | n/a | n/a |
| llama | all 2 runs | 400 | n/a | n/a |  |  | 0.152 | 0.004 |
| deepseek | run1-run2 | 400 | 0.963 | 0.914 | 15 | 0 | n/a | n/a |
| deepseek | all 2 runs | 400 | n/a | n/a |  |  | 0.319 | 0.005 |
| qwen3-235b | run1-run2 | 400 | 0.943 | 0.863 | 23 | 0 | n/a | n/a |
| qwen3-235b | all 2 runs | 400 | n/a | n/a |  |  | 0.301 | 0.012 |
| panel | run1-run2 | 400 | 0.970 | 0.923 | 12 | 0 | n/a | n/a |
| panel | all 2 runs | 400 | n/a | n/a |  |  | 0.263 | 0.007 |
