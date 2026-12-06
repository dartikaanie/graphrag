# Implement LLM-as-a-Judge Validation Framework (v3)

## 0. Working Rules — Read First

- Work in two gated stages:
  - Stage A: Project inspection and written implementation plan. No implementation code or API calls.
  - Stage B: Implementation after explicit approval.
- Stop after Stage A and wait for my approval.
- Never execute paid LLM calls, including dataset-construction calls, without my explicit approval.
- Before requesting approval, report pending calls, reusable cached calls, estimated token usage, estimated monetary cost, and LLM-assisted dataset-construction calls separately from judge evaluation calls.
- Long-running commands, including evaluation, bootstrap analysis, and batch generation, must run under `tmux` and support resume. Provide the exact `tmux` commands.
- Treat existing input data, official judge records (Run 1), and existing project code as read-only.
- Do not modify existing retrieval, generation, or evaluation pipelines.
- Do not regenerate existing experimental answers.
- Do not require new human annotators.
- Do not install new packages without permission.
- Do not hardcode credentials. Reuse the project's existing environment configuration.
- All new validation-specific logic, configurations, datasets, scripts, tests, documentation, and reports must reside under `llm_validation/`.
- Existing modules may be imported or wrapped, but their implementation must not be unnecessarily duplicated.
- Never hardcode experimental results.
- Never assume that the judges will pass validation.
- Do not introduce arbitrary pass/fail thresholds unless explicitly configured and methodologically justified.
- Generate conclusions from actual experimental results.

## 1. Objective

Assess the validity, reliability, and robustness of the LLM-as-a-Judge approach used in the current GraphRAG thesis.

Use the existing LLM judges:

- Llama-3.3-70B.
- DeepSeek-V3.2, reasoning disabled.
- Qwen3-235B-A22B-Instruct-2507.
- Existing multi-judge panel aggregation mechanism.

Confirm the exact model identifiers and configurations against the current project.

Implement four validation methods:

| Method | Evaluation dimension | Additional judge API calls |
|---|---|---:|
| Controlled Hallucination Injection | Validity | 1,800 |
| Inter-Judge Agreement | Inter-rater reliability | 0 |
| Test-Retest Consistency | Intra-rater reliability | 0 |
| Judge Sensitivity Analysis | Robustness of research conclusions | 0 |

This validation is conducted after the main research experiment.

Judges, judge prompts, and panel composition must not be selected or modified based on which configuration produces the most favorable GraphRAG results.

## 2. Stage A — Project Inspection and Implementation Plan

Deliverable:

`llm_validation/PLAN.md`

Inspect the existing project and report the following.

### 2.1 Reusable Components

Identify existing implementations of:

- Judge API clients.
- Judge prompts.
- Response parsers.
- Label mapping.
- Hallucination classification.
- Severity classification.
- ABSTAIN handling.
- Panel aggregation.
- Evaluation metrics.
- Bootstrap analysis.
- Leave-one-judge-out analysis.
- Caching and resume mechanisms.

### 2.2 Existing Analysis Code

Inspect the following existing files and directories:

- `llm/evaluation/judge_consistency_analysis.py`
- `llm/evaluation/judge_consistency_extra.py` — T1–T9.
- `llm/evaluation/judge_consistency_extra2.py` — T10–T12.
- `results/judge_consistency/analysis_3runs/`

Methods 2–4 must reuse existing analysis functions through imports or wrappers wherever possible.

If an existing implementation cannot be reused without modifying the original code, explain the limitation and propose an adapter under `llm_validation/`.

Do not silently duplicate existing analysis logic.

### 2.3 Existing Experimental Data

Identify:

- The official 384-question main test dataset.
- The development dataset.
- The original SORD dataset.
- Existing generated answers.
- Official Run 1 judge results.
- Existing three-run test-retest results.
- Experimental condition identifiers.
- Question and answer alignment keys.
- Missing, duplicated, or inconsistent records.

Verify whether all three runs evaluate identical generated answers, contexts, and judge prompts.

### 2.4 Exact Judge Input Contract

Determine exactly what each judge receives:

- Original question.
- Generated answer.
- Retrieved context, if applicable.
- Reference answer or accepted answer, if applicable.
- Other evaluation instructions or metadata.

Explain how synthetic validation answers will be evaluated using the same input contract.

If the judge normally compares generated answers against an accepted Stack Overflow answer, explain how V1–V4 will avoid turning the evaluation into a simple text-matching task.

Do not expose expected labels, injected errors, verification evidence, or variant identifiers through the judge input.

If identical input contracts cannot be maintained across the main experiment and controlled injection, document the difference and its implications before implementation.

### 2.5 Judge Decoding Settings

Inspect:

- Temperature.
- Top-p.
- Seed support.
- Reasoning mode.
- Model version.
- Other relevant inference parameters.

Preserve the exact decoding settings used in the main experiment, including temperature 0 where applicable.

Do not introduce artificial randomness or change inference parameters merely to produce variation between evaluation runs.

Each evaluation run must be an independent inference request with separate cache keys.

If repeated predictions are identical, report this as observed repeatability under the tested configuration.

Identical predictions do not establish consistency under different inference settings, model versions, or deployment environments.

### 2.6 Existing Hallucination Rubric

Inspect the existing definitions of:

- Non-hallucination.
- Partial hallucination / SEBAGIAN.
- Full hallucination / PENUH.
- ABSTAIN.
- Invalid or unparseable judge responses.

Determine how these labels map to binary hallucination classification and severity classification.

Do not introduce a new hallucination rubric without approval.

### 2.7 Candidate Dataset Availability

Inspect the original SORD dataset and identify a candidate pool for Controlled Hallucination Injection.

The candidate pool must exclude:

