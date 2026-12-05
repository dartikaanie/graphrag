# Judge order check (hallucination rate, conditions A-D)

Read-only. Source: llm/evaluation/results/panel_official_R{1,3,5,9}_judge-v2.3_panel.jsonl (R1=A, R3=B, R5=C, R9=D); 384 questions, same list in all four, 0 incomplete, 0 missing labels.

## Definitions used
- Per judge: `judge_labels[judge]` in the panel file. FAKTUAL = not hallucinated; HALUSINASI_PENUH and HALUSINASI_SEBAGIAN = hallucinated; ABSTAIN = ABSTAIN (judge_binary.py:46-53 `category_of`, constants judge_binary.py:21-23).
- Panel: `panel_label` (2-of-3 majority as stored).
- (a) excl. ABSTAIN = hallucinated / (hallucinated + not hallucinated); (b) ABSTAIN as failed = (hallucinated + ABSTAIN) / all 384 (official_report.py:84-88, `three_numbers`).

## Version (a): ABSTAIN excluded

### llama

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 23 | 0 | 384 | 5.99% |
| B | 17 | 65 | 319 | 5.33% |
| C | 14 | 65 | 319 | 4.39% |
| D | 11 | 73 | 311 | 3.54% |

### deepseek

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 139 | 0 | 384 | 36.20% |
| B | 115 | 86 | 298 | 38.59% |
| C | 107 | 84 | 300 | 35.67% |
| D | 84 | 102 | 282 | 29.79% |

### qwen3-235b

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 143 | 0 | 384 | 37.24% |
| B | 109 | 79 | 305 | 35.74% |
| C | 96 | 83 | 301 | 31.89% |
| D | 91 | 92 | 292 | 31.16% |

### panel

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 99 | 0 | 384 | 25.78% |
| B | 76 | 77 | 307 | 24.76% |
| C | 70 | 72 | 312 | 22.44% |
| D | 52 | 91 | 293 | 17.75% |

### Rank order (lowest to highest rate), version (a)

| judge | order | ties/near-ties (<1 pp) |
|---|---|---|
| llama | D < C < B < A | A-B (0.66 pp), B-C (0.94 pp), C-D (0.85 pp) |
| deepseek | D < C < A < B | A-C (0.53 pp) |
| qwen3-235b | D < C < B < A | C-D (0.73 pp) |
| panel | D < C < B < A | none |

Order identical across the three judges and the panel: **NO**
- pair A/B differs: llama: A>B, deepseek: A<B, qwen3-235b: A>B, panel: A>B

#### Rank correlation between judges (4 condition rates)

| pair | Spearman rho | Kendall tau |
|---|---|---|
| llama vs deepseek | 0.800 | 0.667 |
| llama vs qwen3-235b | 1.000 | 1.000 |
| deepseek vs qwen3-235b | 0.800 | 0.667 |

#### Pairwise differences (rate X minus rate Y), version (a)

Sign per judge; panel: paired on questions both conditions have usable non-ABSTAIN panel labels (n shown), diff with paired bootstrap 95% CI (10000 resamples, seed 0) and exact McNemar p.

| X vs Y | llama | deepseek | qwen3-235b | panel diff (pp) | 95% CI (pp) | n pairs | b (X fail,Y ok) | c (X ok,Y fail) | McNemar p | judges disagree in direction |
|---|---|---|---|---|---|---|---|---|---|---|
| A vs B | + (+0.66) | - (-2.39) | + (+1.50) | -1.95 | [-8.14, +4.23] | 307 | 43 | 49 | 0.6024 | YES |
| A vs C | + (+1.60) | + (+0.53) | + (+5.35) | +1.92 | [-3.85, +7.69] | 312 | 46 | 40 | 0.59 | no |
| A vs D | + (+2.45) | + (+6.41) | + (+6.08) | +5.12 | [-0.68, +10.92] | 293 | 44 | 29 | 0.1006 | no |
| B vs C | + (+0.94) | + (+2.92) | + (+3.84) | +1.77 | [-4.24, +7.42] | 283 | 40 | 35 | 0.6445 | no |
| B vs D | + (+1.79) | + (+8.80) | + (+4.57) | +4.46 | [-1.49, +10.78] | 269 | 41 | 29 | 0.1882 | no |
| C vs D | + (+0.85) | + (+5.88) | + (+0.73) | +4.35 | [-1.45, +10.14] | 276 | 41 | 29 | 0.1882 | no |

(+ means X has the higher rate than Y; 0 = exactly equal.)

## Version (b): ABSTAIN counted as failed

### llama

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 23 | 0 | 384 | 5.99% |
| B | 82 | 65 | 384 | 21.35% |
| C | 79 | 65 | 384 | 20.57% |
| D | 84 | 73 | 384 | 21.88% |

