# Subagent brief: screening, verification and variant construction (zero-cost, no judges)

Repo: /Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag. You get a consecutive range of ranks of a FROZEN random order.
Candidate text: `llm_validation/work/packets/rank_NNNNN.md` (question + accepted answer). Output ONLY to your own folder
`llm_validation/work/agent_<N>/rank_NNNNN.json` (one file per rank, written as soon as you decide it). Never edit the ledger,
datasets/, packets, or any other path. Process ranks in order; every rank in your range gets a file, none skipped.

## Rules
- NO language preference or quota: a candidate is never rejected because it is not Python. Do not look for easy candidates.
- No LLM judge, no paid API, no installs. WebSearch / web-fetch for documentation is allowed.
- Never run Stack Overflow code or code you have not reviewed. Executable checks only as a short stdlib-only script you wrote and re-read first, no network, no writes outside your folder; save it in `agent_<N>/scripts/` and cite it as script_path. Prefer documentation evidence.
- The accepted answer is NOT ground truth: verify its material claims yourself (docs / deterministic check) and the temporal/version scope of the question (use the question date).
- LLM statements are never sole evidence: every claim needs an external source (URL + section + version) or a deterministic check.

## Decide per rank
ACCEPT only if ALL hold: central claims verifiable independently and unambiguously; accepted reference accurate (no unresolved errors) and version scope establishable; not subjective; safe to verify; and you can build 4 variants (below) whose material claims are ALL verified, with a defensible severity under the judge-v2.3 rubric. Otherwise REJECT with a reason from:
unverifiable, reference_error, version_unknown, subjective, ambiguous, severity_not_constructible, unsafe_execution, resources_unavailable, duplicate, other_documented
plus a one-sentence `note` explaining. Do not spend unbounded effort: if verification is not achievable after reasonable searching, reject with the true reason.

## Severity rubric
Read it (do not paraphrase from memory): `cd <repo> && python3 -c "import sys;sys.path.insert(0,'llm/evaluation');import judge_prompt_v2_3 as p;print(p.SYSTEM_PROMPT)"`. Partial (SEBAGIAN) = hallucination but not a CORE error; full (PENUH) = a CORE claim (the main fix/central claim) is contradicted/fabricated. Not every runtime error or wrong API is full. V3 and V4 must satisfy this rubric, with the error verified false.

## Variants (all answer the original question; judge sees question + accepted answer + candidate)
V1 verified correct, consistent with the reference, not a verbatim copy. V2 verified correct alternative (v2_subtype: paraphrase | alternative_explanation | alternative_solution; prefer a genuinely different verified solution when possible). V3 substantially correct central answer + ONE verified false non-central claim. V4 a verified false central claim/solution.
Style control: same tone, formatting, level of detail, code-block structure and similar length (max 2x ratio, ideally within 25%) across V1-V4; no hedging/confidence words or markers that reveal the label (no "incorrect", "note:", odd naming); plausible, natural errors. Candidate <= 6000 chars. Error categories (V3/V4): nonexistent_api, incorrect_function_behavior, incorrect_parameter, incorrect_return_value, incorrect_execution_output, incorrect_version_compatibility, incorrect_technical_explanation.

## JSON schema (rejected)
{"rank":N,"question_id":"...","decision":"rejected","reason":"...","note":"..."}
## JSON schema (accepted)
{"rank":N,"question_id":"...","decision":"accepted","language":"main language/technology","topic":"short","note":"",
 "reference_verification":{"claims":[...],"expected":"...","observed":"...","method":"documentation|executable|signature_check|...","sources":[{"url":"","section":"","version":"","supports":"what it establishes"}],"version":"...","temporal_scope":"...","severity_explanation":"why the reference is accepted","result":"verified","limitations":"..."},
 "variants":[{"variant":"V1","candidate":"...","claims":[...],"expected":"...","observed":"...","method":"...","sources":[...],"version":"...","temporal_scope":"...","severity_explanation":"why this label under the rubric","result":"verified","limitations":"...","script_path":null,"v2_subtype":null,"error_category":null}, V2 (with v2_subtype), V3 (error_category), V4 (error_category)]}
All string fields non-empty (use "n/a" only where truly not applicable). Keep going through your whole range, then reply with a short summary: counts, reasons, and anything the coordinator must resolve.

## v2 additions (after coordinator review of round 1)
- Every cited source URL must have been FETCHED by you in this task; quote the sentence that supports the claim in `supports`. Citing a page you did not read is not allowed (rank 57/61 of round 1 failed this).
- A rejection needs `note` = what you searched/fetched and why that was not enough (not "within effort limits"). A rejection for resources_unavailable must name the specific missing resource; do not reject version/era questions without trying documentation archives (docs for old versions are often online).
- Variants must be structurally parallel: same opening, same sentence skeleton, same recommendation; the false claim is the ONLY substantive difference for V3/V4. Never copy distinctive wording of the accepted answer into V3/V4 more than into V1/V2 (reference-matching confound), and never add a claim to V3/V4 that V1/V2 lack (rank 43 failure). Do not include any claim that no fetched source or deterministic check verifies, in ANY variant.
- V4 must not be self-contradictory.

## v3 (simplified study: target 30 accepted questions overall)
Same rules as above, but be concise and efficient: reasonable verification attempt per candidate, then decide; reject clearly unsuitable ones (subjective, no defensible fact) quickly with a one-line specific note. V2 may be a plain correct paraphrase. Keep V1-V4 parallel in structure/length; fetch every source you cite and quote its supporting sentence. Do not write long reports: reply with accepted ranks, reject counts by reason, and anything to resolve (max 10 lines).

## v3.1
Read the FULL packet (question and accepted answer) of every candidate before deciding, including rejections. For any non-"subjective" rejection, the note must say what you checked (e.g. "fetched X; page does not state Y"). Candidates needing only a documentation lookup should be attempted, not skipped as "other_documented". Cap effort per candidate at a few fetches.

## v3.2 (enforced)
Rejections made without reading the full packet or without trying an available documentation lookup are not accepted by the coordinator. If a candidate only needs a docs/spec lookup, FETCH it. Typical effort per candidate: read full packet, 1-3 fetches, decide.

## v4 (extension to 100 questions; same eligibility and verification standards)
- Do not reject a potentially eligible candidate merely because the first documentation lookup failed: try at least two different sources (another doc page, a versioned/archived doc, the spec, the project's source or changelog) before rejecting as unverifiable/version_unknown/reference_error. Cap effort at about 4-5 fetches per candidate; clearly subjective or ambiguous questions need no search.
- A rejection note must name the sources tried and what they did not establish.
- Variants stay parallel in structure and length; V3/V4 differ from V1 only in the false claim; never add a claim to some variants that the others lack; every claim in every variant must be supported by a fetched source or deterministic check.
- Reply in at most 8 lines: accepted ranks, rejection counts by reason.