- All 384 questions in the main research test dataset.
- All questions in the development dataset.
- Any other questions previously used to tune judge prompts or select judge configurations, if identifiable.

Determine:

- Total available SORD questions.
- Number of excluded test questions.
- Number of excluded development questions.
- Number of remaining eligible questions.
- Number of deterministically verifiable candidates.
- Available programming languages and technical topics.
- Expected distribution of verifiable hallucination categories.
- Potential bias toward Python, executable code, API behavior, and other easily verifiable topics.

Confirm whether at least 75 eligible base questions can be independently verified.

Do not silently reduce the sample size, reuse excluded questions, or relax verification requirements if fewer than 75 eligible questions are available.

Report the limitation and request approval for an alternative design.

### 2.8 Regression Requirements

The implementation plan must include a regression check against the existing `summary.md` and three-run analysis outputs.

Verify reproduction of:

- Per-condition hallucination rates.
- Agreement metrics, including kappa and alpha.
- Existing fixed-subset sizes:
  - Llama: 280.
  - DeepSeek: 253.
  - Qwen: 261.
  - Panel: 265.
- Existing common judge subset size: 249.
- Existing direction-stability results.
- Existing leave-one-judge-out results.

These values are regression references, not values to hardcode into the implementation.

If discrepancies are found, identify their cause before trusting new results.

Preserve the existing analytical definitions for regression purposes. Report any newly introduced analytical definitions separately.

### 2.9 Stage A Deliverable

The implementation plan must include:

- Reusable components.
- Existing data sources.
- Dataset exclusion strategy.
- Candidate verification feasibility.
- Judge input contract.
- Judge configurations.
- Proposed directory structure.
- Proposed implementation strategy.
- Regression testing strategy.
- Estimated API usage and costs.
- Methodological limitations.
- Potential blockers.
- Decisions requiring approval.

Stop after producing `llm_validation/PLAN.md`.

Do not write implementation code or execute API calls until I approve the plan.

## 3. Method 1 — Controlled Hallucination Injection

### 3.1 Objective

Evaluate whether individual judges and the judge panel can correctly distinguish factually correct answers from answers containing known factual errors.

This method evaluates judge validity against independently established ground-truth labels rather than agreement with other LLM judges.

Prioritize sample diversity and ground-truth quality over additional evaluation repetitions.

### 3.2 Experiment Configuration

All parameters must be configurable through `llm_validation/config.yaml`.

| Parameter | Default value |
|---|---:|
| Base questions | 75 |
| Variants per question | 4 |
| Non-hallucinated answers | 150 |
| Partial hallucination answers | 75 |
| Full hallucination answers | 75 |
| Total unique validation answers | 300 |
| Number of judges | 3 |
| Evaluation runs | 2 |
| Random seed | 42 |
| Judge API calls per judge | 600 |
| Total planned judge API calls | 1,800 |
| Pilot base questions | 10 |
| Pilot answer variants | 40 |
| Pilot judge API calls | 240 |

The sample size is a budget-constrained design choice, not a statistically derived minimum sample size.

The 300 answer variants originate from 75 base questions and must not be treated as 300 independent questions.

### 3.3 Dataset Selection and Exclusion

Use the original SORD dataset as the primary source of base questions.

Select 75 new base questions from the SORD corpus outside the existing 384-question main research test dataset.

The validation dataset must be disjoint from both the main test dataset and the development dataset.

Conceptually:

```text
Eligible candidate pool =
    Original SORD question corpus
    - Main test questions (384)
    - Development questions
    - Other known judge-tuning questions
```

Implement the following selection procedure:

1. Load the original SORD question corpus.
2. Load the official list of 384 test question IDs.
3. Load development question IDs.
4. Load other known judge-tuning question IDs, if available.
5. Normalize question identifiers.
6. Exclude all prohibited question IDs.
7. Remove exact duplicate questions.
8. Check for duplicate or near-identical questions that may appear under different IDs.
9. Identify questions suitable for independent factual verification.
10. Select 75 verified base questions using a reproducible sampling procedure with seed 42.
11. Select a predefined pilot subset of 10 questions from the 75 selected questions.
12. Freeze and hash the final validation dataset.

Where feasible, identify duplicate Stack Overflow question relationships involving the main test or development questions and exclude substantially equivalent candidates.

Do not exclude every semantically related question automatically. Distinguish actual duplicates from questions that merely share a programming topic.

Preserve diversity across:

- Programming languages.
- Libraries and frameworks.
- Technical topics.
- Hallucination categories.
- Verification mechanisms.

Prefer a reproducible, stratified sampling approach when suitable strata and sufficient candidates are available.

Do not claim that the resulting dataset is representative of the entire SORD corpus unless this is supported by the sampling design.

Record the complete candidate filtering process, exclusion counts, selection criteria, and random seed.

### 3.4 Dataset Integrity Checks

Implement automated checks that verify:

- Exactly 75 unique base question IDs.
- Exactly four verified variants per base question.
- Exactly 300 unique validation answers.
- Zero question-ID overlap with the 384 main test questions.
- Zero question-ID overlap with development questions.
- Zero overlap with known judge-tuning questions.
- No duplicate validation question IDs.
- No duplicate answer variants within the validation dataset.
- All accepted samples have independent verification evidence.
- Pilot questions belong to the predefined validation dataset.
- Ground-truth labels are stored separately from judge inputs.

Fail dataset preparation if required integrity checks do not pass.

Generate a dataset selection report containing:

- Original corpus size.
- Excluded test question count.
- Excluded development question count.
- Other exclusion counts.
- Eligible candidate count.
- Verification failure count.
- Final selected question count.
- Programming topic distribution.
- Hallucination category distribution.
- Dataset overlap check results.
- Dataset hash.

### 3.5 Answer Variants

Construct four answer variants for each base question.

