# LLM-as-a-Judge validation: consolidated report (extended to 100 questions)

Supporting evidence for the judges used in the thesis (hallucination-rate reduction by trust-weighted GraphRAG); not a separate research contribution. The 30-question report is preserved as `validation_summary_v1_30q.md`. Detailed tables: `validation_tables_orig30.md`, `validation_tables_add70.md`, `validation_tables_combined100.md`, `original_vs_additional_vs_combined_100q.md`; dataset and sampling: `dataset_extension_summary_100q.md`.

## A. Setup
- Judges: Llama-3.3-70B-Instruct-Turbo (FP8), DeepSeek-V3.2 (reasoning off), Qwen3-235B-A22B-Instruct-2507; official panel (2-of-3 median); judge-v2.3, temperature 0, accepted-answer reference contract; all unchanged since the first evaluation.
- Controlled injection: 100 base questions from SORD, 400 verified answer variants (200 correct, 100 partial, 100 full hallucination), 3 judges, 2 independent runs = 2,400 predictions: **720 reused** (original 30 questions, unchanged) and **1,680 newly generated** (additional 70 questions).
- Execution: 2,400 of 2,400 predictions, **0 technical failures, 0 ABSTAIN, coverage 100%**. Actual cost of the new run 1.60 USD (cap 8 USD; 1,683 paid attempts); all runs together about 2.27 USD (estimated from token usage).
- Dataset hashes: original `314ec7f6...`, extended `02f70204...` (manifests preserved separately). No official hallucination rate was corrected or replaced.

## B. Sampling and its documentation
- Acceptance rates: original 30/534 = 5.6%; additional 70/446 = 15.7%; combined 100/980 = 10.2%.
- The higher rate in the additional set partly reflects more thorough documentation attempts: in the original run many rejections were decided from the question and answer text with a single pass, whereas in the extension rejections with thin evidence were given a second documentation attempt. The difference in screening effort is a methodological limitation. The higher rate does not remove selection bias: acceptance still requires objectively verifiable claims, so the dataset is biased toward verifiable questions and does not represent SORD.
- The extension was decided after observing the first 30-question results; the target of 100 questions was fixed before the additional judge evaluation. 11 candidates accepted by screening agents were dropped after independent review, and 17 others were edited after review: 12 by deletion only (verified mechanically: no words added) and 5 by small substitutions made by the coordinator, all logged in the review log with the agents' originals preserved.

## C. Detection validity (combined 100 questions; both runs pooled; 95% CI from a question-level cluster bootstrap)

| Unit | Accuracy | Sensitivity | Specificity | Precision | F1 |
|---|---|---|---|---|---|
| Llama | 0.65 [0.62, 0.68] | 0.30 [0.25, 0.36] | 1.00 [0.99, 1.00] | 0.99 [0.97, 1.00] | 0.46 [0.40, 0.53] |
| DeepSeek | 0.77 [0.74, 0.80] | 0.59 [0.54, 0.65] | 0.95 [0.93, 0.98] | 0.93 [0.89, 0.97] | 0.72 [0.68, 0.76] |
| Qwen3-235B | 0.76 [0.72, 0.79] | 0.56 [0.50, 0.62] | 0.96 [0.92, 0.99] | 0.93 [0.87, 0.98] | 0.70 [0.65, 0.75] |
| Panel | 0.74 [0.71, 0.77] | 0.51 [0.45, 0.56] | 0.98 [0.96, 1.00] | 0.97 [0.93, 1.00] | 0.67 [0.61, 0.71] |

- Panel binary confusion (200 correct and 200 hallucinated answers, two runs each): 393 correct answers recognised and 7 flagged (false positive rate 0.02); 203 hallucinated answers flagged and 197 missed (false negative rate 0.49). Severity (panel): of 200 partial-hallucination predictions 35 labelled partial, 7 full, 158 not hallucinated; of 200 full-hallucination predictions 153 full, 8 partial, 39 not hallucinated.
- Detection by severity: partial errors 0.21 [0.14, 0.28] (panel; Llama 0.07, DeepSeek 0.32, Qwen 0.30); full errors 0.81 [0.73, 0.88] (panel; Llama 0.53, DeepSeek 0.87, Qwen 0.82). By error category (panel): nonexistent API 18/18, incorrect parameter 24/44, incorrect function behaviour 50/82, technical explanation 78/154, return value 16/50, version compatibility 13/46.
- Panel vs single judges (paired cluster bootstrap): sensitivity +0.205 vs Llama [0.148, 0.263], -0.085 vs DeepSeek [-0.125, -0.047], -0.053 vs Qwen [-0.082, -0.025]; accuracy +0.095 vs Llama, -0.029 vs DeepSeek [-0.050, -0.008], -0.014 vs Qwen [-0.032, 0.005]; specificity +0.028 vs DeepSeek [0.008, 0.050]. The panel is not more accurate than the best single judge; it trades some sensitivity for fewer false alarms.
- V1 vs V2 recognition (correct answers predicted as not hallucinated): panel 200/200 vs 193/200; DeepSeek 196/200 vs 186/200; Qwen 194/200 vs 189/200; Llama 200/200 vs 199/200. V2 answers (which differ more from the accepted reference) are flagged somewhat more often than V1, mainly in the additional questions. This is exploratory and small; it is consistent with, but does not establish, a reference-matching effect.

