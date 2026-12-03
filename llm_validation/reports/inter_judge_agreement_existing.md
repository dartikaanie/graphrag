# Method 2 - Inter-judge agreement (existing 5-cell, 3-run data)

Zero API calls. Denominators: binary rows use items non-ABSTAIN for all raters concerned (pairwise: both judges); alpha uses items with >= 2 non-ABSTAIN judges; AC1/Fleiss use complete cases. Statistics are the repo's original functions. Severity metrics (ordinal alpha, AC2 linear weights) are **new definitions**, reported separately. Agreement is not evidence of factual correctness.

## Binary pairwise (percent agreement, Cohen kappa). Primary = common subset (non-ABSTAIN for all 3 judges, as original T2); secondary = pairwise subset. n = evaluated items; excluded counts in CSV (n_excluded)
| cell | run | scope | n | pct_agree | kappa |
|---|---|---|---|---|---|
| A | 1 | llama-deepseek | 384 | 0.672 | 0.133 |
| A | 1 | llama-qwen3-235b | 384 | 0.651 | 0.100 |
| A | 1 | deepseek-qwen3-235b | 384 | 0.760 | 0.485 |
| A | 2 | llama-deepseek | 384 | 0.688 | 0.113 |
| A | 2 | llama-qwen3-235b | 384 | 0.638 | 0.097 |
| A | 2 | deepseek-qwen3-235b | 384 | 0.784 | 0.533 |
| A | 3 | llama-deepseek | 384 | 0.654 | 0.104 |
| A | 3 | llama-qwen3-235b | 384 | 0.677 | 0.150 |
| A | 3 | deepseek-qwen3-235b | 384 | 0.763 | 0.489 |
| B-Vec | 1 | llama-deepseek | 296 | 0.649 | 0.113 |
| B-Vec | 1 | llama-qwen3-235b | 296 | 0.676 | 0.127 |
| B-Vec | 1 | deepseek-qwen3-235b | 296 | 0.730 | 0.422 |
| B-Vec | 2 | llama-deepseek | 297 | 0.670 | 0.104 |
| B-Vec | 2 | llama-qwen3-235b | 297 | 0.670 | 0.104 |
| B-Vec | 2 | deepseek-qwen3-235b | 297 | 0.751 | 0.457 |
| B-Vec | 3 | llama-deepseek | 297 | 0.684 | 0.126 |
| B-Vec | 3 | llama-qwen3-235b | 297 | 0.673 | 0.106 |
| B-Vec | 3 | deepseek-qwen3-235b | 297 | 0.747 | 0.446 |
| B-Acc | 1 | llama-deepseek | 304 | 0.691 | 0.028 |
| B-Acc | 1 | llama-qwen3-235b | 304 | 0.694 | 0.115 |
| B-Acc | 1 | deepseek-qwen3-235b | 304 | 0.740 | 0.401 |
| B-Acc | 2 | llama-deepseek | 305 | 0.662 | 0.025 |
| B-Acc | 2 | llama-qwen3-235b | 305 | 0.682 | 0.065 |
| B-Acc | 2 | deepseek-qwen3-235b | 305 | 0.751 | 0.440 |
| B-Acc | 3 | llama-deepseek | 306 | 0.650 | 0.044 |
| B-Acc | 3 | llama-qwen3-235b | 306 | 0.709 | 0.082 |
| B-Acc | 3 | deepseek-qwen3-235b | 306 | 0.771 | 0.484 |
| C-Acc | 1 | llama-deepseek | 296 | 0.672 | 0.009 |
| C-Acc | 1 | llama-qwen3-235b | 296 | 0.693 | 0.033 |
| C-Acc | 1 | deepseek-qwen3-235b | 296 | 0.750 | 0.420 |
| C-Acc | 2 | llama-deepseek | 292 | 0.682 | 0.032 |
| C-Acc | 2 | llama-qwen3-235b | 292 | 0.634 | 0.035 |
| C-Acc | 2 | deepseek-qwen3-235b | 292 | 0.767 | 0.485 |
| C-Acc | 3 | llama-deepseek | 297 | 0.680 | 0.004 |
| C-Acc | 3 | llama-qwen3-235b | 297 | 0.690 | 0.098 |
| C-Acc | 3 | deepseek-qwen3-235b | 297 | 0.734 | 0.391 |
| C-Acc+Vote | 1 | llama-deepseek | 301 | 0.721 | 0.097 |
| C-Acc+Vote | 1 | llama-qwen3-235b | 301 | 0.691 | 0.098 |
| C-Acc+Vote | 1 | deepseek-qwen3-235b | 301 | 0.718 | 0.342 |
| C-Acc+Vote | 2 | llama-deepseek | 297 | 0.663 | 0.077 |
| C-Acc+Vote | 2 | llama-qwen3-235b | 297 | 0.673 | 0.046 |
| C-Acc+Vote | 2 | deepseek-qwen3-235b | 297 | 0.747 | 0.442 |
| C-Acc+Vote | 3 | llama-deepseek | 299 | 0.672 | 0.057 |
| C-Acc+Vote | 3 | llama-qwen3-235b | 299 | 0.679 | 0.041 |
| C-Acc+Vote | 3 | deepseek-qwen3-235b | 299 | 0.773 | 0.489 |

