# Query parity: B's query text vs the cached question embedding used by C-v2

a = C path (cached embedding), b = B path (encode build_query_text of the parquet Body); B's answer search, k = 10, leakage thread.

| metric | devlarge | test | all |
|---|---|---|---|
| n | 150 | 100 | 250 |
| cos_min | 1.0000 | 1.0000 | 1.0000 |
| cos_median | 1.0000 | 1.0000 | 1.0000 |
| share_cos_below_0.99 | 0.0% | 0.0% | 0.0% |
| share_cos_below_0.95 | 0.0% | 0.0% | 0.0% |
| top5_overlap_mean | 1.000 | 1.000 | 1.000 |
| top5_overlap_min | 1.00 | 1.00 | 1.00 |
| top5_identical_sets | 100.0% | 100.0% | 100.0% |
| top5_identical_order | 100.0% | 100.0% | 100.0% |
| top10_overlap_mean | 1.000 | 1.000 | 1.000 |
| top10_overlap_min | 1.00 | 1.00 | 1.00 |
| top10_identical_sets | 100.0% | 100.0% | 100.0% |
| share_anchors_differ | 0.0% | 0.0% | 0.0% |
| mean_anchors_differ | 0.000 | 0.000 | 0.000 |

Verdict: devlarge: **identical**, test: **identical**, all: **identical**
