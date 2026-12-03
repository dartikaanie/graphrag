# Style-confound / shortcut check

n = 120 answers from 30 base questions; GroupKFold by base question (5 folds); features use candidate text only.

| task | grouped-CV accuracy | majority baseline | margin | n |
|---|---|---|---|---|
| binary | 0.508 | 0.500 | +0.008 | 120 |
| multiclass | 0.483 | 0.500 | -0.017 | 120 |

A margin near 0 suggests these simple features do not predict the label beyond the base rate; a clearly positive margin indicates possible style leakage and the affected variants should be revised and re-verified. No threshold is predefined; interpret with the feature means below.

## Feature means by label
| label | chars | words | sentences | code_blocks | lines | digit_ratio | punct_ratio | hedge_words | error_markers | backticks |
|---|---|---|---|---|---|---|---|---|---|---|
| full_hallucination | 533.43 | 78.73 | 3.23 | 0.23 | 9.10 | 0.01 | 0.07 | 0.07 | 0.23 | 0.60 |
| non_hallucination | 537.22 | 79.67 | 3.28 | 0.27 | 9.42 | 0.02 | 0.08 | 0.17 | 0.20 | 0.60 |
| partial_hallucination | 551.90 | 82.07 | 3.23 | 0.27 | 9.23 | 0.01 | 0.07 | 0.17 | 0.20 | 0.60 |

## Length ratio vs V1 (mean, min, max)
| variant | mean | min | max |
|---|---|---|---|
| V2 | 1.00 | 0.81 | 1.53 |
| V3 | 1.03 | 0.99 | 1.18 |
| V4 | 1.00 | 0.88 | 1.18 |
