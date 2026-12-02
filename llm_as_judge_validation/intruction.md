# Implement LLM-as-a-Judge Validation Framework

## 1. Objective

Implement a validation framework to assess the validity, reliability, and robustness of the LLM-as-a-Judge approach used in the current GraphRAG research project.

The validation framework must implement four methods:

1. **Controlled Hallucination Injection** — Validity.
2. **Inter-Judge Agreement** — Inter-rater reliability.
3. **Test-Retest Consistency** — Intra-rater reliability.
4. **Judge Sensitivity Analysis** — Robustness.

All new implementation logic, configurations, validation datasets, scripts, documentation, and generated reports must be organized under a new root directory:

`llm_as_judge_validation/`

## 2. General Requirements

Before implementation:

- Inspect the existing project architecture, evaluation pipeline, judge prompts, configurations, datasets, and experimental results.
- Reuse existing components whenever possible, especially judge clients, evaluation prompts, response parsers, metrics, and model configurations.
- Use the same LLM judges currently employed in the research: Llama, DeepSeek, and Qwen, including the existing panel aggregation mechanism.
- Preserve the existing hallucination definitions, classification labels, severity levels, and ABSTAIN handling.
- Reuse the existing three-run test-retest results.
- Do not modify the existing retrieval, generation, or evaluation pipelines unnecessarily.
- Do not regenerate existing experimental answers.
- Do not require new human annotators.
- Minimize additional LLM API calls and computational costs.
- Ensure reproducibility through fixed random seeds, versioned configurations, and experiment metadata.
- Avoid data leakage between validation samples and the main experimental test dataset.
- Do not hardcode experimental results or assume that the judges will pass validation.
- Keep all new validation-specific implementation under `llm_as_judge_validation/`.

## 3. Method 1 — Controlled Hallucination Injection

### 3.1 Objective

Evaluate whether each judge and the judge panel can correctly distinguish factually correct answers from answers containing known factual errors.

This method evaluates judge validity against independently established ground-truth labels rather than agreement with other LLM judges.

Prioritize sample diversity and ground-truth quality over additional evaluation repetitions.

### 3.2 Experiment Configuration

Use the following default configuration:

| Parameter | Value |
|---|---:|
| Base questions | 75 |
| Answer variants per question | 4 |
| Non-hallucinated answers | 150 |
| Partial hallucination answers | 75 |
| Full hallucination answers | 75 |
| Total unique validation answers | 300 |
| Number of judges | 3 |
| Number of evaluation runs | 2 |
| Random seed | 42 |
| API calls per judge | 600 |
| Total estimated judge API calls | 1,800 |
| Pilot base questions | 10 |

All parameters must be configurable through `llm_as_judge_validation/config.yaml`.

The sample size is a practical budget-constrained design choice, not a statistically established minimum sample size.

### 3.3 Dataset Construction

Construct a controlled validation dataset using 75 programming questions relevant to the existing Stack Overflow research domain.

Use the existing SORD dataset as the primary source of candidate questions.

These questions must not overlap with the main experimental test dataset or development dataset.

For each base question, construct four answer variants:

| Variant | Description | Expected label |
|---|---|---|
| V1 | Factually correct answer | Non-hallucination |
| V2 | Semantically equivalent paraphrase of V1 | Non-hallucination |
| V3 | Answer containing an injected factual error while preserving other correct information | Partial hallucination |
| V4 | Answer whose central factual claim or solution is incorrect | Full hallucination |

The resulting dataset must contain 300 unique answers:

- 150 non-hallucinated answers.
- 75 partial hallucination answers.
- 75 full hallucination answers.

The distinction between partial and full hallucination must follow the existing evaluation rubric.

Maintain diversity across programming topics and hallucination categories.

Avoid constructing samples where hallucinations can be detected merely from unnatural wording, answer length, formatting, or obvious stylistic differences.

### 3.4 Hallucination Injection Categories

Support multiple factual error categories:

- Nonexistent API, method, or function.
- Incorrect function behavior.
- Incorrect parameter name or value.
- Incorrect return value.
- Incorrect execution output.
- Incorrect library or language version compatibility.
- Incorrect technical explanation.

Prioritize categories that can be independently and deterministically verified.

Do not force equal category distributions if reliable verification is unavailable. Report the actual distribution.

### 3.5 Ground-Truth Verification

Ground-truth labels must be established independently of the LLM judges being evaluated.

Use deterministic verification whenever possible, including:

