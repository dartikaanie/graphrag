# Method 3 - Test-retest consistency (existing 3-run data, PRIMARY)

Zero API calls. Runs 1-3 judge the same frozen answers with the same prompt, model, temperature, max_tokens, response format and extra_body: verified on every (item, judge) pair of every cell (counts below). Binary view = hallucinated vs not; comparisons use items non-ABSTAIN in both runs (n_matched). ABSTAIN status changes are counted separately from label flips. Alpha/AC1/Fleiss are the repo's original functions. Identical outputs would be observed repeatability under this configuration only; flips here show the endpoint is not fully deterministic at temperature 0.

## Input parity across runs
| cell | (item,judge) pairs compared | with any difference |
|---|---|---|
| A | 1152 | 0 |
| B-Vec | 1152 | 0 |
| B-Acc | 1152 | 0 |
| C-Acc | 1152 | 0 |
| C-Acc+Vote | 1152 | 0 |

## Pairwise run comparisons
| unit | cell | pair | n_matched | % agree | kappa | flips | flip rate | ABSTAIN changes | severity changes |
|---|---|---|---|---|---|---|---|---|---|
| llama | A | run1-run2 | 384 | 0.971 | 0.740 | 11 | 0.029 | 0 | 0 |
| llama | A | run1-run3 | 384 | 0.958 | 0.644 | 16 | 0.042 | 0 | 0 |
| llama | A | run2-run3 | 384 | 0.956 | 0.615 | 17 | 0.044 | 0 | 0 |
| llama | B-Vec | run1-run2 | 319 | 0.978 | 0.776 | 7 | 0.022 | 1 | 1 |
| llama | B-Vec | run1-run3 | 318 | 0.972 | 0.675 | 9 | 0.028 | 2 | 1 |
| llama | B-Vec | run2-run3 | 318 | 0.962 | 0.552 | 12 | 0.038 | 3 | 1 |
| llama | B-Acc | run1-run2 | 330 | 0.976 | 0.588 | 8 | 0.024 | 2 | 0 |
| llama | B-Acc | run1-run3 | 331 | 0.967 | 0.505 | 11 | 0.033 | 1 | 1 |
| llama | B-Acc | run2-run3 | 331 | 0.982 | 0.691 | 6 | 0.018 | 1 | 1 |
| llama | C-Acc | run1-run2 | 328 | 0.976 | 0.654 | 8 | 0.024 | 1 | 0 |
| llama | C-Acc | run1-run3 | 327 | 0.979 | 0.621 | 7 | 0.021 | 2 | 0 |
| llama | C-Acc | run2-run3 | 327 | 0.966 | 0.505 | 11 | 0.034 | 1 | 0 |
| llama | C-Acc+Vote | run1-run2 | 334 | 0.967 | 0.460 | 11 | 0.033 | 4 | 0 |
| llama | C-Acc+Vote | run1-run3 | 334 | 0.970 | 0.431 | 10 | 0.030 | 6 | 0 |
| llama | C-Acc+Vote | run2-run3 | 335 | 0.973 | 0.387 | 9 | 0.027 | 4 | 0 |
| deepseek | A | run1-run2 | 384 | 0.893 | 0.765 | 41 | 0.107 | 0 | 4 |
| deepseek | A | run1-run3 | 384 | 0.862 | 0.703 | 53 | 0.138 | 0 | 4 |
| deepseek | A | run2-run3 | 384 | 0.875 | 0.726 | 48 | 0.125 | 0 | 8 |
| deepseek | B-Vec | run1-run2 | 297 | 0.835 | 0.647 | 49 | 0.165 | 7 | 10 |
| deepseek | B-Vec | run1-run3 | 295 | 0.868 | 0.715 | 39 | 0.132 | 6 | 6 |
| deepseek | B-Vec | run2-run3 | 298 | 0.832 | 0.634 | 50 | 0.168 | 5 | 8 |
| deepseek | B-Acc | run1-run2 | 304 | 0.855 | 0.667 | 44 | 0.145 | 9 | 7 |
| deepseek | B-Acc | run1-run3 | 304 | 0.868 | 0.703 | 40 | 0.132 | 7 | 8 |
| deepseek | B-Acc | run2-run3 | 305 | 0.875 | 0.725 | 38 | 0.125 | 8 | 8 |
| deepseek | C-Acc | run1-run2 | 301 | 0.897 | 0.762 | 31 | 0.103 | 8 | 4 |
| deepseek | C-Acc | run1-run3 | 300 | 0.890 | 0.745 | 33 | 0.110 | 6 | 6 |
| deepseek | C-Acc | run2-run3 | 302 | 0.881 | 0.724 | 36 | 0.119 | 6 | 7 |
| deepseek | C-Acc+Vote | run1-run2 | 299 | 0.866 | 0.696 | 40 | 0.134 | 5 | 6 |
| deepseek | C-Acc+Vote | run1-run3 | 300 | 0.893 | 0.754 | 32 | 0.107 | 6 | 8 |
| deepseek | C-Acc+Vote | run2-run3 | 299 | 0.913 | 0.808 | 26 | 0.087 | 5 | 9 |
| qwen3-235b | A | run1-run2 | 384 | 0.833 | 0.646 | 64 | 0.167 | 0 | 10 |
| qwen3-235b | A | run1-run3 | 384 | 0.849 | 0.675 | 58 | 0.151 | 0 | 12 |
| qwen3-235b | A | run2-run3 | 384 | 0.833 | 0.645 | 64 | 0.167 | 0 | 12 |
| qwen3-235b | B-Vec | run1-run2 | 301 | 0.837 | 0.644 | 49 | 0.163 | 5 | 7 |
| qwen3-235b | B-Vec | run1-run3 | 304 | 0.839 | 0.647 | 49 | 0.161 | 6 | 6 |
| qwen3-235b | B-Vec | run2-run3 | 302 | 0.848 | 0.666 | 46 | 0.152 | 7 | 9 |
| qwen3-235b | B-Acc | run1-run2 | 309 | 0.812 | 0.578 | 58 | 0.188 | 10 | 8 |
| qwen3-235b | B-Acc | run1-run3 | 314 | 0.847 | 0.646 | 48 | 0.153 | 9 | 12 |
| qwen3-235b | B-Acc | run2-run3 | 311 | 0.836 | 0.619 | 51 | 0.164 | 9 | 8 |
| qwen3-235b | C-Acc | run1-run2 | 298 | 0.775 | 0.501 | 67 | 0.225 | 17 | 15 |
| qwen3-235b | C-Acc | run1-run3 | 306 | 0.814 | 0.571 | 57 | 0.186 | 11 | 13 |
| qwen3-235b | C-Acc | run2-run3 | 300 | 0.830 | 0.624 | 51 | 0.170 | 10 | 3 |
| qwen3-235b | C-Acc+Vote | run1-run2 | 306 | 0.810 | 0.571 | 58 | 0.190 | 13 | 7 |
| qwen3-235b | C-Acc+Vote | run1-run3 | 310 | 0.787 | 0.513 | 66 | 0.213 | 10 | 8 |
| qwen3-235b | C-Acc+Vote | run2-run3 | 306 | 0.827 | 0.605 | 53 | 0.173 | 7 | 6 |
| panel | A | run1-run2 | 384 | 0.898 | 0.739 | 39 | 0.102 | 0 | 6 |
| panel | A | run1-run3 | 384 | 0.898 | 0.737 | 39 | 0.102 | 0 | 10 |
| panel | A | run2-run3 | 384 | 0.885 | 0.708 | 44 | 0.115 | 0 | 12 |
| panel | B-Vec | run1-run2 | 306 | 0.866 | 0.636 | 41 | 0.134 | 3 | 4 |
| panel | B-Vec | run1-run3 | 306 | 0.882 | 0.676 | 36 | 0.118 | 4 | 2 |
| panel | B-Vec | run2-run3 | 307 | 0.879 | 0.663 | 37 | 0.121 | 3 | 4 |
| panel | B-Acc | run1-run2 | 316 | 0.886 | 0.647 | 36 | 0.114 | 4 | 5 |
| panel | B-Acc | run1-run3 | 319 | 0.897 | 0.683 | 33 | 0.103 | 4 | 8 |
| panel | B-Acc | run2-run3 | 316 | 0.902 | 0.708 | 31 | 0.098 | 6 | 5 |
| panel | C-Acc | run1-run2 | 313 | 0.891 | 0.670 | 34 | 0.109 | 7 | 8 |
| panel | C-Acc | run1-run3 | 314 | 0.850 | 0.525 | 47 | 0.150 | 5 | 5 |
| panel | C-Acc | run2-run3 | 312 | 0.875 | 0.628 | 39 | 0.125 | 4 | 7 |
| panel | C-Acc+Vote | run1-run2 | 309 | 0.900 | 0.682 | 31 | 0.100 | 9 | 4 |
| panel | C-Acc+Vote | run1-run3 | 314 | 0.901 | 0.684 | 31 | 0.099 | 6 | 1 |
| panel | C-Acc+Vote | run2-run3 | 308 | 0.922 | 0.771 | 24 | 0.078 | 9 | 4 |

