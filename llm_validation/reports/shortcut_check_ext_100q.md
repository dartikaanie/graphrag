# Style-confound / shortcut check

n = 400 answers from 100 base questions; GroupKFold by base question (5 folds); features use candidate text only.

| task | grouped-CV accuracy | majority baseline | margin | n |
|---|---|---|---|---|
| binary | 0.495 | 0.500 | -0.005 | 400 |
| multiclass | 0.500 | 0.500 | +0.000 | 400 |

A margin near 0 suggests these simple features do not predict the label beyond the base rate; a clearly positive margin indicates possible style leakage and the affected variants should be revised and re-verified. No threshold is predefined; interpret with the feature means below.

## Feature means by label
| label | chars | words | sentences | code_blocks | lines | digit_ratio | punct_ratio | hedge_words | error_markers | backticks |
|---|---|---|---|---|---|---|---|---|---|---|
| full_hallucination | 591.51 | 82.92 | 3.54 | 0.41 | 10.56 | 0.01 | 0.08 | 0.21 | 0.21 | 1.14 |
| non_hallucination | 595.79 | 83.48 | 3.54 | 0.43 | 10.75 | 0.01 | 0.08 | 0.21 | 0.17 | 1.14 |
| partial_hallucination | 612.23 | 86.12 | 3.63 | 0.43 | 10.75 | 0.01 | 0.07 | 0.23 | 0.18 | 1.14 |

## Length ratio vs V1 (mean, min, max)
| variant | mean | min | max |
|---|---|---|---|
| V2 | 0.99 | 0.77 | 1.53 |
| V3 | 1.02 | 0.92 | 1.18 |
| V4 | 0.99 | 0.64 | 1.23 |