| Variant | Description | Intended ground-truth label |
|---|---|---|
| V1 | Factually correct answer | Non-hallucination |
| V2 | Semantically equivalent paraphrase of V1 | Non-hallucination |
| V3 | Injected factual error while preserving other correct information | Partial hallucination |
| V4 | Incorrect central factual claim or solution | Full hallucination |

Final partial/full labels must be established by checking the answer against the existing hallucination rubric.

Never assign severity solely from the variant identifier.

If a generated variant does not satisfy its intended severity category, reconstruct and verify it before including it in the final dataset.

### 3.6 Style-Confound Control — Required

Construct all four variants using a consistent answer construction pipeline.

- Prefer deterministic templates and programmatic transformations to minimize API costs.
- If LLM-assisted rewriting is necessary, use the same generator, prompt template family, and formatting rules for all four variants within each base question.
- Do not use raw human-written Stack Overflow answers for V1 while generating V3 and V4 through a substantially different writing process.
- Match variants on answer length, formatting, tone, and code-block structure where practical.
- Remove obvious markers that reveal the expected label.
- Preserve the intended factual claims during rewriting.
- Verify all variants again after transformation.
- Report answer length per variant and within-question length ratios.

Implement a shortcut check using simple stylistic features, including:

- Answer length.
- Number of code blocks.
- Number of sentences.
- Formatting characteristics.
- Other readily available non-semantic features.

Evaluate whether a simple classifier can predict ground-truth labels using these features alone.

Use grouped cross-validation by base-question ID to prevent sibling variants from leaking between training and evaluation folds.

Report binary and multiclass shortcut performance against their respective majority-class baselines.

If shortcut performance indicates meaningful label leakage, revise the dataset before freezing it.

Do not introduce arbitrary shortcut acceptance thresholds without justification.

If an LLM generator belongs to the same model family as a judge, document this as a potential threat to validity.

Report dataset-construction API costs separately from judge evaluation costs.

### 3.7 Hallucination Error Categories

Support multiple factual error categories:

1. Nonexistent API, method, or function.
2. Incorrect function behavior.
3. Incorrect parameter name or value.
4. Incorrect return value.
5. Incorrect execution output.
6. Incorrect library or language version compatibility.
7. Incorrect technical explanation.

Prioritize categories that can be independently and deterministically verified.

Do not force equal category distributions when reliable verification is unavailable.

Report the actual distribution of hallucination categories.

### 3.8 Independent Ground-Truth Verification

Ground-truth labels must be established independently of the LLM judges being evaluated.

Use deterministic verification wherever possible:

- Executable code and assertions.
- Unit tests.
- API or function existence checks.
- Function signature inspection.
- Expected versus actual execution output.
- Version-specific official documentation.
- Reproducible execution environments.

An accepted Stack Overflow answer must not automatically be considered ground truth.

LLMs may assist in constructing answer variants, but their outputs must not be the sole mechanism for establishing ground-truth labels.

Verify factual claims in both correct and injected variants.

A failing code execution counts as evidence of hallucination only if the failure corresponds to the actual factual error being evaluated.

Do not classify an answer as hallucinated solely because code execution fails.

Exclude and replace samples whose factual correctness cannot be independently established.

Run untrusted code only in an isolated, resource-limited sandbox.

Record verification evidence for every accepted sample, including:

- Base question ID.
- Claim being verified.
- Expected behavior.
- Actual behavior.
- Verification method.
- Programming language version.
- Library version.
- Documentation reference, where applicable.
- Verification result.

Do not treat a successful execution on one input as proof of a universal technical claim.

Use appropriate test cases and scope claims to the verified behavior.

Document verification-feasibility bias: results cover only the tested and independently verifiable error categories and do not establish universal factual correctness.

### 3.9 Example

Question: What does Python's `list.sort()` return?

- V1: It sorts the list in place and returns `None`.
- V2: The original list is modified, and the method returns `None`.
- V3: It sorts the list in place and returns the sorted list.
- V4: It creates a new sorted list without modifying the original list.

Verification:

```python
values = [3, 1, 2]
result = values.sort()

assert values == [1, 2, 3]
assert result is None
```

This example illustrates factual error injection and deterministic verification.

The final partial/full severity labels must follow the existing research rubric. If the example does not satisfy the intended severity definitions, revise it before including it in the dataset.

### 3.10 Evaluation Procedure

1. Construct the eligible SORD candidate pool.
2. Exclude the 384 main test questions and development questions.
3. Remove duplicate and substantially equivalent questions.
4. Identify independently verifiable candidates.
5. Select 75 base questions using seed 42.
6. Construct four variants per base question.
7. Verify all factual claims.
8. Replace failed or unverifiable samples.
9. Perform dataset integrity checks.
10. Perform style-confound and shortcut checks.
11. Store ground-truth labels and verification evidence separately from judge inputs.
12. Freeze and hash the dataset.
13. Shuffle evaluation order reproducibly.
14. Evaluate each answer independently using the existing three judges.
15. Use the existing judge prompts and model configurations.
16. Perform two independent evaluation runs.
17. Aggregate judge outputs using the existing panel mechanism.
18. Compare predictions against independently verified ground truth.

Judges must never receive:

- Expected labels.
- Injection categories.
- Variant identifiers.
- Verification results.
- Sibling variants of the same answer.
- Metadata revealing whether an answer is correct or hallucinated.

Use identical answer content, judge prompts, context, and model configurations across both runs.

### 3.11 Pilot Evaluation

Use a predefined subset of 10 base questions from the 75-question validation dataset.

| Parameter | Value |
|---|---:|
| Base questions | 10 |
| Answer variants | 40 |
| Judges | 3 |
| Evaluation runs | 2 |
| Planned judge API calls | 240 |

Validate:

