# Judge consistency (hallucination), runs: 1, 2

Descriptive only. Rate = (SEBAGIAN + PENUH) / (N - ABSTAIN), as in the repo. Run 1 = official judge records.

> **Interim: 2 runs.** Fleiss' kappa with 2 raters equals Scott's pi. The 3-run analysis requires run_3.

## Run 1 vs official results (verification)

| cell | official items | recomputed | differing items |
|---|---|---|---|
| A | 384 | 384 | 0 |
| B-Vec | 384 | 384 | 0 |
| B-Acc | 384 | 384 | 0 |
| C-Acc | 384 | 384 | 0 |
| C-Acc+Vote | 384 | 384 | 0 |

## llama: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|
| A | 6.0% (23/384) | 5.7% (22/384) | 5.9% | 5.7% | 6.0% | 373/384 (97.1%) | 11 | 0.743 | 0.740 |
| B-Vec | 5.3% (17/319) | 5.0% (16/320) | 5.2% | 5.0% | 5.3% | 375/384 (97.7%) | 9 | 0.933 | 0.940 |
| B-Acc | 3.6% (12/331) | 2.7% (9/331) | 3.2% | 2.7% | 3.6% | 374/384 (97.4%) | 10 | 0.908 | 0.908 |
| C-Acc | 3.0% (10/329) | 4.3% (14/328) | 3.7% | 3.0% | 4.3% | 375/384 (97.7%) | 9 | 0.922 | 0.922 |
| C-Acc+Vote | 3.6% (12/336) | 2.7% (9/336) | 3.1% | 2.7% | 3.6% | 369/384 (96.1%) | 15 | 0.853 | 0.853 |

## deepseek: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|
| A | 36.2% (139/384) | 33.3% (128/384) | 34.8% | 33.3% | 36.2% | 339/384 (88.3%) | 45 | 0.752 | 0.765 |
| B-Vec | 38.6% (115/298) | 36.0% (109/303) | 37.3% | 36.0% | 38.6% | 318/384 (82.8%) | 66 | 0.732 | 0.767 |
| B-Acc | 30.0% (92/307) | 33.2% (103/310) | 31.6% | 30.0% | 33.2% | 324/384 (84.4%) | 60 | 0.744 | 0.768 |
| C-Acc | 31.7% (96/303) | 31.3% (96/307) | 31.5% | 31.3% | 31.7% | 341/384 (88.8%) | 43 | 0.817 | 0.830 |
| C-Acc+Vote | 29.4% (89/303) | 35.3% (106/300) | 32.4% | 29.4% | 35.3% | 333/384 (86.7%) | 51 | 0.785 | 0.807 |

## qwen3-235b: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|
| A | 37.2% (143/384) | 38.8% (149/384) | 38.0% | 37.2% | 38.8% | 310/384 (80.7%) | 74 | 0.620 | 0.646 |
| B-Vec | 35.7% (109/305) | 35.4% (107/302) | 35.6% | 35.4% | 35.7% | 323/384 (84.1%) | 61 | 0.749 | 0.772 |
| B-Acc | 32.8% (104/317) | 32.8% (102/311) | 32.8% | 32.8% | 32.8% | 308/384 (80.2%) | 76 | 0.675 | 0.701 |
| C-Acc | 30.7% (96/313) | 36.3% (109/300) | 33.5% | 30.7% | 36.3% | 285/384 (74.2%) | 99 | 0.586 | 0.639 |
| C-Acc+Vote | 32.7% (104/318) | 32.9% (101/307) | 32.8% | 32.7% | 32.9% | 306/384 (79.7%) | 78 | 0.667 | 0.689 |

## panel: rate (excl. ABSTAIN) per run

| cell | run 1 | run 2 | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |
|---|---|---|---|---|---|---|---|---|---|
| A | 25.8% (99/384) | 27.1% (104/384) | 26.4% | 25.8% | 27.1% | 339/384 (88.3%) | 45 | 0.709 | 0.739 |
| B-Vec | 24.8% (76/307) | 23.7% (73/308) | 24.2% | 23.7% | 24.8% | 336/384 (87.5%) | 48 | 0.777 | 0.793 |
| B-Acc | 19.4% (62/320) | 20.9% (66/316) | 20.1% | 19.4% | 20.9% | 339/384 (88.3%) | 45 | 0.771 | 0.794 |
| C-Acc | 18.8% (60/319) | 22.3% (70/314) | 20.6% | 18.8% | 22.3% | 335/384 (87.2%) | 49 | 0.755 | 0.791 |
| C-Acc+Vote | 17.0% (54/318) | 21.7% (67/309) | 19.3% | 17.0% | 21.7% | 340/384 (88.5%) | 44 | 0.777 | 0.795 |

## Order of configurations (lowest to highest rate, each config on its own denominator)

| unit | run | order |
|---|---|---|
| llama | 1 | C-Acc < C-Acc+Vote < B-Acc < B-Vec < A |
| llama | 2 | C-Acc+Vote < B-Acc < C-Acc < B-Vec < A |
| deepseek | 1 | C-Acc+Vote < B-Acc < C-Acc < A < B-Vec |
| deepseek | 2 | C-Acc < B-Acc < A < C-Acc+Vote < B-Vec |
| qwen3-235b | 1 | C-Acc < C-Acc+Vote < B-Acc < B-Vec < A |
| qwen3-235b | 2 | B-Acc < C-Acc+Vote < B-Vec < C-Acc < A |
| panel | 1 | C-Acc+Vote < C-Acc < B-Acc < B-Vec < A |
| panel | 2 | B-Acc < C-Acc+Vote < C-Acc < B-Vec < A |

## Common denominator (non-ABSTAIN in B-Vec, B-Acc, C-Acc and C-Acc+Vote in every run)

The repo reports each cell on its own non-ABSTAIN denominator; here one fixed item set is used for all four cells, so cells are compared on identical questions. This is not the repo's definition.

| unit | run | n common | order (low to high) |
|---|---|---|---|
| llama | 1 | 281 | C-Acc < B-Acc < C-Acc+Vote < B-Vec |
| llama | 2 | 281 | C-Acc+Vote < B-Acc < C-Acc < B-Vec |
| deepseek | 1 | 254 | C-Acc+Vote < B-Acc < C-Acc < B-Vec |
| deepseek | 2 | 254 | C-Acc < B-Acc < C-Acc+Vote < B-Vec |
| qwen3-235b | 1 | 261 | C-Acc < C-Acc+Vote < B-Acc < B-Vec |
| qwen3-235b | 2 | 261 | C-Acc+Vote < B-Acc < B-Vec < C-Acc |
| panel | 1 | 266 | C-Acc+Vote < C-Acc < B-Acc < B-Vec |
| panel | 2 | 266 | C-Acc+Vote < B-Acc < C-Acc < B-Vec |

## Severity (secondary): PENUH / SEBAGIAN counts per run, panel

| cell | run 1 PENUH/SEBAGIAN | run 2 PENUH/SEBAGIAN |
|---|---|---|
| A | 87/12 | 94/10 |
| B-Vec | 70/6 | 63/10 |
| B-Acc | 49/13 | 59/7 |
| C-Acc | 45/15 | 59/11 |
| C-Acc+Vote | 47/7 | 58/9 |

Kappa notes (kappa is sensitive to skewed label distributions; undefined when expected agreement is 1):

