# Run 3: cost preview (Stage A, zero cost; no paid call made)

- Dataset: `datasets/controlled_injection_v2_100/` (100 questions, 400 variants), manifest file hashes all match; unchanged.
- Reusable existing predictions: 2,400 (3 judges x runs 1-2 x 400), verified by cache key under the current prompt/config (parity: same models, judge-v2.3, temperature 0, max_tokens 2000, JSON mode, pv2.3-1, blind-v3; no seed/top_p).
- Pending: 1,200 (stage `run3`, run id 3 only; separate result files `run_03/`, run id inside the cache key).
- Expected cost: USD 1.23 (rendered-prompt estimate; per-judge Llama 0.26, DeepSeek 0.62, Qwen 0.36); about 1.25 with retries; earlier actual reference 1.60 for 1,680 calls.
- Worst case under the existing safeguard (3 attempts, 2000 output tokens each): USD 5.37. Proposed cap: **USD 6**.
- Tests: 12 passed.

## Actual execution (Stage B, 2026-12-03)
- Command: `LLMVAL_DATASET=controlled_injection_v2_100 python -m llm_validation.run_validation --method controlled-injection --stage run3 --execute --max-cost-usd 6` (tmux).
- Executed 1,200 of 1,200 pending predictions (Llama 400, DeepSeek 400, Qwen 400); 0 cached, 0 technical failures, 0 ABSTAIN; served-model mismatches 0; reasoning present 0.
- Paid attempts: 1,203 (3 retries). Actual estimated cost: **1.13 USD** (cap 6 USD; expected 1.23-1.25).
- Runs 1-2 files unchanged (modification times and 400 records each preserved); total individual predictions 3,600.
- Approval file removed after completion. No further paid evaluation planned or authorized.