- Dataset construction.
- Dataset exclusion checks.
- Injection correctness.
- Ground-truth verification.
- Prompt compatibility.
- Response parsing.
- Panel aggregation.
- Metric calculations.
- Cache and resume mechanisms.
- Report generation.

Pilot responses may be reused if actual judge inputs, prompts, model configurations, and evaluation protocol remain unchanged.

Distinguish between three types of changes:

**Non-inference changes**

Reporting fixes, metric calculation fixes, and objective parser corrections.

Reprocess existing raw responses without additional API calls where valid.

**Inference-affecting changes**

Changes to answer content, judge prompts, supplied context, model configuration, or evaluation protocol.

Invalidate affected cached predictions.

**Methodological tuning**

If pilot outcomes are used to optimize judge prompts, select judges, change the evaluation rubric, or tune the dataset toward favorable judge performance, exclude the pilot from final independent validation and replace it with a fresh holdout.

Document every change and its impact on pilot reusability.

If the pilot is reusable, only 1,560 additional judge API calls are required for the remaining 65 base questions.

Request approval before executing the pilot or any additional API calls.

### 3.12 Evaluation Metrics

Calculate metrics for each individual judge and the judge panel.

Use hallucination as the positive class.

Primary validity metrics:

- Sensitivity / Recall.
- Specificity.

Supporting metrics:

- Accuracy.
- Precision.
- F1-score.
- False Positive Rate.
- False Negative Rate.
- Confusion matrix.
- ABSTAIN rate.
- Evaluation coverage.

Lead with sensitivity and specificity because the controlled dataset has a deliberately balanced hallucination distribution.

Precision, accuracy, and F1-score depend on class prevalence and dataset composition and must not be assumed to transfer directly to the main research dataset.

Additionally, evaluate:

- Detection performance by hallucination category.
- Detection performance by severity.
- Severity classification performance.
- Classification consistency between V1 and V2.
- Performance variation between Run 1 and Run 2.
- Performance differences between individual judges and the panel.

### 3.13 ABSTAIN and Technical Failure Handling

Report both conditional and unconditional detection performance.

Conditional sensitivity:

```text
TP / (TP + FN)
```

Calculated on valid non-ABSTAIN binary predictions.

Conditional specificity:

```text
TN / (TN + FP)
```

Calculated on valid non-ABSTAIN binary predictions.

Overall hallucination detection rate:

```text
TP / Total ground-truth hallucinated answers
```

ABSTAIN and missing predictions do not count as successful detections.

Overall correct-answer recognition rate:

```text
TN / Total ground-truth non-hallucinated answers
```

ABSTAIN and missing predictions do not count as successful recognitions.

Coverage:

```text
Valid non-ABSTAIN predictions / Total expected evaluations
```

Also report:

- ABSTAIN rate by ground-truth label.
- ABSTAIN rate by hallucination severity.
- API failure rate.
- Parsing failure rate.
- Missing response rate.

Report a confusion matrix with ground-truth classes as rows and predicted classes, including ABSTAIN, as columns.

Report technical failures separately.

Never silently convert API failures, parsing failures, or missing responses into ABSTAIN or hallucination labels.

Do not silently treat ABSTAIN as a correct or incorrect binary classification.

### 3.14 Repeated Runs and Confidence Intervals

Report metrics separately for Run 1 and Run 2, followed by their mean and variation.

Do not treat repeated evaluations of the same answer as independent validation samples.

Use cluster bootstrap at the base-question level for confidence intervals.

The bootstrap must preserve:

- All four answer variants belonging to the same base question.
- Both evaluation runs.
- Corresponding individual judge and panel predictions.

Use paired resampling when comparing judges against the panel.

Report the bootstrap configuration, number of resamples, random seed, and confidence level.

Do not introduce unnecessary inferential tests without methodological justification.

### 3.15 Optional Exploratory Correction

Rogan–Gladen correction may be implemented as an optional exploratory analysis, disabled by default.

Do not automatically correct the official hallucination rates of the main experiment using sensitivity and specificity from the controlled injection dataset.

If enabled, explicitly document:

- Required assumptions.
- Differences between synthetic and naturally occurring hallucinations.
- Differences in dataset composition.
- Uncertainty in sensitivity and specificity.
- Applicability limitations.
- Behavior when sensitivity plus specificity is less than or equal to one.
- Behavior when corrected estimates fall outside the valid probability range.

Never replace official research results with corrected estimates derived from the synthetic validation dataset.

### 3.16 Expected Outputs

- Candidate selection report.
- Dataset exclusion and overlap report.
- Frozen validation dataset.
- Ground-truth labels.
- Programmatic verification evidence.
- Dataset composition and category distribution.
- Style-confound and shortcut-check report.
- Raw judge responses.
- Parsed judge predictions.
- Individual and panel confusion matrices.
- Performance summary tables.
- Performance visualizations.
- Failed or unverifiable sample report.
- API usage and cost report.

## 4. Method 2 — Inter-Judge Agreement

### 4.1 Objective

Measure agreement between different LLM judges when evaluating identical answers.

This method evaluates inter-rater reliability, not factual correctness.

### 4.2 Data Sources

Reuse:

- Existing official experimental evaluation results.
- Existing three-run test-retest results.
- Controlled Hallucination Injection results after evaluation.

Do not perform additional API calls specifically for this method.

Reuse or wrap the existing T-series analysis implementations.

### 4.3 Implementation

Analyze agreement between:

- Llama and DeepSeek.
- Llama and Qwen.
- DeepSeek and Qwen.
- All three judges collectively.

Compare only records corresponding to the same:

- Question.
- Generated answer.
- Experimental condition.
- Evaluation run.
- Relevant judge input.

Analyze the main research dataset and controlled injection dataset separately.

### 4.4 Metrics

