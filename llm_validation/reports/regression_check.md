# Regression check (existing 3-run analysis)

Recomputed from the raw run files with the original functions (`judge_consistency_extra.load_arrays/step0/fixed_set/aggregate_two_binary`) and compared with `results/judge_consistency/analysis_3runs/`. Zero API calls.

- Questions per cell: 384
- Original step-0 values reproduced: 140; problems: 0
- Fixed-set sizes S (non-ABSTAIN in all 5 cells x 3 runs, per unit): {'llama': 280, 'deepseek': 253, 'qwen3-235b': 261, 'panel': 265}
- Common subset (intersection of the three judges' S): 249; `common.csv` n values: [253, 261, 265, 280]
- Leave-one-judge-out differences recomputed: 63, mismatches: 0
- Per-run contrasts recomputed: 84, mismatches: 0
- T2 (inter-judge, common subset) rows recomputed: 15 (all cells x runs), mismatches: 0
- T1 (binary reliability alpha/AC1/Fleiss) rows recomputed: 20 (all units x cells), mismatches: 0

