# API usage preview: extension evaluation (NOT executed; needs your explicit approval)

Pending: **1,680** new predictions (70 questions x 4 variants x 3 judges x 2 runs). Reusable from cache: **720** (the original 120 samples; pending 0). Dataset-construction API cost: 0.

Basis: actual rendered judge-v2.3 prompts of the 280 new answers (tiktoken count x per-judge calibration ratio measured on official prompts); output tokens = mean official completion tokens per judge; prices from `judge_panel_config`.

| judge | model | calls | est input tok | est output tok | USD in/out per 1M | est USD | retry overhead | worst case |
|---|---|---|---|---|---|---|---|---|
| llama | meta-llama/Llama-3.3-70B-Instruct-Turbo | 560 | 2,436,872 | 379,277 | 0.1/0.32 | 0.365 | 0.001 | 1.81 |
| deepseek | deepseek-ai/DeepSeek-V3.2 | 560 | 2,502,293 | 580,406 | 0.26/0.38 | 0.871 | 0.009 | 3.23 |
| qwen3-235b | Qwen/Qwen3-235B-A22B-Instruct-2507 | 560 | 2,454,339 | 513,544 | 0.09/0.55 | 0.503 | 0.005 | 2.51 |

Expected cost **1.74 USD** (1.75 with retry overhead). Observed in the previous run: 600 calls cost about 0.56 USD (about 0.00093 per call), which scales to about 1.57 USD for 1,680 calls. Worst case (3 attempts at max tokens for every call, essentially unreachable): **7.55 USD**.

**Spending cap and the existing safeguard.** `execute()` refuses to start if the worst case exceeds `--max-cost-usd`, so a cap of 3 USD would be refused (worst case about 7.5 USD). To keep the safeguard unchanged, the proposed cap is **--max-cost-usd 8**; the realistic spend is about 1.6-1.8 USD. If you prefer a lower real ceiling, tell me and I will propose a change (for example a runtime stop) for your approval; I will not change the safeguards on my own.

**Approval file:** `llm_validation/APPROVED_EXECUTION.txt` must contain the word `extend` (it currently contains `evaluate`, which does not match, so execution is refused). You create it; I will not.

```bash
cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag"
export LLMVAL_DATASET=controlled_injection_v2_100
# 1. no-cost preview (shows pending 1680, cached 0 for the new samples)
python -m llm_validation.run_validation --method controlled-injection --stage extend
# 2. after you approve: create the approval file yourself
echo extend > llm_validation/APPROVED_EXECUTION.txt
# 3. run in tmux (resumable: rerun the same command)
tmux new -s llmext -d 'cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag" && LLMVAL_DATASET=controlled_injection_v2_100 python -m llm_validation.run_validation --method controlled-injection --stage extend --execute --max-cost-usd 8 2>&1 | tee -a llm_validation/logs/extend.log; echo EXT_EXIT_DONE >> llm_validation/logs/extend.log'
tmux attach -t llmext
tail -f llm_validation/logs/extend.log
```
Raw responses are appended to the existing per-run, per-judge files (original records untouched; a read-only snapshot of the original 720 is in `results/controlled_injection_original_720/`). Run 2 never reads run 1 files.