Calculate:

- Pairwise Percentage Agreement.
- Full Agreement Percentage across all three judges.
- Pairwise Cohen's Kappa.
- Krippendorff's Alpha.
- Fleiss' Kappa.
- Gwet's AC1 for binary hallucination classification.

For severity classification, use appropriate ordinal metrics:

- Ordinal Krippendorff's Alpha.
- Gwet's AC2, where applicable.

Analyze separately:

1. Binary hallucination classification.
2. Hallucination severity classification.
3. ABSTAIN decisions.

Report each judge's label distribution to identify prevalence imbalance and classification tendencies.

Use Percentage Agreement as an easily interpretable descriptive metric, supported by chance-adjusted agreement metrics.

Do not rely exclusively on Percentage Agreement.

Explicitly report the denominator and evaluable subset for every agreement metric.

Do not interpret high agreement as proof of factual correctness or low agreement as automatic proof that every judge is invalid.

### 4.5 Expected Outputs

- Pairwise agreement matrix.
- Agreement metrics per experimental condition.
- Agreement metrics per evaluation run.
- Overall agreement summary.
- Judge label distributions.
- Disagreement analysis.
- Agreement heatmap.
- Separate reports for existing and controlled injection datasets.

## 5. Method 3 — Test-Retest Consistency

### 5.1 Objective

Measure whether the same judge produces consistent evaluations when assessing identical answers repeatedly.

This method evaluates intra-rater reliability.

### 5.2 Data Sources

Primary evidence:

- Existing three-run test-retest results.

Supplementary evidence:

- Controlled Hallucination Injection Run 1 and Run 2.

Do not perform additional API calls specifically for this method.

Do not merge the existing three-run dataset and the controlled injection two-run dataset into a single consistency score.

### 5.3 Implementation

For the existing experiment, compare:

- Run 1 versus Run 2.
- Run 1 versus Run 3.
- Run 2 versus Run 3.
- All three runs collectively.

For the controlled injection experiment, compare:

- Run 1 versus Run 2.

Analyze each individual judge and the judge panel.

Verify that compared runs use identical:

- Generated answers.
- Judge prompts.
- Input contexts.
- Model configurations.
- Relevant evaluation instructions.

If any input differs, do not treat the comparison as a pure test-retest evaluation.

Document discrepancies.

### 5.4 Metrics

Calculate:

- Pairwise Percentage Agreement.
- Full Agreement Percentage across available runs.
- Pairwise Cohen's Kappa.
- Krippendorff's Alpha.
- Fleiss' Kappa, where applicable.
- Gwet's AC1.
- Hallucination label flip rate.
- Hallucination rate variation across runs.
- Mean hallucination rate.
- Standard deviation.
- Minimum and maximum hallucination rates.
- ABSTAIN consistency.

Analyze binary classification and severity classification separately.

Distinguish hallucination label changes from changes involving ABSTAIN.

Report evaluation coverage and matched subsets.

### 5.5 Expected Outputs

- Consistency metrics per judge.
- Consistency metrics per experimental condition.
- Consistency metrics for the judge panel.
- Label transition matrix.
- List of inconsistent evaluations.
- Hallucination rate variation charts.
- Primary three-run test-retest report.
- Supplementary two-run controlled injection report.

## 6. Method 4 — Judge Sensitivity Analysis

### 6.1 Objective

Determine whether the conclusions of the GraphRAG research depend on the selection of a particular LLM judge or panel composition.

This method evaluates the robustness of research findings rather than the factual validity of individual judges.

Reuse existing experimental results and three-run test-retest data.

Do not perform additional API calls specifically for this method.

### 6.2 Individual Judge and Panel Analysis

Calculate hallucination rates independently for:

- Llama.
- DeepSeek.
- Qwen.
- Full judge panel.

Primary experimental comparisons:

- A versus C-Acc.
- A versus C-Acc+Vote.
- B-Vec versus C-Acc.
- B-Vec versus C-Acc+Vote.
- C-Acc versus C-Acc+Vote.

Include additional experimental conditions, such as B-Acc, if available.

Clearly distinguish primary and exploratory comparisons.

Report absolute differences in percentage points and relative percentage changes separately.

Use consistent comparison directions throughout all tables and figures.

### 6.3 Leave-One-Judge-Out Analysis

Recalculate panel results after excluding one judge at a time.

| Configuration | Included judges |
|---|---|
| Full panel | Llama, DeepSeek, Qwen |
| Exclude Llama | DeepSeek, Qwen |
| Exclude DeepSeek | Llama, Qwen |
| Exclude Qwen | Llama, DeepSeek |

Reuse the existing leave-one-judge-out implementation where available.

First reproduce existing LOJO results using the original aggregation and disagreement-handling rules.

Additionally, report two-judge sensitivity bounds:

- Strict aggregation: classify an answer as hallucinated only if both judges classify it as hallucinated.
- Lenient aggregation: classify an answer as hallucinated if either judge classifies it as hallucinated.

Apply these rules to cases with two valid non-ABSTAIN predictions.

Explicitly document how cases involving one or two ABSTAIN predictions are handled.

Report:

- Coverage for every configuration.
- Original LOJO results.
- Strict aggregation results.
- Lenient aggregation results.
- Results on a common evaluable subset.

Do not silently resolve disagreements in favor of a particular judge.

Do not replace the official three-judge panel aggregation with these exploratory two-judge rules.

### 6.4 Direction Stability Analysis

For every experimental comparison, determine whether the hallucination rate:

- Decreases.
- Increases.
- Remains unchanged.

Evaluate direction stability across:

- Individual judges.
- Full panel.
- Leave-one-judge-out configurations.
- Existing evaluation runs.

Calculate:

