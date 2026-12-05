# Judge consistency (hallucination), runs: 1, 2, 3

Descriptive only. Rate = (SEBAGIAN + PENUH) / (N - ABSTAIN), as in the repo. Run 1 = official judge records.

## Run 1 vs official results (verification)

| cell | official items | recomputed | differing items |
|---|---|---|---|
| A | 384 | 384 | 0 |
| B-Vec | 384 | 384 | 0 |
| B-Acc | 384 | 384 | 0 |
| C-Acc | 384 | 384 | 0 |
| C-Acc+Vote | 384 | 384 | 0 |

## llama: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | run 3 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 6.0% (23/384) | 5.7% (22/384) | 6.5% (25/384) | 6.1% | 5.7% | 6.5% | 362/384 (94.3%) | 22 | 0.668 | 0.665 |
| B-Vec | 5.3% (17/319) | 5.0% (16/320) | 3.8% (12/319) | 4.7% | 3.8% | 5.3% | 366/384 (95.3%) | 18 | 0.906 | 0.914 |
| B-Acc | 3.6% (12/331) | 2.7% (9/331) | 3.3% (11/332) | 3.2% | 2.7% | 3.6% | 369/384 (96.1%) | 15 | 0.905 | 0.911 |
| C-Acc | 3.0% (10/329) | 4.3% (14/328) | 2.8% (9/327) | 3.4% | 2.8% | 4.3% | 369/384 (96.1%) | 15 | 0.912 | 0.912 |
| C-Acc+Vote | 3.6% (12/336) | 2.7% (9/336) | 1.8% (6/338) | 2.7% | 1.8% | 3.6% | 362/384 (94.3%) | 22 | 0.851 | 0.851 |

## deepseek: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | run 3 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 36.2% (139/384) | 33.3% (128/384) | 37.0% (142/384) | 35.5% | 33.3% | 37.0% | 306/384 (79.7%) | 78 | 0.714 | 0.731 |
| B-Vec | 38.6% (115/298) | 36.0% (109/303) | 34.9% (104/298) | 36.5% | 34.9% | 38.6% | 297/384 (77.3%) | 87 | 0.756 | 0.783 |
| B-Acc | 30.0% (92/307) | 33.2% (103/310) | 35.4% (109/308) | 32.9% | 30.0% | 35.4% | 300/384 (78.1%) | 84 | 0.762 | 0.789 |
| C-Acc | 31.7% (96/303) | 31.3% (96/307) | 31.0% (94/303) | 31.3% | 31.0% | 31.7% | 317/384 (82.6%) | 67 | 0.806 | 0.826 |
| C-Acc+Vote | 29.4% (89/303) | 35.3% (106/300) | 33.7% (102/303) | 32.8% | 29.4% | 35.3% | 318/384 (82.8%) | 66 | 0.809 | 0.837 |

## qwen3-235b: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | run 3 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 37.2% (143/384) | 38.8% (149/384) | 36.2% (139/384) | 37.4% | 36.2% | 38.8% | 277/384 (72.1%) | 107 | 0.619 | 0.655 |
| B-Vec | 35.7% (109/305) | 35.4% (107/302) | 35.3% (109/309) | 35.5% | 35.3% | 35.7% | 295/384 (76.8%) | 89 | 0.747 | 0.771 |
| B-Acc | 32.8% (104/317) | 32.8% (102/311) | 30.0% (96/320) | 31.9% | 30.0% | 32.8% | 280/384 (72.9%) | 104 | 0.692 | 0.726 |
| C-Acc | 30.7% (96/313) | 36.3% (109/300) | 32.3% (100/310) | 33.1% | 30.7% | 36.3% | 266/384 (69.3%) | 118 | 0.657 | 0.693 |
| C-Acc+Vote | 32.7% (104/318) | 32.9% (101/307) | 32.1% (100/312) | 32.6% | 32.1% | 32.9% | 273/384 (71.1%) | 111 | 0.675 | 0.698 |

## panel: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | run 3 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 25.8% (99/384) | 27.1% (104/384) | 26.6% (102/384) | 26.5% | 25.8% | 27.1% | 311/384 (81.0%) | 73 | 0.678 | 0.728 |
| B-Vec | 24.8% (76/307) | 23.7% (73/308) | 22.7% (70/309) | 23.7% | 22.7% | 24.8% | 318/384 (82.8%) | 66 | 0.791 | 0.804 |
| B-Acc | 19.4% (62/320) | 20.9% (66/316) | 21.7% (70/322) | 20.7% | 19.4% | 21.7% | 319/384 (83.1%) | 65 | 0.778 | 0.805 |
| C-Acc | 18.8% (60/319) | 22.3% (70/314) | 20.1% (63/314) | 20.4% | 18.8% | 22.3% | 308/384 (80.2%) | 76 | 0.740 | 0.769 |
| C-Acc+Vote | 17.0% (54/318) | 21.7% (67/309) | 21.2% (67/316) | 20.0% | 17.0% | 21.7% | 326/384 (84.9%) | 58 | 0.800 | 0.813 |

## Order of configurations (lowest to highest rate, each config on its own denominator)

Ties (equal rate on the same denominator) are written with "=".

| unit | run | order |
|---|---|---|
| llama | 1 | C-Acc < C-Acc+Vote < B-Acc < B-Vec < A |
| llama | 2 | C-Acc+Vote < B-Acc < C-Acc < B-Vec < A |
| llama | 3 | C-Acc+Vote < C-Acc < B-Acc < B-Vec < A |
| deepseek | 1 | C-Acc+Vote < B-Acc < C-Acc < A < B-Vec |
| deepseek | 2 | C-Acc < B-Acc < A < C-Acc+Vote < B-Vec |
| deepseek | 3 | C-Acc < C-Acc+Vote < B-Vec < B-Acc < A |
| qwen3-235b | 1 | C-Acc < C-Acc+Vote < B-Acc < B-Vec < A |
| qwen3-235b | 2 | B-Acc < C-Acc+Vote < B-Vec < C-Acc < A |
| qwen3-235b | 3 | B-Acc < C-Acc+Vote < C-Acc < B-Vec < A |
| panel | 1 | C-Acc+Vote < C-Acc < B-Acc < B-Vec < A |
| panel | 2 | B-Acc < C-Acc+Vote < C-Acc < B-Vec < A |
| panel | 3 | C-Acc < C-Acc+Vote < B-Acc < B-Vec < A |

## Common denominator (non-ABSTAIN in B-Vec, B-Acc, C-Acc and C-Acc+Vote in every run)

The repo reports each cell on its own non-ABSTAIN denominator; here one fixed item set is used for all four cells, so cells are compared on identical questions. This is not the repo's definition.

Note: this set is identical item for item to the fixed set S below (|S| = llama 280 / deepseek 253 / qwen3-235b 261 / panel 265); S only adds A as a fifth cell. Ties are written with "=".

| unit | run | n common | order (low to high) |
|---|---|---|---|
| llama | 1 | 280 | C-Acc < B-Acc < C-Acc+Vote < B-Vec |
| llama | 2 | 280 | C-Acc+Vote < B-Acc = C-Acc < B-Vec |
| llama | 3 | 280 | C-Acc = C-Acc+Vote < B-Acc < B-Vec |
| deepseek | 1 | 253 | C-Acc+Vote < C-Acc < B-Acc < B-Vec |
| deepseek | 2 | 253 | C-Acc < B-Acc < C-Acc+Vote < B-Vec |
| deepseek | 3 | 253 | C-Acc < C-Acc+Vote < B-Vec < B-Acc |
| qwen3-235b | 1 | 261 | C-Acc < C-Acc+Vote < B-Acc < B-Vec |
| qwen3-235b | 2 | 261 | C-Acc+Vote < B-Acc < B-Vec = C-Acc |
| qwen3-235b | 3 | 261 | B-Acc < C-Acc+Vote < C-Acc < B-Vec |
| panel | 1 | 265 | C-Acc+Vote < C-Acc < B-Acc < B-Vec |
| panel | 2 | 265 | C-Acc+Vote < B-Acc < C-Acc < B-Vec |
| panel | 3 | 265 | C-Acc < C-Acc+Vote < B-Acc < B-Vec |

## Fixed item set S (non-ABSTAIN in every cell and every run; rate = hallucinated / |S|)

S is defined per unit after seeing the data and is smaller than n=384, so items that are often ABSTAIN are excluded from every number below. This is not the repo's definition (own denominator per cell).

Note: S is identical item for item to the common-denominator set above (checked per unit); the two sections differ only in whether A is one of the compared cells.

### panel (|S| = 265)

| cell | run 1 | run 2 | run 3 | mean | range (pp) |
|---|---|---|---|---|---|
| A | 22.3% (59) | 23.4% (62) | 22.6% (60) | 22.8% | 1.1 |
| B-Vec | 24.9% (66) | 25.3% (67) | 24.5% (65) | 24.9% | 0.8 |
| B-Acc | 21.5% (57) | 23.4% (62) | 23.0% (61) | 22.6% | 1.9 |
| C-Acc | 20.4% (54) | 23.8% (63) | 20.8% (55) | 21.6% | 3.4 |
| C-Acc+Vote | 18.5% (49) | 22.3% (59) | 22.3% (59) | 21.0% | 3.8 |

### llama (|S| = 280)

| cell | run 1 | run 2 | run 3 | mean | range (pp) |
|---|---|---|---|---|---|
| A | 6.1% (17) | 5.7% (16) | 5.4% (15) | 5.7% | 0.7 |
| B-Vec | 4.6% (13) | 4.3% (12) | 3.9% (11) | 4.3% | 0.7 |
| B-Acc | 3.2% (9) | 2.9% (8) | 3.6% (10) | 3.2% | 0.7 |
| C-Acc | 1.8% (5) | 2.9% (8) | 2.1% (6) | 2.3% | 1.1 |
| C-Acc+Vote | 3.9% (11) | 2.5% (7) | 2.1% (6) | 2.9% | 1.8 |

### deepseek (|S| = 253)