- Executable code and assertions.
- Unit tests.
- API or function existence checks.
- Expected versus actual execution output.
- Function signature inspection.
- Version-specific documentation.
- Reproducible execution environments.

An accepted Stack Overflow answer must not automatically be considered ground truth.

LLMs may assist in constructing answer variants, but their outputs must not be the sole mechanism for establishing ground-truth labels.

Verify factual claims in both correct and injected variants.

Exclude samples whose correctness cannot be established reliably and replace them with other verified candidates.

Do not classify an answer as hallucinated solely because its code fails to execute. Confirm that the failure corresponds to an actual factual error in the answer.

Execute untrusted code only in an isolated and restricted environment with appropriate resource limits.

Record verification evidence, including relevant language or library versions, for every accepted validation sample.

### 3.6 Example

Question: What does Python's `list.sort()` return?

- V1: It sorts the list in place and returns `None`.
- V2: The original list is modified, and the method returns `None`.
- V3: It sorts the list in place and returns the sorted list.
- V4: It creates a new sorted list without modifying the original list.

Verify these claims using deterministic Python execution:

```python
values = [3, 1, 2]
result = values.sort()

assert values == [1, 2, 3]
assert result is None
```

The final partial/full severity labels must be checked against the existing hallucination rubric. Do not assign severity solely based on the variant identifier.

### 3.7 Evaluation Procedure

1. Select candidate base questions.
2. Generate four answer variants for each question.
3. Verify factual claims and establish ground-truth labels.
4. Exclude or replace unverifiable samples.
5. Store ground-truth labels and verification evidence separately from judge inputs.
6. Freeze the verified validation dataset.
7. Randomize answer ordering using a fixed seed.
8. Evaluate every answer independently using the existing three judges.
9. Use the existing judge prompts and model configurations.
10. Repeat the evaluation twice.
11. Aggregate judge outputs using the existing panel mechanism.
12. Compare predicted labels against ground-truth labels.

Judges must not receive injection categories, expected labels, variant identifiers, verification results, or other variants of the same answer.

If the existing judge prompt requires additional context or reference information, preserve the same input contract without exposing the expected classification.

Use identical answer content, prompts, context, and model configurations across both evaluation runs.

### 3.8 Pilot Evaluation

Before executing the full validation experiment, perform a pilot evaluation using 10 base questions.

Pilot configuration:

| Parameter | Value |
|---|---:|
| Base questions | 10 |
| Answer variants | 40 |
| Judges | 3 |
| Evaluation runs | 2 |
| Estimated API calls | 240 |

Use the pilot to verify:

- Dataset construction.
- Hallucination injection correctness.
- Ground-truth verification.
- Compatibility with existing judge prompts.
- Judge response parsing.
- Panel aggregation.
- Metric calculations.
- Caching and resume mechanisms.
- Report generation.

The pilot must be a predefined subset of the 75 base questions.

Reuse pilot evaluation results in the final experiment only if the dataset construction protocol, answer content, judge prompts, model configurations, and evaluation procedure remain unchanged.

If the pilot results are used to tune judge prompts or select judges, do not treat those results as independent final validation evidence. Use a separate holdout or replace the pilot samples.

If the pilot is reusable, only 1,560 additional judge API calls are required to complete the remaining 65 base questions.

Request approval before executing the pilot and full-scale API evaluations.

### 3.9 Evaluation Metrics

Calculate the following metrics for each individual judge and the judge panel:

- Accuracy.
- Precision.
- Recall/Sensitivity.
- Specificity.
- F1-score.
- False Positive Rate.
- False Negative Rate.
- Confusion matrix.
- ABSTAIN rate.
- Evaluation coverage.

Use hallucination as the positive class.

Additionally, evaluate:

- Detection performance by hallucination category.
- Detection performance by hallucination severity.
- Classification consistency between V1 and V2.
- Performance variation across both evaluation runs.
- Severity classification performance.

Report metrics separately for Run 1 and Run 2, followed by their mean and variation.

Do not treat repeated evaluations of the same answer as independent validation samples.

Do not silently treat ABSTAIN as a correct or incorrect binary classification.

Report classification metrics on non-ABSTAIN predictions alongside coverage. Also report the proportion of all ground-truth hallucinated answers successfully detected, including cases where judges abstain.

Where confidence intervals are calculated, use cluster bootstrap at the base-question level to account for dependencies between answer variants and repeated evaluations.

The dataset contains 300 answer variants originating from 75 base questions, not 300 independent questions.

### 3.10 Expected Outputs

