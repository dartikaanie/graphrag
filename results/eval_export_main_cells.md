# Evaluation export: A, B, C-Acc, C-Acc+Vote (384 test questions)

Read-only, no API call. Numbers: `results/eval_export_main_cells.json`. Script: `results/eval_export_main_cells.py`.

## 1. Hallucination (panel label)
|  | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| (a) halluc / den (ABSTAIN excluded) | 99/384 = 25.78% | 76/307 = 24.76% | 60/319 = 18.81% | 54/318 = 16.98% |
| (b) (halluc+ABSTAIN) / 384 | 99/384 = 25.78% | 153/384 = 39.84% | 125/384 = 32.55% | 120/384 = 31.25% |
| ABSTAIN | 0 (0.0%) | 77 (20.05%) | 65 (16.93%) | 66 (17.19%) |
| factual / partial / full / ABSTAIN | 285 / 12 / 87 / 0 | 231 / 6 / 70 / 77 | 259 / 15 / 45 / 65 | 264 / 7 / 47 / 66 |
| unverifiable claims | 4053/7864 = 51.54% | 1977/5108 = 38.7% | 1940/5041 = 38.48% | 1957/5236 = 37.38% |

## 2. Per judge ((a) / (b) rate %)
| judge | A | B | C-Acc | C-Acc+Vote |
|---|---|---|---|---|
| llama | 5.99 / 5.99 | 5.33 / 21.35 | 3.04 / 16.93 | 3.57 / 15.62 |
| deepseek | 36.2 / 36.2 | 38.59 / 52.34 | 31.68 / 46.09 | 29.37 / 44.27 |
| qwen3-235b | 37.24 / 37.24 | 35.74 / 48.96 | 30.67 / 43.49 | 32.7 / 44.27 |
| all 3 same category | 54.17% | 57.55% | 57.03% | 56.25% |
| Fleiss kappa | 0.2152 | 0.4978 | 0.4418 | 0.4219 |
| Cohen llama-deepseek | 0.1331 | 0.4284 | 0.3685 | 0.3807 |
| Cohen llama-qwen3-235b | 0.0999 | 0.4756 | 0.4033 | 0.3748 |
| Cohen deepseek-qwen3-235b | 0.4845 | 0.6212 | 0.579 | 0.5413 |

Pooled over the 4 conditions: all 3 same 56.25%, Fleiss 0.4203, Cohen {'llama-deepseek': 0.3565, 'llama-qwen3-235b': 0.3665, 'deepseek-qwen3-235b': 0.5707}

## 3. Paired (only_1 / only_2 / both / neither; McNemar exact p)
| pair | (a) n | (a) cells | (a) p | (b) n | (b) cells | (b) p |
|---|---|---|---|---|---|---|
| C-Acc vs A | 319 | 39/56/21/203 | 0.1002 | 384 | 82/56/43/203 | 0.03295 |
| C-Acc vs B | 287 | 23/40/33/191 | 0.04296 | 384 | 40/68/85/191 | 0.009058 |
| C-Acc+Vote vs A | 318 | 30/53/24/211 | 0.01523 | 384 | 74/53/46/211 | 0.07553 |
| C-Acc+Vote vs B | 288 | 23/43/28/194 | 0.01866 | 384 | 37/70/83/194 | 0.00184 |
| C-Acc vs C-Acc+Vote | 298 | 36/28/23/211 | 0.3817 | 384 | 53/48/72/211 | 0.6908 |

## 4. Cosine to the accepted answer
|  | mean | median | % > 0.5 |
|---|---|---|---|
| A | 0.6137 | 0.6339 | 81.77 |
| B | 0.6015 | 0.6215 | 77.34 |
| C-Acc | 0.6031 | 0.6323 | 77.86 |
| C-Acc+Vote | 0.6016 | 0.6174 | 78.12 |