### Secondary: pairwise subset

| cell | run | scope | n | pct_agree | kappa |
|---|---|---|---|---|---|
| A | 1 | llama-deepseek | 384 | 0.672 | 0.133 |
| A | 1 | llama-qwen3-235b | 384 | 0.651 | 0.100 |
| A | 1 | deepseek-qwen3-235b | 384 | 0.760 | 0.485 |
| A | 2 | llama-deepseek | 384 | 0.688 | 0.113 |
| A | 2 | llama-qwen3-235b | 384 | 0.638 | 0.097 |
| A | 2 | deepseek-qwen3-235b | 384 | 0.784 | 0.533 |
| A | 3 | llama-deepseek | 384 | 0.654 | 0.104 |
| A | 3 | llama-qwen3-235b | 384 | 0.677 | 0.150 |
| A | 3 | deepseek-qwen3-235b | 384 | 0.763 | 0.489 |
| B-Vec | 1 | llama-deepseek | 298 | 0.648 | 0.112 |
| B-Vec | 1 | llama-qwen3-235b | 305 | 0.682 | 0.146 |
| B-Vec | 1 | deepseek-qwen3-235b | 296 | 0.730 | 0.422 |
| B-Vec | 2 | llama-deepseek | 303 | 0.670 | 0.112 |
| B-Vec | 2 | llama-qwen3-235b | 302 | 0.675 | 0.115 |
| B-Vec | 2 | deepseek-qwen3-235b | 297 | 0.751 | 0.457 |
| B-Vec | 3 | llama-deepseek | 298 | 0.685 | 0.127 |
| B-Vec | 3 | llama-qwen3-235b | 308 | 0.672 | 0.102 |
| B-Vec | 3 | deepseek-qwen3-235b | 297 | 0.747 | 0.446 |
| B-Acc | 1 | llama-deepseek | 307 | 0.694 | 0.029 |
| B-Acc | 1 | llama-qwen3-235b | 317 | 0.697 | 0.112 |
| B-Acc | 1 | deepseek-qwen3-235b | 304 | 0.740 | 0.401 |
| B-Acc | 2 | llama-deepseek | 310 | 0.668 | 0.025 |
| B-Acc | 2 | llama-qwen3-235b | 311 | 0.685 | 0.064 |
| B-Acc | 2 | deepseek-qwen3-235b | 305 | 0.751 | 0.440 |
| B-Acc | 3 | llama-deepseek | 308 | 0.653 | 0.044 |
| B-Acc | 3 | llama-qwen3-235b | 320 | 0.716 | 0.094 |
| B-Acc | 3 | deepseek-qwen3-235b | 306 | 0.771 | 0.484 |
| C-Acc | 1 | llama-deepseek | 302 | 0.679 | 0.023 |
| C-Acc | 1 | llama-qwen3-235b | 312 | 0.692 | 0.031 |
| C-Acc | 1 | deepseek-qwen3-235b | 297 | 0.751 | 0.421 |
| C-Acc | 2 | llama-deepseek | 306 | 0.686 | 0.044 |
| C-Acc | 2 | llama-qwen3-235b | 300 | 0.637 | 0.029 |
| C-Acc | 2 | deepseek-qwen3-235b | 292 | 0.767 | 0.485 |
| C-Acc | 3 | llama-deepseek | 302 | 0.679 | 0.004 |
| C-Acc | 3 | llama-qwen3-235b | 308 | 0.698 | 0.098 |
| C-Acc | 3 | deepseek-qwen3-235b | 298 | 0.735 | 0.392 |
| C-Acc+Vote | 1 | llama-deepseek | 303 | 0.719 | 0.095 |
| C-Acc+Vote | 1 | llama-qwen3-235b | 316 | 0.690 | 0.093 |
| C-Acc+Vote | 1 | deepseek-qwen3-235b | 301 | 0.718 | 0.342 |
| C-Acc+Vote | 2 | llama-deepseek | 300 | 0.667 | 0.077 |
| C-Acc+Vote | 2 | llama-qwen3-235b | 306 | 0.676 | 0.045 |
| C-Acc+Vote | 2 | deepseek-qwen3-235b | 297 | 0.747 | 0.442 |
| C-Acc+Vote | 3 | llama-deepseek | 303 | 0.677 | 0.057 |
| C-Acc+Vote | 3 | llama-qwen3-235b | 312 | 0.686 | 0.041 |
| C-Acc+Vote | 3 | deepseek-qwen3-235b | 299 | 0.773 | 0.489 |