| cell | run 1 | run 2 | run 3 | mean | range (pp) |
|---|---|---|---|---|---|
| A | 32.8% (83) | 31.6% (80) | 34.4% (87) | 32.9% | 2.8 |
| B-Vec | 39.5% (100) | 38.3% (97) | 36.4% (92) | 38.1% | 3.2 |
| B-Acc | 33.6% (85) | 36.0% (91) | 37.5% (95) | 35.7% | 4.0 |
| C-Acc | 33.2% (84) | 32.0% (81) | 32.0% (81) | 32.4% | 1.2 |
| C-Acc+Vote | 31.6% (80) | 37.2% (94) | 36.0% (91) | 34.9% | 5.5 |

### qwen3-235b (|S| = 261)

| cell | run 1 | run 2 | run 3 | mean | range (pp) |
|---|---|---|---|---|---|
| A | 33.0% (86) | 34.1% (89) | 32.2% (84) | 33.1% | 1.9 |
| B-Vec | 35.2% (92) | 36.0% (94) | 34.5% (90) | 35.2% | 1.5 |
| B-Acc | 34.1% (89) | 34.9% (91) | 30.3% (79) | 33.1% | 4.6 |
| C-Acc | 31.8% (83) | 36.0% (94) | 33.0% (86) | 33.6% | 4.2 |
| C-Acc+Vote | 33.7% (88) | 32.6% (85) | 31.4% (82) | 32.6% | 2.3 |


## Severity (secondary): PENUH / SEBAGIAN counts per run, panel

| cell | run 1 PENUH/SEBAGIAN | run 2 PENUH/SEBAGIAN | run 3 PENUH/SEBAGIAN |
|---|---|---|---|
| A | 87/12 | 94/10 | 88/14 |
| B-Vec | 70/6 | 63/10 | 61/9 |
| B-Acc | 49/13 | 59/7 | 57/13 |
| C-Acc | 45/15 | 59/11 | 50/13 |
| C-Acc+Vote | 47/7 | 58/9 | 58/9 |

Kappa notes: none flagged (no unit/cell has an undefined kappa, nor observed agreement > 0.8 together with kappa < 0.6).

<!-- EXTRA-ANALYSIS-START -->

## Reproduction check (step 0)

Before the new analysis, 140 values of the old tables were recomputed with independent code from the run records (hallucinated / denominator / ABSTAIN per unit, cell and run; Fleiss kappa 4-class and 3-class; items with the same label; |S| and hallucinated counts on S). All agree with the old tables (tolerance 1e-9).

| unit | |S| (non-ABSTAIN in every cell and run) |
|---|---|
| llama | 280 |
| deepseek | 253 |
| qwen3-235b | 261 |
| panel | 265 |

## Binary inter-run reliability (T1)

Raters = the 3 runs, label = hallucinated vs not, ABSTAIN = missing (dropped for that run only). Krippendorff alpha (nominal) uses every item with at least 2 non-ABSTAIN runs; Gwet AC1 and Fleiss kappa (pooled marginals) use the complete cases (non-ABSTAIN in all 3 runs). 95% percentile CI, item bootstrap, B = 2000, seed 20261203. The old tables' kappa is Fleiss' kappa with the 3 runs as raters over all 384 items, on the 4 labels (FAKTUAL / SEBAGIAN / PENUH / ABSTAIN); "3-class" collapses them to NOT_HALLUCINATED / HALLUCINATED / ABSTAIN (ABSTAIN stays a category, so it is a different quantity from the binary kappa here).

| unit | cell | n (alpha / complete) | Krippendorff alpha | Gwet AC1 | Fleiss kappa |
|---|---|---|---|---|---|
| llama | A | 384 / 384 | 0.666 [0.520, 0.785] | 0.957 [0.938, 0.974] | 0.665 [0.520, 0.785] |
| llama | B-Vec | 319 / 318 | 0.674 [0.487, 0.817] | 0.968 [0.948, 0.984] | 0.673 [0.486, 0.817] |
| llama | B-Acc | 332 / 330 | 0.581 [0.299, 0.772] | 0.974 [0.959, 0.988] | 0.600 [0.302, 0.795] |
| llama | C-Acc | 328 / 327 | 0.593 [0.361, 0.766] | 0.972 [0.954, 0.985] | 0.592 [0.360, 0.765] |
| llama | C-Acc+Vote | 337 / 333 | 0.430 [0.157, 0.645] | 0.968 [0.951, 0.983] | 0.429 [0.156, 0.645] |
| deepseek | A | 384 / 384 | 0.731 [0.673, 0.785] | 0.773 [0.722, 0.822] | 0.731 [0.673, 0.785] |
| deepseek | B-Vec | 300 / 295 | 0.663 [0.594, 0.728] | 0.714 [0.651, 0.775] | 0.668 [0.598, 0.733] |
| deepseek | B-Acc | 311 / 301 | 0.701 [0.634, 0.766] | 0.756 [0.697, 0.813] | 0.697 [0.629, 0.762] |
| deepseek | C-Acc | 305 / 299 | 0.745 [0.678, 0.807] | 0.803 [0.751, 0.855] | 0.742 [0.674, 0.805] |
| deepseek | C-Acc+Vote | 302 / 298 | 0.754 [0.695, 0.811] | 0.803 [0.752, 0.853] | 0.752 [0.692, 0.808] |
| qwen3-235b | A | 384 / 384 | 0.656 [0.595, 0.713] | 0.696 [0.641, 0.752] | 0.655 [0.595, 0.713] |
| qwen3-235b | B-Vec | 305 / 301 | 0.655 [0.587, 0.720] | 0.707 [0.642, 0.768] | 0.651 [0.582, 0.717] |
| qwen3-235b | B-Acc | 316 / 309 | 0.614 [0.536, 0.683] | 0.701 [0.636, 0.763] | 0.615 [0.538, 0.684] |
| qwen3-235b | C-Acc | 308 / 298 | 0.567 [0.495, 0.639] | 0.648 [0.580, 0.717] | 0.564 [0.491, 0.638] |
| qwen3-235b | C-Acc+Vote | 312 / 305 | 0.564 [0.485, 0.639] | 0.657 [0.592, 0.721] | 0.563 [0.485, 0.637] |
| panel | A | 384 / 384 | 0.728 [0.661, 0.791] | 0.827 [0.779, 0.869] | 0.728 [0.660, 0.791] |
| panel | B-Vec | 307 / 306 | 0.659 [0.581, 0.730] | 0.805 [0.751, 0.855] | 0.658 [0.580, 0.729] |
| panel | B-Acc | 319 / 316 | 0.680 [0.595, 0.756] | 0.843 [0.798, 0.886] | 0.680 [0.594, 0.756] |
| panel | C-Acc | 315 / 312 | 0.609 [0.521, 0.689] | 0.809 [0.759, 0.860] | 0.608 [0.519, 0.688] |
| panel | C-Acc+Vote | 315 / 308 | 0.714 [0.634, 0.787] | 0.862 [0.816, 0.903] | 0.713 [0.632, 0.786] |

Binary inter-run agreement of the panel is moderate to substantial (alpha 0.61-0.73, AC1 0.81-0.86), and the CIs are wide (for example alpha 0.52-0.69 for C-Acc). Llama has a high AC1 (0.96-0.97) but a low alpha / kappa (0.43-0.67): it flags only about 3% of the items, so chance-corrected agreement is low although most of its labels repeat. DeepSeek (alpha 0.66-0.75) is more repeatable than Qwen3-235B (0.56-0.66).

## Inter-judge agreement (T2)

Binary hallucinated vs not. Pairwise Cohen kappa and 3-judge Krippendorff alpha on items non-ABSTAIN for all three judges (n); panel vs judge on items non-ABSTAIN for both (n in CSV). The panel label is built by the repo's aggregate_labels (panel-v2): ABSTAIN if at least 2 judges abstain, otherwise the median of the ordinal scores (FAKTUAL 0, SEBAGIAN 1, PENUH 2) of the 3 judges, i.e. hallucinated when at least 2 judges say so. The panel is a function of the three judges, so panel-vs-judge agreement is partly built in.

| cell | run | n | k llama-deepseek | k llama-qwen | k deepseek-qwen | alpha (3 judges) | k panel-llama | k panel-deepseek | k panel-qwen |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 384 | 0.133 | 0.100 | 0.485 | 0.216 | 0.237 | 0.747 | 0.703 |
| A | 2 | 384 | 0.113 | 0.097 | 0.533 | 0.228 | 0.229 | 0.803 | 0.704 |
| A | 3 | 384 | 0.104 | 0.150 | 0.489 | 0.226 | 0.270 | 0.703 | 0.755 |
| B-Vec | 1 | 296 | 0.113 | 0.127 | 0.422 | 0.189 | 0.286 | 0.659 | 0.717 |
| B-Vec | 2 | 297 | 0.104 | 0.104 | 0.457 | 0.196 | 0.241 | 0.698 | 0.711 |
| B-Vec | 3 | 297 | 0.126 | 0.106 | 0.446 | 0.201 | 0.242 | 0.712 | 0.668 |
| B-Acc | 1 | 304 | 0.028 | 0.115 | 0.401 | 0.164 | 0.221 | 0.658 | 0.665 |
| B-Acc | 2 | 305 | 0.025 | 0.065 | 0.440 | 0.154 | 0.123 | 0.672 | 0.711 |
| B-Acc | 3 | 306 | 0.044 | 0.082 | 0.484 | 0.185 | 0.173 | 0.659 | 0.774 |
| C-Acc | 1 | 296 | 0.009 | 0.033 | 0.420 | 0.137 | 0.131 | 0.661 | 0.672 |
| C-Acc | 2 | 292 | 0.032 | 0.035 | 0.485 | 0.164 | 0.132 | 0.754 | 0.672 |
| C-Acc | 3 | 297 | 0.004 | 0.098 | 0.391 | 0.143 | 0.210 | 0.635 | 0.681 |
| C-Acc+Vote | 1 | 301 | 0.097 | 0.098 | 0.342 | 0.157 | 0.257 | 0.650 | 0.575 |
| C-Acc+Vote | 2 | 297 | 0.077 | 0.046 | 0.442 | 0.162 | 0.147 | 0.690 | 0.693 |
| C-Acc+Vote | 3 | 299 | 0.057 | 0.041 | 0.489 | 0.175 | 0.106 | 0.717 | 0.718 |

Llama agrees with DeepSeek and with Qwen only at chance level (kappa 0.00-0.15), while DeepSeek and Qwen agree moderately (0.34-0.53); the 3-judge alpha is 0.14-0.23. The panel agrees most with DeepSeek (0.64-0.80) and Qwen (0.58-0.77) and least with Llama (0.11-0.29), a pattern that repeats in every cell and run.

