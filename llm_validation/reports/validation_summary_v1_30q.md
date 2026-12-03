# LLM-as-a-Judge validation: consolidated report

Supporting evidence for the judges used in the thesis (hallucination-rate reduction by trust-weighted GraphRAG). This is a small, post-hoc validation, not a separate research contribution. Detailed tables: `validation_tables.md`, `pilot_results.md`, `inter_judge_agreement_existing.md`, `test_retest_existing.md`, `judge_sensitivity_existing.md`, `regression_check.md`, `api_usage.md`.

## A. Setup
- Judges: Llama-3.3-70B-Instruct-Turbo (FP8), DeepSeek-V3.2 (reasoning off), Qwen3-235B-A22B-Instruct-2507; official panel (2-of-3 median); judge-v2.3, temperature 0, accepted-answer reference contract, all unchanged.
- Controlled injection: 30 base questions from SORD (random sampling with eligibility screening, seed 42; 30 accepted of 534 inspected = 5.6%), 120 answer variants (60 correct, 30 partial, 30 full hallucination), each fact independently verified from documentation or small local checks; 2 independent runs, 720 predictions. Pilot (5 questions, 120 calls) was reused unchanged. Frozen dataset hash `314ec7f6...3342`.
- Execution: 720 of 720 predictions, 0 technical failures, 0 ABSTAIN, coverage 100%. Estimated judge cost 0.67 USD in total (722 paid attempts). No official hallucination rate was corrected or replaced using these results.

## B. Validity: do the judges detect verified errors? (hallucination = positive class; both runs pooled; 95% CI from question-level cluster bootstrap)

| Unit | Accuracy | Sensitivity | Specificity | Precision | F1 |
|---|---|---|---|---|---|
| Llama | 0.66 [0.61, 0.72] | 0.33 [0.22, 0.43] | 1.00 | 1.00 | 0.49 |
| DeepSeek | 0.77 [0.70, 0.82] | 0.62 [0.50, 0.73] | 0.92 [0.84, 0.97] | 0.88 | 0.73 |
| Qwen3-235B | 0.75 [0.68, 0.82] | 0.53 [0.42, 0.65] | 0.97 [0.93, 1.00] | 0.96 | 0.68 |
| Panel | 0.74 [0.68, 0.80] | 0.50 [0.38, 0.62] | 0.98 [0.95, 1.00] | 0.97 | 0.66 |

- **Favourable:** specificity is high. Of the 120 correct-answer predictions per unit (60 correct answers x 2 runs), false positives were Llama 0, Qwen 3, panel 2 and DeepSeek 10. Nonexistent-API errors were detected almost always (panel 10 of 10).
- **Unfavourable:** sensitivity is limited. The panel misses about half of the injected errors and Llama about two thirds. Partial errors are rarely detected (panel 22% [8, 37]; Llama 12%, DeepSeek 38%, Qwen 28%), full errors much more often (panel 78% [63, 92]; DeepSeek 85%, Qwen 78%, Llama 53%). Errors about version compatibility (panel 2 of 18) and return values (6 of 14) were detected least.
- **Panel vs single judges:** the panel is more sensitive than Llama (+0.175, CI [0.067, 0.292]) and less sensitive than DeepSeek (-0.117, [-0.200, -0.042]), with higher specificity than DeepSeek (+0.067, [0.017, 0.133]). Its accuracy equals that of DeepSeek and Qwen within noise (differences -0.025 and -0.012, CIs include 0), so aggregation did not improve accuracy over the best single judge here.
- **Correct V1 vs V2 (reference matching):** recognition was V1 60/60 vs V2 60/60 (Llama), 56/60 vs 54/60 (DeepSeek), 59/60 vs 58/60 (Qwen), 60/60 vs 58/60 (panel). The few false alarms fall on alternative-solution answers (panel 2 of 24, paraphrases 0 of 36). Numbers are tiny and exploratory; they give no strong evidence of reference-matching bias, nor rule it out.
- Specificity CIs of [1.00, 1.00] reflect zero observed false positives in the resamples and understate uncertainty.

## C. Inter-rater reliability: do the judges agree with each other?
- Controlled data: pairwise binary kappa 0.41-0.72 (run 1: Llama-DeepSeek 0.53, Llama-Qwen 0.57, DeepSeek-Qwen 0.72; run 2: 0.41, 0.53, 0.61); three-judge alpha 0.61 (run 1) and 0.51 (run 2); all three agree on 78% and 71% of answers.
- Main experiment data (existing five conditions, three runs): Llama agrees with DeepSeek and Qwen only near chance level (kappa about 0.0-0.15), DeepSeek and Qwen agree moderately (0.34-0.53), three-judge alpha 0.14-0.23. Agreement here is lower than on the controlled data, which has clearer-cut errors.
- Agreement is not accuracy: Llama and the others disagree mostly because Llama flags far fewer answers.

## D. Intra-rater reliability: does a judge repeat itself?
- Controlled data (run 1 vs run 2, 120 answers): binary agreement Llama 97.5% (3 flips), DeepSeek 95.0% (6), Qwen 92.5% (9), panel 96.7% (4); kappa 0.81-0.91; no ABSTAIN changes.
- Main data (three runs): DeepSeek and Qwen change their four-class label on roughly 17-28% of items; the panel gives the same binary label in all three runs for about 81-85% of items. Outputs at temperature 0 are therefore not fully deterministic.
- High consistency does not establish accuracy: Llama is the most repeatable judge and also the least sensitive.

## E. Robustness of the main conclusions to the choice of judge (existing data, no new calls)
- B-Vec has a higher hallucination rate than C-Acc and C-Acc+Vote in 11 of 12 and 12 of 12 unit-by-run combinations (4 units x 3 runs; dependent observations, not independent replications). Panel differences are +3.3 and +3.9 percentage points, but all panel confidence intervals include 0 (smallest Holm p 0.69 for B-Vec vs C-Acc+Vote, McNemar 0.098).
- A vs C-Acc (5 decreases, 7 increases) and C-Acc vs C-Acc+Vote (5, 6, and 1 unchanged) are not stable in direction across judges and runs.
- Direction consistency is not statistical significance. Leave-one-judge-out and strict/lenient two-judge bounds (conditional on the eligible subset) are in `judge_sensitivity_existing.md`.

## F. Overall assessment
- The instrument is conservative: when it flags an answer, the answer very likely contains a verified error (high specificity and precision on this synthetic set; precision depends on the 50% prevalence of the set and does not transfer to the main data). It misses a large share of injected errors, especially partial ones.
- Consequence for the thesis: absolute hallucination rates from these judges probably understate the true rates; this validation does not show whether the understatement is the same across conditions, so comparisons between conditions rest on that untested assumption. No correction was applied.
- The reference-grounded rubric counts a claim as a hallucination only when it is contradicted or fabricated, and some verified injected errors may not be contradicted by the accepted reference. This is a possible mismatch between independently verified errors and the rubric; it has not been tested and is not an established explanation.
- Reliability is acceptable on repeated runs for all judges but not perfect; inter-judge agreement is moderate on the controlled set and lower on the main data.

## G. Threats to validity
Small post-hoc dataset (30 questions; variants of a question are dependent; CIs are wide); selection toward objectively verifiable questions (5.6% acceptance, some rejections screened without a full documentation attempt; duplicate checks limited to links and exact/title matches); synthetic rather than naturally occurring errors; the controlled set has 50% hallucinated answers, unlike the main data; documentation used was sometimes the current version for older questions; same API provider and model snapshot at one point in time; results do not establish judge accuracy across SORD or across other judges.