## Binary, 3 judges
| cell | run | scope | n | pct_agree |
|---|---|---|---|---|
| A | 1 | 3 judges | 384 | 0.542 |
| A | 2 | 3 judges | 384 | 0.555 |
| A | 3 | 3 judges | 384 | 0.547 |
| B-Vec | 1 | 3 judges | 296 | 0.527 |
| B-Vec | 2 | 3 judges | 297 | 0.545 |
| B-Vec | 3 | 3 judges | 297 | 0.552 |
| B-Acc | 1 | 3 judges | 304 | 0.562 |
| B-Acc | 2 | 3 judges | 305 | 0.548 |
| B-Acc | 3 | 3 judges | 306 | 0.565 |
| C-Acc | 1 | 3 judges | 296 | 0.557 |
| C-Acc | 2 | 3 judges | 292 | 0.541 |
| C-Acc | 3 | 3 judges | 297 | 0.552 |
| C-Acc+Vote | 1 | 3 judges | 301 | 0.565 |
| C-Acc+Vote | 2 | 3 judges | 297 | 0.542 |
| C-Acc+Vote | 3 | 3 judges | 299 | 0.562 |

| cell | run | scope | n | alpha | ac1 | fleiss |
|---|---|---|---|---|---|---|
| A | 1 | 3 judges | 384 | 0.216 | 0.500 | 0.215 |
| A | 2 | 3 judges | 384 | 0.228 | 0.518 | 0.228 |
| A | 3 | 3 judges | 384 | 0.226 | 0.505 | 0.226 |
| B-Vec | 1 | 3 judges | 296 | 0.197 | 0.485 | 0.188 |
| B-Vec | 2 | 3 judges | 297 | 0.205 | 0.514 | 0.195 |
| B-Vec | 3 | 3 judges | 297 | 0.193 | 0.524 | 0.200 |
| B-Acc | 1 | 3 judges | 304 | 0.162 | 0.552 | 0.163 |
| B-Acc | 2 | 3 judges | 305 | 0.156 | 0.532 | 0.153 |
| B-Acc | 3 | 3 judges | 306 | 0.192 | 0.551 | 0.184 |
| C-Acc | 1 | 3 judges | 296 | 0.139 | 0.552 | 0.136 |
| C-Acc | 2 | 3 judges | 292 | 0.165 | 0.518 | 0.163 |
| C-Acc | 3 | 3 judges | 297 | 0.143 | 0.542 | 0.143 |
| C-Acc+Vote | 1 | 3 judges | 301 | 0.145 | 0.558 | 0.156 |
| C-Acc+Vote | 2 | 3 judges | 297 | 0.162 | 0.520 | 0.161 |
| C-Acc+Vote | 3 | 3 judges | 299 | 0.178 | 0.548 | 0.174 |