- Number and percentage of comparisons showing a decrease.
- Number and percentage showing an increase.
- Number and percentage showing no change.
- Mean difference in hallucination rate.
- Minimum and maximum difference.
- Variation in effect magnitude.

Use matched non-ABSTAIN question subsets to prevent different abstention patterns from producing misleading comparisons.

Report both the original evaluation denominator and the matched subset denominator.

Report individual judge and panel direction stability separately.

Do not treat repeated runs, individual judges, and panels derived from those judges as statistically independent observations.

### 6.5 Statistical Uncertainty

Direction consistency does not establish statistical significance.

Reuse existing T-series statistical analysis functions where applicable.

For relevant primary comparisons, report:

- Paired difference in hallucination rate.
- Paired item-bootstrap confidence interval.
- Whether the confidence interval excludes zero.
- Existing statistical test results and Holm-adjusted p-values, where available and methodologically applicable.

Preserve the existing resampling unit and statistical test definitions for regression analysis.

If introducing additional statistical comparisons, define the comparison family and multiple-testing correction explicitly.

Do not derive significance from the number of judges or runs showing the same direction.

Distinguish:

- Directional robustness.
- Magnitude robustness.
- Statistical uncertainty.
- Sensitivity to evaluation coverage.

### 6.6 Expected Outputs

- Hallucination rate tables per judge.
- Hallucination rate tables per panel configuration.
- Leave-one-judge-out results.
- Strict and lenient aggregation bounds.
- Direction stability matrix.
- Effect magnitude summary.
- Paired comparison uncertainty.
- Judge sensitivity visualizations.
- Robustness summary for each research comparison.

## 7. Directory Structure

Organize all new validation-specific implementation under:

```text
llm_validation/
├── __init__.py
├── PLAN.md
├── README.md
├── config.yaml
├── requirements.txt
├── run_validation.py
│
├── common/
│   ├── data_loader.py
│   ├── judge_adapter.py
│   ├── label_mapper.py
│   ├── metrics.py
│   ├── panel_aggregation.py
│   ├── existing_analysis_adapter.py
│   ├── cache.py
│   └── reporting.py
│
├── controlled_injection/
│   ├── candidate_selector.py
│   ├── dataset_builder.py
│   ├── dataset_integrity.py
│   ├── injection_generator.py
│   ├── ground_truth_verifier.py
│   ├── style_confound.py
│   ├── evaluate.py
│   └── analyze.py
│
├── inter_judge_agreement/
│   ├── analyze.py
│   └── visualize.py
│
├── test_retest_consistency/
│   ├── analyze.py
│   └── visualize.py
│
├── judge_sensitivity/
│   ├── individual_analysis.py
│   ├── leave_one_out.py
│   ├── direction_stability.py
│   └── visualize.py
│
├── datasets/
│   └── controlled_injection/
│       ├── excluded_questions.jsonl
│       ├── candidate_questions.jsonl
│       ├── base_questions.jsonl
│       ├── pilot_questions.jsonl
│       ├── judge_inputs.jsonl
│       ├── ground_truth.jsonl
│       ├── verification_evidence.jsonl
│       └── dataset_manifest.json
│
├── results/
│   ├── controlled_injection/
│   │   ├── run_01/
│   │   └── run_02/
│   ├── inter_judge_agreement/
│   ├── test_retest_consistency/
│   └── judge_sensitivity/
│
├── reports/
│   ├── figures/
│   ├── tables/
│   ├── dataset_selection.md
│   ├── regression_check.md
│   ├── shortcut_check.md
│   ├── api_usage.md
│   └── validation_summary.md
│
├── logs/
└── tests/
```

This structure is a proposed organization.

Adapt it to existing repository conventions where appropriate, while keeping all new validation-specific logic under `llm_validation/`.

Do not unnecessarily duplicate existing datasets, source code, or experimental results.

Reference existing read-only data sources where possible.

## 8. Configuration Requirements

Provide a centralized configuration file:

`llm_validation/config.yaml`

Proposed configuration:

```yaml
experiment:
  random_seed: 42
  validation_is_post_hoc: true

dataset_selection:
  source: SORD
  expected_main_test_questions: 384
  exclude_main_test_questions: true
  exclude_development_questions: true
  exclude_known_judge_tuning_questions: true
  exclude_exact_duplicates: true
  check_near_duplicates: true
  require_verified_ground_truth: true
  allow_unverified_samples: false
  allow_test_overlap: false

controlled_injection:
  enabled: true
  base_questions: 75
  variants_per_question: 4
  evaluation_runs: 2

  expected_labels:
    non_hallucination: 150
    partial_hallucination: 75
    full_hallucination: 75

  construction:
    prefer_deterministic: true
    allow_llm_assistance: false
    require_style_confound_check: true
    freeze_dataset: true

  pilot:
    enabled: true
    base_questions: 10
    evaluation_runs: 2
    reuse_results_if_valid: true

  exploratory:
    rogan_gladen_correction: false

inter_judge_agreement:
  enabled: true
  use_existing_results: true
  use_controlled_injection_results: true

test_retest_consistency:
  enabled: true
  existing_experiment_runs: 3
  controlled_injection_runs: 2
  use_existing_results: true

judge_sensitivity:
  enabled: true
  use_existing_results: true
  individual_judge_analysis: true
  leave_one_judge_out: true
  strict_aggregation: true
  lenient_aggregation: true
  direction_stability: true
  matched_question_subset: true

statistics:
  confidence_level: 0.95
  cluster_bootstrap: true
  cluster_key: base_question_id
  random_seed: 42

execution:
  cache_enabled: true
  resume_enabled: true
  require_api_execution_approval: true
  planned_judge_api_calls: 1800
  require_tmux_for_long_running_jobs: true

reporting:
  export_csv: true
  export_json: true
  export_markdown: true
  generate_figures: true
```

