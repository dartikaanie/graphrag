# Hallucination rate on a common denominator: A, B, C-Acc, C-Acc+Vote (descriptive; Amendment 20)

- Descriptive only: raw counts and rates; nothing is tested or estimated.
- Panel label = 2-of-3 of the three judges (panel-v2, judge-v2.3). A is reference only.
- S = test questions whose panel label is not ABSTAIN in all three of B, C-Acc and C-Acc+Vote. Rate on S = (SEBAGIAN + PENUH) / 278 for every condition.

## 1. The set S

|S| = **278** of 384 test questions.

| condition | ABSTAIN (questions excluded by it) |
|---|---|
| B | 77 |
| C-Acc | 65 |
| C-Acc+Vote | 66 |

Overlap of the three ABSTAIN sets (questions excluded from S):

| region | questions |
|---|---|
| only B | 20 |
| only C-Acc | 10 |
| only C-Acc+Vote | 9 |
| B and C-Acc only | 10 |
| B and C-Acc+Vote only | 12 |
| C-Acc and C-Acc+Vote only | 10 |
| all three | 35 |
| union | 106 |

## 2. Panel labels on S

| condition | n | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | hallucinated | rate (hallucinated / |S|) |
|---|---|---|---|---|---|---|---|
| A | 278 | 216 | 8 | 54 | 0 | 62 | 22.30% |
| B | 278 | 209 | 6 | 63 | 0 | 69 | 24.82% |
| C-Acc | 278 | 223 | 15 | 40 | 0 | 55 | 19.78% |
| C-Acc+Vote | 278 | 229 | 6 | 43 | 0 | 49 | 17.63% |

## 3. Per judge on S (each judge's own labels)

**llama**

| condition | n | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | hallucinated | rate (hallucinated / |S|) |
|---|---|---|---|---|---|---|---|
| A | 278 | 262 | 3 | 13 | 0 | 16 | 5.76% |
| B | 278 | 265 | 3 | 10 | 0 | 13 | 4.68% |
| C-Acc | 278 | 273 | 1 | 4 | 0 | 5 | 1.80% |
| C-Acc+Vote | 278 | 267 | 1 | 10 | 0 | 11 | 3.96% |

**deepseek**

| condition | n | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | hallucinated | rate (hallucinated / |S|) |
|---|---|---|---|---|---|---|---|
| A | 278 | 188 | 10 | 80 | 0 | 90 | 32.37% |
| B | 278 | 171 | 10 | 95 | 2 | 105 | 37.77% |
| C-Acc | 278 | 185 | 11 | 77 | 5 | 88 | 31.65% |
| C-Acc+Vote | 278 | 189 | 6 | 76 | 7 | 82 | 29.50% |

**qwen3-235b**

| condition | n | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | hallucinated | rate (hallucinated / |S|) |
|---|---|---|---|---|---|---|---|
| A | 278 | 181 | 21 | 76 | 0 | 97 | 34.89% |
| B | 278 | 177 | 14 | 86 | 1 | 100 | 35.97% |
| C-Acc | 278 | 188 | 21 | 66 | 3 | 87 | 31.29% |
| C-Acc+Vote | 278 | 184 | 12 | 82 | 0 | 94 | 33.81% |

## 4. Previous rate vs common-denominator rate

| condition | previous: hallucinated / (384 - own ABSTAIN) | previous rate | common-denominator rate (S) |
|---|---|---|---|
| A | 99 / 384 (ABSTAIN 0) | 25.78% | 62 / 278 = 22.30% |
| B | 76 / 307 (ABSTAIN 77) | 24.76% | 69 / 278 = 24.82% |
| C-Acc | 60 / 319 (ABSTAIN 65) | 18.81% | 55 / 278 = 19.78% |
| C-Acc+Vote | 54 / 318 (ABSTAIN 66) | 16.98% | 49 / 278 = 17.63% |

## 5. C-Acc -> C-Acc+Vote on S: changed panel labels, counts only

Mean top-5 overlap of the retrieved contexts on S: 0.918; identical as a set: 172 of 278.

| questions | n | label changed | label unchanged |
|---|---|---|---|
| all | 278 | 62 | 216 |
| identical context | 72 | 13 | 59 |
| different context | 206 | 49 | 157 |

**identical context** (C-Acc -> C-Acc+Vote), label counts: FAKTUAL 58 -> 61, HALUSINASI_SEBAGIAN 5 -> 4, HALUSINASI_PENUH 9 -> 7, ABSTAIN 0 -> 0

- FAKTUAL -> HALUSINASI_PENUH: 2
- FAKTUAL -> HALUSINASI_SEBAGIAN: 2
- HALUSINASI_PENUH -> FAKTUAL: 4
- HALUSINASI_PENUH -> HALUSINASI_SEBAGIAN: 1
- HALUSINASI_SEBAGIAN -> FAKTUAL: 3
- HALUSINASI_SEBAGIAN -> HALUSINASI_PENUH: 1

**different context** (C-Acc -> C-Acc+Vote), label counts: FAKTUAL 165 -> 168, HALUSINASI_SEBAGIAN 10 -> 2, HALUSINASI_PENUH 31 -> 36, ABSTAIN 0 -> 0

- FAKTUAL -> HALUSINASI_PENUH: 20
- FAKTUAL -> HALUSINASI_SEBAGIAN: 2
- HALUSINASI_PENUH -> FAKTUAL: 17
- HALUSINASI_SEBAGIAN -> FAKTUAL: 8
- HALUSINASI_SEBAGIAN -> HALUSINASI_PENUH: 2