## Unanimity across runs and 3-run majority label (T3)

On the fixed set S (per unit; see above) each item has a binary label per run; unanimous = same label in all 3 runs, 2-1 = otherwise. The majority label is the label of at least 2 of 3 runs; on S there is no ABSTAIN, so the rule "majority ABSTAIN -> ABSTAIN" only matters in the last column, which uses all 384 items (own denominator): ABSTAIN if >= 2 runs abstain, and an item with 1 ABSTAIN and a 1-1 split of the other two runs is a tie and is left out of that rate.

| unit | cell | |S| | mean rate of runs (S) | unanimous (share) | 2-1 split | rate in unanimous subset | rate, 3-run majority (S) | rate, 3-run majority (own denominator; ABSTAIN / tie) |
|---|---|---|---|---|---|---|---|---|
| llama | A | 280 | 5.7% | 262 (93.6%) | 18 | 3.1% (8/262) | 5.0% (14/280) | 5.2% (0 / 0) |
| llama | B-Vec | 280 | 4.3% | 270 (96.4%) | 10 | 2.6% (7/270) | 4.3% (12/280) | 4.7% (65 / 0) |
| llama | B-Acc | 280 | 3.2% | 272 (97.1%) | 8 | 2.2% (6/272) | 2.5% (7/280) | 2.1% (52 / 1) |
| llama | C-Acc | 280 | 2.3% | 274 (97.9%) | 6 | 1.5% (4/274) | 1.8% (5/280) | 3.0% (56 / 0) |
| llama | C-Acc+Vote | 280 | 2.9% | 268 (95.7%) | 12 | 1.1% (3/268) | 2.1% (6/280) | 1.8% (47 / 0) |
| deepseek | A | 253 | 32.9% | 204 (80.6%) | 49 | 28.9% (59/204) | 32.8% (83/253) | 34.9% (0 / 0) |
| deepseek | B-Vec | 253 | 38.1% | 193 (76.3%) | 60 | 34.7% (67/193) | 37.5% (95/253) | 36.6% (84 / 2) |
| deepseek | B-Acc | 253 | 35.7% | 204 (80.6%) | 49 | 32.4% (66/204) | 35.6% (90/253) | 32.2% (73 / 0) |
| deepseek | C-Acc | 253 | 32.4% | 211 (83.4%) | 42 | 28.4% (60/211) | 33.2% (84/253) | 31.8% (79 / 0) |
| deepseek | C-Acc+Vote | 253 | 34.9% | 206 (81.4%) | 47 | 30.1% (62/206) | 37.2% (94/253) | 34.8% (82 / 0) |
| qwen3-235b | A | 261 | 33.1% | 192 (73.6%) | 69 | 26.6% (51/192) | 33.7% (88/261) | 37.5% (0 / 0) |
| qwen3-235b | B-Vec | 261 | 35.2% | 196 (75.1%) | 65 | 30.1% (59/196) | 35.6% (93/261) | 35.4% (79 / 0) |
| qwen3-235b | B-Acc | 261 | 33.1% | 198 (75.9%) | 63 | 28.8% (57/198) | 31.4% (82/261) | 29.5% (68 / 1) |
| qwen3-235b | C-Acc | 261 | 33.6% | 186 (71.3%) | 75 | 25.8% (48/186) | 35.2% (92/261) | 34.2% (76 / 1) |
| qwen3-235b | C-Acc+Vote | 261 | 32.6% | 185 (70.9%) | 76 | 27.6% (51/185) | 29.5% (77/261) | 28.9% (72 / 1) |
| panel | A | 265 | 22.8% | 220 (83.0%) | 45 | 17.3% (38/220) | 22.6% (60/265) | 25.5% (0 / 0) |
| panel | B-Vec | 265 | 24.9% | 215 (81.1%) | 50 | 19.1% (41/215) | 24.9% (66/265) | 24.1% (77 / 0) |
| panel | B-Acc | 265 | 22.6% | 222 (83.8%) | 43 | 17.6% (39/222) | 22.3% (59/265) | 19.7% (65 / 0) |
| panel | C-Acc | 265 | 21.6% | 216 (81.5%) | 49 | 14.8% (32/216) | 22.3% (59/265) | 20.6% (69 / 0) |
| panel | C-Acc+Vote | 265 | 21.0% | 225 (84.9%) | 40 | 16.4% (37/225) | 20.0% (53/265) | 19.4% (69 / 0) |

On S, 81-85% of the panel's items carry the same binary label in all 3 runs (Llama 94-98%, DeepSeek 76-83%, Qwen 71-76%). The rate inside the unanimous subset (panel 14.8-19.1%) is lower than the mean rate of the runs (21.0-24.9%), so the 2-1 items hold a large part of the hallucinated labels. The 3-run majority rate on S is within 1.2 pp of the mean of the runs for every panel cell.

## Variance decomposition of the individual-judge labels (T4)

Outcome = hallucinated (0/1) of each individual judge, on the items non-ABSTAIN for all 3 judges in all cells and runs (|S_J| = 249); design per cell: item x judge x run nested in judge, balanced. Method of moments (ANOVA expected mean squares) for the random effects item, judge, item x judge, run within judge and residual (= item x run within judge, not separable from noise); negative estimates are set to 0; cell is a fixed factor (each cell fitted separately, mean-over-cells row = plain average of the components). Fixed cell effect: mean over judges and runs with a 2000-draw item bootstrap CI (seed 20261206).

| cell | % item (answer difficulty) | % judge | % item x judge | % run within judge (shift of a whole run) | % residual (item x run within judge) | total variance |
|---|---|---|---|---|---|---|
| A | 24.2% | 13.5% | 31.3% | 0.0% | 31.0% | 0.190 |
| B-Vec | 22.6% | 17.9% | 31.6% | 0.0% | 27.9% | 0.202 |
| B-Acc | 20.0% | 17.6% | 36.1% | 0.1% | 26.2% | 0.195 |
| C-Acc | 20.2% | 16.8% | 34.9% | 0.0% | 28.1% | 0.189 |
| C-Acc+Vote | 18.6% | 17.1% | 33.8% | 0.1% | 30.5% | 0.190 |
| mean over cells | 21.1% | 16.6% | 33.5% | 0.0% | 28.7% | 0.193 |

| cell (fixed effect) | mean P(hallucinated) over 3 judges x 3 runs | 95% CI (item bootstrap) |
|---|---|---|
| A | 23.8% | [20.4%, 27.1%] |
| B-Vec | 25.3% | [21.9%, 28.7%] |
| B-Acc | 24.2% | [21.0%, 27.3%] |
| C-Acc | 23.2% | [20.1%, 26.3%] |
| C-Acc+Vote | 23.3% | [20.2%, 26.3%] |

Limits: a linear model on 0/1 outcomes (variances on the probability scale, not a logistic GLMM; R / lme4 and statsmodels are not installed here); components are point estimates without CI; the item effect combines question difficulty and the specific answer because answers differ by cell; S_J was chosen after seeing the data.

Averaged over the cells, the item x judge component (33.5%) and the residual (28.7%) are the largest, followed by the item (21.1%) and the judge (16.6%) components; the run-within-judge component is 0.0-0.1%. The estimates of the five cell effects (23.2-25.3%) have overlapping CIs about 6-7 pp wide.

## Stability of the decisions across runs (T5)

Contrasts X - Y of the hallucination rate on the fixed set S of the unit (same items for both cells, so a negative value means X is lower). McNemar exact p (two-sided binomial on the discordant items) is shown per run without multiplicity correction.

**Panel, difference in rate on S (X minus Y, percentage points; McNemar exact p in brackets), per run**

| contrast (X - Y) | run 1 (resmi) | run 2 | run 3 |
|---|---|---|---|
| A - C-Acc | +1.9 pp (p=0.65) | -0.4 pp (p=1.00) | +1.9 pp (p=0.64) |
| A - C-Acc+Vote | +3.8 pp (p=0.27) | +1.1 pp (p=0.82) | +0.4 pp (p=1.00) |
| B-Vec - B-Acc | +3.4 pp (p=0.27) | +1.9 pp (p=0.56) | +1.5 pp (p=0.67) |
| B-Vec - C-Acc | +4.5 pp (p=0.15) | +1.5 pp (p=0.71) | +3.8 pp (p=0.28) |
| B-Vec - C-Acc+Vote | +6.4 pp (p=0.04) | +3.0 pp (p=0.38) | +2.3 pp (p=0.52) |
| B-Acc - C-Acc | +1.1 pp (p=0.78) | -0.4 pp (p=1.00) | +2.3 pp (p=0.53) |
| C-Acc - C-Acc+Vote | +1.9 pp (p=0.60) | +1.5 pp (p=0.69) | -1.5 pp (p=0.70) |

**Sign of the difference over the 12 unit x run combinations (4 units x 3 runs, each on its own S)**

| contrast (X - Y) | negative (X lower) | positive (X higher) | zero | share with the most common sign |
|---|---|---|---|---|
| A - C-Acc | 5 | 7 | 0 | 58% |
| A - C-Acc+Vote | 3 | 9 | 0 | 75% |
| B-Vec - B-Acc | 1 | 11 | 0 | 92% |
| B-Vec - C-Acc | 0 | 11 | 1 | 92% |
| B-Vec - C-Acc+Vote | 0 | 12 | 0 | 100% |
| B-Acc - C-Acc | 3 | 8 | 1 | 67% |
| C-Acc - C-Acc+Vote | 5 | 6 | 1 | 50% |

**Panel with one judge left out** (2-judge repo rule: an item counts only when the two remaining judges agree on hallucinated vs not; rate = hallucinated / resolved items; difference in pp)

