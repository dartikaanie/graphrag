# Run comparison: A, B, C-Acc, C-Acc+Vote (descriptive; Amendment 20)

- Descriptive only: raw counts and rates; nothing is tested or estimated.
- Panel label = 2-of-3 of the three judges (panel-v2, judge-v2.3). Rates 'excluding ABSTAIN' drop ABSTAIN answers from the denominator; 'ABSTAIN as failure' counts them as hallucinated.
- Faithfulness / citation support are micro rates: supported claims / rated claims, pooled over the three judges.
- Context relevance uses every (question, answer, text) triple judged in the official, earlier post-hoc or main-cell panels; 'without panel label' counts triples no panel has judged yet.

## Hallucination (reference-based, panel label, 384 answers)

| | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| FAKTUAL | 285 | 231 | 259 | 264 |
| HALUSINASI_SEBAGIAN | 12 | 6 | 15 | 7 |
| HALUSINASI_PENUH | 87 | 70 | 45 | 47 |
| ABSTAIN | 0 | 77 | 65 | 66 |
| hallucinated (SEBAGIAN + PENUH) | 99 | 76 | 60 | 54 |
| rate, excluding ABSTAIN | 25.8% | 24.8% | 18.8% | 17.0% |
| rate, ABSTAIN as failure | 25.8% | 39.8% | 32.6% | 31.2% |
| ABSTAIN rate | 0.0% | 20.1% | 16.9% | 17.2% |
| faithfulness (micro, pooled) | n/a | 61.3% | 57.8% | 57.2% |
| citation support (micro, pooled) | n/a | 90.2% | 90.9% | 89.6% |
| answers with a valid citation | 0/384 | 278/384 | 270/384 | 289/384 |

### Per judge (hallucinated / not hallucinated / ABSTAIN counts; faithfulness micro)

| judge | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| llama | 23 / 361 / 0; faith. n/a | 17 / 302 / 65; faith. 62.1% | 10 / 319 / 55; faith. 57.7% | 12 / 324 / 48; faith. 55.6% |
| deepseek | 139 / 245 / 0; faith. n/a | 115 / 183 / 86; faith. 49.6% | 96 / 207 / 81; faith. 46.0% | 89 / 214 / 81; faith. 46.2% |
| qwen3-235b | 143 / 241 / 0; faith. n/a | 109 / 196 / 79; faith. 74.2% | 96 / 217 / 71; faith. 71.8% | 104 / 214 / 66; faith. 71.3% |

## Answer relevance (panel label)

| | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| MENJAWAB | 360 | 183 | 166 | 165 |
| MENJAWAB_SEBAGIAN | 24 | 144 | 167 | 170 |
| TIDAK_MENJAWAB | 0 | 57 | 51 | 49 |
| mean panel score | 0.9688 | 0.6641 | 0.6497 | 0.651 |
| answers without panel label | 0 | 0 | 0 | 0 |

## Context relevance (panel label per retrieved item)

| | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| RELEVANT | not available | 414 | 365 | 377 |
| PARTIAL | not available | 484 | 489 | 484 |
| IRRELEVANT | not available | 1022 | 1066 | 1059 |
| mean panel score | not available | 0.3417 | 0.3174 | 0.3224 |
| items without panel label | not available | 0 | 0 | 0 |
| questions with a relevant item | not available | 196/384 (51.0%) | 187/384 (48.7%) | 185/384 (48.2%) |

## C-Acc vs C-Acc+Vote: changed panel labels (hallucination panel), counts only

Mean top-5 overlap of the retrieved contexts: 0.9203; identical as a set: 240 of 384 questions.

| questions | n | label changed | label unchanged |
|---|---|---|---|
| all | 384 | 109 | 275 |
| identical context | 97 | 24 | 73 |
| different context | 287 | 85 | 202 |

**identical context** (C-Acc -> C-Acc+Vote), label counts: FAKTUAL 65 -> 69, HALUSINASI_SEBAGIAN 5 -> 5, HALUSINASI_PENUH 11 -> 9, ABSTAIN 16 -> 14

- ABSTAIN -> FAKTUAL: 3
- ABSTAIN -> HALUSINASI_PENUH: 2
- FAKTUAL -> ABSTAIN: 3
- FAKTUAL -> HALUSINASI_PENUH: 2
- FAKTUAL -> HALUSINASI_SEBAGIAN: 3
- HALUSINASI_PENUH -> FAKTUAL: 6
- HALUSINASI_PENUH -> HALUSINASI_SEBAGIAN: 1
- HALUSINASI_SEBAGIAN -> FAKTUAL: 3
- HALUSINASI_SEBAGIAN -> HALUSINASI_PENUH: 1

**different context** (C-Acc -> C-Acc+Vote), label counts: FAKTUAL 194 -> 195, HALUSINASI_SEBAGIAN 10 -> 2, HALUSINASI_PENUH 34 -> 38, ABSTAIN 49 -> 52

- ABSTAIN -> FAKTUAL: 14
- ABSTAIN -> HALUSINASI_PENUH: 1
- FAKTUAL -> ABSTAIN: 17
- FAKTUAL -> HALUSINASI_PENUH: 21
- FAKTUAL -> HALUSINASI_SEBAGIAN: 2
- HALUSINASI_PENUH -> ABSTAIN: 1
- HALUSINASI_PENUH -> FAKTUAL: 19
- HALUSINASI_SEBAGIAN -> FAKTUAL: 8
- HALUSINASI_SEBAGIAN -> HALUSINASI_PENUH: 2