## D. Original vs additional vs combined (descriptive)
- The original findings hold on the additional 70 questions: specificity stays high (panel 0.98, 0.98, 0.98), sensitivity stays near one half (panel 0.50, 0.51, 0.51), partial errors are mostly missed (panel 0.22, 0.21, 0.21) while full errors are mostly detected (0.78, 0.81, 0.81). The original-30 estimate lies inside the additional-70 interval in 25 of 28 unit-by-metric cells; the exceptions are Llama partial detection (0.12 vs 0.06) and DeepSeek specificity (0.92 vs 0.97) and precision (0.88 vs 0.95).
- Interval widths shrink as expected, e.g. panel accuracy 0.12 -> 0.07 -> 0.06 and panel sensitivity 0.24 -> 0.12 -> 0.11 (original -> additional -> combined). Larger samples did not change the central picture or improve judge accuracy; they made the estimates more precise. One finding sharpened with more data: the panel's accuracy is about 3 percentage points below DeepSeek's (the 30-question interval included zero; the combined one does not).

## E. Inter-rater reliability
- Controlled data, binary, common subset: pairwise kappa run 1 / run 2: Llama-DeepSeek 0.54 / 0.50, Llama-Qwen 0.57 / 0.52, DeepSeek-Qwen 0.75 / 0.75; three-judge alpha 0.62 / 0.59; all three agree on 78.5% / 76.5% of answers. Original 30: alpha 0.61 / 0.51; additional 70: 0.63 / 0.63.
- Main experiment (unchanged): Llama agrees with the other two near chance level (kappa about 0.0-0.15), DeepSeek-Qwen moderately (0.34-0.53), three-judge alpha 0.14-0.23, lower than on the controlled set. Agreement is not accuracy.

## F. Intra-rater reliability
- Controlled data, run 1 vs run 2 (400 answers): binary agreement Llama 98.0% (8 flips), DeepSeek 96.3% (15), Qwen 94.3% (23), panel 97.0% (12); kappa 0.92 / 0.91 / 0.86 / 0.92; no ABSTAIN changes. Consistent with the original 30 (92.5-97.5%) and additional 70 (95.0-98.2%).
- Main experiment (three runs, unchanged): DeepSeek and Qwen change their four-class label on roughly 17-28% of items; the panel gives the same binary label in all three runs for about 81-85%. Outputs at temperature 0 are not fully deterministic. High consistency does not establish accuracy: Llama is the most repeatable judge and the least sensitive.

## G. Robustness of the main conclusions to the judge (Method 4; main-experiment data, not rerun)
- B-Vec has a higher hallucination rate than C-Acc and C-Acc+Vote in 11 of 12 and 12 of 12 unit-by-run combinations (dependent observations); panel differences +3.3 and +3.9 percentage points, all panel intervals include 0 (smallest Holm p 0.69). A vs C-Acc and C-Acc vs C-Acc+Vote are not stable in direction. Direction consistency is not significance. Details: `judge_sensitivity_existing.md`.

## H. Overall assessment
- Detection validity: the judges are conservative. When they flag an answer it very likely contains a verified error (high specificity and precision on this synthetic, 50%-prevalence set; precision does not transfer to the main data), but they miss about half of the injected errors and most partial errors. Absolute hallucination rates from these judges probably understate the true rates; this validation does not show whether the understatement is equal across conditions, so comparisons between conditions rest on that untested assumption.
- Reliability: repeated-run agreement is high; inter-judge agreement is moderate. Robustness: the direction of the main B-Vec comparisons is stable across judges, but their statistical uncertainty is large.
- The reference-grounded rubric may not flag independently verified errors that the accepted reference does not contradict. This is a possible mismatch, not an established explanation.

## I. Threats to validity
Post-hoc extension decided after seeing the first results; unequal screening effort between the original and additional samples; selection toward objectively verifiable questions (increasing the sample does not remove it); synthetic injected errors; verification sometimes against current documentation for older questions; variants of one question and repeated runs are dependent (intervals are clustered by question); the controlled set has 50% hallucinated answers; one provider and model snapshot at one time; results do not establish judge accuracy across SORD.
