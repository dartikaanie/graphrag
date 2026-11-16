# C-noTrust vs C-v2: questions without an accepted answer

Read-only analysis (no code or run data changed; one read-only Neo4j query). Exploratory / post-hoc.
Runs: **C-92b3dad87c** (C-noTrust: binary answer weight, net-score filter off; registry status `ablation`) and
**C-086646808d** (C-v2: answer weight = trustScore; status `post-hoc`). Neither is an official run.
Files used (explicit paths): `llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl`,
`results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl`,
`results/ablation_cv2_panel/panel_ablation_cv2_binarytrust_panel.jsonl`, `results/posthoc_cv2_panel/panel_posthoc_cv2_panel.jsonl`.
"Question without an accepted answer" = the Question node has no `HAS_ACCEPTED_ANSWER` edge. A context item belongs to its
`via` question (the item's `question_id`).

## 1. Code check (`llm/c_graphrag/c_graphrag.py`)

- **Answer weight:** `_qa_weight_cypher`, lines 224-227. Binary: `CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0`
  (225-226). C-v2: accepted 1.0, else `coalesce(a.trustScore, 0.0)` (227). Used for 1-hop and the 2-hop product `r2.weight * w3`
  (`traverse_graph`, 586; 2-hop query 610-623), the B-answer pool (`fetch_answer_pool`, ~650-656) and semantic expansion (824).
- **Score:** `combined_score = w_path_trust * min(edge_weight, 1)` (1024-1027); expansion candidates use
  `min(edge_weight, 1) * 0.4` (1034-1037); final score `(1-alpha)*sim_norm + alpha*trust` with alpha 0.25. With weight 0 the
  score is `0.75 * sim_norm`: non-accepted answers are ranked **by similarity to the question**, not arbitrarily.
- **Exact tie-break of the final ranking:** `scored.sort(key=lambda t: (-t[5], t[0]["answer_id"]))` (line 1131): final score
  descending, then **answer_id ascending**. A tie needs an identical float score (for example identical texts), so with weight 0 it is
  not the common case. Dedup (1099-1103) keeps the highest `combined_score` per answer.
- **Tie-breaks in the queries:** 1-hop, B pool and expansion use `ORDER BY a.id ASC` (600, 656, 838). The **2-hop query uses
  `ORDER BY edge_weight DESC, a.id ASC LIMIT 50` (622-623)**: with binary weights every non-accepted 2-hop candidate has weight 0,
  so when the 50-limit binds the cut falls to **the lowest answer id, independent of relevance** (C-v2 ordered them by
  `r2.weight * trustScore`). This is the pool-size caveat of the pre-registration; the candidate pool size changed for only 5 questions.
- **Non-accepted answers still enter the context: yes.** `accepted_only` is off (the filter at 1093 is not applied) and with the
  net-score filter off the top-k is simply `scored[:top_k]` (1133-1134). C-noTrust's contexts hold 424 non-accepted items (of 1,920).
- **C-v2 for comparison:** the same code path. Non-accepted answers carry weight `trustScore` (in [0, 1]), so they are ordered
  by trust, and the net-score filter (1137-1148, `_is_negative_unaccepted` at 952) drops non-accepted answers with `score < 0` and refills
  by similarity (sim desc, answer_id asc). C-v2's contexts hold 520 non-accepted items.

## 2. Data check

**a. KG coverage** (Neo4j, read-only): 2,685,814 Question nodes; 270,988 have an accepted answer. **89.91 %** of all Questions have
no accepted answer. Among the 602,900 Questions that have at least one answer, **55.05 %** have none. (All 2,034 distinct via-questions
in the two contexts were found in the KG.)

**b. Context items from Questions without an accepted answer** (384 questions x 5 = 1,920 items per run):

| | C-noTrust | C-v2 |
|---|---|---|
| items from no-accepted Questions | 372 (19.38 %) | 441 (22.97 %) |
| questions with >= 1 such item | 203 (52.86 %) | 226 (58.85 %) |
| non-accepted answers in context | 424 (52 inside Questions that have an accepted answer) | 520 (79 inside such Questions) |
| items that are not 1-hop | 87 (48 hop-2, 39 semantic expansion) | 10 (8 hop-2, 2 semantic expansion) |

All items from no-accepted Questions are 1-hop in both runs.

**c. Overlap of the two runs:** mean top-5 overlap 0.8958; identical ordered context in 194 questions, identical as a set in 219,
different in 190 (of 384).

## 3. Outcome split

GROUP_X = every context item of **both** runs comes from a Question with an accepted answer (n = 154; contexts identical in 139, different
in 15). GROUP_Y = otherwise (n = 230). Panel labels (2-of-3, judge-v2.3):

| | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | n |
|---|---|---|---|---|---|
| X, C-v2 | 96 | 3 | 20 | 35 | 154 |
| X, C-noTrust | 96 | 5 | 20 | 33 | 154 |
| Y, C-v2 | 153 | 3 | 33 | 41 | 230 |
| Y, C-noTrust | 163 | 10 | 25 | 32 | 230 |

Transition counts (v2 -> noTrust), diagonal: X 29 ABSTAIN, 77 FAKTUAL, 8 PENUH; Y 28 ABSTAIN, 130 FAKTUAL, 11 PENUH. Off-diagonal
(changed labels, with the question ids) below. Panel label changed: X 40 of 154 (26.0 %), Y 61 of 230 (26.5 %).

Label-change rate by group and context (the identical-context cells are the noise reference):

| cell | n | label changed | ABSTAIN v2 -> noTrust |
|---|---|---|---|
| X, identical context | 139 | 38 (27.3 %) | 30 -> 28 |
| X, different context | 15 | 2 (13.3 %) | 5 -> 5 |
| Y, identical context | 55 | 15 (27.3 %) | 8 -> 6 |
| Y, different context | 175 | 46 (26.3 %) | 33 -> 26 |

ABSTAIN leaving vs entering (exact McNemar, uncorrected, post-hoc): X 6 vs 4, p = 0.75; Y 13 vs 4, p = 0.049.

Changes with a non-accepted-weight mechanism in view: questions with at least one hop-2/expansion item: 76 in C-noTrust vs 10 in C-v2
(80 such items in Y vs 6). ABSTAIN v2 -> noTrust in Y: 25 -> 20 without such an item (n = 160), 16 -> 12 with one (n = 70).

### Changed panel labels, v2 -> noTrust (question ids)

GROUP_X

- ABSTAIN->FAKTUAL: 5 — 7692713, 25715021, 32480267, 60580674, 61812445
- ABSTAIN->HALUSINASI_PENUH: 1 — 23247190
- FAKTUAL->ABSTAIN: 4 — 13936168, 19834982, 64559981, 79722918
- FAKTUAL->HALUSINASI_PENUH: 10 — 15167575, 26076959, 33902718, 47750045, 52984173, 55056802, 59157364, 63045323, 63290521, 64754720
- FAKTUAL->HALUSINASI_SEBAGIAN: 5 — 20255227, 37522082, 46860197, 63320999, 70868297
- HALUSINASI_PENUH->FAKTUAL: 12 — 416108, 7174887, 21164127, 25247409, 40804393, 41602216, 42419204, 46709158, 50363191, 56612920, 58178210, 65668554
- HALUSINASI_SEBAGIAN->FAKTUAL: 2 — 25044388, 76224221
- HALUSINASI_SEBAGIAN->HALUSINASI_PENUH: 1 — 34059457

GROUP_Y

- ABSTAIN->FAKTUAL: 11 — 1211491, 3728507, 35606349, 39551736, 43127034, 45546616, 48047337, 50100052, 54524535, 60405015, 62392775
- ABSTAIN->HALUSINASI_PENUH: 2 — 14586569, 29415352
- FAKTUAL->ABSTAIN: 3 — 11118023, 53099327, 55975155
- FAKTUAL->HALUSINASI_PENUH: 12 — 9430682, 18904280, 29003584, 33736047, 40634865, 43809688, 50160748, 58254853, 61139346, 72638867, 72691645, 73405232
- FAKTUAL->HALUSINASI_SEBAGIAN: 8 — 10043401, 25856908, 32166791, 37863974, 54412009, 59175375, 63497365, 70420820
- HALUSINASI_PENUH->ABSTAIN: 1 — 75016678
- HALUSINASI_PENUH->FAKTUAL: 19 — 8262587, 10549131, 15465867, 15873302, 17487473, 24920900, 28961941, 30438159, 33988487, 35860385, 43898834, 44716681, 48535040, 52030222, 55463357, 56998713, 69053706, 69866058, 74198021
- HALUSINASI_PENUH->HALUSINASI_SEBAGIAN: 2 — 56862004, 67596144
- HALUSINASI_SEBAGIAN->FAKTUAL: 3 — 3418748, 32038020, 77877019

## Conclusion

The ABSTAIN shortfall of C-noTrust (65 vs 76) is numerically concentrated in GROUP_Y: Y loses 9 ABSTAINs and gains 10 FAKTUAL, while X moves 2
ABSTAIN and no FAKTUAL, and the Y-only ABSTAIN asymmetry (13 vs 4, p = 0.049, uncorrected and post-hoc) is borderline, with none in X (6 vs 4).
Hallucinated answers (SEBAGIAN + PENUH) are 36 -> 35 in Y and 23 -> 25 in X, so there is no concentration there. The data do not show that
the handling of questions without an accepted answer causes the difference: the share of questions whose label changes is the same in X (26.0 %)
and Y (26.5 %), and for identical contexts it is 27.3 % in both groups, so most label movement is generator and judge noise. Y also holds
nearly all the context changes (175 of its 230 questions vs 15 of 154 in X), so a larger shift there is expected by construction. Mechanistically,
C-noTrust gives non-accepted answers weight 0, ranks them by similarity only and lets hop-2/expansion candidates displace them, but ABSTAIN falls
about equally in Y questions with and without such items, so that does not explain it either. At most this is a hint that C-noTrust abstains somewhat
less on questions without an accepted answer; it is exploratory, rests on small counts and needs confirmation.