## Severity (NEW: ordinal alpha, Gwet AC2), complete cases
| cell | run | scope | n | alpha_ordinal | ac2 |
|---|---|---|---|---|---|
| A | 1 | 3 judges | 384 | 0.234 | 0.571 |
| A | 2 | 3 judges | 384 | 0.236 | 0.576 |
| A | 3 | 3 judges | 384 | 0.241 | 0.573 |
| B-Vec | 1 | 3 judges | 296 | 0.209 | 0.553 |
| B-Vec | 2 | 3 judges | 297 | 0.206 | 0.566 |
| B-Vec | 3 | 3 judges | 297 | 0.198 | 0.577 |
| B-Acc | 1 | 3 judges | 304 | 0.171 | 0.613 |
| B-Acc | 2 | 3 judges | 305 | 0.158 | 0.580 |
| B-Acc | 3 | 3 judges | 306 | 0.194 | 0.602 |
| C-Acc | 1 | 3 judges | 296 | 0.145 | 0.611 |
| C-Acc | 2 | 3 judges | 292 | 0.168 | 0.570 |
| C-Acc | 3 | 3 judges | 297 | 0.142 | 0.590 |
| C-Acc+Vote | 1 | 3 judges | 301 | 0.153 | 0.610 |
| C-Acc+Vote | 2 | 3 judges | 297 | 0.168 | 0.582 |
| C-Acc+Vote | 3 | 3 judges | 299 | 0.188 | 0.609 |

## ABSTAIN decisions
| cell | run | scope | n | pct_agree | alpha | ac1 | fleiss |
|---|---|---|---|---|---|---|---|
| A | 1 | 3 judges | 384 | 1.000 | n/a | 1.000 | n/a |
| A | 2 | 3 judges | 384 | 1.000 | n/a | 1.000 | n/a |
| A | 3 | 3 judges | 384 | 1.000 | n/a | 1.000 | n/a |
| B-Vec | 1 | 3 judges | 384 | 0.940 | 0.875 | 0.941 | 0.875 |
| B-Vec | 2 | 3 judges | 384 | 0.940 | 0.874 | 0.942 | 0.874 |
| B-Vec | 3 | 3 judges | 384 | 0.940 | 0.874 | 0.942 | 0.873 |
| B-Acc | 1 | 3 judges | 384 | 0.930 | 0.835 | 0.935 | 0.835 |
| B-Acc | 2 | 3 judges | 384 | 0.932 | 0.843 | 0.937 | 0.843 |
| B-Acc | 3 | 3 judges | 384 | 0.932 | 0.838 | 0.938 | 0.838 |
| C-Acc | 1 | 3 judges | 384 | 0.911 | 0.800 | 0.916 | 0.800 |
| C-Acc | 2 | 3 judges | 384 | 0.904 | 0.790 | 0.907 | 0.790 |
| C-Acc | 3 | 3 judges | 384 | 0.917 | 0.815 | 0.921 | 0.815 |
| C-Acc+Vote | 1 | 3 judges | 384 | 0.904 | 0.772 | 0.911 | 0.772 |
| C-Acc+Vote | 2 | 3 judges | 384 | 0.896 | 0.766 | 0.901 | 0.766 |
| C-Acc+Vote | 3 | 3 judges | 384 | 0.898 | 0.763 | 0.905 | 0.763 |