## All three runs
| unit | cell | n complete | % all agree | alpha | AC1 | Fleiss | rate mean | sd | min | max | ABSTAIN same all runs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| llama | A | 384 | 0.943 | 0.666 | 0.957 | 0.665 | 0.061 | 0.004 | 0.057 | 0.065 | 1.000 |
| llama | B-Vec | 318 | 0.956 | 0.674 | 0.968 | 0.673 | 0.047 | 0.008 | 0.038 | 0.053 | 0.992 |
| llama | B-Acc | 330 | 0.964 | 0.581 | 0.974 | 0.600 | 0.032 | 0.005 | 0.027 | 0.036 | 0.995 |
| llama | C-Acc | 327 | 0.960 | 0.593 | 0.972 | 0.592 | 0.034 | 0.008 | 0.028 | 0.043 | 0.995 |
| llama | C-Acc+Vote | 333 | 0.955 | 0.430 | 0.968 | 0.429 | 0.027 | 0.009 | 0.018 | 0.036 | 0.982 |
| deepseek | A | 384 | 0.815 | 0.731 | 0.773 | 0.731 | 0.355 | 0.019 | 0.333 | 0.370 | 1.000 |
| deepseek | B-Vec | 295 | 0.769 | 0.663 | 0.714 | 0.668 | 0.365 | 0.019 | 0.349 | 0.386 | 0.977 |
| deepseek | B-Acc | 301 | 0.797 | 0.701 | 0.756 | 0.697 | 0.329 | 0.027 | 0.300 | 0.354 | 0.969 |
| deepseek | C-Acc | 299 | 0.833 | 0.745 | 0.803 | 0.742 | 0.313 | 0.003 | 0.310 | 0.317 | 0.974 |
| deepseek | C-Acc+Vote | 298 | 0.836 | 0.754 | 0.803 | 0.752 | 0.328 | 0.031 | 0.294 | 0.353 | 0.979 |
| qwen3-235b | A | 384 | 0.758 | 0.656 | 0.696 | 0.655 | 0.374 | 0.013 | 0.362 | 0.388 | 1.000 |
| qwen3-235b | B-Vec | 301 | 0.761 | 0.655 | 0.707 | 0.651 | 0.355 | 0.002 | 0.353 | 0.357 | 0.977 |
| qwen3-235b | B-Acc | 309 | 0.748 | 0.614 | 0.701 | 0.615 | 0.319 | 0.016 | 0.300 | 0.328 | 0.964 |
| qwen3-235b | C-Acc | 298 | 0.708 | 0.567 | 0.648 | 0.564 | 0.331 | 0.029 | 0.307 | 0.363 | 0.951 |
| qwen3-235b | C-Acc+Vote | 305 | 0.711 | 0.564 | 0.657 | 0.563 | 0.326 | 0.004 | 0.321 | 0.329 | 0.961 |
| panel | A | 384 | 0.841 | 0.728 | 0.827 | 0.728 | 0.265 | 0.007 | 0.258 | 0.271 | 1.000 |
| panel | B-Vec | 306 | 0.814 | 0.659 | 0.805 | 0.658 | 0.237 | 0.011 | 0.227 | 0.248 | 0.987 |
| panel | B-Acc | 316 | 0.842 | 0.680 | 0.843 | 0.680 | 0.207 | 0.012 | 0.194 | 0.217 | 0.982 |
| panel | C-Acc | 312 | 0.808 | 0.609 | 0.809 | 0.608 | 0.204 | 0.018 | 0.188 | 0.223 | 0.979 |
| panel | C-Acc+Vote | 308 | 0.860 | 0.714 | 0.862 | 0.713 | 0.200 | 0.026 | 0.170 | 0.217 | 0.969 |

Items with any label difference across runs: 1341 (unit x cell x item) in `inconsistent_items.csv`; transition matrices run 1 -> run 2 in `transitions_run1_run2.csv`.