### deepseek

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 139 | 0 | 384 | 36.20% |
| B | 201 | 86 | 384 | 52.34% |
| C | 191 | 84 | 384 | 49.74% |
| D | 186 | 102 | 384 | 48.44% |

### qwen3-235b

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 143 | 0 | 384 | 37.24% |
| B | 188 | 79 | 384 | 48.96% |
| C | 179 | 83 | 384 | 46.61% |
| D | 183 | 92 | 384 | 47.66% |

### panel

| cond | hallucinated | ABSTAIN | denominator | rate |
|---|---|---|---|---|
| A | 99 | 0 | 384 | 25.78% |
| B | 153 | 77 | 384 | 39.84% |
| C | 142 | 72 | 384 | 36.98% |
| D | 143 | 91 | 384 | 37.24% |

### Rank order (lowest to highest rate), version (b)

| judge | order | ties/near-ties (<1 pp) |
|---|---|---|
| llama | A < C < B < D | B-C (0.78 pp), B-D (0.52 pp) |
| deepseek | A < D < C < B | none |
| qwen3-235b | A < C < D < B | none |
| panel | A < C < D < B | C-D (0.26 pp) |

Order identical across the three judges and the panel: **NO**
- pair B/D differs: llama: B<D, deepseek: B>D, qwen3-235b: B>D, panel: B>D
- pair C/D differs: llama: C<D, deepseek: C>D, qwen3-235b: C<D, panel: C<D

#### Rank correlation between judges (4 condition rates)

| pair | Spearman rho | Kendall tau |
|---|---|---|
| llama vs deepseek | 0.400 | 0.333 |
| llama vs qwen3-235b | 0.800 | 0.667 |
| deepseek vs qwen3-235b | 0.800 | 0.667 |

#### Pairwise differences (rate X minus rate Y), version (b)

Sign per judge; panel: paired on questions both conditions have usable panel labels (n shown), diff with paired bootstrap 95% CI (10000 resamples, seed 0) and exact McNemar p.

| X vs Y | llama | deepseek | qwen3-235b | panel diff (pp) | 95% CI (pp) | n pairs | b (X fail,Y ok) | c (X ok,Y fail) | McNemar p | judges disagree in direction |
|---|---|---|---|---|---|---|---|---|---|---|
| A vs B | - (-15.36) | - (-16.15) | - (-11.72) | -14.06 | [-20.05, -8.07] | 384 | 43 | 97 | 5.815e-06 | no |
| A vs C | - (-14.58) | - (-13.54) | - (-9.38) | -11.20 | [-16.93, -5.21] | 384 | 46 | 89 | 0.0002698 | no |
| A vs D | - (-15.89) | - (-12.24) | - (-10.42) | -11.46 | [-17.19, -5.73] | 384 | 44 | 88 | 0.0001602 | no |
| B vs C | + (+0.78) | + (+2.60) | + (+2.34) | +2.86 | [-2.60, +8.33] | 384 | 63 | 52 | 0.3511 | no |
| B vs D | - (-0.52) | + (+3.91) | + (+1.30) | +2.60 | [-2.86, +8.07] | 384 | 63 | 53 | 0.4035 | YES |
| C vs D | - (-1.30) | + (+1.30) | - (-1.04) | -0.26 | [-5.73, +5.21] | 384 | 56 | 57 | 1 | YES |

(+ means X has the higher rate than Y; 0 = exactly equal.)


---

# post-hoc: common-question set

Common set = questions whose PANEL label is not ABSTAIN in ANY of A-D. One set, one denominator, for all three judges and the panel. Post-hoc: not in the frozen analysis plan.

Definitions: hallucinated = HALUSINASI_PENUH or HALUSINASI_SEBAGIAN, not hallucinated = FAKTUAL, ABSTAIN per judge_binary.py:46-53 (`category_of`); panel ABSTAIN = `panel_label == "ABSTAIN"` in the panel file, same mapping as judge_panel_aggregate.py:116-123 (`panel_category`). Judges' own labels are used for the judge columns, even where a judge says ABSTAIN on a common-set question (counted below).

## 1. Size and overlap

- All questions: 384; common set: **260**; dropped: **124** (union of panel-ABSTAIN questions).

| condition | panel-ABSTAIN (questions) |
|---|---|
| A | 0 |
| B | 77 |
| C | 72 |
| D | 91 |

| ABSTAIN overlap | count |
|---|---|
| B & C | 48 |
| B & D | 53 |
| C & D | 55 |
| B & C & D | 40 |
| B or C or D (union = dropped) | 124 |
| only one of B, C, D | 48 |
| exactly two | 36 |
| all three | 40 |

