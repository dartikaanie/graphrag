# Context size vs ABSTAIN, official n=384 (C vs D)

Label counts verified: C = 242/4/66/72, D = 241/9/43/91 (FAKTUAL/SEBAGIAN/PENUH/ABSTAIN).

Context size = number of items in `retrieved_context`; chars = sum of `chunk_text` length.

## 1. Context size

| cond | metric | mean | median | min | max | N ctx=0 |
|---|---|---|---|---|---|---|
| C | items | 5.00 | 5 | 5 | 5 | 0 |
| C | chars | 5315.88 | 5317.5 | 2011 | 9378 | 0 |
| D | items | 4.91 | 5 | 3 | 5 | 0 |
| D | chars | 4966.38 | 4889 | 1486 | 8900 | 0 |

## 2a. ABSTAIN by context-size bin (items); ctx=0 separate, Q1-Q4 = quartiles of pooled non-zero C+D values (edges 5, 5, 5; bin = value <= edge)

| cond | bin | N | ABSTAIN | % | FAKTUAL | SEBAGIAN | PENUH |
|---|---|---|---|---|---|---|---|
| C | ctx=0 | 0 | 0 | - | 0 | 0 | 0 |
| C | Q1 | 384 | 72 | 18.8% | 242 | 4 | 66 |
| C | Q2 | 0 | 0 | - | 0 | 0 | 0 |
| C | Q3 | 0 | 0 | - | 0 | 0 | 0 |
| C | Q4 | 0 | 0 | - | 0 | 0 | 0 |
| D | ctx=0 | 0 | 0 | - | 0 | 0 | 0 |
| D | Q1 | 384 | 91 | 23.7% | 241 | 9 | 43 |
| D | Q2 | 0 | 0 | - | 0 | 0 | 0 |
| D | Q3 | 0 | 0 | - | 0 | 0 | 0 |
| D | Q4 | 0 | 0 | - | 0 | 0 | 0 |

## 2b. ABSTAIN by context-size bin (chars); ctx=0 separate, Q1-Q4 = quartiles of pooled non-zero C+D values (edges 4201.25, 5129, 6091.5; bin = value <= edge)

| cond | bin | N | ABSTAIN | % | FAKTUAL | SEBAGIAN | PENUH |
|---|---|---|---|---|---|---|---|
| C | ctx=0 | 0 | 0 | - | 0 | 0 | 0 |
| C | Q1 | 79 | 16 | 20.3% | 53 | 1 | 9 |
| C | Q2 | 92 | 22 | 23.9% | 48 | 1 | 21 |
| C | Q3 | 102 | 22 | 21.6% | 65 | 1 | 14 |
| C | Q4 | 111 | 12 | 10.8% | 76 | 1 | 22 |
| D | ctx=0 | 0 | 0 | - | 0 | 0 | 0 |
| D | Q1 | 113 | 35 | 31.0% | 69 | 0 | 9 |
| D | Q2 | 100 | 26 | 26.0% | 59 | 5 | 10 |
| D | Q3 | 90 | 18 | 20.0% | 59 | 2 | 11 |
| D | Q4 | 81 | 12 | 14.8% | 54 | 2 | 13 |

## 3. D=ABSTAIN and C!=ABSTAIN (items): N = 36

- D context = 0: 0
- D context > 0 and < C context: 0
- D context >= C context (D>0): 36
- (sum check: 36)
- By chars: D chars < C chars: 23; D chars >= C chars: 13
- D items < 5 among these: 0

10 random examples (random.Random(42).sample over sorted question_ids):

| question_id | C ctx | D ctx | C label | D label |
|---|---|---|---|---|
| 10549131 | 5 | 5 | PENUH | ABSTAIN |
| 6930094 | 5 | 5 | FAKTUAL | ABSTAIN |
| 41152052 | 5 | 5 | FAKTUAL | ABSTAIN |
| 35606349 | 5 | 5 | FAKTUAL | ABSTAIN |
| 27341939 | 5 | 5 | FAKTUAL | ABSTAIN |
| 8516239 | 5 | 5 | FAKTUAL | ABSTAIN |
| 55036479 | 5 | 5 | FAKTUAL | ABSTAIN |
| 7705733 | 5 | 5 | FAKTUAL | ABSTAIN |
| 47750045 | 5 | 5 | FAKTUAL | ABSTAIN |
| 64270057 | 5 | 5 | FAKTUAL | ABSTAIN |