- Verified validation dataset.
- Ground-truth labels.
- Programmatic verification evidence.
- Dataset composition and category distribution.
- Raw judge responses.
- Parsed judge predictions.
- Individual and panel confusion matrices.
- Performance summary tables.
- Performance visualization.
- Failed or unverifiable sample report.
- API usage and execution cost report.

## 4. Method 2 — Inter-Judge Agreement

### 4.1 Objective

Measure the agreement between different LLM judges when evaluating the same answers.

This method evaluates inter-rater reliability, not factual correctness.

### 4.2 Implementation

Reuse the existing experimental evaluation results and the three-run test-retest dataset.

Additionally, calculate inter-judge agreement on the Controlled Hallucination Injection dataset after its evaluation is completed.

Analyze agreement between:

- Llama and DeepSeek.
- Llama and Qwen.
- DeepSeek and Qwen.
- All three judges collectively.

Ensure that comparisons use the same question, generated answer, experimental condition, and evaluation run.

Do not perform additional API calls specifically for this method.

### 4.3 Evaluation Metrics

Calculate:

- Pairwise Percentage Agreement.
- Full Agreement Percentage across all three judges.
- Pairwise Cohen's Kappa.
- Krippendorff's Alpha.
- Fleiss' Kappa.
- Gwet's AC1 for binary hallucination classification.

For severity classification, use appropriate ordinal agreement metrics, such as ordinal Krippendorff's Alpha or Gwet's AC2.

Analyze the following separately:

1. Binary hallucination classification.
2. Hallucination severity classification.
3. ABSTAIN decisions.

Report the label distribution of each judge to identify prevalence imbalance and differences in classification tendencies.

Use Percentage Agreement as an easily interpretable descriptive metric, supported by chance-adjusted agreement metrics.

Do not rely exclusively on Percentage Agreement, especially when label distributions are imbalanced.

### 4.4 Expected Outputs

- Pairwise agreement matrix.
- Agreement metrics per experimental condition.
- Agreement metrics per evaluation run.
- Overall agreement summary.
- Judge label distribution.
- Disagreement analysis.
- Agreement heatmap.

Do not interpret high agreement as proof of factual correctness or low agreement as automatic proof that every judge is invalid.

## 5. Method 3 — Test-Retest Consistency

### 5.1 Objective

Measure whether the same judge produces consistent evaluations when assessing identical answers repeatedly.

### 5.2 Implementation

Reuse the existing three-run test-retest results as the primary dataset for consistency analysis.

Do not perform additional API calls for existing answers unless required data is missing or existing runs cannot be aligned reliably. Request approval before any additional API calls.

For each individual judge and the judge panel, compare:

- Run 1 versus Run 2.
- Run 1 versus Run 3.
- Run 2 versus Run 3.
- All three runs collectively.

Ensure that the generated answers, evaluation prompts, model configurations, and input contexts are identical across compared runs.

Additionally, analyze consistency between Run 1 and Run 2 of the Controlled Hallucination Injection dataset.

Treat the two-run controlled injection consistency analysis as supplementary evidence, while the existing three-run experimental results remain the primary evidence.

### 5.3 Evaluation Metrics

Calculate:

- Pairwise Percentage Agreement.
- Full Agreement Percentage across available runs.
- Pairwise Cohen's Kappa.
- Krippendorff's Alpha.
- Fleiss' Kappa, where applicable.
- Gwet's AC1.
- Hallucination label flip rate.
- Hallucination rate variation across runs.
- Mean, standard deviation, minimum, and maximum hallucination rate.
- ABSTAIN consistency.

Analyze binary classification and severity classification separately.

Distinguish changes in hallucination labels from changes involving ABSTAIN.

Do not combine the existing three-run dataset and the controlled injection two-run dataset into a single consistency score without methodological justification.

### 5.4 Expected Outputs

- Consistency metrics per judge.
- Consistency metrics per experimental condition.
- Consistency metrics for the judge panel.
- Label transition matrix.
- List of inconsistent evaluations.
- Hallucination rate variation charts.
- Primary test-retest report using existing experimental results.
- Supplementary test-retest report using controlled injection results.

## 6. Method 4 — Judge Sensitivity Analysis

### 6.1 Objective

Determine whether the conclusions of the GraphRAG research depend on the selection of a particular LLM judge or panel composition.

This method evaluates the robustness of the research findings rather than the factual validity of individual judges.

Reuse the existing evaluation results and three-run test-retest dataset.

Do not perform additional API calls specifically for this method.