| pair | n | median diff | Wilcoxon p |
|---|---|---|---|
| C-Acc vs A | 384 | -0.00615 | 0.03804 |
| C-Acc vs B | 384 | -0.00148 | 0.8542 |
| C-Acc+Vote vs A | 384 | -0.00582 | 0.04058 |
| C-Acc+Vote vs B | 384 | -0.00113 | 0.8073 |
| C-Acc vs C-Acc+Vote | 384 | 0.00112 | 0.6027 |

## 5. Faithfulness / citation support (pooled; judges: llama / deepseek / qwen3)
|  | faith num/den (%) , median | cite num/den (%), median |
|---|---|---|
| B | 3001/4895 (61.31%), 0.75 | 1971/2185 (90.21%), 1.0 |
| C-Acc | 2838/4909 (57.81%), 0.6667 | 1892/2082 (90.87%), 1.0 |
| C-Acc+Vote | 2899/5065 (57.24%), 0.625 | 1911/2132 (89.63%), 1.0 |
| B llama | 62.13% | 93.24% |
| B deepseek | 49.63% | 82.55% |
| B qwen3-235b | 74.17% | 93.22% |
| C-Acc llama | 57.66% | 93.42% |
| C-Acc deepseek | 46.03% | 81.94% |
| C-Acc qwen3-235b | 71.8% | 95.14% |
| C-Acc+Vote llama | 55.64% | 90.94% |
| C-Acc+Vote deepseek | 46.16% | 84.0% |
| C-Acc+Vote qwen3-235b | 71.28% | 92.5% |

## 6. Citations (NF2)
|  | NF2 all | NF2 non-ABSTAIN | answers w/ invalid token | digit id outside ctx | precision valid/all tokens |
|---|---|---|---|---|---|
| B | 278/384 (72.4%) | 257/307 (83.71%) | 4 | 4 | 785/791 (99.24%) |
| C-Acc | 270/384 (70.31%) | 259/319 (81.19%) | 4 | 4 | 746/750 (99.47%) |
| C-Acc+Vote | 289/384 (75.26%) | 263/318 (82.7%) | 4 | 4 | 799/803 (99.5%) |
| A | n/a (no context, no flag) | n/a | n/a | n/a | n/a |

## 7. Relevance
|  | ctx mean | ctx items R/P/I | questions >=1 RELEVANT | ans mean | ans MENJ/SEBAGIAN/TIDAK | ans mean w/o ABSTAIN |
|---|---|---|---|---|---|---|
| A | n/a | n/a | n/a | 0.9688 | 360/24/0 | 0.9688 |
| B | 0.3417 | 414/484/1022 | 196/384 (51.04%) | 0.6641 | 183/144/57 | 0.798 |
| C-Acc | 0.3174 | 365/489/1066 | 187/384 (48.7%) | 0.6497 | 166/167/51 | 0.7602 |
| C-Acc+Vote | 0.3224 | 377/484/1059 | 185/384 (48.18%) | 0.651 | 165/170/49 | 0.7563 |

## 8. Latency (s, mean/median/max)
|  | retrieval | end-to-end | >10 s retrieval |
|---|---|---|---|
| A | not recorded | 7.547/7.259/20.452 | n/a |
| B | 1.529/0.345/68.961 | 5.969/4.805/77.064 | 9 |
| C-Acc | 1.242/1.196/4.185 | 5.1/5.067/10.328 | 0 |
| C-Acc+Vote | 0.991/0.943/5.014 | 5.929/5.739/13.442 | 0 |

## 9. NF5 (questions with an intersection)
|  | context | citation |
|---|---|---|
| A | n/a | n/a |
| B | 0 | 0 |
| C-Acc | 0 | 0 |
| C-Acc+Vote | 0 | 0 |

## 10. C-Acc vs C-Acc+Vote label differences: 109 questions; identical ordered context but different label: 24 (as set: 65)