## Label distribution per judge and panel
| cell | run | unit | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | rate |
|---|---|---|---|---|---|---|---|
| A | 1 | llama | 361 | 4 | 19 | 0 | 0.060 |
| A | 1 | deepseek | 245 | 10 | 129 | 0 | 0.362 |
| A | 1 | qwen3-235b | 241 | 27 | 116 | 0 | 0.372 |
| A | 1 | panel | 285 | 12 | 87 | 0 | 0.258 |
| A | 2 | llama | 362 | 4 | 18 | 0 | 0.057 |
| A | 2 | deepseek | 256 | 12 | 116 | 0 | 0.333 |
| A | 2 | qwen3-235b | 235 | 15 | 134 | 0 | 0.388 |
| A | 2 | panel | 280 | 10 | 94 | 0 | 0.271 |
| A | 3 | llama | 359 | 1 | 24 | 0 | 0.065 |
| A | 3 | deepseek | 242 | 17 | 125 | 0 | 0.370 |
| A | 3 | qwen3-235b | 245 | 18 | 121 | 0 | 0.362 |
| A | 3 | panel | 282 | 14 | 88 | 0 | 0.266 |
| B-Vec | 1 | llama | 302 | 3 | 14 | 65 | 0.053 |
| B-Vec | 1 | deepseek | 183 | 10 | 105 | 86 | 0.386 |
| B-Vec | 1 | qwen3-235b | 196 | 16 | 93 | 79 | 0.357 |
| B-Vec | 1 | panel | 231 | 6 | 70 | 77 | 0.248 |
| B-Vec | 2 | llama | 304 | 2 | 14 | 64 | 0.050 |
| B-Vec | 2 | deepseek | 194 | 12 | 97 | 81 | 0.360 |
| B-Vec | 2 | qwen3-235b | 195 | 8 | 99 | 82 | 0.354 |
| B-Vec | 2 | panel | 235 | 10 | 63 | 76 | 0.237 |
| B-Vec | 3 | llama | 307 | 4 | 8 | 65 | 0.038 |
| B-Vec | 3 | deepseek | 194 | 10 | 94 | 86 | 0.349 |
| B-Vec | 3 | qwen3-235b | 200 | 11 | 98 | 75 | 0.353 |
| B-Vec | 3 | panel | 239 | 9 | 61 | 75 | 0.227 |
| B-Acc | 1 | llama | 319 | 1 | 11 | 53 | 0.036 |
| B-Acc | 1 | deepseek | 215 | 14 | 78 | 77 | 0.300 |
| B-Acc | 1 | qwen3-235b | 213 | 21 | 83 | 67 | 0.328 |
| B-Acc | 1 | panel | 258 | 13 | 49 | 64 | 0.194 |
| B-Acc | 2 | llama | 322 | 1 | 8 | 53 | 0.027 |
| B-Acc | 2 | deepseek | 207 | 11 | 92 | 74 | 0.332 |
| B-Acc | 2 | qwen3-235b | 209 | 5 | 97 | 73 | 0.328 |
| B-Acc | 2 | panel | 250 | 7 | 59 | 68 | 0.209 |
| B-Acc | 3 | llama | 321 | 0 | 11 | 52 | 0.033 |
| B-Acc | 3 | deepseek | 199 | 12 | 97 | 76 | 0.354 |
| B-Acc | 3 | qwen3-235b | 224 | 13 | 83 | 64 | 0.300 |
| B-Acc | 3 | panel | 252 | 13 | 57 | 62 | 0.217 |
| C-Acc | 1 | llama | 319 | 2 | 8 | 55 | 0.030 |
| C-Acc | 1 | deepseek | 207 | 11 | 85 | 81 | 0.317 |
| C-Acc | 1 | qwen3-235b | 217 | 21 | 75 | 71 | 0.307 |
| C-Acc | 1 | panel | 259 | 15 | 45 | 65 | 0.188 |
| C-Acc | 2 | llama | 314 | 0 | 14 | 56 | 0.043 |
| C-Acc | 2 | deepseek | 211 | 13 | 83 | 77 | 0.313 |
| C-Acc | 2 | qwen3-235b | 191 | 7 | 102 | 84 | 0.363 |
| C-Acc | 2 | panel | 244 | 11 | 59 | 70 | 0.223 |
| C-Acc | 3 | llama | 318 | 1 | 8 | 57 | 0.028 |
| C-Acc | 3 | deepseek | 209 | 14 | 80 | 81 | 0.310 |
| C-Acc | 3 | qwen3-235b | 210 | 8 | 92 | 74 | 0.323 |
| C-Acc | 3 | panel | 251 | 13 | 50 | 70 | 0.201 |
| C-Acc+Vote | 1 | llama | 324 | 1 | 11 | 48 | 0.036 |
| C-Acc+Vote | 1 | deepseek | 214 | 7 | 82 | 81 | 0.294 |
| C-Acc+Vote | 1 | qwen3-235b | 214 | 13 | 91 | 66 | 0.327 |
| C-Acc+Vote | 1 | panel | 264 | 7 | 47 | 66 | 0.170 |
| C-Acc+Vote | 2 | llama | 327 | 1 | 8 | 48 | 0.027 |
| C-Acc+Vote | 2 | deepseek | 194 | 13 | 93 | 84 | 0.353 |
| C-Acc+Vote | 2 | qwen3-235b | 206 | 11 | 90 | 77 | 0.329 |
| C-Acc+Vote | 2 | panel | 242 | 9 | 58 | 75 | 0.217 |
| C-Acc+Vote | 3 | llama | 332 | 0 | 6 | 46 | 0.018 |
| C-Acc+Vote | 3 | deepseek | 201 | 12 | 90 | 81 | 0.337 |
| C-Acc+Vote | 3 | qwen3-235b | 212 | 15 | 85 | 72 | 0.321 |
| C-Acc+Vote | 3 | panel | 249 | 9 | 58 | 68 | 0.212 |