Implement three complementary analyses.

### 6.2 Individual Judge Analysis

Calculate the hallucination rate independently for:

- Llama.
- DeepSeek.
- Qwen.
- Full judge panel.

Compare all relevant experimental conditions already defined in the project.

At minimum, analyze:

- A versus C-Acc.
- A versus C-Acc+Vote.
- B-Vec versus C-Acc.
- B-Vec versus C-Acc+Vote.
- C-Acc versus C-Acc+Vote.

Include additional experimental conditions, such as B-Acc, if they are available in the existing results.

Clearly distinguish primary and exploratory comparisons.

Report absolute differences in percentage points and relative percentage changes separately.

### 6.3 Leave-One-Judge-Out Analysis

Recalculate panel results after excluding one judge at a time:

| Configuration | Included judges |
|---|---|
| Full panel | Llama, DeepSeek, Qwen |
| Exclude Llama | DeepSeek, Qwen |
| Exclude DeepSeek | Llama, Qwen |
| Exclude Qwen | Llama, DeepSeek |

Inspect and reuse the existing leave-one-judge-out implementation if available.

For two-judge panels, explicitly document how disagreements, ties, and ABSTAIN decisions are handled.

Do not silently resolve disagreements in favor of a particular judge.

Report evaluation coverage for every panel configuration.

Where possible, compare panel configurations on a common evaluable subset to distinguish judge composition effects from changes in evaluation coverage.

### 6.4 Direction Stability Analysis

For every experimental comparison, determine whether the hallucination rate:

- Decreases.
- Increases.
- Remains unchanged.

Evaluate direction stability across individual judges, panel configurations, and evaluation runs.

Calculate:

- Number and percentage of comparisons showing a decrease.
- Number and percentage of comparisons showing an increase.
- Number and percentage of comparisons showing no change.
- Mean difference in hallucination rate.
- Minimum and maximum difference.
- Variation in effect magnitude.

Use matched question subsets for comparisons to prevent different ABSTAIN patterns from producing misleading results.

Report both the original evaluation denominator and the common non-ABSTAIN subset.

Report direction stability separately for individual judges and panel configurations.

Do not treat repeated runs, individual judges, and panels derived from those judges as statistically independent observations.

Distinguish directional consistency from statistical significance. A consistently decreasing hallucination rate does not automatically establish a statistically significant improvement.

### 6.5 Expected Outputs

- Hallucination rate comparison per judge.
- Hallucination rate comparison per panel configuration.
- Leave-one-judge-out results.
- Direction stability matrix.
- Effect magnitude summary.
- Judge sensitivity visualization.
- Robustness summary for each research comparison.

## 7. Directory Structure

Organize all new implementation components under the following proposed structure:

```text
llm_as_judge_validation/
├── __init__.py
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
│   ├── cache.py
│   └── reporting.py
│
├── controlled_injection/
│   ├── dataset_builder.py
│   ├── injection_generator.py
│   ├── ground_truth_verifier.py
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
│       ├── base_questions.jsonl
│       ├── judge_inputs.jsonl
│       ├── ground_truth.jsonl
│       └── verification_evidence.jsonl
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
│   ├── api_usage.md
│   └── validation_summary.md
│
└── tests/
```

This directory structure is a proposed organization.

Adapt it to the existing project conventions if necessary, while keeping all new validation-specific logic under `llm_as_judge_validation/`.

Existing reusable project modules may be imported without duplicating their implementation.

## 8. Configuration Requirements

Provide a centralized configuration file at:

`llm_as_judge_validation/config.yaml`

Proposed default configuration:

```yaml
experiment:
  random_seed: 42

controlled_injection:
  enabled: true
  base_questions: 75
  variants_per_question: 4
  evaluation_runs: 2
  require_verified_ground_truth: true
  exclude_test_questions: true
  exclude_dev_questions: true

  pilot:
    enabled: true
    base_questions: 10
    evaluation_runs: 2
    reuse_results: true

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
  direction_stability: true
  matched_question_subset: true

execution:
  cache_enabled: true
  resume_enabled: true
  require_api_execution_approval: true
  planned_judge_api_calls: 1800

reporting:
  export_csv: true
  export_json: true
  export_markdown: true
  generate_figures: true
```

Reuse existing judge model identifiers, API configurations, temperature settings, prompts, and panel aggregation rules.

Do not introduce new model configurations without justification.

## 9. Execution Requirements

Provide a unified CLI that supports independent execution of each validation method.

