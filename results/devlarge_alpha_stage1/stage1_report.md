# Dev-large alpha selection, stage 1 (Amendment 19)

Context relevance by the panel (ctxrel-v2), 1104 unique triples judged once and shared.

| alpha | questions with >=1 RELEVANT | primary | mean ctxrel score | items scored |
|---|---|---|---|---|
| 0.0 (reference, not eligible) | 75/150 | 50.0% | 0.345 | 750 |
| 0.1 | 76/150 | 50.7% | 0.345 | 750 |
| 0.25 | 75/150 | 50.0% | 0.335 | 750 |
| 0.5 | 74/150 | 49.3% | 0.323 | 750 |

Unusable per judge: llama 0.0%, deepseek 0.0%, qwen3-235b 0.0%

**Advancing to stage 2: alpha [0.1, 0.25]**
- pick 1: alpha 0.1, rule branch: tie -> smaller alpha (primary within 2 pp and secondary within 0.02)
- pick 2: alpha 0.25, rule branch: tie -> smaller alpha (primary within 2 pp and secondary within 0.02)

Rule: alpha 0 is a reference (not eligible); primary margin 2 pp, secondary margin 0.02; ties go to the smaller alpha. ties go to the smaller alpha; the margin comparison is to the best value, so it is not transitive.

## Per-judge detail (descriptive, post-hoc; does not affect the selection)

| judge | alpha | primary | mean score | RELEVANT | PARTIAL | IRRELEVANT | left out (unusable) |
|---|---|---|---|---|---|---|---|
| llama | 0.0 | 62.0% | 0.422 | 206 | 221 | 323 | 0/750 |
| llama | 0.1 | 60.7% | 0.415 | 208 | 207 | 335 | 0/750 |
| llama | 0.25 | 58.7% | 0.409 | 203 | 208 | 339 | 0/750 |
| llama | 0.5 | 58.0% | 0.396 | 196 | 202 | 352 | 0/750 |
| deepseek | 0.0 | 38.0% | 0.271 | 98 | 210 | 442 | 0/750 |
| deepseek | 0.1 | 37.3% | 0.268 | 96 | 210 | 444 | 0/750 |
| deepseek | 0.25 | 34.7% | 0.258 | 88 | 211 | 451 | 0/750 |
| deepseek | 0.5 | 34.7% | 0.247 | 87 | 197 | 466 | 0/750 |
| qwen3-235b | 0.0 | 50.0% | 0.351 | 154 | 218 | 378 | 0/750 |
| qwen3-235b | 0.1 | 52.0% | 0.351 | 159 | 208 | 383 | 0/750 |
| qwen3-235b | 0.25 | 52.0% | 0.342 | 155 | 203 | 392 | 0/750 |
| qwen3-235b | 0.5 | 50.0% | 0.329 | 148 | 197 | 405 | 0/750 |

Alpha ranking implied by each judge (best first); panel secondary direction: decreasing.

- llama: by primary [0.0, 0.1, 0.25, 0.5], by secondary [0.0, 0.1, 0.25, 0.5]; secondary decreasing; same direction as the panel: True
- deepseek: by primary [0.0, 0.1, 0.25, 0.5], by secondary [0.0, 0.1, 0.25, 0.5]; secondary decreasing; same direction as the panel: True
- qwen3-235b: by primary [0.1, 0.25, 0.0, 0.5], by secondary [0.0, 0.1, 0.25, 0.5]; secondary lower at highest alpha (not monotone); same direction as the panel: False

Agreement between judges on the unique triples:

| pair | n | agreement | Cohen's kappa |
|---|---|---|---|
| llama-deepseek | 1104 | 69.29% | 0.4985 |
| llama-qwen3-235b | 1104 | 76.63% | 0.628 |
| deepseek-qwen3-235b | 1104 | 74.82% | 0.5652 |

3-way unanimous: 61.41% of 1104 triples with 3 usable labels (1104 unique triples).

The panel (2-of-3) selection is unchanged: advancing alphas [0.1, 0.25].