Judge-level ABSTAIN labels inside the common set (judge says ABSTAIN where the panel does not), summed over A-D: llama 0, deepseek 12, qwen3-235b 7. They stay in the denominator as not-hallucinated-or-hallucinated only if the judge gave one of those labels; the denominator below is therefore the common-set size minus that judge's own ABSTAINs in that cell, and is printed per cell.

## 2. Rates on the common set

### llama

| cond | hallucinated | judge ABSTAIN in set | denominator | rate |
|---|---|---|---|---|
| A | 13 | 0 | 260 | 5.00% |
| B | 7 | 0 | 260 | 2.69% |
| C | 10 | 0 | 260 | 3.85% |
| D | 7 | 0 | 260 | 2.69% |

### deepseek

| cond | hallucinated | judge ABSTAIN in set | denominator | rate |
|---|---|---|---|---|
| A | 84 | 0 | 260 | 32.31% |
| B | 97 | 6 | 254 | 38.19% |
| C | 88 | 2 | 258 | 34.11% |
| D | 78 | 4 | 256 | 30.47% |

### qwen3-235b

| cond | hallucinated | judge ABSTAIN in set | denominator | rate |
|---|---|---|---|---|
| A | 83 | 0 | 260 | 31.92% |
| B | 87 | 1 | 259 | 33.59% |
| C | 82 | 5 | 255 | 32.16% |
| D | 84 | 1 | 259 | 32.43% |

### panel

| cond | hallucinated | judge ABSTAIN in set | denominator | rate |
|---|---|---|---|---|
| A | 56 | 0 | 260 | 21.54% |
| B | 58 | 0 | 260 | 22.31% |
| C | 59 | 0 | 260 | 22.69% |
| D | 49 | 0 | 260 | 18.85% |

## 3. Rank order (lowest to highest), common set

| judge | order | near-ties (<1 pp) |
|---|---|---|
| llama | B < D < C < A | B-D (0.00 pp) |
| deepseek | D < A < C < B | none |
| qwen3-235b | A < C < D < B | A-C (0.23 pp), A-D (0.51 pp), C-D (0.28 pp) |
| panel | D < A < B < C | A-B (0.77 pp), B-C (0.38 pp) |

Order identical across the three judges and the panel: **NO**
- pair A/B differs: llama: A>B, deepseek: A<B, qwen3-235b: A<B, panel: A<B
- pair A/C differs: llama: A>C, deepseek: A<C, qwen3-235b: A<C, panel: A<C
- pair A/D differs: llama: A>D, deepseek: A>D, qwen3-235b: A<D, panel: A>D
- pair B/C differs: llama: B<C, deepseek: B>C, qwen3-235b: B>C, panel: B<C
- pair B/D differs: llama: B<D, deepseek: B>D, qwen3-235b: B>D, panel: B>D
- pair C/D differs: llama: C>D, deepseek: C>D, qwen3-235b: C<D, panel: C>D

| pair | Spearman rho | Kendall tau |
|---|---|---|
| llama vs deepseek | -0.105 | -0.183 |
| llama vs qwen3-235b | -0.949 | -0.913 |
| deepseek vs qwen3-235b | 0.400 | 0.333 |

## 4. Paired comparisons on the common set

Pairs: questions in the common set where both judge labels are hallucinated/not hallucinated (for the panel and normally for judges this is all common questions; n shown). Difference = rate X minus rate Y; paired bootstrap 95% CI (10,000 resamples, seed 0 per row); exact McNemar (b = only X hallucinated, c = only Y hallucinated); Holm over the 6 pairs within each judge/panel.

### llama

| X vs Y | n | diff (pp) | 95% CI (pp) | b | c | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A vs B | 260 | +2.31 | [-1.15, +5.77] | 13 | 7 | 0.2632 | 1 |
| A vs C | 260 | +1.15 | [-1.92, +4.62] | 11 | 8 | 0.6476 | 1 |
| A vs D | 260 | +2.31 | [-0.77, +5.77] | 13 | 7 | 0.2632 | 1 |
| B vs C | 260 | -1.15 | [-3.85, +1.54] | 5 | 8 | 0.5811 | 1 |
| B vs D | 260 | +0.00 | [-2.69, +2.69] | 7 | 7 | 1 | 1 |
| C vs D | 260 | +1.15 | [-1.54, +3.85] | 8 | 5 | 0.5811 | 1 |

### deepseek

| X vs Y | n | diff (pp) | 95% CI (pp) | b | c | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A vs B | 254 | -5.51 | [-12.60, +1.18] | 34 | 48 | 0.1507 | 0.7534 |
| A vs C | 258 | -1.55 | [-8.91, +5.81] | 45 | 49 | 0.7572 | 1 |
| A vs D | 256 | +1.95 | [-5.08, +9.38] | 47 | 42 | 0.6718 | 1 |
| B vs C | 253 | +3.95 | [-3.16, +11.07] | 48 | 38 | 0.3318 | 1 |
| B vs D | 251 | +6.77 | [+0.00, +13.55] | 46 | 29 | 0.06395 | 0.3837 |
| C vs D | 254 | +3.54 | [-3.15, +10.24] | 44 | 35 | 0.3682 | 1 |

