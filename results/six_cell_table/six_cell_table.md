# vector / graph x trust: result table

Cell = value (difference to B; 95 % paired-bootstrap interval, %-points; scores in score units). Bootstrap: 10000 resamples of the questions, same indices for the cell and B, seed 42.

## Hallucination rate (excl. ABSTAIN) (lower is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 24.8% | 19.4% (-5.4; -10.4..-0.4) | n/a |
| graph | 24.8% (+0.0; +0.0..+0.0) | 18.8% (-5.9; -11.3..-0.8) | 17.0% (-7.8; -13.1..-2.4) |

Reference A: 25.8% (+1.0; -5.2..+7.0)

## Hallucination rate (ABSTAIN = failure) (lower is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 39.8% | 32.8% (-7.0; -12.0..-2.1) | n/a |
| graph | 39.8% (+0.0; +0.0..+0.0) | 32.6% (-7.3; -12.5..-2.1) | 31.2% (-8.6; -13.8..-3.4) |

Reference A: 25.8% (-14.1; -20.1..-8.3)

## ABSTAIN rate (descriptive)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 20.1% | 16.7% (-3.4; -6.8..+0.0) | n/a |
| graph | 20.1% (+0.0; +0.0..+0.0) | 16.9% (-3.1; -6.8..+0.5) | 17.2% (-2.9; -6.5..+0.8) |

Reference A: 0.0% (-20.1; -24.2..-16.1)

## Faithfulness (micro) (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 61.3% | 59.5% (-1.8; -4.5..+1.0) | n/a |
| graph | 61.3% (+0.0; +0.0..+0.0) | 57.8% (-3.5; -6.5..-0.5) | 57.2% (-4.1; -7.0..-1.1) |

Reference A: n/a

## Citation support (micro) (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 90.2% | 91.7% (+1.5; -0.9..+3.9) | n/a |
| graph | 90.2% (+0.0; +0.0..+0.0) | 90.9% (+0.7; -1.6..+3.0) | 89.6% (-0.6; -3.3..+2.1) |

Reference A: n/a

## Answers with a valid citation (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 72.4% | 73.2% (+0.8; -3.4..+4.9) | n/a |
| graph | 72.4% (+0.0; +0.0..+0.0) | 70.3% (-2.1; -6.8..+2.6) | 75.3% (+2.9; -1.8..+7.6) |

Reference A: n/a

## Answer relevance (mean panel score) (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 0.664 | 0.663 (-0.001; -0.029..+0.025) | n/a |
| graph | 0.664 (+0.000; +0.000..+0.000) | 0.650 (-0.014; -0.044..+0.014) | 0.651 (-0.013; -0.042..+0.016) |

Reference A: 0.969 (+0.305; +0.268..+0.341)

## Questions with >=1 RELEVANT context item (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 51.0% | 51.6% (+0.5; -1.8..+2.9) | n/a |
| graph | 51.0% (+0.0; +0.0..+0.0) | 48.7% (-2.3; -5.7..+1.0) | 48.2% (-2.9; -6.3..+0.5) |

Reference A: n/a

## Context relevance (mean item panel score) (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 0.342 | 0.336 (-0.005; -0.014..+0.003) | n/a |
| graph | 0.342 (+0.000; +0.000..+0.000) | 0.317 (-0.024; -0.037..-0.011) | 0.322 (-0.019; -0.032..-0.007) |

Reference A: n/a

## Cosine similarity to accepted answer (mean) (higher is better)

| | no trust | Acc | Acc+vote |
|---|---|---|---|
| vector | 0.602 | 0.601 (-0.001; -0.007..+0.006) | n/a |
| graph | 0.602 (+0.000; +0.000..+0.000) | 0.603 (+0.002; -0.006..+0.009) | 0.602 (+0.000; -0.007..+0.007) |

Reference A: 0.614 (+0.012; +0.003..+0.022)