| contrast (X - Y) | judge left out | run 1 | run 2 | run 3 | runs with the full panel's sign |
|---|---|---|---|---|---|
| A - C-Acc | llama | +1.1 | -1.5 | +1.6 | 3/3 |
| A - C-Acc | deepseek | +3.9 | +3.7 | +3.7 | 2/3 |
| A - C-Acc | qwen3-235b | +4.3 | +2.1 | +3.4 | 2/3 |
| A - C-Acc+Vote | llama | +2.6 | -2.1 | -1.2 | 1/3 |
| A - C-Acc+Vote | deepseek | +0.6 | +3.9 | +4.3 | 3/3 |
| A - C-Acc+Vote | qwen3-235b | +1.6 | +0.8 | +2.1 | 3/3 |
| B-Vec - B-Acc | llama | +4.2 | +2.4 | +2.0 | 3/3 |
| B-Vec - B-Acc | deepseek | +1.2 | +1.2 | +1.3 | 3/3 |
| B-Vec - B-Acc | qwen3-235b | +3.6 | +2.9 | +2.0 | 3/3 |
| B-Vec - C-Acc | llama | +5.5 | +3.0 | +4.7 | 3/3 |
| B-Vec - C-Acc | deepseek | +3.9 | +1.7 | +2.3 | 3/3 |
| B-Vec - C-Acc | qwen3-235b | +4.2 | +2.5 | +4.0 | 3/3 |
| B-Vec - C-Acc+Vote | llama | +7.0 | +2.5 | +1.9 | 3/3 |
| B-Vec - C-Acc+Vote | deepseek | +0.6 | +1.8 | +2.8 | 3/3 |
| B-Vec - C-Acc+Vote | qwen3-235b | +1.5 | +1.2 | +2.7 | 3/3 |
| B-Acc - C-Acc | llama | +1.2 | +0.7 | +2.7 | 2/3 |
| B-Acc - C-Acc | deepseek | +2.8 | +0.5 | +1.0 | 2/3 |
| B-Acc - C-Acc | qwen3-235b | +0.6 | -0.4 | +1.9 | 3/3 |
| C-Acc - C-Acc+Vote | llama | +1.5 | -0.5 | -2.9 | 2/3 |
| C-Acc - C-Acc+Vote | deepseek | -3.3 | +0.1 | +0.6 | 1/3 |
| C-Acc - C-Acc+Vote | qwen3-235b | -2.7 | -1.3 | -1.3 | 1/3 |

**Kendall tau-b between runs for the order of the cells** (ties allowed)

| unit | ordering | tau runs 1-2 | tau runs 1-3 | tau runs 2-3 | mean |
|---|---|---|---|---|---|
| llama | own denominator, 5 cells | 0.600 | 0.800 | 0.800 | 0.733 |
| llama | S, 4 cells (common denominator) | 0.183 | 0.548 | 0.800 | 0.510 |
| deepseek | own denominator, 5 cells | 0.200 | 0.200 | 0.200 | 0.200 |
| deepseek | S, 4 cells (common denominator) | 0.333 | 0.333 | 0.333 | 0.333 |
| qwen3-235b | own denominator, 5 cells | 0.200 | 0.400 | 0.800 | 0.467 |
| qwen3-235b | S, 4 cells (common denominator) | 0.183 | 0.000 | 0.548 | 0.243 |
| panel | own denominator, 5 cells | 0.600 | 0.800 | 0.400 | 0.600 |
| panel | S, 4 cells (common denominator) | 0.667 | 0.667 | 0.333 | 0.556 |

B-Vec is above B-Acc, C-Acc and C-Acc+Vote in 11, 11 and 12 of the 12 unit x run combinations and for the panel in every run (+1.5 to +6.4 pp, McNemar p between 0.04 and 0.71); the other contrasts change sign across runs or units (C-Acc vs C-Acc+Vote: 5 negative, 6 positive, 1 zero). Panel order Kendall tau between runs averages 0.60 (own denominator) and 0.56 (S); DeepSeek 0.20 and 0.33. Leaving one judge out keeps the sign of every B-Vec contrast in all 3 runs, but only 1/3 runs for C-Acc vs C-Acc+Vote when DeepSeek or Qwen is left out.

## Paired inference on the contrasts (T6)

Per item the score is the mean over the 3 runs of the binary label (0, 1/3, 2/3, 1) on S of the unit; the mean difference X - Y is given with a paired item-bootstrap 95% percentile CI (B = 10000, seed 20261208). P(diff < 0) is the share of two-level bootstrap draws (items, then runs drawn with replacement within each item, independently per cell) with a negative difference. The McNemar exact test uses the 3-run majority label on S (no ABSTAIN there); Holm correction over the 7 contrasts, per unit.

**llama** (|S| = 280)

| contrast (X - Y) | mean diff (pp) | 95% CI (pp) | P(diff < 0) | McNemar, majority label: X only / Y only | p | p Holm (7) |
|---|---|---|---|---|---|---|
| A - C-Acc | +3.45 | [+0.83, +6.19] | 0.008 | 14 / 5 | 0.064 | 0.445 |
| A - C-Acc+Vote | +2.86 | [+0.36, +5.60] | 0.021 | 13 / 5 | 0.096 | 0.481 |
| B-Vec - B-Acc | +1.07 | [-1.19, +3.33] | 0.182 | 8 / 3 | 0.227 | 0.680 |
| B-Vec - C-Acc | +2.02 | [+0.00, +4.29] | 0.035 | 9 / 2 | 0.065 | 0.445 |
| B-Vec - C-Acc+Vote | +1.43 | [-0.36, +3.33] | 0.085 | 8 / 2 | 0.109 | 0.481 |
| B-Acc - C-Acc | +0.95 | [-1.07, +3.10] | 0.193 | 5 / 3 | 0.727 | 1.000 |
| C-Acc - C-Acc+Vote | -0.60 | [-2.50, +1.19] | 0.725 | 4 / 5 | 1.000 | 1.000 |

**deepseek** (|S| = 253)

| contrast (X - Y) | mean diff (pp) | 95% CI (pp) | P(diff < 0) | McNemar, majority label: X only / Y only | p | p Holm (7) |
|---|---|---|---|---|---|---|
| A - C-Acc | +0.53 | [-5.80, +6.72] | 0.436 | 43 / 44 | 1.000 | 1.000 |
| A - C-Acc+Vote | -1.98 | [-8.43, +4.61] | 0.711 | 40 / 51 | 0.294 | 1.000 |
| B-Vec - B-Acc | +2.37 | [-3.29, +8.04] | 0.221 | 39 / 34 | 0.640 | 1.000 |
| B-Vec - C-Acc | +5.67 | [+0.00, +11.33] | 0.033 | 41 / 30 | 0.235 | 1.000 |
| B-Vec - C-Acc+Vote | +3.16 | [-2.37, +8.96] | 0.148 | 37 / 36 | 1.000 | 1.000 |
| B-Acc - C-Acc | +3.29 | [-1.84, +8.43] | 0.121 | 35 / 29 | 0.532 | 1.000 |
| C-Acc - C-Acc+Vote | -2.50 | [-7.91, +2.90] | 0.803 | 27 / 37 | 0.260 | 1.000 |

**qwen3-235b** (|S| = 261)

| contrast (X - Y) | mean diff (pp) | 95% CI (pp) | P(diff < 0) | McNemar, majority label: X only / Y only | p | p Holm (7) |
|---|---|---|---|---|---|---|
| A - C-Acc | -0.51 | [-7.15, +6.00] | 0.552 | 54 / 58 | 0.777 | 1.000 |
| A - C-Acc+Vote | +0.51 | [-5.62, +6.90] | 0.438 | 57 / 46 | 0.324 | 1.000 |
| B-Vec - B-Acc | +2.17 | [-2.94, +7.28] | 0.214 | 39 / 28 | 0.222 | 1.000 |
| B-Vec - C-Acc | +1.66 | [-3.96, +7.15] | 0.300 | 43 / 42 | 1.000 | 1.000 |
| B-Vec - C-Acc+Vote | +2.68 | [-2.81, +8.05] | 0.190 | 49 / 33 | 0.097 | 0.679 |
| B-Acc - C-Acc | -0.51 | [-5.75, +4.47] | 0.579 | 32 / 42 | 0.295 | 1.000 |
| C-Acc - C-Acc+Vote | +1.02 | [-4.09, +6.26] | 0.362 | 46 / 31 | 0.110 | 0.679 |

**panel** (|S| = 265)

| contrast (X - Y) | mean diff (pp) | 95% CI (pp) | P(diff < 0) | McNemar, majority label: X only / Y only | p | p Holm (7) |
|---|---|---|---|---|---|---|
| A - C-Acc | +1.13 | [-4.53, +6.67] | 0.355 | 40 / 39 | 1.000 | 1.000 |
| A - C-Acc+Vote | +1.76 | [-4.03, +7.42] | 0.279 | 43 / 36 | 0.500 | 1.000 |
| B-Vec - B-Acc | +2.26 | [-1.89, +6.42] | 0.166 | 29 / 22 | 0.401 | 1.000 |
| B-Vec - C-Acc | +3.27 | [-1.64, +8.05] | 0.110 | 34 / 27 | 0.443 | 1.000 |
| B-Vec - C-Acc+Vote | +3.90 | [-0.88, +8.68] | 0.066 | 33 / 20 | 0.098 | 0.689 |
| B-Acc - C-Acc | +1.01 | [-3.40, +5.66] | 0.346 | 29 / 29 | 1.000 | 1.000 |
| C-Acc - C-Acc+Vote | +0.63 | [-3.90, +5.41] | 0.400 | 32 / 26 | 0.512 | 1.000 |

For the panel, all 7 CIs of the 3-run mean difference include 0; the largest is B-Vec - C-Acc+Vote at +3.90 pp [-0.88, +8.68] (P(diff < 0) = 0.066; McNemar p = 0.098, Holm 0.689). The smallest Holm-adjusted p of any unit is 0.445 (Llama, A vs C-Acc and B-Vec vs C-Acc); for Llama the CIs of A - C-Acc and A - C-Acc+Vote exclude 0 and the CIs of B-Vec - C-Acc of Llama and of DeepSeek have a lower bound of +0.00; all other CIs include 0.

## Coverage: ABSTAIN (T7)

N = 384 per cell. Kappa for ABSTAIN vs non-ABSTAIN is Fleiss' kappa with the 3 runs as raters. The last column is an alternative rate hallucinated / 384 that counts every ABSTAIN as not hallucinated: it is the upper bound of the benefit of abstaining and not the repo's definition.