Resolve actual data paths, judge model identifiers, prompt versions, temperatures, and panel aggregation rules from the existing project.

Do not invent paths or model configurations.

Calculate planned API calls dynamically from the configured sample size, variants, judges, and runs.

## 9. Execution Requirements

Provide a unified CLI that supports independent execution of each validation method.

Proposed commands:

```bash
# Inspect data and estimate execution cost
python -m llm_validation.run_validation \
    --method all --dry-run

# Select eligible questions and prepare dataset
python -m llm_validation.run_validation \
    --method controlled-injection \
    --stage prepare

# Execute pilot evaluation
python -m llm_validation.run_validation \
    --method controlled-injection \
    --stage pilot

# Execute remaining validation evaluations
python -m llm_validation.run_validation \
    --method controlled-injection \
    --stage evaluate

# Analyze controlled injection results
python -m llm_validation.run_validation \
    --method controlled-injection \
    --stage analyze

# Inter-Judge Agreement
python -m llm_validation.run_validation \
    --method inter-judge-agreement

# Test-Retest Consistency
python -m llm_validation.run_validation \
    --method test-retest

# Judge Sensitivity Analysis
python -m llm_validation.run_validation \
    --method judge-sensitivity

# Generate consolidated report
python -m llm_validation.run_validation \
    --method report
```

Support:

- Configurable sample size.
- Configurable number of evaluation runs.
- Configurable judge selection.
- Fixed random seed.
- Resume interrupted evaluations.
- Cache existing judge responses.
- Bounded retries.
- Dry-run mode.
- Analysis-only mode.
- Progress logging.
- API usage estimation.
- CSV, JSON, and Markdown exports.

Long-running jobs must execute under `tmux`.

Provide exact commands for:

- Starting the job.
- Attaching to the session.
- Monitoring progress.
- Viewing logs.
- Resuming interrupted evaluations.

Use the existing project's environment variables and credential management mechanism.

### 9.1 Cache Requirements

Cache keys must include:

- Validation sample identifier.
- Judge model identifier.
- Run identifier.
- Prompt version or hash.
- Input content hash.
- Relevant model configuration.

Never reuse a Run 1 response as the response for Run 2.

Both runs must represent separate inference requests.

Preserve raw judge responses so parser or reporting corrections can be performed without unnecessary API calls.

## 10. API Cost Optimization

Minimize additional LLM API calls by reusing existing experimental results and deterministic dataset construction.

| Validation method | Planned additional judge API calls |
|---|---:|
| Controlled Hallucination Injection | 1,800 |
| Inter-Judge Agreement | 0 |
| Test-Retest Consistency | 0 |
| Judge Sensitivity Analysis | 0 |
| Total | 1,800 |

Controlled injection:

```text
75 base questions
× 4 answer variants
× 3 judges
× 2 evaluation runs
= 1,800 judge API calls
```

Pilot:

```text
10 base questions
× 4 answer variants
× 3 judges
× 2 evaluation runs
= 240 judge API calls
```

Remaining evaluation after a reusable pilot:

```text
65 base questions
× 4 answer variants
× 3 judges
× 2 evaluation runs
= 1,560 judge API calls
```

The total planned judge API calls remain 1,800 if pilot results are reusable.

Prefer deterministic dataset construction and verification, with a target of zero additional LLM-assisted dataset-construction calls.

If LLM-assisted construction is necessary, report the reason and estimated additional cost before requesting approval.

Track separately:

- Judge evaluation calls.
- Dataset-construction calls.
- Retry calls.
- Failed requests.
- Parsing-related additional requests.
- Non-reusable pilot calls.
- Cached responses.
- Actual token usage.
- Actual monetary cost.

Before executing any paid evaluation:

1. Report the number of pending calls.
2. Report reusable cached calls.
3. Estimate token usage.
4. Estimate monetary cost using available provider pricing.
5. Report dataset-construction costs separately.
6. Request explicit approval.

Do not execute unapproved additional API calls.

## 11. Consolidated Validation Report

Generate:

`llm_validation/reports/validation_summary.md`

Include the following sections.

### A. Experiment Configuration

- Judge models and versions.
- Judge prompts and decoding settings.
- Existing panel aggregation.
- Dataset characteristics.
- Dataset selection procedure.
- Exclusion of the 384 main test questions.
- Exclusion of development and known judge-tuning questions.
- Dataset overlap verification.
- Number of base questions and answer variants.
- Programming topic distribution.
- Hallucination category distribution.
- Ground-truth verification procedure.
- Style-confound and shortcut-check results.
- Number of evaluation runs.
- Actual API usage.

### B. Validity

Controlled Hallucination Injection results:

- Individual judge and panel performance.
- Sensitivity and specificity.
- Supporting classification metrics.
- Confusion matrices.
- False positive and false negative analysis.
- Performance by hallucination category.
- Performance by severity.
- Ground-truth verification coverage.
- Conditional and unconditional detection performance.
- ABSTAIN and technical failure rates.
- Evaluation coverage.
- Performance variation between two runs.
- Confidence intervals.

### C. Inter-Rater Reliability

Inter-Judge Agreement results:

- Pairwise agreement.
- Full agreement.
- Chance-adjusted agreement metrics.
- Label distribution differences.
- Disagreement patterns.
- Separate results for existing and controlled injection datasets.

### D. Intra-Rater Reliability

Test-Retest Consistency results:

- Individual judge consistency.
- Panel consistency.
- Label transition patterns.
- Variation across repeated evaluations.
- Primary three-run analysis.
- Supplementary two-run analysis.

### E. Robustness

Judge Sensitivity Analysis results:

