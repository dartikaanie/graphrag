# Chapter IV facts and retrieval profile: B, C-Acc, C-Acc+Vote

Generated 2026-11-05. Read-only analysis; nothing committed, no run or registry file changed.
Scripts: `results/retrieval_profile.py`, `results/two_hop_truncation_check.py`.

**Correction to the premise:** the C-Acc+Vote run is already executed: registry entry 174, run `condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71`, 384/384 completed 2026-11-04 15:54 UTC, cost $0.2146, status `main`.
C-Acc (dashboard id C-92b3dad87c = config hash `7048606315`, manifest run_id `73719917-739d-4b90-830a-96cdda9bdd56`) has registry status `main` (reclassified from `ablation` 2026-11-04 15:13 UTC), not `official`. The official C in the registry is a different run (v4, alpha 0.5, `…95d2f39d2c`).

## Part 1

### 1. Mode selection
CLI flag `--vote-trust` (v5 only; exclusive with `--binary-trust` = C-Acc; test split also needs `--allow-main-cell`). Sets `vote_trust: true` in the config (hash `b71a886f71`) and file suffix `_votetrust`. No separate mode-name string.
```python
# c_graphrag.py:1920
parser.add_argument("--vote-trust", action="store_true", default=False, help="v5 only, C-Acc+Vote ... 0.7*accepted + 0.3*norm_log(upvote score; P99_A=46), no reputation term, net-score filter off. ...")
# :1964-1974
if args.vote_trust and args.c_retrieval_version != "v5": parser.error(...)
if args.vote_trust and args.binary_trust: parser.error("... different answer weights; pick one")
args.net_score_filter = (not (args.binary_trust or args.vote_trust)) or args.keep_net_score_filter
```

### 2. Source of trust_A
- trust_A is computed at query time from `Answer.score` in the Cypher (`_vote_norm_cypher`, `c_graphrag.py:230`). No stored property is read.
- `Answer.trustScore` still exists on the nodes (keys: `id, body, score, trustScore, isAccepted, authorReputation, trustScoreVersion`; manifest `trustScoreVersion: "v3-logscore"`). The "3-signal composite" description is not confirmed by the code, only the version label.
- Neither C-Acc nor C-Acc+Vote reads it: `_trust_col(binary or vote)` returns `null` for `answer_trust_score`, and `w_intrinsic` is pinned to 0. `test_cvote.py::test_vote_query_reads_votes_only` checks that no vote-mode query contains `trustScore`, `reputation` or `AUTHOR_TRUST`. Only C-v2 reads `trustScore`.

### 3. Neo4j `graphrag`
| Nodes | | Edges | |
|---|---|---|---|
| Question | 2,685,814 | TAG_COOCCUR | 11,841,429 |
| Answer | 725,795 | EMBED_SIM | 10,141,497 |
| Tag | 56,435 | TAGGED_WITH | 8,525,257 |
| User | 293,078 | AUTHOR_TRUST | 715,604 |
| | | HAS_ANSWER | 454,807 |
| | | HAS_ACCEPTED_ANSWER | 270,988 |
| | | IS_RELATED_TO | 151,094 |

Total: **32,100,676 edges**. User nodes and AUTHOR_TRUST edges are **not deleted**. 32,100,676 − 715,604 = 31,385,072, exactly the expected figure. HAS_ANSWER + HAS_ACCEPTED_ANSWER = 725,795 = Answer count.