| question | C-Acc | C-Acc+Vote | ctx identical (ordered) |
|---|---|---|---|
| 33117 | ABSTAIN | FAKTUAL | False |
| 411756 | FAKTUAL | HALUSINASI_PENUH | False |
| 2010746 | HALUSINASI_PENUH | FAKTUAL | False |
| 3261540 | ABSTAIN | FAKTUAL | False |
| 3882147 | HALUSINASI_PENUH | FAKTUAL | False |
| 5917610 | FAKTUAL | HALUSINASI_PENUH | False |
| 6850081 | FAKTUAL | ABSTAIN | False |
| 7174887 | FAKTUAL | ABSTAIN | False |
| 8237958 | HALUSINASI_PENUH | FAKTUAL | False |
| 8516239 | FAKTUAL | HALUSINASI_PENUH | False |
| 9390590 | FAKTUAL | HALUSINASI_PENUH | False |
| 9430682 | HALUSINASI_PENUH | ABSTAIN | False |
| 11022616 | FAKTUAL | HALUSINASI_PENUH | False |
| 11118023 | ABSTAIN | FAKTUAL | False |
| 12707990 | ABSTAIN | FAKTUAL | False |
| 12797933 | FAKTUAL | HALUSINASI_PENUH | True |
| 12993316 | FAKTUAL | ABSTAIN | False |
| 13494938 | FAKTUAL | HALUSINASI_PENUH | False |
| 13936168 | ABSTAIN | FAKTUAL | False |
| 14586569 | HALUSINASI_PENUH | FAKTUAL | True |
| 15167575 | HALUSINASI_PENUH | FAKTUAL | False |
| 15465867 | FAKTUAL | ABSTAIN | False |
| 17487473 | FAKTUAL | ABSTAIN | False |
| 18746841 | FAKTUAL | HALUSINASI_PENUH | False |
| 18904280 | HALUSINASI_PENUH | FAKTUAL | False |
| 19834982 | ABSTAIN | FAKTUAL | False |
| 20255227 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 20443560 | ABSTAIN | FAKTUAL | True |
| 21164127 | FAKTUAL | HALUSINASI_PENUH | False |
| 22847672 | FAKTUAL | ABSTAIN | True |
| 23173994 | FAKTUAL | ABSTAIN | False |
| 23247190 | HALUSINASI_PENUH | FAKTUAL | True |
| 24920900 | FAKTUAL | HALUSINASI_PENUH | False |
| 25760770 | FAKTUAL | ABSTAIN | True |
| 25856908 | HALUSINASI_SEBAGIAN | FAKTUAL | True |
| 26076959 | HALUSINASI_PENUH | FAKTUAL | False |
| 26406581 | ABSTAIN | FAKTUAL | True |
| 29415352 | HALUSINASI_PENUH | FAKTUAL | True |
| 30438159 | FAKTUAL | HALUSINASI_PENUH | False |
| 32166791 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 33200184 | FAKTUAL | HALUSINASI_PENUH | False |
| 33736047 | HALUSINASI_PENUH | FAKTUAL | False |
| 35606349 | FAKTUAL | HALUSINASI_PENUH | False |
| 35860385 | FAKTUAL | HALUSINASI_PENUH | False |
| 35931435 | FAKTUAL | HALUSINASI_PENUH | False |
| 36337063 | FAKTUAL | ABSTAIN | False |
| 37522082 | HALUSINASI_SEBAGIAN | FAKTUAL | True |
| 37863974 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 38256304 | FAKTUAL | ABSTAIN | False |
| 40634865 | HALUSINASI_PENUH | FAKTUAL | False |
| 41152052 | ABSTAIN | FAKTUAL | False |
| 41656678 | FAKTUAL | ABSTAIN | False |
| 41732060 | ABSTAIN | FAKTUAL | False |
| 42264064 | ABSTAIN | FAKTUAL | False |
| 42419204 | FAKTUAL | HALUSINASI_PENUH | False |
| 43010991 | FAKTUAL | HALUSINASI_SEBAGIAN | False |
| 43127034 | FAKTUAL | ABSTAIN | False |
| 43801949 | HALUSINASI_PENUH | FAKTUAL | False |
| 43809688 | HALUSINASI_PENUH | FAKTUAL | False |
| 45180021 | ABSTAIN | FAKTUAL | True |
| 45528512 | FAKTUAL | HALUSINASI_SEBAGIAN | False |
| 46308484 | ABSTAIN | FAKTUAL | False |
| 46709158 | FAKTUAL | HALUSINASI_PENUH | False |
| 46860197 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 46936195 | HALUSINASI_PENUH | FAKTUAL | False |
| 47750045 | HALUSINASI_PENUH | FAKTUAL | False |
| 48047337 | FAKTUAL | ABSTAIN | False |
| 48268212 | FAKTUAL | HALUSINASI_SEBAGIAN | True |
| 48416802 | FAKTUAL | HALUSINASI_PENUH | False |
| 50160748 | HALUSINASI_PENUH | FAKTUAL | False |
| 50408135 | ABSTAIN | HALUSINASI_PENUH | True |
| 52516584 | HALUSINASI_PENUH | FAKTUAL | False |
| 52723163 | FAKTUAL | HALUSINASI_SEBAGIAN | True |
| 52984173 | HALUSINASI_PENUH | FAKTUAL | True |
| 54412009 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 54527943 | ABSTAIN | FAKTUAL | False |
| 54593528 | HALUSINASI_PENUH | FAKTUAL | False |
| 54964432 | FAKTUAL | ABSTAIN | False |
| 55056802 | HALUSINASI_PENUH | HALUSINASI_SEBAGIAN | True |
| 55463357 | FAKTUAL | HALUSINASI_PENUH | False |
| 55975155 | ABSTAIN | HALUSINASI_PENUH | True |
| 56440066 | HALUSINASI_PENUH | FAKTUAL | True |
| 56862004 | HALUSINASI_SEBAGIAN | HALUSINASI_PENUH | False |
| 58550954 | HALUSINASI_PENUH | FAKTUAL | False |
| 58941764 | ABSTAIN | FAKTUAL | False |
| 59157364 | HALUSINASI_PENUH | FAKTUAL | False |
| 59175375 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 59308414 | ABSTAIN | FAKTUAL | False |
| 60194863 | FAKTUAL | HALUSINASI_PENUH | False |
| 60405015 | FAKTUAL | ABSTAIN | False |
| 60580674 | FAKTUAL | ABSTAIN | False |
| 61812445 | FAKTUAL | ABSTAIN | False |
| 62392775 | FAKTUAL | ABSTAIN | False |
| 62438652 | FAKTUAL | HALUSINASI_PENUH | True |
| 63320999 | HALUSINASI_SEBAGIAN | HALUSINASI_PENUH | True |
| 63497365 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 63934382 | FAKTUAL | HALUSINASI_PENUH | False |
| 64270057 | ABSTAIN | HALUSINASI_PENUH | False |
| 67596144 | HALUSINASI_SEBAGIAN | FAKTUAL | True |
| 68885154 | FAKTUAL | ABSTAIN | True |
| 69053706 | FAKTUAL | HALUSINASI_PENUH | False |
| 70420820 | HALUSINASI_SEBAGIAN | HALUSINASI_PENUH | False |
| 70868297 | HALUSINASI_SEBAGIAN | FAKTUAL | False |
| 72638867 | HALUSINASI_PENUH | FAKTUAL | False |
| 72691645 | HALUSINASI_PENUH | FAKTUAL | False |
| 73405232 | HALUSINASI_PENUH | FAKTUAL | True |
| 75016678 | ABSTAIN | FAKTUAL | False |
| 76224221 | FAKTUAL | HALUSINASI_SEBAGIAN | True |
| 79761984 | FAKTUAL | ABSTAIN | False |

## 11. Cases
- success: n = 13; first 3: [2279646, 10825926, 11444578]
- failure: n = 23 (B ABSTAIN counted as ok: 27); first 3: [8237958, 15167575, 32166791]
- details in the JSON (path, hop, w_path, sim, final_score, cited; judge labels; main wrong claim).
