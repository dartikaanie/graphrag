# Method 4 - Judge sensitivity analysis (existing data)

Zero API calls. Direction = first minus second cell (negative = first lower). Matched subset S = items non-ABSTAIN in all 5 cells and 3 runs, per unit (Llama 280, DeepSeek 253, Qwen 261, panel 265); own-denominator differences are in `contrasts_per_run.csv`. Judges, runs and panel are derived from the same items, so the 12 unit x run combinations are dependent observations; direction counts are descriptive evidence, not independent replications, and direction consistency is not statistical significance. Uncertainty is the original T6 (3-run-mean difference, item bootstrap CI, McNemar on 3-run majority, Holm over 7 contrasts per unit), re-run with redirected output; reproduction mismatches vs reference CSV: 0 of 28.

## Direction stability (12 combinations = 4 units x 3 runs; per-unit strings are runs 1-3)
| kind | contrast | dec | inc | 0 | mean pp | min | max | sd | panel mean pp | llama | deepseek | qwen | panel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| primary | A - C-Acc | 5 | 7 | 0 | 1.15 | -1.92 | 4.29 | 1.90 | 1.13 | +++ | --+ | +-- | +-+ |
| primary | A - C-Acc+Vote | 3 | 9 | 0 | 0.79 | -5.53 | 3.77 | 2.55 | 1.76 | +++ | +-- | -++ | +++ |
| primary | B-Vec - C-Acc | 0 | 11 | 1 | 3.15 | 0.00 | 6.32 | 2.00 | 3.27 | +++ | +++ | +0+ | +++ |
| primary | B-Vec - C-Acc+Vote | 0 | 12 | 0 | 2.79 | 0.40 | 7.91 | 2.26 | 3.90 | +++ | +++ | +++ | +++ |
| primary | C-Acc - C-Acc+Vote | 5 | 6 | 1 | -0.36 | -5.14 | 3.45 | 2.59 | 0.63 | -+0 | +-- | -++ | ++- |
| exploratory | B-Vec - B-Acc | 1 | 11 | 0 | 1.97 | -1.19 | 5.93 | 1.85 | 2.26 | +++ | ++- | +++ | +++ |
| exploratory | B-Acc - C-Acc | 3 | 8 | 1 | 1.19 | -2.68 | 5.53 | 2.21 | 1.01 | +0+ | +++ | +-- | +-+ |

## Paired uncertainty, panel (T6)
| kind | contrast | n_S | mean diff pp | 95% CI | CI excludes 0 | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| primary | A - C-Acc | 265 | 1.13 | [-4.53, 6.67] | False | 1.000 | 1.000 |
| primary | A - C-Acc+Vote | 265 | 1.76 | [-4.03, 7.42] | False | 0.500 | 1.000 |
| exploratory | B-Vec - B-Acc | 265 | 2.26 | [-1.89, 6.42] | False | 0.401 | 1.000 |
| primary | B-Vec - C-Acc | 265 | 3.27 | [-1.64, 8.05] | False | 0.443 | 1.000 |
| primary | B-Vec - C-Acc+Vote | 265 | 3.90 | [-0.88, 8.68] | False | 0.098 | 0.689 |
| exploratory | B-Acc - C-Acc | 265 | 1.01 | [-3.40, 5.66] | False | 1.000 | 1.000 |
| primary | C-Acc - C-Acc+Vote | 265 | 0.63 | [-3.90, 5.41] | False | 0.512 | 1.000 |

## Per-judge CIs excluding 0
| unit | contrast | mean diff pp | 95% CI | Holm p |
|---|---|---|---|---|
| llama | A - C-Acc | 3.45 | [0.83, 6.19] | 0.445 |
| llama | A - C-Acc+Vote | 2.86 | [0.36, 5.60] | 0.481 |
| deepseek | B-Vec - C-Acc | 5.67 | [0.00, 11.33] | 1.000 |