| unit | cell | ABSTAIN run 1 / 2 / 3 (of 384) | kappa ABSTAIN vs not (3 runs) | ABSTAIN in 3 / in 1-2 runs | halluc./384 run 1 / 2 / 3 (ABSTAIN counted as not hallucinated) |
|---|---|---|---|---|---|
| llama | A | 0 (0.0%) / 0 (0.0%) / 0 (0.0%) | n/a | 0 / 0 | 6.0% / 5.7% / 6.5% |
| llama | B-Vec | 65 (16.9%) / 64 (16.7%) / 65 (16.9%) | 0.981 | 63 / 3 | 4.4% / 4.2% / 3.1% |
| llama | B-Acc | 53 (13.8%) / 53 (13.8%) / 52 (13.5%) | 0.985 | 52 / 2 | 3.1% / 2.3% / 2.9% |
| llama | C-Acc | 55 (14.3%) / 56 (14.6%) / 57 (14.8%) | 0.986 | 55 / 2 | 2.6% / 3.6% / 2.3% |
| llama | C-Acc+Vote | 48 (12.5%) / 48 (12.5%) / 46 (12.0%) | 0.944 | 44 / 7 | 3.1% / 2.3% / 1.6% |
| deepseek | A | 0 (0.0%) / 0 (0.0%) / 0 (0.0%) | n/a | 0 / 0 | 36.2% / 33.3% / 37.0% |
| deepseek | B-Vec | 86 (22.4%) / 81 (21.1%) / 86 (22.4%) | 0.954 | 80 / 9 | 29.9% / 28.4% / 27.1% |
| deepseek | B-Acc | 77 (20.1%) / 74 (19.3%) / 76 (19.8%) | 0.934 | 71 / 12 | 24.0% / 26.8% / 28.4% |
| deepseek | C-Acc | 81 (21.1%) / 77 (20.1%) / 81 (21.1%) | 0.947 | 75 / 10 | 25.0% / 25.0% / 24.5% |
| deepseek | C-Acc+Vote | 81 (21.1%) / 84 (21.9%) / 81 (21.1%) | 0.959 | 78 / 8 | 23.2% / 27.6% / 26.6% |
| qwen3-235b | A | 0 (0.0%) / 0 (0.0%) / 0 (0.0%) | n/a | 0 / 0 | 37.2% / 38.8% / 36.2% |
| qwen3-235b | B-Vec | 79 (20.6%) / 82 (21.4%) / 75 (19.5%) | 0.952 | 74 / 9 | 28.4% / 27.9% / 28.4% |
| qwen3-235b | B-Acc | 67 (17.4%) / 73 (19.0%) / 64 (16.7%) | 0.917 | 61 / 14 | 27.1% / 26.6% / 25.0% |
| qwen3-235b | C-Acc | 71 (18.5%) / 84 (21.9%) / 74 (19.3%) | 0.896 | 67 / 19 | 25.0% / 28.4% / 26.0% |
| qwen3-235b | C-Acc+Vote | 66 (17.2%) / 77 (20.1%) / 72 (18.8%) | 0.914 | 64 / 15 | 27.1% / 26.3% / 26.0% |
| panel | A | 0 (0.0%) / 0 (0.0%) / 0 (0.0%) | n/a | 0 / 0 | 25.8% / 27.1% / 26.6% |
| panel | B-Vec | 77 (20.1%) / 76 (19.8%) / 75 (19.5%) | 0.973 | 73 / 5 | 19.8% / 19.0% / 18.2% |
| panel | B-Acc | 64 (16.7%) / 68 (17.7%) / 62 (16.1%) | 0.957 | 61 / 7 | 16.1% / 17.2% / 18.2% |
| panel | C-Acc | 65 (16.9%) / 70 (18.2%) / 70 (18.2%) | 0.953 | 64 / 8 | 15.6% / 18.2% / 16.4% |
| panel | C-Acc+Vote | 66 (17.2%) / 75 (19.5%) / 68 (17.7%) | 0.930 | 64 / 12 | 14.1% / 17.4% / 17.4% |

ABSTAIN is repeatable (kappa ABSTAIN vs not 0.93-0.97 for the panel, 0.90-0.99 for the judges) and A has none, whereas the other cells have 16-20% panel ABSTAIN. Counting ABSTAIN as not hallucinated, the panel rate is 25.8-27.1% for A and 14.1-19.8% for the other four cells.

## Run 1 vs the mean of 3 runs (T8)