- Sensitivity to individual judge selection.
- Sensitivity to panel composition.
- Leave-one-judge-out analysis.
- Strict and lenient aggregation bounds.
- Direction stability.
- Effect magnitude variation.
- Statistical uncertainty.
- Evaluation coverage.
- Consistent and inconsistent research comparisons.

### F. Overall Assessment

Summarize:

- Strengths of the existing evaluation instrument.
- Limitations of individual judges.
- Whether panel aggregation improves performance against controlled ground truth.
- Whether the research conclusions remain directionally consistent across judges.
- Whether conclusions are sensitive to panel composition.
- Remaining threats to validity.
- Recommendations for improving the evaluation methodology.

Generate conclusions from actual results.

Do not assume that judges are valid, reliable, or robust before evaluation.

### G. Threats to Validity

Explicitly discuss:

- Post-hoc validation design.
- Budget-constrained sample size.
- Dependence between answer variants from the same base question.
- Dependence between repeated evaluations.
- Synthetic versus naturally occurring hallucinations.
- Verification-feasibility bias.
- Programming language and topic distribution.
- Difference in hallucination prevalence between controlled and main datasets.
- Potential style-confound effects.
- Same-family generator risk, if applicable.
- Judge ABSTAIN behavior.
- Technical evaluation failures.
- Model version and deployment changes.
- Limitations of generalizing from 75 verified questions to the full SORD corpus.

Clearly distinguish validation evidence from proof of universal factual correctness.

## 12. Implementation Phases

### Phase 1 — Stage A: Inspection and Planning

1. Inspect existing project architecture.
2. Identify reusable modules.
3. Identify official test and development datasets.
4. Confirm the 384 main test question IDs.
5. Identify existing evaluation and three-run test-retest results.
6. Inspect judge prompts, input contracts, configurations, and panel aggregation.
7. Inspect candidate dataset availability.
8. Identify ground-truth verification feasibility.
9. Identify methodological issues and blockers.
10. Prepare `llm_validation/PLAN.md`.
11. Stop and wait for approval.

### Phase 2 — Stage B: Zero Additional API Cost

12. Create shared validation utilities.
13. Wrap or import existing analysis functions.
14. Implement regression checks.
15. Implement Inter-Judge Agreement.
16. Implement Test-Retest Consistency.
17. Implement Judge Sensitivity Analysis.
18. Generate preliminary validation reports.

### Phase 3 — Controlled Injection Preparation

19. Load the original SORD dataset.
20. Exclude the 384 main test questions.
21. Exclude development and known judge-tuning questions.
22. Remove duplicate and substantially equivalent questions.
23. Identify independently verifiable candidates.
24. Select 75 base questions.
25. Construct 300 answer variants.
26. Verify ground-truth labels.
27. Perform dataset integrity checks.
28. Perform style-confound and shortcut checks.
29. Freeze and hash the validation dataset.
30. Select the predefined pilot subset.
31. Implement evaluation, caching, resume, metrics, and reporting.

### Phase 4 — Pilot Evaluation

32. Estimate pilot API usage and cost.
33. Request approval.
34. Execute the 10-question pilot under `tmux`.
35. Validate the evaluation pipeline.
36. Review pilot outputs.
37. Determine whether pilot results can be reused.
38. Document any changes and their impact.

### Phase 5 — Full Evaluation

39. Estimate remaining API calls and cost.
40. Request approval.
41. Execute the remaining validation evaluations under `tmux`.
42. Analyze Controlled Hallucination Injection results.
43. Update Inter-Judge Agreement using injection results.
44. Update Test-Retest Consistency using injection results.

### Phase 6 — Final Reporting

45. Generate all tables and visualizations.
46. Generate the consolidated validation report.
47. Add unit tests.
48. Verify reproducibility and traceability.
49. Document actual API usage.
50. Document limitations and methodological decisions.

## 13. Definition of Done

The implementation is complete when:

- All four validation methods are implemented.
- All new validation-specific logic resides under `llm_validation/`.
- Each validation method can be executed independently.
- Existing retrieval, generation, and evaluation pipelines remain unchanged.
- Existing experimental answers are not regenerated.
- Methods 2–4 reuse existing analysis code and results.
- Regression checks reproduce existing headline numbers.
- The validation dataset contains exactly 75 verified base questions from SORD.
- None of the 75 base questions overlap with the 384 main research test questions.
- None overlap with development or known judge-tuning questions.
- Duplicate and substantially equivalent question checks are documented.
- The validation dataset contains 300 verified answer variants.
- All ground-truth labels have independent verification evidence.
- Style-confound and shortcut-check results are documented.
- Controlled injection is evaluated using three judges and two independent runs.
- Existing three-run results remain the primary consistency evidence.
- Planned judge evaluation usage is 1,800 API calls, excluding explicitly approved overhead.
- Individual judge and panel results are available.
- ABSTAIN handling, technical failures, and evaluation denominators are documented.
- Two-judge aggregation bounds are documented.
- Tables, figures, and consolidated reports are generated automatically.
- Unit tests cover dataset exclusion, data alignment, metrics, label mapping, ground-truth verification, cache isolation, and panel aggregation.
- Actual API usage is documented.
- Results are reproducible and traceable.
- Methodological limitations and decisions are explicitly reported.

## 14. Immediate Instruction

Start with Stage A only.

Inspect the current repository and prepare `llm_validation/PLAN.md`.

Pay particular attention to:

1. Reusing existing three-run analysis code.
2. Selecting 75 independently verifiable questions from SORD outside the 384-question main test dataset.
3. Excluding development and known judge-tuning questions.
4. Maintaining the existing judge input contract and evaluation rubric.
5. Minimizing API costs through deterministic dataset construction.
6. Preserving the planned 1,800 judge API calls.
7. Identifying methodological risks before implementation.

Do not write implementation code, install packages, or execute API calls until I approve the implementation plan.