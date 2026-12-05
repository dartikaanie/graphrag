# Owner-Question vs answer-text similarity: D abstentions

Label counts verified (C (242, 4, 66, 72), D (241, 9, 43, 91)). |S| = 36 (D ABSTAIN, C not ABSTAIN), |R| = 348. Raw numbers only, no significance tests.

## Summary (mean / median)

| Set | Metric | Cond. | n | mean | median |
|---|---|---|---|---|---|
| S | overlap | C∩D | 36 | 2.7500 | 3.0000 |
| S | ans_sim_mean | C | 36 | 0.5655 | 0.5645 |
| S | ans_sim_mean | D | 36 | 0.5365 | 0.5300 |
| S | ans_sim_max | C | 36 | 0.6288 | 0.6512 |
| S | ans_sim_max | D | 36 | 0.6204 | 0.6191 |
| S | q_sim_mean | C | 36 | 0.5949 | 0.5865 |
| S | q_sim_mean | D | 36 | 0.6301 | 0.6217 |
| S | n_owner_q | C | 36 | 4.9722 | 5.0000 |
| S | n_owner_q | D | 36 | 4.3333 | 5.0000 |
| R | overlap | C∩D | 348 | 2.9655 | 3.0000 |
| R | ans_sim_mean | C | 348 | 0.5939 | 0.5942 |
| R | ans_sim_mean | D | 348 | 0.5752 | 0.5767 |
| R | ans_sim_max | C | 348 | 0.6624 | 0.6628 |
| R | ans_sim_max | D | 348 | 0.6584 | 0.6604 |
| R | q_sim_mean | C | 348 | 0.6295 | 0.6327 |
| R | q_sim_mean | D | 348 | 0.6601 | 0.6581 |
| R | n_owner_q | C | 348 | 4.7644 | 5.0000 |
| R | n_owner_q | D | 348 | 4.0546 | 4.0000 |

**D in S, answer-text similarity lower than C for the same question:** mean-sim 27/36, max-sim 15/36.

## 10 random examples from S (`random.Random(42).sample(sorted(S), 10)`)

| question_id | query (first 200 chars) | C top-5 | D top-5 | overlap | ans_sim mean C | ans_sim mean D |
|---|---|---|---|---|---|---|
| 10549131 | JavaScript redirect from Tumblr to WordPress | 47709200 1819560 15926317 17105901 19657221 | 8781927 47709200 1819560 17105901 371800 | 3 | 0.5155 | 0.4661 |
| 6930094 | how to validate not null elements using with schemaValidation in JAX-WS/JAXB | 8256771 26224040 27129126 9085827 10406038 | 27129126 8256771 8283928 26224040 10406038 | 4 | 0.7006 | 0.7076 |
| 41152052 | Excel js addin and COM object | 65332936 76438792 39354217 59254187 74334416 | 65332936 56462697 60325727 74332942 74334416 | 2 | 0.5068 | 0.4358 |
| 35606349 | Clearcase: make baseline, but donot recommend, Can it cause error for others | 11115671 23884621 8892060 12075051 46285474 | 11115671 23884621 28913162 14600988 17228653 | 2 | 0.5158 | 0.4679 |
| 27341939 | Flash AS3 Pinch Gesture Support | 13990958 57616980 72210341 2915912 10155802 | 10155802 57616980 13990958 72210341 17517320 | 4 | 0.5421 | 0.5391 |
| 8516239 | How to build 'migrations' or similar functionalities for modules in FuelPHP | 17569393 22637363 2982312 73498594 16982062 | 22637363 17569393 2982312 73498594 48964884 | 4 | 0.4680 | 0.4640 |
| 55036479 | How to support artifact binding in itfoxtec? | 21466188 77510650 69254970 47712752 9319132 | 69254970 77510650 21466188 37712950 47712752 | 4 | 0.4807 | 0.5059 |
| 7705733 | Convert 3D model to SceneJS JSON, including texture | 17286384 23773678 19318557 35328828 8614100 | 17286384 23120413 33056878 35420867 23773678 | 2 | 0.5637 | 0.5048 |
| 47750045 | Unable to connect to Sybase ASE 16.0 at server | 48511019 12710820 37870470 6192433 40094701 | 48511019 71377628 735194 12710820 11037702 | 2 | 0.5955 | 0.5301 |
| 64270057 | inverse of EnumConstant as u32 | 32783564 2972065 33934861 9853734 27638035 | 2972065 45347832 32783564 33934861 33938157 | 3 | 0.4893 | 0.5003 |

## Assumptions and columns

- Labels: `panel_label` in `panel_official_R5_*_panel.jsonl` (C, run C-c522f523c9) and `panel_official_R9_*_panel.jsonl` (D, run D-e9c4125742).
- Retrieval: `retrieved_context[:5]` of the n=384 run files (C `95d2f39d2c`, D `5ae879c9c0`); columns `answer_id`, `chunk_text`, `owner_question_id` (fallback `via_question_id`).
- Query = cached all-MiniLM-L6-v2 embedding of the evaluation question (title + first 1000 body chars), the vector both conditions used at run time; the query text shown is the stored `title` only (the body is not stored in the records).
- Answer-text similarity = cosine(query, `chunk_text`), the final truncated `Q: title / A: body` text shown to the LLM, encoded one text per call and L2-normalised.
- Question similarity = cosine(query, cached embedding of the owning Question); an item's owner is `owner_question_id`.
- Overlap is one value per question (C∩D), so it is reported once per set. Items fewer than 5 are averaged over what exists (`n_items_*` in per_question.csv).
- Missing cache embeddings: query 0, owner 0.
- Nothing was generated, judged, or sent to an API; run files were only read.