### 4. Cypher
Weights (`c_graphrag.py:236`; `r` is `r3` in the 2-hop query):
```cypher
-- C-Acc
CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END
-- C-Acc+Vote
(0.7 * CASE WHEN type(r)='HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END
 + 0.3 * (CASE WHEN a.score IS NULL OR a.score <= 0 THEN 0.0
                WHEN log(1.0+a.score) >= log(1.0+46.0) THEN 1.0
                ELSE log(1.0+a.score)/log(1.0+46.0) END))
```
Queries (`traverse_graph`, lines 601-640; `{w}` is the weight above):
```cypher
-- 1-hop
UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {id: anchor_id})-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
WHERE NOT a.id IN $exclude_a
RETURN anchor_id AS via_question_id, anchor.title AS via_question_title, a.id AS answer_id, a.body AS answer_body,
       null AS answer_trust_score, a.isAccepted AS is_accepted, {w(r)} AS edge_weight, 1 AS hop, type(r) AS rel_type
ORDER BY a.id ASC
-- 2-hop
UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {id: anchor_id})-[r2:IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM]->(q2:Question)
WHERE NOT q2.id IN $exclude_q
MATCH (q2)-[r3:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer) WHERE NOT a.id IN $exclude_a
WITH anchor_id, q2, a, r2, r3, (r2.weight * {w(r3)}) AS edge_weight
ORDER BY edge_weight DESC, a.id ASC LIMIT 50
RETURN q2.id AS via_question_id, q2.title AS via_question_title, a.id AS answer_id, a.body AS answer_body,
       null AS answer_trust_score, a.isAccepted AS is_accepted, edge_weight, 2 AS hop,
       (type(r2)+'->'+type(r3)) AS rel_type, anchor_id
```
Returned names are the same in both modes (`via_question_id`, `via_question_title`, `answer_id`, `answer_body`, `answer_trust_score`, `is_accepted`, `edge_weight`, `hop`, `rel_type`, `anchor_id`). `answer_score` is not returned in either mode (net-score filter off). The thesis listings were not available to me, so a match is not confirmed.

