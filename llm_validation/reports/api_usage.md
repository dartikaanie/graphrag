# API usage projection (NOT spent; no paid call has been made)

Basis: ACTUAL rendered judge-v2.3 prompts of the frozen 120-answer dataset (tiktoken cl100k count x per-judge calibration ratio measured on official condition-A prompts); output tokens = mean official completion tokens per judge; prices from `judge_panel_config` (dated per judge). Estimate, not a quote. Dataset-construction API cost: 0 (all construction and verification used documentation fetches and local scripts, no LLM judge or paid call).

## Stage `pilot`: 120 calls (20 answers x 3 judges x 2 runs); cached reusable: 0

| judge | model | calls | est input tok | est output tok | USD in/out per 1M | calib | est USD | retry | worst case |
|---|---|---|---|---|---|---|---|---|---|
| llama | meta-llama/Llama-3.3-70B-Instruct-Turbo | 40 | 159,248 | 27,091 | 0.1/0.32 | 1.003 | 0.025 | 0.000 | 0.12 |
| deepseek | deepseek-ai/DeepSeek-V3.2 | 40 | 163,523 | 41,457 | 0.26/0.38 | 1.03 | 0.058 | 0.001 | 0.22 |
| qwen3-235b | Qwen/Qwen3-235B-A22B-Instruct-2507 | 40 | 160,389 | 36,681 | 0.09/0.55 | 1.01 | 0.035 | 0.000 | 0.18 |

Total est **0.12 USD**; with retry overhead 0.12; worst case (3 attempts at max_tokens) 0.52.

## Stage `evaluate`: 600 calls (100 answers x 3 judges x 2 runs); cached reusable: 0

| judge | model | calls | est input tok | est output tok | USD in/out per 1M | calib | est USD | retry | worst case |
|---|---|---|---|---|---|---|---|---|---|
| llama | meta-llama/Llama-3.3-70B-Instruct-Turbo | 200 | 850,989 | 135,456 | 0.1/0.32 | 1.003 | 0.128 | 0.000 | 0.64 |
| deepseek | deepseek-ai/DeepSeek-V3.2 | 200 | 873,835 | 207,288 | 0.26/0.38 | 1.03 | 0.306 | 0.003 | 1.14 |
| qwen3-235b | Qwen/Qwen3-235B-A22B-Instruct-2507 | 200 | 857,089 | 183,408 | 0.09/0.55 | 1.01 | 0.178 | 0.002 | 0.89 |

Total est **0.61 USD**; with retry overhead 0.62; worst case (3 attempts at max_tokens) 2.67.

## Total: 720 calls, est 0.73 USD (with retry 0.74; worst case 3.19).

## Exact pilot commands (NOT executed; they need your explicit approval)

```bash
cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag"
# 1. preview, no cost: pending vs cached
python -m llm_validation.run_validation --method controlled-injection --stage pilot
# 2. gate: you create this file yourself (naming the stage) only when you approve the spend
echo pilot > llm_validation/APPROVED_EXECUTION.txt
# 3. run in tmux (resumable: rerun the same command)
tmux new -s llmval -d 'cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag" && python -m llm_validation.run_validation --method controlled-injection --stage pilot --execute --max-cost-usd 1 2>&1 | tee -a llm_validation/logs/pilot.log'
tmux attach -t llmval            # attach
tail -f llm_validation/logs/pilot.log   # monitor
```

Remaining 600 calls: `echo "pilot evaluate" > llm_validation/APPROVED_EXECUTION.txt`, then the same command with `--stage evaluate`. Cache: one JSONL per (run, judge) under `results/controlled_injection/run_NN/`; resume skips records whose cache key is already parsed OK; Run 2 never reads Run 1 files.