Per unit and cell, the rate of run 1 (official) minus the mean of the 3 runs, on the own denominator (the repo's definition) and on the fixed set S. Negative = run 1 lower (more favourable) than the 3-run mean.

| unit | cell | own den.: run 1 | mean of 3 | run 1 - mean (pp) | S: run 1 | mean of 3 | run 1 - mean (pp) |
|---|---|---|---|---|---|---|---|
| llama | A | 6.0% | 6.1% | -0.1 | 6.1% | 5.7% | +0.4 |
| llama | B-Vec | 5.3% | 4.7% | +0.6 | 4.6% | 4.3% | +0.4 |
| llama | B-Acc | 3.6% | 3.2% | +0.4 | 3.2% | 3.2% | +0.0 |
| llama | C-Acc | 3.0% | 3.4% | -0.3 | 1.8% | 2.3% | -0.5 |
| llama | C-Acc+Vote | 3.6% | 2.7% | +0.9 | 3.9% | 2.9% | +1.1 |
| deepseek | A | 36.2% | 35.5% | +0.7 | 32.8% | 32.9% | -0.1 |
| deepseek | B-Vec | 38.6% | 36.5% | +2.1 | 39.5% | 38.1% | +1.4 |
| deepseek | B-Acc | 30.0% | 32.9% | -2.9 | 33.6% | 35.7% | -2.1 |
| deepseek | C-Acc | 31.7% | 31.3% | +0.4 | 33.2% | 32.4% | +0.8 |
| deepseek | C-Acc+Vote | 29.4% | 32.8% | -3.4 | 31.6% | 34.9% | -3.3 |
| qwen3-235b | A | 37.2% | 37.4% | -0.2 | 33.0% | 33.1% | -0.1 |
| qwen3-235b | B-Vec | 35.7% | 35.5% | +0.3 | 35.2% | 35.2% | -0.0 |
| qwen3-235b | B-Acc | 32.8% | 31.9% | +0.9 | 34.1% | 33.1% | +1.0 |
| qwen3-235b | C-Acc | 30.7% | 33.1% | -2.4 | 31.8% | 33.6% | -1.8 |
| qwen3-235b | C-Acc+Vote | 32.7% | 32.6% | +0.2 | 33.7% | 32.6% | +1.1 |
| panel | A | 25.8% | 26.5% | -0.7 | 22.3% | 22.8% | -0.5 |
| panel | B-Vec | 24.8% | 23.7% | +1.1 | 24.9% | 24.9% | -0.0 |
| panel | B-Acc | 19.4% | 20.7% | -1.3 | 21.5% | 22.6% | -1.1 |
| panel | C-Acc | 18.8% | 20.4% | -1.6 | 20.4% | 21.6% | -1.3 |
| panel | C-Acc+Vote | 17.0% | 20.0% | -3.0 | 18.5% | 21.0% | -2.5 |

**Key contrasts, run 1 vs mean of 3 runs** (difference of the rates X - Y in pp; a more negative run 1 means run 1 favours X more than the 3-run mean does)

| contrast (X - Y) | unit | own den.: run 1 (pp) | mean 3 runs (pp) | run 1 - mean | S: run 1 (pp) | mean 3 runs (pp) | run 1 - mean |
|---|---|---|---|---|---|---|---|
| B-Vec - C-Acc+Vote | llama | +1.8 | +2.0 | -0.3 | +0.7 | +1.4 | -0.7 |
| B-Vec - C-Acc+Vote | deepseek | +9.2 | +3.7 | +5.5 | +7.9 | +3.2 | +4.7 |
| B-Vec - C-Acc+Vote | qwen3-235b | +3.0 | +2.9 | +0.1 | +1.5 | +2.7 | -1.1 |
| B-Vec - C-Acc+Vote | panel | +7.8 | +3.7 | +4.0 | +6.4 | +3.9 | +2.5 |
| A - C-Acc+Vote | llama | +2.4 | +3.4 | -1.0 | +2.1 | +2.9 | -0.7 |
| A - C-Acc+Vote | deepseek | +6.8 | +2.7 | +4.1 | +1.2 | -2.0 | +3.2 |
| A - C-Acc+Vote | qwen3-235b | +4.5 | +4.9 | -0.3 | -0.8 | +0.5 | -1.3 |
| A - C-Acc+Vote | panel | +8.8 | +6.5 | +2.3 | +3.8 | +1.8 | +2.0 |

Cells where run 1 is below its 3-run mean (own denominator / S): llama: 2/5 (own), 1/5 (S); deepseek: 2/5 (own), 3/5 (S); qwen3-235b: 2/5 (own), 3/5 (S); panel: 4/5 (own), 5/5 (S).

Run 1 is below the 3-run mean for 4 of the 5 panel cells on the own denominator and for all 5 on S, most for C-Acc+Vote (-3.0 and -2.5 pp), mainly through DeepSeek (-3.4 pp for C-Acc+Vote, -2.9 for B-Acc). The contrast B-Vec - C-Acc+Vote of the panel is +7.8 pp in run 1 and +3.7 pp on the 3-run mean (own denominator), +6.4 and +3.9 pp on S.

## Answer length vs the hallucination label (T9)

Panel label (hallucinated vs not, ABSTAIN dropped) against the length of the frozen answer in words (the answer files do not store answer tokens; n_tokens there is the question length), per cell and run. Point-biserial r with its two-sided p.

| cell | run | n | r (point-biserial) | p | mean words: hallucinated | mean words: not |
|---|---|---|---|---|---|---|
| A | 1 | 384 | -0.061 | 0.232 | 430 | 442 |
| A | 2 | 384 | -0.029 | 0.570 | 435 | 441 |
| A | 3 | 384 | +0.017 | 0.741 | 442 | 438 |
| B-Vec | 1 | 307 | +0.116 | 0.042 | 295 | 273 |
| B-Vec | 2 | 308 | +0.016 | 0.776 | 281 | 278 |
| B-Vec | 3 | 309 | +0.105 | 0.065 | 294 | 273 |
| B-Acc | 1 | 320 | +0.184 | 0.001 | 307 | 268 |
| B-Acc | 2 | 316 | +0.129 | 0.022 | 298 | 272 |
| B-Acc | 3 | 322 | +0.152 | 0.006 | 299 | 268 |
| C-Acc | 1 | 319 | +0.123 | 0.028 | 290 | 265 |
| C-Acc | 2 | 314 | +0.112 | 0.048 | 288 | 266 |
| C-Acc | 3 | 314 | +0.013 | 0.814 | 273 | 270 |
| C-Acc+Vote | 1 | 318 | +0.136 | 0.016 | 299 | 268 |
| C-Acc+Vote | 2 | 309 | +0.095 | 0.094 | 291 | 272 |
| C-Acc+Vote | 3 | 316 | +0.094 | 0.095 | 290 | 270 |

For A the correlation is about 0 (r between -0.06 and +0.02); for the four cells with retrieval it is positive (r +0.01 to +0.18), and in 7 of those 12 cell-run pairs p < 0.05 (15 tests, no multiplicity correction). Hallucinated answers are on average 3-39 words longer than the others in these cells.

<!-- EXTRA2-START -->

## Reproduction check for T10-T12 (step 0)

The fixed sets and one T9 value were recomputed from the loader before the new analysis.

| quantity | recomputed | expected |
|---|---|---|
| |S| llama / deepseek / qwen3-235b / panel | 280 / 253 / 261 / 265 | 280 / 253 / 261 / 265 |
| |S_J| | 249 | 249 |
| T9: r(A, run 1) | -0.061 | -0.061 |

## Selective answering: which items does X abstain on? (T10, exploratory)

Does the retrieval cell abstain on items that are hard for A? Per item and run, "stable ABSTAIN" = ABSTAIN in all 3 runs of cell X, "stable answered" = non-ABSTAIN in all 3; unstable items (mixed) are only counted and are left out of the comparisons. The score of A on an item is the mean of its 3 binary run labels (A has no ABSTAIN). Difference = A rate on stable ABSTAIN minus A rate on stable answered items, 95% item-bootstrap CI (B = 10000, seed 20261220); the permutation p is the share of random draws (same number of items drawn as ABSTAIN among the stable items) whose A rate on the remaining "answered" items is <= the observed one. The last columns compare A and X on the items X answered in all 3 runs, which is a different item set from S (S is the intersection over all cells).

| cell X | stable ABSTAIN / answered / unstable (items) | A rate: stable ABSTAIN | A rate: stable answered | diff (pp) [95% CI] | permutation p | A rate on X-answered items | X rate on the same items | A - X (pp) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| B-Vec | 73 / 306 / 5 | 39.3% | 23.6% | +15.6 [+4.4, +27.1] | 0.002 | 23.6% | 23.9% | -0.2 [-5.3, +5.0] |
| B-Acc | 61 / 316 / 7 | 41.0% | 23.3% | +17.7 [+5.2, +30.2] | 0.001 | 23.3% | 20.8% | +2.5 [-2.4, +7.5] |
| C-Acc | 64 / 312 / 8 | 36.5% | 24.8% | +11.7 [-0.1, +23.8] | 0.022 | 24.8% | 20.6% | +4.2 [-1.0, +9.3] |
| C-Acc+Vote | 64 / 308 / 12 | 37.5% | 24.2% | +13.3 [+1.6, +25.2] | 0.014 | 24.2% | 20.3% | +3.9 [-1.2, +9.1] |

**Sensitivity: individual judges**

| unit | cell X | stable ABSTAIN / answered | diff (pp) [95% CI] | permutation p | A - X on X-answered items (pp) [95% CI] |
|---|---|---|---|---|---|
| llama | B-Vec | 63 / 318 | +0.1 [-5.3, +6.4] | 0.426 | +1.0 [-1.8, +3.9] |
| llama | B-Acc | 52 / 330 | +3.6 [-3.3, +12.3] | 0.144 | +2.2 [-0.2, +4.6] |
| llama | C-Acc | 55 / 327 | +7.0 [-0.9, +16.5] | 0.022 | +1.7 [-0.8, +4.3] |
| llama | C-Acc+Vote | 44 / 333 | +1.6 [-5.4, +10.3] | 0.347 | +3.3 [+0.9, +5.8] |
| deepseek | B-Vec | 80 / 295 | +7.6 [-3.6, +18.6] | 0.088 | -2.6 [-8.1, +3.1] |
| deepseek | B-Acc | 71 / 301 | +16.5 [+4.7, +28.9] | 0.002 | -0.7 [-6.5, +5.3] |
| deepseek | C-Acc | 75 / 299 | +8.4 [-2.8, +20.3] | 0.062 | +1.7 [-4.2, +7.5] |
| deepseek | C-Acc+Vote | 78 / 298 | +8.0 [-3.3, +19.2] | 0.066 | -0.0 [-5.9, +6.0] |
| qwen3-235b | B-Vec | 74 / 301 | +14.1 [+2.7, +25.4] | 0.006 | -0.7 [-6.8, +5.5] |
| qwen3-235b | B-Acc | 61 / 309 | +17.4 [+5.4, +29.0] | 0.002 | +2.3 [-3.6, +8.1] |
| qwen3-235b | C-Acc | 67 / 298 | +9.3 [-2.0, +20.8] | 0.047 | +0.8 [-5.4, +6.9] |
| qwen3-235b | C-Acc+Vote | 64 / 305 | +10.6 [-1.4, +23.0] | 0.038 | +2.5 [-3.4, +8.2] |

**Risk-coverage with a proxy score** (the system has no confidence score that decides ABSTAIN, and the record field `cosine_similarity` is computed from the generated answer against the accepted answer, so it cannot be used. Proxy: the mean over the 5 retrieved items of the query-time retrieval score, `final_score` (similarity and trust) for B-Acc, C-Acc and C-Acc+Vote and the cosine `score` for B-Vec. Items answered by X in that run are sorted from high to low proxy score; risk = panel hallucination rate among the top-k items, coverage = k / 384; the curve ends at the actual operating point (all items answered by X). AURC = mean risk over k; random order = 10000 permutations.)

| cell | run | answered (coverage of 384) | risk, top 50% by score | risk, top 80% by score | risk at the actual operating point | AURC | AURC, random order (mean) | P(random AURC <= observed) |
|---|---|---|---|---|---|---|---|---|
| B-Vec | 1 | 307 (79.9%) | 26.1% | 24.9% | 24.8% | 0.250 | 0.247 | 0.559 |
| B-Vec | 2 | 308 (80.2%) | 27.9% | 23.6% | 23.7% | 0.263 | 0.237 | 0.863 |
| B-Vec | 3 | 309 (80.5%) | 25.3% | 23.5% | 22.7% | 0.265 | 0.226 | 0.945 |
| B-Acc | 1 | 320 (83.3%) | 16.9% | 19.1% | 19.4% | 0.171 | 0.194 | 0.157 |
| B-Acc | 2 | 316 (82.3%) | 22.2% | 20.6% | 20.9% | 0.177 | 0.209 | 0.069 |
| B-Acc | 3 | 322 (83.9%) | 21.1% | 23.0% | 21.7% | 0.186 | 0.217 | 0.082 |
| C-Acc | 1 | 319 (83.1%) | 20.1% | 19.6% | 18.8% | 0.195 | 0.188 | 0.636 |
| C-Acc | 2 | 314 (81.8%) | 22.3% | 22.3% | 22.3% | 0.234 | 0.223 | 0.682 |
| C-Acc | 3 | 314 (81.8%) | 19.1% | 19.5% | 20.1% | 0.189 | 0.201 | 0.311 |
| C-Acc+Vote | 1 | 318 (82.8%) | 19.5% | 17.3% | 17.0% | 0.188 | 0.170 | 0.809 |
| C-Acc+Vote | 2 | 309 (80.5%) | 26.0% | 23.1% | 21.7% | 0.246 | 0.217 | 0.895 |
| C-Acc+Vote | 3 | 316 (82.3%) | 24.7% | 21.4% | 21.2% | 0.236 | 0.212 | 0.856 |

On the panel, A's hallucination rate is 36.5-41.0% on the items a retrieval cell abstains on in all 3 runs and 23.3-24.8% on the items it answers in all 3 runs (difference +11.7 to +17.7 pp; the CI excludes 0 for B-Vec, B-Acc and C-Acc+Vote and is [-0.1, +23.8] for C-Acc; permutation p 0.001-0.022). On the items each cell answered, A minus X is -0.2 to +4.2 pp with all CIs including 0; by judge, the abstain gap is clear for DeepSeek (B-Acc) and Qwen (B-Vec, B-Acc) and smaller for Llama. With the proxy retrieval score the AURC is below the random-order mean in all 3 runs only for B-Acc (P(random <= observed) 0.07-0.16); in the other cells it is at or above it in at least 2 of 3 runs.

## Soft score and statistical power (T11, exploratory)

Per item the soft score is the mean of 9 binary labels (3 judges x 3 runs) on S_J (|S_J| = 249, non-ABSTAIN for all 3 judges in every cell and run); difference X - Y with a paired item-bootstrap 95% CI (B = 10000, seed 20261210), P(diff < 0) from the same draws, a paired sign-flip permutation test (two-sided, B = 10000) with Holm correction over the 7 contrasts, and Cohen's dz (mean / SD of the paired difference). No primary contrast is defined in the repo: the thesis chapter text is not in the repository, and DECISION_C_SCORING.md states that C-Acc and C-Acc+Vote were defined after the C-v2 results were seen, so all 7 contrasts are treated alike.

| contrast (X - Y) | mean diff (pp) | 95% CI (pp) | P(diff < 0) | sign-flip p | p Holm (7) | Cohen's dz |
|---|---|---|---|---|---|---|
| A - C-Acc | +0.62 | [-3.26, +4.60] | 0.379 | 0.774 | 1.000 | +0.019 |
| A - C-Acc+Vote | +0.45 | [-3.57, +4.55] | 0.426 | 0.847 | 1.000 | +0.014 |
| B-Vec - B-Acc | +1.16 | [-1.83, +4.15] | 0.232 | 0.478 | 1.000 | +0.047 |
| B-Vec - C-Acc | +2.19 | [-1.25, +5.53] | 0.095 | 0.211 | 1.000 | +0.081 |
| B-Vec - C-Acc+Vote | +2.01 | [-1.16, +5.27] | 0.112 | 0.227 | 1.000 | +0.078 |
| B-Acc - C-Acc | +1.03 | [-1.96, +4.15] | 0.249 | 0.517 | 1.000 | +0.042 |
| C-Acc - C-Acc+Vote | -0.18 | [-3.30, +2.86] | 0.556 | 0.931 | 1.000 | -0.007 |

**Power** (alpha 0.05 two-sided, power 80%: minimum detectable difference = 2.80 x SD / sqrt(n); items needed = (2.80 x SD / delta)^2). SD = SD of the paired per-item difference, on the soft score of S_J:

| contrast (X - Y) | SD of paired difference | minimum detectable difference (pp) | items needed for 3 pp | items needed for 4 pp | items available (|S_J|) |
|---|---|---|---|---|---|
| A - C-Acc | 0.321 | 5.7 | 896 | 504 | 249 |
| A - C-Acc+Vote | 0.326 | 5.8 | 926 | 521 | 249 |
| B-Vec - B-Acc | 0.246 | 4.4 | 529 | 297 | 249 |
| B-Vec - C-Acc | 0.270 | 4.8 | 636 | 358 | 249 |
| B-Vec - C-Acc+Vote | 0.259 | 4.6 | 583 | 328 | 249 |
| B-Acc - C-Acc | 0.244 | 4.3 | 517 | 291 | 249 |
| C-Acc - C-Acc+Vote | 0.247 | 4.4 | 531 | 299 | 249 |

**Same calculation for the binary panel label** (3-run majority label on S of the panel; the other units are in `extra_T11_power_majority_label.csv`):

| unit | contrast (X - Y) | |S| | SD of paired difference | minimum detectable (pp) | items for 3 pp | items for 4 pp |
|---|---|---|---|---|---|---|
| panel | A - C-Acc | 265 | 0.547 | 9.4 | 2607 | 1466 |
| panel | A - C-Acc+Vote | 265 | 0.546 | 9.4 | 2601 | 1463 |
| panel | B-Vec - B-Acc | 265 | 0.439 | 7.5 | 1677 | 943 |
| panel | B-Vec - C-Acc | 265 | 0.480 | 8.3 | 2007 | 1129 |
| panel | B-Vec - C-Acc+Vote | 265 | 0.445 | 7.7 | 1728 | 972 |
| panel | B-Acc - C-Acc | 265 | 0.469 | 8.1 | 1914 | 1077 |
| panel | C-Acc - C-Acc+Vote | 265 | 0.468 | 8.1 | 1909 | 1074 |

All 7 CIs of the soft-score difference include 0 (largest: B-Vec - C-Acc +2.19 pp [-1.07, +5.58]); the Holm-adjusted sign-flip p is 1.000 for every contrast and |dz| <= 0.081. The minimum detectable difference is 4.3-5.8 pp for the soft score on 249 items and 7.5-9.4 pp for the binary panel majority label on S, against observed differences of 0.2-2.2 pp (soft score). Detecting 3 pp would take 517-926 items with the soft score and 1,677-2,607 with the binary panel label.

## Answer-length control (T12, exploratory)

Does the difference between cells change when the length of the frozen answer (words) is controlled for? OLS of the hallucination score (3-run mean of the panel label) on cell dummies and the centred log of the number of words, on S of the unit, with cluster-robust SE per item (CR1); coefficients in percentage points.

**Length of the frozen answers on S of the panel**

| cell | |S| | mean words | median words | rate (S, panel) |
|---|---|---|---|---|
| A | 265 | 436 | 443 | 22.8% |
| B-Vec | 265 | 286 | 289 | 24.9% |
| B-Acc | 265 | 288 | 289 | 22.6% |
| C-Acc | 265 | 281 | 282 | 21.6% |
| C-Acc+Vote | 265 | 287 | 282 | 21.0% |

**Rate per cell by tertile of answer length** (tertile cut-offs from the pooled lengths of all cells on S)

| cell | tertile 1 (80-268 words): rate (n) | tertile 2 (269-349 words): rate (n) | tertile 3 (350-682 words): rate (n) |
|---|---|---|---|
| A | 20.0% (5) | 16.3% (41) | 24.0% (219) |
| B-Vec | 21.9% (111) | 25.0% (100) | 30.9% (54) |
| B-Acc | 16.8% (103) | 25.7% (105) | 27.5% (57) |
| C-Acc | 19.6% (109) | 23.4% (107) | 22.4% (49) |
| C-Acc+Vote | 15.6% (113) | 24.0% (89) | 26.5% (63) |

**OLS, reference A** (outcome = 3-run mean panel label of an item, one row per item x cell; cluster-robust SE by item)

| cell (reference A) | coefficient, no length control (pp) [95% CI] | coefficient, length-adjusted (pp) [95% CI] |
|---|---|---|
| B-Vec | +2.1 [-3.7, +7.9] | +8.4 [+1.5, +15.4] |
| B-Acc | -0.1 [-5.6, +5.3] | +6.0 [-0.7, +12.7] |
| C-Acc | -1.1 [-6.7, +4.5] | +5.4 [-1.3, +12.0] |
| C-Acc+Vote | -1.8 [-7.4, +3.9] | +4.4 [-2.5, +11.4] |

Length coefficient (panel, reference A): +9.7 pp per doubling of the answer length [+4.0, +15.5] (cluster-robust SE by item).

**OLS, reference B-Vec** (contrasts between the retrieval cells)

| cell (reference B-Vec) | coefficient, no length control (pp) [95% CI] | coefficient, length-adjusted (pp) [95% CI] |
|---|---|---|
| A | -2.1 [-7.9, +3.7] | -8.4 [-15.4, -1.5] |
| B-Acc | -2.3 [-6.5, +1.9] | -2.4 [-6.6, +1.7] |
| C-Acc | -3.3 [-8.1, +1.6] | -3.0 [-7.9, +1.8] |
| C-Acc+Vote | -3.9 [-8.6, +0.8] | -4.0 [-8.7, +0.7] |

**Length coefficient per unit** (same OLS, reference A, S of each unit)

| unit | |S| | length coefficient (pp per doubling) [95% CI] |
|---|---|---|
| llama | 280 | -0.3 [-2.6, +1.9] |
| deepseek | 253 | +14.5 [+7.1, +21.9] |
| qwen3-235b | 261 | +12.3 [+6.0, +18.6] |
| panel | 265 | +9.7 [+4.0, +15.5] |

**Logistic version** (panel; observations = item x run, unpenalised logistic regression, 5 cells x 3 runs x 265 items; 95% percentile CI from a cluster bootstrap over items, B = 2000, seed 20261222)

| cell | reference | log-odds, no length control [95% CI] | log-odds, length-adjusted [95% CI] |
|---|---|---|---|
| B-Vec | A | +0.12 [-0.21, +0.43] | +0.49 [+0.09, +0.88] |
| B-Acc | A | -0.01 [-0.33, +0.29] | +0.36 [-0.04, +0.74] |
| C-Acc | A | -0.07 [-0.40, +0.25] | +0.32 [-0.06, +0.70] |
| C-Acc+Vote | A | -0.10 [-0.44, +0.23] | +0.27 [-0.16, +0.68] |
| B-Acc | B-Vec | -0.12 [-0.36, +0.11] | -0.13 [-0.37, +0.10] |
| C-Acc | B-Vec | -0.18 [-0.47, +0.09] | -0.17 [-0.46, +0.10] |
| C-Acc+Vote | B-Vec | -0.22 [-0.51, +0.04] | -0.23 [-0.51, +0.04] |
| log(words), centred (adjusted model only) | - | n/a | +0.86 [+0.32, +1.42] |

The answers of the retrieval cells have 281-288 words on average against 436 for A, and the length distributions overlap little (5 of 265 A answers fall in the shortest tertile), so the length-adjusted coefficients against A depend largely on the assumed log-linear form. The panel hallucination score rises by +9.7 pp per doubling of the length [+4.0, +15.5] (DeepSeek +14.5, Qwen +12.3, Llama -0.3), and the coefficients of the retrieval cells against A move from -1.8 .. +2.1 pp to +4.4 .. +8.4 pp after adjustment (the CI excludes 0 only for B-Vec; the logistic version gives the same picture). Differences among the retrieval cells hardly change with length (B-Vec against the other three: -2.3 .. -3.9 pp before, -2.4 .. -4.0 pp after; all CIs include 0).

<!-- EXTRA3-START -->

## Reproduction check for T13 (step 0)

The fixed sets, the Fleiss kappa function (hand-made example) and the T1 values were checked before the new analysis.

| check | result | expected |
|---|---|---|
| |S| llama / deepseek / qwen3-235b / panel | 280 / 253 / 261 / 265 | 280 / 253 / 261 / 265 |
| Fleiss unit test (10 items, 3 raters): P-bar / Pe / kappa | 0.8667 / 0.58 / 0.683 | 0.8667 / 0.58 / 0.683 |
| T1 alpha, AC1 and kappa recomputed (20 unit x cell, 60 values): largest difference | 0.0e+00 | < 1e-9 |
| T1 kappa: panel C-Acc / llama A / deepseek B-Acc | 0.608 / 0.665 / 0.697 | 0.608 / 0.665 / 0.697 |

## Binary reliability between runs on the fixed set S (T13a, exploratory)

Raters = the 3 runs, label = hallucinated vs not, on S of the unit (items non-ABSTAIN in every cell and run; |S| = 280 / 253 / 261 / 265 for llama / deepseek / qwen3-235b / panel), so every cell is rated on the same items and all 3 labels exist for every item; 95% percentile CI from an item bootstrap (B = 2000, seed 20261213). S was chosen after seeing the data.

| unit | cell | |S| | Krippendorff alpha [95% CI] | Gwet AC1 [95% CI] | Fleiss kappa [95% CI] |
|---|---|---|---|---|---|
| llama | A | 280 | 0.603 [0.409, 0.740] | 0.952 [0.927, 0.972] | 0.602 [0.408, 0.740] |
| llama | B-Vec | 280 | 0.710 [0.510, 0.857] | 0.974 [0.957, 0.990] | 0.710 [0.510, 0.857] |
| llama | B-Acc | 280 | 0.694 [0.405, 0.864] | 0.980 [0.965, 0.992] | 0.694 [0.405, 0.864] |
| llama | C-Acc | 280 | 0.677 [0.264, 0.893] | 0.985 [0.972, 0.995] | 0.677 [0.263, 0.893] |
| llama | C-Acc+Vote | 280 | 0.486 [0.191, 0.702] | 0.970 [0.951, 0.985] | 0.485 [0.190, 0.702] |
| deepseek | A | 253 | 0.708 [0.633, 0.779] | 0.769 [0.703, 0.829] | 0.708 [0.632, 0.779] |
| deepseek | B-Vec | 253 | 0.665 [0.590, 0.739] | 0.701 [0.630, 0.770] | 0.665 [0.589, 0.739] |
| deepseek | B-Acc | 253 | 0.719 [0.644, 0.785] | 0.761 [0.696, 0.820] | 0.719 [0.644, 0.785] |
| deepseek | C-Acc | 253 | 0.748 [0.675, 0.809] | 0.803 [0.743, 0.857] | 0.747 [0.675, 0.808] |
| deepseek | C-Acc+Vote | 253 | 0.728 [0.656, 0.792] | 0.773 [0.705, 0.831] | 0.727 [0.656, 0.792] |
| qwen3-235b | A | 261 | 0.602 [0.528, 0.679] | 0.684 [0.611, 0.752] | 0.602 [0.528, 0.679] |
| qwen3-235b | B-Vec | 261 | 0.637 [0.564, 0.709] | 0.695 [0.625, 0.762] | 0.636 [0.564, 0.709] |
| qwen3-235b | B-Acc | 261 | 0.637 [0.556, 0.712] | 0.711 [0.644, 0.775] | 0.637 [0.555, 0.712] |
| qwen3-235b | C-Acc | 261 | 0.571 [0.489, 0.650] | 0.654 [0.577, 0.728] | 0.571 [0.488, 0.649] |
| qwen3-235b | C-Acc+Vote | 261 | 0.559 [0.470, 0.638] | 0.654 [0.580, 0.722] | 0.558 [0.469, 0.638] |
| panel | A | 265 | 0.678 [0.592, 0.757] | 0.825 [0.773, 0.875] | 0.678 [0.591, 0.757] |
| panel | B-Vec | 265 | 0.664 [0.576, 0.743] | 0.799 [0.735, 0.852] | 0.664 [0.575, 0.743] |
| panel | B-Acc | 265 | 0.692 [0.606, 0.767] | 0.833 [0.783, 0.884] | 0.691 [0.605, 0.767] |
| panel | C-Acc | 265 | 0.637 [0.548, 0.721] | 0.813 [0.755, 0.864] | 0.636 [0.547, 0.721] |
| panel | C-Acc+Vote | 265 | 0.697 [0.602, 0.777] | 0.849 [0.798, 0.893] | 0.697 [0.602, 0.777] |

Conventions, not tests. Krippendorff: alpha >= 0.80 reliable, 0.667-0.80 tentative, < 0.667 unreliable; kappa (Landis & Koch): 0.61-0.80 substantial, 0.81-1.00 almost perfect.

On S the panel has alpha 0.637-0.697 and kappa 0.636-0.697 across the five cells (CI widths about 0.15-0.18): 'tentative' by the alpha convention for A, B-Acc and C-Acc+Vote, below 0.667 for B-Vec and C-Acc, and 'substantial' by the kappa convention for all five. DeepSeek is at 0.665-0.748 and Qwen3-235B at 0.558-0.637 (all below 0.667), while Llama is at 0.486-0.710 with wide CIs although its AC1 is 0.952-0.985. The differences between cells are smaller than the CI widths.

## T1 (own item set per cell) versus S (T13b, exploratory)

Alpha and kappa from T1 (items non-ABSTAIN in the cell itself: alpha with >= 2 valid runs, kappa with 3 valid runs) next to the same measures on S; S - T1 is the difference.

| unit | cell | n T1 (alpha / kappa) | n S | alpha T1 | alpha S | S - T1 | kappa T1 | kappa S | S - T1 |
|---|---|---|---|---|---|---|---|---|---|
| llama | A | 384 / 384 | 280 | 0.666 | 0.603 | -0.063 | 0.665 | 0.602 | -0.063 |
| llama | B-Vec | 319 / 318 | 280 | 0.674 | 0.710 | +0.036 | 0.673 | 0.710 | +0.036 |
| llama | B-Acc | 332 / 330 | 280 | 0.581 | 0.694 | +0.114 | 0.600 | 0.694 | +0.093 |
| llama | C-Acc | 328 / 327 | 280 | 0.593 | 0.677 | +0.084 | 0.592 | 0.677 | +0.085 |
| llama | C-Acc+Vote | 337 / 333 | 280 | 0.430 | 0.486 | +0.056 | 0.429 | 0.485 | +0.056 |
| deepseek | A | 384 / 384 | 253 | 0.731 | 0.708 | -0.023 | 0.731 | 0.708 | -0.023 |
| deepseek | B-Vec | 300 / 295 | 253 | 0.663 | 0.665 | +0.002 | 0.668 | 0.665 | -0.003 |
| deepseek | B-Acc | 311 / 301 | 253 | 0.701 | 0.719 | +0.018 | 0.697 | 0.719 | +0.022 |
| deepseek | C-Acc | 305 / 299 | 253 | 0.745 | 0.748 | +0.003 | 0.742 | 0.747 | +0.005 |
| deepseek | C-Acc+Vote | 302 / 298 | 253 | 0.754 | 0.728 | -0.026 | 0.752 | 0.727 | -0.025 |
| qwen3-235b | A | 384 / 384 | 261 | 0.656 | 0.602 | -0.053 | 0.655 | 0.602 | -0.053 |
| qwen3-235b | B-Vec | 305 / 301 | 261 | 0.655 | 0.637 | -0.018 | 0.651 | 0.636 | -0.014 |
| qwen3-235b | B-Acc | 316 / 309 | 261 | 0.614 | 0.637 | +0.023 | 0.615 | 0.637 | +0.022 |
| qwen3-235b | C-Acc | 308 / 298 | 261 | 0.567 | 0.571 | +0.004 | 0.564 | 0.571 | +0.006 |
| qwen3-235b | C-Acc+Vote | 312 / 305 | 261 | 0.564 | 0.559 | -0.005 | 0.563 | 0.558 | -0.005 |
| panel | A | 384 / 384 | 265 | 0.728 | 0.678 | -0.050 | 0.728 | 0.678 | -0.050 |
| panel | B-Vec | 307 / 306 | 265 | 0.659 | 0.664 | +0.005 | 0.658 | 0.664 | +0.006 |
| panel | B-Acc | 319 / 316 | 265 | 0.680 | 0.692 | +0.011 | 0.680 | 0.691 | +0.012 |
| panel | C-Acc | 315 / 312 | 265 | 0.609 | 0.637 | +0.027 | 0.608 | 0.636 | +0.028 |
| panel | C-Acc+Vote | 315 / 308 | 265 | 0.714 | 0.697 | -0.017 | 0.713 | 0.697 | -0.016 |

A rise or fall between T1 and S can come from the change of item set (S drops the items that are often ABSTAIN and puts every cell on the same items), not from a change in the quality of the judge.

Moving from the own item set to S changes the panel's kappa by -0.050 (A) to +0.028 (C-Acc); over the 20 unit x cell pairs the kappa changes by -0.063 to +0.093 (alpha up to +0.114 for Llama B-Acc), 11 up and 9 down. A falls in all four units (-0.023 to -0.063) and is the cell that loses the most items (384 to 253-280), and the largest rises are for Llama B-Acc and C-Acc. For B-Vec, B-Acc, C-Acc and C-Acc+Vote the panel's kappa stays within 0.028 of its T1 value.

## Raw agreement between runs on S (T13c, exploratory)

On S of the unit: share of items with the same binary label in all 3 runs, and the mean over the 3 run pairs of the share of items on which the two runs agree (no chance correction).

| unit | cell | |S| | same label in 3 runs (share) | mean raw agreement between run pairs | mean rate of the runs |
|---|---|---|---|---|---|
| llama | A | 280 | 262 (93.6%) | 95.7% | 5.7% |
| llama | B-Vec | 280 | 270 (96.4%) | 97.6% | 4.3% |
| llama | B-Acc | 280 | 272 (97.1%) | 98.1% | 3.2% |
| llama | C-Acc | 280 | 274 (97.9%) | 98.6% | 2.3% |
| llama | C-Acc+Vote | 280 | 268 (95.7%) | 97.1% | 2.9% |
| deepseek | A | 253 | 204 (80.6%) | 87.1% | 32.9% |
| deepseek | B-Vec | 253 | 193 (76.3%) | 84.2% | 38.1% |
| deepseek | B-Acc | 253 | 204 (80.6%) | 87.1% | 35.7% |
| deepseek | C-Acc | 253 | 211 (83.4%) | 88.9% | 32.4% |
| deepseek | C-Acc+Vote | 253 | 206 (81.4%) | 87.6% | 34.9% |
| qwen3-235b | A | 261 | 192 (73.6%) | 82.4% | 33.1% |
| qwen3-235b | B-Vec | 261 | 196 (75.1%) | 83.4% | 35.2% |
| qwen3-235b | B-Acc | 261 | 198 (75.9%) | 83.9% | 33.1% |
| qwen3-235b | C-Acc | 261 | 186 (71.3%) | 80.8% | 33.6% |
| qwen3-235b | C-Acc+Vote | 261 | 185 (70.9%) | 80.6% | 32.6% |
| panel | A | 265 | 220 (83.0%) | 88.7% | 22.8% |
| panel | B-Vec | 265 | 215 (81.1%) | 87.4% | 24.9% |
| panel | B-Acc | 265 | 222 (83.8%) | 89.2% | 22.6% |
| panel | C-Acc | 265 | 216 (81.5%) | 87.7% | 21.6% |
| panel | C-Acc+Vote | 265 | 225 (84.9%) | 89.9% | 21.0% |

On S, 81-85% of the panel's items keep the same label in all 3 runs and the mean raw agreement between run pairs is 87.4-89.9%, against a kappa and alpha of 0.636-0.697. For Llama the raw agreement is 95.7-98.6% although its alpha is 0.486-0.710, because only 2-6% of its labels are hallucinated; DeepSeek is at 84.2-88.9% and Qwen3-235B at 80.6-83.9%.
