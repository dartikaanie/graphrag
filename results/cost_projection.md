# Cost projection (stored token counts, +10% buffer)

Generation: OpenAI gpt-4o-mini $0.15 / $0.60 per 1M tokens (prompt caching ignored). Judging: DeepInfra panel-v2 (Llama $0.10/$0.32, DeepSeek $0.26/$0.38, Qwen3-235B $0.09/$0.55). C and D are judged with the token means of B's records of the same grounding (no C/D judge-v2.3 records exist).

## Alpha stage 2 (4 x 50 dev answers)

| Run | n | Generation | Llama | DeepSeek | Qwen3-235B | Judging |
|---|---|---|---|---|---|---|
| S2-a0.25-on (C, grounding True) | 50 | $0.026 | $0.035 | $0.087 | $0.038 | $0.160 |
| S2-a0.25-off (C, grounding False) | 50 | $0.030 | $0.041 | $0.096 | $0.050 | $0.186 |
| S2-a0-on (C, grounding True) | 50 | $0.026 | $0.035 | $0.087 | $0.038 | $0.160 |
| S2-a0-off (C, grounding False) | 50 | $0.030 | $0.041 | $0.096 | $0.050 | $0.186 |
| **total** | 200 | $0.112 | $0.151 | $0.366 | $0.175 | $0.692 |
| **+10%** | | **$0.123** | $0.166 | $0.403 | $0.192 | **$0.761** |

## Official: R1 A, R3 B-grounded, R5 C-primary-grounded, R9 D-grounded (4 x 384)

| Run | n | Generation | Llama | DeepSeek | Qwen3-235B | Judging |
|---|---|---|---|---|---|---|
| R1 (A, grounding None) | 384 | $0.196 | $0.274 | $0.643 | $0.361 | $1.279 |
| R3 (B, grounding True) | 384 | $0.210 | $0.268 | $0.669 | $0.290 | $1.227 |
| R5 (C, grounding True) | 384 | $0.201 | $0.268 | $0.669 | $0.290 | $1.227 |
| R9 (D, grounding True) | 384 | $0.171 | $0.268 | $0.669 | $0.290 | $1.227 |
| **total** | 1536 | $0.778 | $1.077 | $2.651 | $1.231 | $4.959 |
| **+10%** | | **$0.856** | $1.184 | $2.916 | $1.354 | **$5.455** |

## C-noTrust ablation: 1 x 384, generation + hallucination panel only (no ansrel / ctxrel)

| Run | n | Generation | Llama | DeepSeek | Qwen3-235B | Judging |
|---|---|---|---|---|---|---|
| ABL-cnotrust (C, grounding True) | 384 | $0.201 | $0.268 | $0.669 | $0.290 | $1.227 |
| **total** | 384 | $0.201 | $0.268 | $0.669 | $0.290 | $1.227 |
| **+10%** | | **$0.221** | $0.294 | $0.736 | $0.319 | **$1.349** |

## Legacy cells, reference only (not run): R2, R4, R6, R7, R8 (5 x 384)

| Run | n | Generation | Llama | DeepSeek | Qwen3-235B | Judging |
|---|---|---|---|---|---|---|
| R2 (B, grounding False) | 384 | $0.234 | $0.313 | $0.738 | $0.381 | $1.431 |
| R4 (C, grounding False) | 384 | $0.228 | $0.313 | $0.738 | $0.381 | $1.431 |
| R6 (C, grounding False) | 384 | $0.228 | $0.313 | $0.738 | $0.381 | $1.431 |
| R7 (C, grounding True) | 384 | $0.201 | $0.268 | $0.669 | $0.290 | $1.227 |
| R8 (D, grounding False) | 384 | $0.191 | $0.313 | $0.738 | $0.381 | $1.431 |
| **total** | 1920 | $1.082 | $1.519 | $3.619 | $1.813 | $6.951 |
| **+10%** | | **$1.190** | $1.671 | $3.981 | $1.994 | **$7.647** |

## Secondary metrics (context relevance B/C/D + answer relevance A-D, one judge Llama-3.3-70B)

5760 context-relevance calls (upper bound before dedup) + 1536 answer-relevance calls = 7296 calls; estimated $1.198 (+10%: $1.318). estimate from rough per-call token sizes; no call was made.
