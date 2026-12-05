# Claude vs official judges on the 50 items Claude judged

Per run: A=13, B=12, C=11, D=14

## Rates on these items (hallucinated / (hallucinated + not hallucinated); 95% Wilson interval)

| Judge | hallucinated | not halluc. | ABSTAIN | rate [CI] |
|---|---|---|---|---|
| llama | 2 | 44 | 4 | 4% [1-15] |
| deepseek | 17 | 27 | 6 | 39% [26-53] |
| qwen3-235b | 14 | 30 | 6 | 32% [20-47] |
| claude | 12 | 34 | 4 | 26% [16-40] |
| official panel (3) | 12 | 33 | 5 | 27% [16-41] |

## Claude vs each judge (Cohen κ / raw agreement, 3 categories ABSTAIN|NOT|HALLUC, items both judged)

| vs | κ | agree | n |
|---|---|---|---|
| llama | 0.378 | 0.76 | 50 |
| deepseek | 0.372 | 0.66 | 50 |
| qwen3-235b | 0.457 | 0.72 | 50 |
| official panel (3) | 0.547 | 0.78 | 50 |

## Reference: κ between the official judges themselves (same items)

| pair | κ | agree |
|---|---|---|
| llama / deepseek | 0.242 | 0.62 |
| llama / qwen3-235b | 0.291 | 0.68 |
| deepseek / qwen3-235b | 0.682 | 0.82 |

## Binary (hallucinated yes/no; items where both judges answered)

| vs | κ | agree | n | Claude halluc / other halluc |
|---|---|---|---|---|
| llama | 0.074 | 0.739 | 46 | 12 / 2 |
| deepseek | 0.24 | 0.659 | 44 | 12 / 17 |
| qwen3-235b | 0.347 | 0.727 | 44 | 12 / 14 |
| official panel (3) | 0.432 | 0.778 | 45 | 12 / 12 |

## Claude (rows) vs official panel (columns), 3 categories

| | panel ABSTAIN | panel NOT | panel HALLUC | panel UNRESOLVED |
|---|---|---|---|---|
| Claude ABSTAIN | 4 | 0 | 0 | 0 |
| Claude NOT_HALLUCINATED | 1 | 28 | 5 | 0 |
| Claude HALLUCINATED | 0 | 5 | 7 | 0 |
| Claude missing | 0 | 0 | 0 | 0 |

## Per run: Claude vs official panel (hallucinated, items both answered)

| Run | n | Claude halluc | panel halluc | same label |
|---|---|---|---|---|
| A | 13 | 6 | 3 | 10 |
| B | 10 | 2 | 3 | 7 |
| C | 11 | 3 | 2 | 10 |
| D | 11 | 1 | 4 | 8 |