### qwen3-235b

| X vs Y | n | diff (pp) | 95% CI (pp) | b | c | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A vs B | 259 | -1.54 | [-9.27, +6.18] | 53 | 57 | 0.775 | 1 |
| A vs C | 255 | -0.78 | [-7.84, +6.27] | 44 | 46 | 0.9161 | 1 |
| A vs D | 259 | -0.77 | [-8.11, +6.56] | 45 | 47 | 0.917 | 1 |
| B vs C | 254 | +1.18 | [-5.91, +8.27] | 42 | 39 | 0.8243 | 1 |
| B vs D | 258 | +1.16 | [-5.81, +8.14] | 43 | 40 | 0.8264 | 1 |
| C vs D | 254 | -0.39 | [-7.09, +6.69] | 38 | 39 | 1 | 1 |

### panel

| X vs Y | n | diff (pp) | 95% CI (pp) | b | c | McNemar p | Holm p |
|---|---|---|---|---|---|---|---|
| A vs B | 260 | -0.77 | [-7.31, +5.77] | 37 | 39 | 0.9088 | 1 |
| A vs C | 260 | -1.15 | [-7.31, +5.00] | 32 | 35 | 0.8072 | 1 |
| A vs D | 260 | +2.69 | [-3.46, +8.46] | 35 | 28 | 0.45 | 1 |
| B vs C | 260 | -0.38 | [-6.54, +5.77] | 33 | 34 | 1 | 1 |
| B vs D | 260 | +3.46 | [-2.69, +9.62] | 38 | 29 | 0.3284 | 1 |
| C vs D | 260 | +3.85 | [-2.31, +10.00] | 38 | 28 | 0.2678 | 1 |

### Direction across judges (sign of rate difference X minus Y)

| X vs Y | llama | deepseek | qwen3-235b | panel | judges disagree in direction |
|---|---|---|---|---|---|
| A vs B | + | - | - | - | YES |
| A vs C | + | - | - | - | YES |
| A vs D | + | + | - | + | YES |
| B vs C | - | + | + | - | YES |
| B vs D | 0 | + | + | + | YES |
| C vs D | + | + | - | + | YES |

## 5. Selection check: dropped vs common questions

Condition A rate (A has no panel ABSTAIN, so all dropped questions have an A answer), hallucinated / denominator:

| judge | A on common set | A on dropped set |
|---|---|---|
| llama | 13/260 = 5.00% | 10/124 = 8.06% |
| deepseek | 84/260 = 32.31% | 55/124 = 44.35% |
| qwen3-235b | 83/260 = 31.92% | 60/124 = 48.39% |
| panel | 56/260 = 21.54% | 43/124 = 34.68% |

Per-condition panel ABSTAIN rate, on the common set (0 by construction) and on the dropped set:

| cond | common set | dropped set |
|---|---|---|
| A | 0/260 = 0.00% | 0/124 = 0.00% |
| B | 0/260 = 0.00% | 77/124 = 62.10% |
| C | 0/260 = 0.00% | 72/124 = 58.06% |
| D | 0/260 = 0.00% | 91/124 = 73.39% |

## 6. Relation to the frozen analysis plan

- docs/DECISION_C_SCORING.md:810-823 (Amendment 14 (e)) pre-registers only C vs A, C vs B, C vs D (official_report.py:61 `COMPARISONS`), labelled consistent/inconclusive by sign agreement of panel and DeepSeek-only differences (DECISION_C_SCORING.md:815-818). "The 2 x 2 table (only C hallucinated, only the other, both, neither) is the primary paired report" (DECISION_C_SCORING.md:822).
- official_report.py:473-507 `paired_counts` builds that 2x2 table per question; primary excludes pairs where either answer is ABSTAIN, secondary counts ABSTAIN as failed. official_report.py:510-531 `paired_rate_difference` gives the rate difference on the same non-ABSTAIN pairs. Neither contains a bootstrap CI, McNemar test or Holm adjustment (no match in official_report.py or DECISION_C_SCORING.md).
- This analysis: duplicates the pairwise-sign idea, **differs** in the set (questions non-ABSTAIN in all of A-D, instead of pairwise non-ABSTAIN), and **extends** with the three non-C pairs (A-B, A-D, B-D), per-judge results, CIs, McNemar and Holm. It is post-hoc and is not a replacement for the pre-registered report.
