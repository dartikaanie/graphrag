# Sampling review: metadata pre-filter (proposal, nothing reconstructed)

The frozen dataset (`datasets/controlled_injection/`) is untouched. Code: `controlled_injection/prefilter.py`. No paid API call was made.

## Proposed method
Random sampling with eligibility screening (seed 42), preceded by a metadata pre-filter on SORD:
- v1: accepted answer with >= 200 chars of text (not a bare link) and fitting the judge's size cut; answer contains a code snippet or a documentation/reference link; title and tags do not match a short list of recommendation/opinion patterns.
- v2 = v1 + question contains a code snippet + accepted answer score >= 1 + answer text 200-1500 chars.
No language, framework or domain condition. Excluded splits and duplicate checks unchanged. Verification standards unchanged.

## Retrospective check on the 534 already-screened ranks (single-pass screening, labels known)
| Filter | Pass n | Accepted among pass | Accepted among fail | Accepted questions that would have been dropped |
|---|---:|---:|---:|---:|
| none | 534 | 30 (5.6%) | n/a | 0 of 30 |
| v1 | 355 | 26 (7.3%) | 4/179 (2.2%) | 4 of 30 (13%) |
| v2 | 169 | 19 (11.2%) | 11/365 (3.0%) | 11 of 30 (37%) |
Year of the question, views and answer length bands showed no useful signal; question without code snippet (1/124) and accepted-answer score <= 0 (1/112) were the clearest low-yield groups. v2 was derived from these same 534 ranks, so its retrospective rate is optimistic.

## Prospective check: 60 fresh random candidates that pass v2 (disjoint from the 534; random 20,000 eligible subset, seed 42; ~2.9% of eligible questions pass v2)
- First pass (same single-pass effort as the original screening): 6 accepted of 60 = 10%, consistent with the 11.2% retrospective figure.
- After a second documentation attempt on rejections that had no fetch: 14 accepted of 60 = 23% (lower bound); 10 rejections still have no real documentation attempt, so the upper bound is 24 of 60 = 40%.
- These are agent decisions not yet reviewed by the coordinator; in the main run about 1 in 10 agent acceptances needed edits or was dropped on review.

## Comparison with 5.6%
- Like for like (single pass): about 10-11% with v2 versus 5.6% without a filter, roughly 2x.
- The 23% figure is not comparable with 5.6%, because it includes a second pass; the original 534 ranks were also screened thinly (many rejections without lookups). The low 5.6% therefore reflects screening effort as well as question suitability.

## Selection bias
- Any acceptance rule that requires objectively verifiable claims selects verifiable questions. The pre-filter does not remove that bias; it adds a second one toward questions with code snippets, positively scored accepted answers and shorter answers (v2) or code/doc-link answers (v1).
- The existing frozen sample has no such pre-filter and its acceptance was decided by verification alone. v2 would have excluded 37% of the questions in it.
- Neither version imposes language, framework or domain restrictions.

## Options (decision for the user)
A. Keep the frozen 30 questions (no filter bias; verification-only selection). Cost: none.
B. Rebuild with v1 (small bias, modest yield gain, ~7%).
C. Rebuild with v2 (larger yield gain, larger bias toward code-bearing, well-received answers). The v2 sample already holds 14 agent-accepted candidates needing coordinator review.

## Decision (user): Option A, retain the original frozen dataset
The 30-question, 120-variant dataset, its ledger, manifest and hash (`314ec7f6...3342`) are retained unchanged. The pre-filter experiment is kept only as methodological documentation; the dataset is not rebuilt and no further sampling experiments are run.

Transparent statements for the thesis:
- Observed acceptance rate of the frozen sampling: 30 accepted of 534 inspected candidates (5.6%), screened in strict rank order from a seed-42 random order of eligible SORD questions (random sampling with eligibility screening).
- Limitations of the eligibility screening: the 504 rejections were decided partly from the packet text alone; a share of them had no complete documentation attempt (the agents' own notes say which), so the 5.6% reflects screening effort as well as question suitability. Duplicate detection used Duplicate-type links and exact/title matching only (no embedding check).
- Acceptance required objectively verifiable claims, so the dataset is biased toward verifiable questions. It is small, post hoc, and not representative of the SORD population; its results do not establish judge accuracy across SORD.