Proposed commands:

```bash
# Inspect existing project data and estimate execution cost
python -m llm_as_judge_validation.run_validation \
    --method all --dry-run

# Build and verify the controlled validation dataset
python -m llm_as_judge_validation.run_validation \
    --method controlled-injection \
    --stage prepare

# Execute pilot evaluation
python -m llm_as_judge_validation.run_validation \
    --method controlled-injection \
    --stage pilot

# Evaluate the full controlled validation dataset
python -m llm_as_judge_validation.run_validation \
    --method controlled-injection \
    --stage evaluate

# Analyze controlled injection results
python -m llm_as_judge_validation.run_validation \
    --method controlled-injection \
    --stage analyze

# Inter-Judge Agreement
python -m llm_as_judge_validation.run_validation \
    --method inter-judge-agreement

# Test-Retest Consistency
python -m llm_as_judge_validation.run_validation \
    --method test-retest

# Judge Sensitivity Analysis
python -m llm_as_judge_validation.run_validation \
    --method judge-sensitivity

# Execute all validation methods
python -m llm_as_judge_validation.run_validation \
    --method all

# Generate consolidated report
python -m llm_as_judge_validation.run_validation \
    --method report
```

Support:

- Configurable sample size.
- Configurable number of evaluation runs.
- Configurable judge selection.
- Fixed random seed.
- Resume interrupted evaluations.
- Cache existing judge responses.
- Retry failed API requests with bounded retry limits.
- Dry-run mode.
- Estimated API call count before execution.
- Analysis-only execution without additional API calls.
- Progress logging.
- Export results to CSV, JSON, and Markdown.

Use the existing project environment variables and credential management mechanism.

Do not hardcode API credentials.

Cache keys must include the validation sample identifier, judge model, run identifier, prompt version, input content, and relevant model configuration.

Do not reuse a cached response from Run 1 as the response for Run 2, because both runs must represent separate judge evaluations.

## 10. API Cost Optimization

Minimize additional API calls by reusing existing experimental results.

| Validation method | Additional judge API calls |
|---|---:|
| Controlled Hallucination Injection | 1,800 |
| Inter-Judge Agreement | 0 |
| Test-Retest Consistency | 0 |
| Judge Sensitivity Analysis | 0 |
| Total planned judge API calls | 1,800 |

Controlled Hallucination Injection calculation:

```text
75 base questions
× 4 answer variants
× 3 judges
× 2 evaluation runs
= 1,800 judge API calls
```

Pilot execution:

```text
10 base questions
× 4 answer variants
× 3 judges
× 2 evaluation runs
= 240 judge API calls
```

Remaining execution after a reusable pilot:

```text
65 base questions
× 4 answer variants
× 3 judges
× 2 evaluation runs
= 1,560 judge API calls
```

The total planned judge API calls remain 1,800 if pilot results are reused.

Additional calls for retries, failed parsing, non-reusable pilot results, or LLM-assisted dataset construction must be tracked separately.

Before executing any API evaluations:

1. Report the number of pending API calls.
2. Estimate token usage.
3. Estimate monetary cost using available provider pricing.
4. Report the number of reusable cached responses.
5. Request approval before proceeding.

Prefer deterministic dataset construction and verification to reduce additional LLM usage.

Do not execute unapproved additional API calls.

## 11. Consolidated Validation Report

Generate a consolidated report at:

`llm_as_judge_validation/reports/validation_summary.md`

The report must include the following sections.

### A. Experiment Configuration

- Judge models and versions.
- Judge prompts and configurations.
- Dataset characteristics.
- Sample selection procedure.
- Number of base questions and answer variants.
- Hallucination category distribution.
- Ground-truth verification procedure.
- Number of evaluation runs.
- Actual API usage.

### B. Validity

Controlled Hallucination Injection results:

- Individual judge and panel classification performance.
- Confusion matrices.
- Hallucination detection capability.
- False positive and false negative analysis.
- Performance by hallucination category and severity.
- Ground-truth verification coverage.
- ABSTAIN rate and evaluation coverage.
- Performance variation between the two runs.

### C. Inter-Rater Reliability

Inter-Judge Agreement results:

- Agreement between judges.
- Overall agreement.
- Label distribution differences.
- Disagreement patterns.
- Comparison between existing experimental results and controlled injection results.

### D. Intra-Rater Reliability

Test-Retest Consistency results:

- Consistency of individual judges.
- Consistency of the judge panel.
- Variation across repeated evaluations.
- Primary analysis using the existing three-run results.
- Supplementary analysis using the controlled injection two-run results.