### 5. Where w_ans is used
- (a) N_trav truncation: yes; the 2-hop `ORDER BY … LIMIT 50` sorts on `r2.weight * w`.
- (b) N_exp source questions: not directly (code reading). Seeds are the first 3 distinct `via_question_id` in the traversal list; 1-hop rows come first ordered by `a.id` ASC, 2-hop rows (ordered by weight) after. w_ans matters only if the 1-hop rows cover fewer than 3 distinct questions. Anchors come from B's answer search and are identical in all 384 questions of both runs.
- (c) Final score: yes. Graph items: `edge_weight = w_qq' · w_ans` (2-hop), `w_ans` (1-hop and B-pool, w_qq' = 1). Expansion items: `min(w_ans,1) · 0.4`. Final score `0.75·sim_norm + 0.25·min(edge_weight,1)`.
- Filter/refill: off in both (`filter: "none"`; summed `v5_n_refilled` = 0). K_B = 10, scan limit 50 and 3 anchors identical. Only the weight differs.

### 6. Parameters (same in both manifests except w_acc/w_vote)
| Parameter | Value |
|---|---|
| alpha | 0.25 in both |
| w_acc / w_vote | C-Acc+Vote 0.7 / 0.3; C-Acc has no split (1[accepted]) |
| K_B | 10 |
| K_scan | 50 |
| N_anchor | 3 |
| N_trav | 50 (hard-coded `LIMIT 50`, not a parameter) |
| N_exp | 3 seeds (hard-coded) |
| n_nb | 3 per seed (`n_semantic_expansion`), overfetch 20 |
| w_exp | 0.4 (`expansion_trust_cap`) |
| k | 5 |
| fusion pins | 1.0 / 0.0 / 0.4 |

Alpha is defined in `llm/c_graphrag/c_v2_params.json` (`alpha_c_v2` = 0.25); CLI `--alpha` defaults to `None` and must be passed. The main-cell gate's alpha check was not read in detail. Documented rationale (`docs/DECISION_C_SCORING.md`, "3. Alpha"): inherited from the C-v2 parameters, not re-selected for either weight; stated there as a limitation.

### 7. Extra provenance in Vote mode
None at record level; record keys are identical between the two runs. Differences: `vote_trust: true` in config/manifest, the `v5.answer_weight` text, the file suffix and the config hash. trust_A is not stored per item (`trust_weight` holds the combined w). No mode marker inside records.

### 8. Run IDs of A and B (both registry `official`)
- A: `condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b`
- B: `condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578`

### 9. Questions with all 2-hop candidates at weight 0 (C-Acc)
Replayed the 2-hop query without LIMIT on the stored anchors; the replay reproduces stored `n_graph_candidates` for 384/384 questions.

| Count | Questions |
|---|---|
| All 2-hop rows weight 0 | 31 |
| No 2-hop rows | 15 |
| More than 50 rows (LIMIT binds) | 8 |
| **All rows weight 0 and LIMIT binds** | **0** |

The earlier figure of 5 is **not confirmed**. In the 31 all-zero questions the LIMIT never binds. In the 8 truncated questions, 6 to 20 rows have weight above 0; the cut by answer id only fills the remaining slots with zero-weight rows. The "5 questions" in `docs/analysis_noaccepted.md` is the number of questions whose pool size changed between C-v2 and C-noTrust, a different quantity.

### 10. Alpha = 0 sanity check
- Procedure only; `test_cvote.py` (8 tests) has none. Documented run: `docs/c_acc_vote_setup.md` §3, dev positions 385-434, both arms identical on 50/50 ordered. No alpha-0 run on the test split.
- On a frozen pool contexts would be identical: at alpha 0 the score is `sim_norm` alone, independent of w.
- In the stored test runs the pools (final context + `not_selected`) are identical for 378/384. The 6 that differ are a subset of the 7 questions where the Acc and Vote top-50 sets differ (N_trav ordering). At alpha 0 their contexts could still differ; not computed.

## Part 2: retrieval profile (384 questions, 5 items each)

| Measure | B | C-Acc | C-Acc+Vote |
|---|---|---|---|
| a. total items | 1920 | 1920 | 1920 |
| a. questions < 5 items / empty | 0 / 0 | 0 / 0 | 0 / 0 |
| b. % accepted | 38.1 | 77.9 | 74.3 |
| b. % non-accepted | 61.9 | 22.1 | 25.7 |
| c. vector_only | 100% (1920) | 0 | 0 |
| c. graph_traversal hop 1 | 0 | 95.5% (1833) | 98.2% (1886) |
| c. graph_traversal hop 2 | 0 | 2.5% (48) | 1.0% (20) |
| c. semantic_expansion | 0 | 2.0% (39) | 0.7% (14) |
| c. b_pool | n/a | not recorded separately | not recorded separately |
| d. non-accepted items (n) | 1188 | 424 | 494 |
| d. non-accepted upvote score mean / median | 2.54 / 1.0 | 2.56 / 1.0 | 4.90 / 2.0 |
| d. non-accepted % score ≤ 0 | 42.1 | 40.3 | 26.3 |
| e. mean raw cosine | 0.6597 | 0.6472 | 0.6493 |
| e. mean sim_norm | not recorded | 0.9031 | 0.9075 |
| e. mean w_path | not recorded | 0.7535 | 0.6047 |
| e. % refilled | not recorded | 0.0 | 0.0 |
| g. questions with no accepted answer reachable in pool | n/a | 0 | 0 |
| g. % accepted items where one was available | n/a | 77.9 | 74.3 |
| h. context items / cited ids in exclusion set | 0 / 0 | 0 / 0 | 0 / 0 |

Notes: B-pool items are labelled `graph_traversal` hop 1 in the records and cannot be separated. B's raw cosine is for the answer chunk, C's for the "Q: … A: …" text, so they are not directly comparable. The pool is complete for g (every `not_selected` list ≤ 100 ids); mean pool size 30.86 (C-Acc), 30.84 (Vote).

### f. Context differences
| Comparison | Identical sets | Mean Jaccard | Mean differing items |
|---|---|---|---|
| B vs C-Acc | 30 | 0.463 | 1.99 |
| B vs C-Acc+Vote | 20 | 0.474 | 1.91 |
| C-Acc vs C-Acc+Vote | 240 | 0.869 | 0.40 |

B vs C-Acc: 764 items per side; all B-only items are non-accepted, all C-only items accepted.

C-Acc vs C-Acc+Vote, items in only one run:

| | Items | Accepted | Non-accepted | Mean upvote | Median |
|---|---|---|---|---|---|
| Only in C-Acc | 153 | 89 | 64 | 2.32 | 1 |
| Only in C-Acc+Vote | 153 | 19 | 134 | 10.20 | 4 |

Pool sets identical in 378/384 questions.

## Reproduce
```
~/.pyenv/versions/3.10.9/bin/python results/retrieval_profile.py 4313f6c578 C-92b3dad87c b71a886f71 --names B C-Acc C-Acc+Vote
~/.pyenv/versions/3.10.9/bin/python results/two_hop_truncation_check.py 7048606315
```