## Leave-one-judge-out and strict/lenient bounds (primary contrasts; mean over 3 runs of the difference in pp, common subset S(panel))
Rules: `original` = repo 2-judge rule (item counts only if the two judges agree on hallucinated status); `strict` = hallucinated only if both are; `lenient` = if either is. strict/lenient use items with two non-ABSTAIN predictions; items with an ABSTAIN among the two are excluded and counted in the CSV (`max_items_excluded_abstain_involved`). These are CONDITIONAL bounds on the eligible subset (items with two non-ABSTAIN predictions in the compared cells); they are not bounds for the whole dataset, and the denominator (min n evaluable, of n_common_S) is shown per row. The original-rule rows preserve the repo's original handling and are the reproduction analysis. These rules are exploratory and do not replace the official panel.
| contrast | configuration | rule | mean diff pp | run1 | run2 | run3 | min n evaluable |
|---|---|---|---|---|---|---|---|
| A - C-Acc | full panel | panel | 1.13 | 1.89 | -0.38 | 1.89 | 265 |
| A - C-Acc | exclude llama | original | 0.38 | 1.06 | -1.53 | 1.63 | 194 |
| A - C-Acc | exclude llama | strict | 0.24 | 1.21 | -1.77 | 1.29 | 261 |
| A - C-Acc | exclude llama | lenient | 0.31 | -0.31 | 0.25 | 1.00 | 261 |
| A - C-Acc | exclude deepseek | original | 3.78 | 3.92 | 3.74 | 3.69 | 171 |
| A - C-Acc | exclude deepseek | strict | 2.63 | 2.63 | 2.63 | 2.63 | 263 |
| A - C-Acc | exclude deepseek | lenient | 1.42 | 3.53 | -0.28 | 1.01 | 263 |
| A - C-Acc | exclude qwen3-235b | original | 3.26 | 4.25 | 2.13 | 3.39 | 177 |
| A - C-Acc | exclude qwen3-235b | strict | 2.26 | 3.01 | 1.50 | 2.26 | 263 |
| A - C-Acc | exclude qwen3-235b | lenient | 1.55 | 0.50 | 0.63 | 3.53 | 263 |
| A - C-Acc+Vote | full panel | panel | 1.76 | 3.77 | 1.13 | 0.38 | 265 |
| A - C-Acc+Vote | exclude llama | original | -0.24 | 2.59 | -2.08 | -1.23 | 182 |
| A - C-Acc+Vote | exclude llama | strict | 0.49 | 3.51 | -0.50 | -1.55 | 259 |
| A - C-Acc+Vote | exclude llama | lenient | -2.03 | -2.61 | -4.13 | 0.65 | 259 |
| A - C-Acc+Vote | exclude deepseek | original | 2.91 | 0.61 | 3.87 | 4.25 | 179 |
| A - C-Acc+Vote | exclude deepseek | strict | 2.01 | 0.38 | 2.63 | 3.02 | 264 |
| A - C-Acc+Vote | exclude deepseek | lenient | 1.72 | 1.13 | 2.51 | 1.51 | 264 |
| A - C-Acc+Vote | exclude qwen3-235b | original | 1.51 | 1.60 | 0.80 | 2.13 | 171 |
| A - C-Acc+Vote | exclude qwen3-235b | strict | 1.09 | 1.09 | 0.70 | 1.47 | 260 |
| A - C-Acc+Vote | exclude qwen3-235b | lenient | -0.37 | 1.77 | -2.96 | 0.07 | 260 |
| B-Vec - C-Acc | full panel | panel | 3.27 | 4.53 | 1.51 | 3.77 | 265 |
| B-Vec - C-Acc | exclude llama | original | 4.41 | 5.49 | 3.04 | 4.71 | 192 |
| B-Vec - C-Acc | exclude llama | strict | 2.91 | 3.65 | 1.05 | 4.02 | 261 |
| B-Vec - C-Acc | exclude llama | lenient | 4.15 | 4.98 | 5.15 | 2.31 | 261 |
| B-Vec - C-Acc | exclude deepseek | original | 2.62 | 3.92 | 1.67 | 2.27 | 171 |
| B-Vec - C-Acc | exclude deepseek | strict | 1.75 | 2.63 | 1.13 | 1.50 | 263 |
| B-Vec - C-Acc | exclude deepseek | lenient | 2.09 | 3.53 | 0.24 | 2.52 | 263 |
| B-Vec - C-Acc | exclude qwen3-235b | original | 3.55 | 4.19 | 2.50 | 3.95 | 170 |
| B-Vec - C-Acc | exclude qwen3-235b | strict | 2.27 | 2.66 | 1.52 | 2.65 | 263 |
| B-Vec - C-Acc | exclude qwen3-235b | lenient | 4.76 | 5.32 | 5.30 | 3.66 | 263 |
| B-Vec - C-Acc+Vote | full panel | panel | 3.90 | 6.42 | 3.02 | 2.26 | 265 |
| B-Vec - C-Acc+Vote | exclude llama | original | 3.79 | 7.02 | 2.49 | 1.85 | 182 |
| B-Vec - C-Acc+Vote | exclude llama | strict | 3.15 | 5.95 | 2.33 | 1.18 | 259 |
| B-Vec - C-Acc+Vote | exclude llama | lenient | 1.80 | 2.68 | 0.78 | 1.96 | 259 |
| B-Vec - C-Acc+Vote | exclude deepseek | original | 1.75 | 0.61 | 1.80 | 2.83 | 174 |
| B-Vec - C-Acc+Vote | exclude deepseek | strict | 1.13 | 0.38 | 1.14 | 1.89 | 264 |
| B-Vec - C-Acc+Vote | exclude deepseek | lenient | 2.39 | 1.13 | 3.03 | 3.02 | 264 |
| B-Vec - C-Acc+Vote | exclude qwen3-235b | original | 1.80 | 1.53 | 1.17 | 2.69 | 170 |
| B-Vec - C-Acc+Vote | exclude qwen3-235b | strict | 1.11 | 0.74 | 0.72 | 1.86 | 260 |
| B-Vec - C-Acc+Vote | exclude qwen3-235b | lenient | 2.84 | 6.60 | 1.71 | 0.21 | 260 |
| C-Acc - C-Acc+Vote | full panel | panel | 0.63 | 1.89 | 1.51 | -1.51 | 265 |
| C-Acc - C-Acc+Vote | exclude llama | original | -0.62 | 1.53 | -0.55 | -2.86 | 182 |
| C-Acc - C-Acc+Vote | exclude llama | strict | 0.24 | 2.30 | 1.27 | -2.84 | 259 |
| C-Acc - C-Acc+Vote | exclude llama | lenient | -2.34 | -2.30 | -4.38 | -0.35 | 259 |
| C-Acc - C-Acc+Vote | exclude deepseek | original | -0.87 | -3.31 | 0.13 | 0.56 | 171 |
| C-Acc - C-Acc+Vote | exclude deepseek | strict | -0.62 | -2.26 | 0.01 | 0.38 | 263 |
| C-Acc - C-Acc+Vote | exclude deepseek | lenient | 0.30 | -2.39 | 2.79 | 0.50 | 263 |
| C-Acc - C-Acc+Vote | exclude qwen3-235b | original | -1.75 | -2.65 | -1.33 | -1.26 | 171 |
| C-Acc - C-Acc+Vote | exclude qwen3-235b | strict | -1.17 | -1.92 | -0.80 | -0.78 | 260 |
| C-Acc - C-Acc+Vote | exclude qwen3-235b | lenient | -1.92 | 1.27 | -3.59 | -3.45 | 260 |