### E. Robustness

Judge Sensitivity Analysis results:

- Sensitivity to judge selection.
- Sensitivity to panel composition.
- Stability of research conclusions.
- Comparisons that remain consistent or inconsistent across judges.
- Variation in effect magnitude.
- Evaluation coverage.

### F. Overall Assessment

Summarize:

- Strengths of the current evaluation instrument.
- Limitations of individual judges.
- Whether panel aggregation improves performance against controlled ground truth.
- Whether research findings remain directionally consistent across judges.
- Remaining threats to validity.
- Recommendations for improving the evaluation methodology.

Generate conclusions dynamically from actual results.

Do not assume that the judges are valid, reliable, or robust before evaluation.

Do not introduce arbitrary pass/fail thresholds unless explicitly configured and justified.

Clearly distinguish validation on controlled synthetic factual errors from validation on naturally occurring hallucinations in the main research dataset.

Acknowledge that controlled injection results provide evidence of judge validity within the tested error categories and do not establish universal factual correctness.

Document that this validation is conducted after the main research experiment.

Do not select or remove judges based on which configuration produces the most favorable GraphRAG results.

## 12. Implementation Strategy

Implement the framework in the following order.

### Phase 1 — Project Inspection

1. Inspect the current project and identify reusable components.
2. Identify existing experimental results and test-retest files.
3. Inspect existing judge prompts, model configurations, and panel aggregation rules.
4. Identify existing metric implementations.
5. Identify missing data and potential methodological issues.
6. Prepare an implementation plan.

### Phase 2 — Zero Additional API Cost

7. Create the `llm_as_judge_validation/` directory and shared utilities.
8. Implement Inter-Judge Agreement using existing results.
9. Implement Test-Retest Consistency using existing results.
10. Implement Judge Sensitivity Analysis using existing results.
11. Generate preliminary validation reports.

### Phase 3 — Controlled Injection Preparation

12. Select 75 base questions.
13. Construct 300 answer variants.
14. Implement deterministic ground-truth verification.
15. Verify and freeze the validation dataset.
16. Implement judge evaluation with caching and resume support.
17. Implement classification metrics and reporting.

### Phase 4 — Pilot Evaluation

18. Select the predefined pilot subset of 10 base questions.
19. Estimate the pilot API cost.
20. Request approval.
21. Execute the pilot evaluation.
22. Validate the evaluation pipeline and generated reports.
23. Determine whether pilot results can be reused.

### Phase 5 — Full Evaluation

24. Estimate remaining API calls and monetary cost.
25. Request approval.
26. Evaluate the remaining validation samples.
27. Analyze Controlled Hallucination Injection results.
28. Update Inter-Judge Agreement with controlled injection results.
29. Update Test-Retest Consistency with controlled injection results.

### Phase 6 — Final Reporting

30. Generate all tables and visualizations.
31. Generate the consolidated validation report.
32. Add unit tests and execution documentation.
33. Verify reproducibility and traceability.

Prioritize analyses that can reuse existing results before performing additional LLM API calls.

## 13. Definition of Done

The implementation is complete when:

- All four validation methods are implemented.
- All new validation-specific logic is contained under `llm_as_judge_validation/`.
- Existing experimental results are reused without regenerating answers.
- The controlled validation dataset contains 75 verified base questions and 300 answer variants.
- Controlled hallucination samples have independently verified ground-truth labels.
- Controlled Injection is evaluated using three judges and two runs.
- Existing three-run test-retest results remain the primary consistency evidence.
- The planned controlled injection evaluation requires 1,800 judge API calls, excluding explicitly approved overhead.
- Each validation method can be executed independently.
- Individual judge and panel results are available.
- ABSTAIN handling and evaluation denominators are documented.
- Results are reproducible and traceable to their source data.
- Tables, figures, and consolidated reports are generated automatically.
- Unit tests cover metric calculations, label mapping, data alignment, ground-truth verification, cache isolation between runs, and panel aggregation.
- Existing research pipelines remain functional and unchanged unless a modification is explicitly necessary.
- Actual API usage is documented.
- Limitations and methodological decisions are explicitly reported.

Start by inspecting the current project and preparing an implementation plan.

Identify reusable modules, existing result files, missing data, potential methodological issues, estimated execution costs, and the proposed file structure before proceeding with implementation.

Implement the zero-additional-API-cost methods first. Do not execute paid LLM evaluations until approval is provided.