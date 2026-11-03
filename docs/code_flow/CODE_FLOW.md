# CODE FLOW: A, B, C-v2, D

Written for: thesis supervisor / examiners who want to see where each step lives in the code.
Read-only analysis; no source file was changed. All `file:line` references were checked against the repo state at commit `206f081`.

Files: `code_flow.mmd` (source), `code_flow.svg` (vector, zoom in; it is large: 6769 x 10257 px), this document.

## 1. Main diagram and legend

Colors: **orange, thick border = SHARED module** (one node, edges from every condition that uses it; first line says `[USED BY ...]`); grey = A; blue = B; green = C-v2; purple = D; yellow cylinder = data store; red = branch/guard; dashed grey = offline step.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "nodeSpacing": 28, "rankSpacing": 48, "curve": "basis"}, "themeVariables": {"fontSize": "13px"}}}%%
flowchart TB

%% ====================================================================
%% LEGEND
%% ====================================================================
subgraph LEG["LEGEND"]
  direction LR
  L1["SHARED module: ONE node, edges from every condition that uses it. Its first line says [USED BY ...]"]:::shared
  L2["Condition A (pure LLM)"]:::condA
  L3["Condition B (FAISS RAG)"]:::condB
  L4["Condition C-v2 (c_retrieval_version v5)"]:::condC
  L5["Condition D (dual-level, v5)"]:::condD
  L6[("Data store: file / parquet / FAISS / Neo4j / log")]:::store
  L7{"Branch / guard"}:::branch
  L8["Offline step (run before the evaluation runs)"]:::offline
end

%% ====================================================================
%% ENTRY POINTS
%% ====================================================================
subgraph ENTRY["ENTRY POINTS"]
  RUN["run.py menu (subprocess, cwd = llm/COND)<br/>run.py:164 A, :173 B, :183 C, :199 D<br/>_condition_c_default_args() run.py:27 passes --c-retrieval-version v3 (NOT v5)<br/>C-v2 is started by hand: c_graphrag.py --c-retrieval-version v5 --alpha 0.25<br/>--allow-posthoc-cv2-cell (c_graphrag.py:1807)"]:::entry
  API["FastAPI POST /api/runs backend/app/routers/runs.py:58<br/>engine_service.run_condition_a :622, _b :753, _c :953, _d :1182<br/>calls the same process_sample() as the CLI"]:::entry
end

%% ====================================================================
%% SHARED INPUT
%% ====================================================================
subgraph SHIN["SHARED INPUT: sampling and ground truth"]
  PQ[("QUESTIONS_PARQUET + ANSWERS_PARQUET (.env)<br/>SORD merged parquet, read with DuckDB read_parquet")]:::store
  SAMP["SAMPLING BLOCK [USED BY A B C D] (same code copied into 4 files)<br/>get_candidate_questions() then filter_by_token_limit() then sample_questions[_split]()<br/>A a_baseline_replication.py:193/245/271 | B b_condition_b_rag.py:232/254/275<br/>C c_graphrag.py:317/338/375 | D d_lightrag.py:245/266/283<br/>n_sample=384 seed=42 oversample_pool=1536 (384x4) TOKEN_LIMIT=2048 split=test<br/>reservoir sample 1536 rows (seed 42) → keep n_tokens ≤ 2048 → permutation random_state=42 → head(n) = NESTED prefix<br/>returns DataFrame[Id,Title,Body,Tags,AcceptedAnswerId,ViewCount,Score,n_tokens]"]:::shared
  FROZEN[("llm/sample_ids/test_ids_v1.json (384) · dev_ids_v1.json (50) · devlarge_ids_v1.json (150)")]:::store
  VER{"verify_sample() llm/sample_split.py:129 [USED BY A B C D]<br/>ids must equal the frozen list, else SampleMismatchError → exit 2"}:::shared
  GT["get_accepted_answers() [USED BY A B C D]<br/>A:301 B:290 C:409 D:294 (copies)<br/>merge AcceptedAnswerBody, drop rows without it<br/>returns sample_df + ground_truth text"]:::shared
end

%% ====================================================================
%% SHARED STORES / INFRA
%% ====================================================================
subgraph SHINF["SHARED KNOWLEDGE STORES AND INFRA"]
  NEO[("Neo4j database graphrag (backend/.env.example:7; code default 'neo4j')<br/>Question / Answer / Tag / User, trustScore v3-logscore")]:::store
  CONN["connect_neo4j() [USED BY C D] c_graphrag.py:449, d_lightrag.py:334 (copies)<br/>NEO4J_URI/USER/PASSWORD/DATABASE from .env<br/>returns (driver, database)"]:::shared
  FQ[("Question FAISS IVF cache 01_data_cleaning/_kg_workspace/<br/>question_embeddings_ivf.faiss + _ids.npy + question_embeddings.f32 (384-d)")]:::store
  LOADF["load_faiss_cache() [USED BY C D] c_graphrag.py:465, d_lightrag.py:350<br/>read_question_index() llm/common/question_index.py:21 (nprobe must be 32)<br/>returns (index, ids_arr, embeddings memmap[N,384], id_to_row)"]:::shared
  KGS[("llm/b_rag/index_cache/kg_answers_v1_tok400_all-MiniLM-L6-v2<br/>kg_answers.parquet + embeddings.f32 + IndexFlatIP + meta")]:::store
  KGBUILD["OFFLINE build_kg_answer_index.py --stage all (b_rag/build_kg_answer_index.py:365)<br/>export (Neo4j, read-only) :149 → encode :246 → index :323<br/>one row per KG Answer: doc_text = Q: title + A: body, cut to 400 tokens"]:::offline
  KGIDX["load_kg_answer_index() kg_corpus.py:220 → KGAnswerIndex :143 [USED BY B, C-v2]<br/>.search(query_emb, top_k, exclusion) :179 exact search, exclusion applied BEFORE the cut<br/>.fetch_docs() :207 · .thread_answer_ids() :164<br/>returns hits list[(row, cosine)]"]:::shared
  EMB["SentenceTransformer all-MiniLM-L6-v2, 384-d, device cpu [USED BY A B C D]<br/>--embed-model default (c_graphrag.py:1739), pinned in official_run_matrix.py:45"]:::shared
end

%% ====================================================================
%% SHARED LEAKAGE
%% ====================================================================
subgraph SHLEAK["SHARED LEAKAGE PREVENTION (not used by A)"]
  EXCL["LeakageContext.exclusion_for() llm/common/leakage.py:213 → build_exclusion() :117 [USED BY B C D]<br/>mode 'thread' (official, Amendment 15): exclude eval question + EVERY answer of its thread incl. accepted<br/>returns LeakageExclusion(question_ids, answer_ids) frozensets"]:::shared
  ASSERT{"assert_no_leakage(retrieved, exclusion) leakage.py:137 [USED BY B C D]<br/>retrieved ∩ exclusion must be empty, else LeakageError"}:::shared
end

%% ====================================================================
%% CONDITION A
%% ====================================================================
subgraph CA["CONDITION A  Pure LLM baseline (no retrieval, no Neo4j, no FAISS, no leakage filter)"]
  A1["main() a_baseline_replication.py:480<br/>--n-sample 384 --seed 42 --provider openai --model gpt-4o-mini<br/>test split: sample_questions() :567"]:::condA
  A2["process_sample() :340 loop per question<br/>t_query_start :373 → build_base_messages() :374<br/>no context, no citation instruction"]:::condA
  A3["record dict, write :420<br/>keys: question_id, condition 'A', prompt_messages, llm_answer, cosine_similarity, latency<br/>NO retrieved_context, NO has_citation / has_valid_citation<br/>retrieval_latency_sec = None, log line retrieval_sec=NA"]:::condA
end

%% ====================================================================
%% CONDITION B
%% ====================================================================
subgraph CB["CONDITION B  Conventional RAG (dense FAISS over the same KG answer set, no Neo4j at runtime)"]
  B1["main() b_condition_b_rag.py:804<br/>--corpus kg_answers (:829) --top-k 5 --token-chunk-limit 400<br/>--require-citation true, --require-grounding default false (:858), official B-grounded passes it<br/>load_kg_answer_index() :989, process_sample() :1037"]:::condB
  B2["query: build_query_text() text.py:23 + encode_query() kg_corpus.py:132 (b:606-607)<br/>text = Title + ' ' + Body[:1000]<br/>returns query_emb float32[1,384] L2-normalised"]:::condB
  B3["retrieve_context_kg() b_condition_b_rag.py:489, top_k=5<br/>kg.search() → fetch_docs() → add_vector_only_provenance() :434<br/>returns list[5 dict]: answer_id, question_id, question_title, chunk_text, score,<br/>is_accepted, source_stage 'vector_only', hop None, trust_weight None"]:::condB
  B4{"len(retrieved) lt top_k ?<br/>b:619 leakage_log final_k_lt_k = True + WARN"}:::branch
  B5["build_rag_messages(require_citation=True, require_grounding) prompts.py:356<br/>context label [SO-question_id] + chunk_text<br/>returns messages list[4 dict]"]:::condB
  B6["record dict, write :715 (fsync)<br/>retrieved_context, query_text, leakage, prompt_messages, llm_answer,<br/>cosine_similarity, has_citation, has_valid_citation, retrieval_latency_sec<br/>retrieval latency = only the search (t_retrieval_start :604, :613)"]:::condB
end

%% ====================================================================
%% CONDITION C-v2
%% ====================================================================
subgraph CC["CONDITION C-v2  Trust-weighted GraphRAG (c_retrieval_version v5, Amendment 19, post-hoc cell)"]
  C0{"GATE official_role_for_args() c_graphrag.py:1695 → check_cv2_posthoc_run() official_params.py:78<br/>test split + v5 needs --allow-posthoc-cv2-cell, alpha=0.25 (c_v2_params.json), n=384, grounded, leakage thread<br/>V5_FUSION_PINS c_graphrag.py:214: w_path_trust 1.0, w_intrinsic 0.0, expansion_trust_cap 0.4 (override any CLI value)"}:::branch
  C1["main() c_graphrag.py:1720 → process_sample() :1173 (called :2014)<br/>top_k=5 n_anchor=3 n_semantic_expansion=3 token_chunk_limit=400 max_hops=2 alpha=0.25<br/>query_emb = query_vector(faiss_embeddings, id_to_row[qid]) :1268 (cached question vector, not re-encoded)"]:::condC
  C2["STAGE a ENTITY ANCHORING (answer-level, same index as B)<br/>select_answer_level_anchors() llm/common/anchors.py:103, n=3<br/>B answer search top N_B_ANSWERS=10 → 3 best DISTINCT parent questions by best answer cosine (scan up to 50 answers if fewer)<br/>returns anchors list[(question_id, cosine)] + b_hits list[(row, score)]<br/>fetch_answer_pool() c_graphrag.py:619 → b_candidates (B's 10 answers as candidate rows)"]:::condC
  C3["STAGE b GRAPH TRAVERSAL traverse_graph() c_graphrag.py:532, trust_weights=True<br/>1-hop: anchor -HAS_ACCEPTED_ANSWER|HAS_ANSWER→ Answer<br/>2-hop: anchor -IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM→ Question2 → Answer, ORDER BY weight DESC, LIMIT 50 (:605)<br/>answer weight = 1.0 if accepted else a.trustScore (_qa_weight_cypher :223), 2-hop edge_weight = r2.weight x answer weight<br/>returns graph_candidates list[dict: answer_id, answer_body, edge_weight, hop 1/2, rel_type, answer_score]"]:::condC
  C4["STAGE c SEMANTIC EXPANSION semantic_expansion() c_graphrag.py:736, trust_weights=True<br/>seeds = first 3 unique via_questions of graph_candidates; n_semantic_expansion=3 per seed<br/>require_answer=True, EXPANSION_OVERFETCH=20 → _select_answerable_expansion() :675 (question FAISS IVF)<br/>returns expansion_candidates list[dict, hop 'semantic'], b_candidates are NOT used as seeds"]:::condC
  C5["FUSION fuse_and_rank() c_graphrag.py:932, v5 branch<br/>pool = b_candidates + graph + expansion (expansion edge_weight x trust_cap 0.4)<br/>trust = 1.0 x min(edge_weight, 1) + 0.0 x intrinsic :995; dedup by answer_id (max trust)<br/>sim = cosine(query, chunk_text) :1089, sim_norm = min-max over pool :1090<br/>final_score = (1-alpha) x sim_norm + alpha x trust  (alpha 0.25) :1099, sort (-final, answer_id)<br/>filter: not accepted AND answer_score lt 0 dropped, refill by sim :1107-1114"]:::condC
  C6{"retrieved empty ? (no anchors / no answers)<br/>n_no_context += 1 :1344, prompt uses GROUNDED_EMPTY_CONTEXT 'no sources found'<br/>NOTE pct_no_retrieval counts n_anchors == 0 (:2112)"}:::branch
  C7["build_graphrag_messages() prompts.py:234 (grounded)<br/>context '[SO-question_id] chunk_text', no trust/hop shown to the model"]:::condC
  C8["record dict, write :1496 (fsync)<br/>retrieved_context[5] with sim, sim_norm, trust, final_score, alpha, hop, rel_type, source_stage, path<br/>v5_n_filtered, v5_n_refilled, n_b_answers, candidate_pool_size, leakage, latencies<br/>retrieval latency = from t_query_start :1252 to :1342 (incl. exclusion + query vector)"]:::condC
end

%% ====================================================================
%% TRUST SCORE (offline)
%% ====================================================================
subgraph TS["OFFLINE trustScore (stored on Answer nodes, read by C-v2)"]
  TF["trust_answer() 01_data_cleaning/trust_formulas.py:85 (TRUST_SCORE_VERSION v3-logscore :28)<br/>trust_A = 0.5 x norm_log(score; P99) + 0.3 x is_accepted + 0.2 x w_auth<br/>norm_log = clip(log1p(max(score,0)) / log1p(P99), 0, 1) :57; w_auth = log-normalised reputation :76<br/>written to Neo4j by 14_apply_logscore_trust.py (SET n.trustScore, n.trustScoreVersion :97)"]:::offline
end

%% ====================================================================
%% CONDITION D
%% ====================================================================
subgraph CD["CONDITION D  LightRAG-adapted dual-level retrieval on the SAME KG (no trust, v5)"]
  D1["main() d_lightrag.py:1152 → process_sample() :846 (called :1304)<br/>top_k=5 n_low_level=3 n_high_level=3 token_chunk_limit=400 d_retrieval_version=v5<br/>query_emb = query_vector(...) :903 (cached question vector)"]:::condD
  D2["ENTITY ANCHORING select_answerable_anchors() llm/common/anchors.py:41, n=max(3,3)=3 (call :910)<br/>scans the question FAISS list (depth 400), keeps questions with ≥1 non-excluded answer<br/>returns anchors list[(question_id, cosine)]"]:::condD
  D3["LOW LEVEL retrieve_low_level_v4() d_lightrag.py:548 (call :923), anchors[:3]<br/>1-hop answers of the anchors; relevance_score = cosine(query, anchor Question vector) question_scores() :533<br/>returns low_level_candidates list[dict: answer_id, relevance_score, hop 1]"]:::condD
  D4["HIGH LEVEL retrieve_high_level_v5() d_lightrag.py:649 (call :928), anchors[:3]<br/>neighbours via IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM with ≥1 answer, cap 100 (:205)<br/>top n_high_level=3 by cosine, then more until ≥ k=5 distinct answers (select_high_level_fill :634)<br/>returns high_level_candidates list[dict: relevance_score, hop 2]"]:::condD
  D5["FUSION fuse_dual_level() d_lightrag.py:734 (call :950)<br/>dedup by answer_id keep highest relevance_score, sort (-score, answer_id), top 5, cut 400 tokens<br/>NO trustScore, NO accepted bonus, NO semantic expansion, trust_weight = None<br/>returns retrieved list[5 dict, source_stage low_level/high_level]"]:::condD
  D6["build_lightrag_messages() prompts.py:302 (grounded)<br/>same text blocks as B-grounded and C"]:::condD
  D7["record dict, write :1064<br/>retrieved_context, anchor_question_ids, n_low_level_candidates, n_high_level_candidates,<br/>high_level_cap_hit, leakage, latencies (retrieval from t_query_start :893 to :952)"]:::condD
end

%% ====================================================================
%% SHARED GENERATION + STORAGE
%% ====================================================================
subgraph SHGEN["SHARED GENERATION, PARSING AND STORAGE"]
  PRM["llm/prompts.py PROMPT_VERSION v3 [USED BY A B C D]<br/>A build_base_messages :215 | B build_rag_messages :356 | C build_graphrag_messages :234 | D build_lightrag_messages :302<br/>B C D share _format_context_block :153, _grounded_context_section :167 (byte-identical text)<br/>returns messages list[4 dict: system, user, assistant, user]"]:::shared
  LLM["get_llm_client() client_factory.py:205 + call_llm_openai_with_meta() :40 [USED BY A B C D]<br/>provider openai, model gpt-4o-mini, temperature and max_tokens NOT sent (provider defaults)<br/>returns dict{content, response_id, usage_full, request_params, finish_reason, ...}"]:::shared
  CIT["extract_citations() llm/citations.py:30 [USED BY B C D, not A]<br/>regex [SO-id] → has_citation (any [SO..] token), has_valid_citation (id ∈ retrieved question_ids)<br/>returns (has_citation, cited_ids, has_valid_citation, valid_ids)"]:::shared
  COS["compute_similarity() [USED BY A B C D] (4 copies)<br/>A:329 B:531 C:1158 D:823 · cosine(embed(llm_answer), embed(AcceptedAnswerBody))<br/>returns float cosine_similarity"]:::shared
  REC["llm/record_schema.py r3 [USED BY A B C D]<br/>record_header() :45, latency_fields() :49, answer_timing() :57<br/>retrieval_latency_sec, generation_latency_sec, total_latency_sec, end_to_end_latency_sec"]:::shared
  MAN["Run bookkeeping [USED BY A B C D]<br/>compute_config_hash() manifest.py:120 · prepare_resume() common/resume.py:114 (resume by question_id)<br/>write_manifest() manifest.py:225 · run_provenance() common/provenance.py:112 · append_run_history()"]:::shared
  RES[("Result JSONL per run: llm/COND/results/condition_*.jsonl (+ .manifest.json, .invocations.jsonl)<br/>1 line per answered question; C-v2 test cell dir: results/c_v2_posthoc_test/")]:::store
  LOGS[("llm/COND/logs/TIMESTAMP_openai_gpt-4o-mini.log (file_log, '[latency] cond=X Id=.. retrieval_sec=.. total_sec=..')<br/>llm/COND/logs/run_history.jsonl (one summary line per run)")]:::store
end

%% ====================================================================
%% SHARED EVALUATION
%% ====================================================================
subgraph EVAL["SHARED EVALUATION (reads stored results, A B C D)"]
  REG["run_registry.py (results/run_registry.json) · register() :75 [USED BY A B C D]<br/>official cells R1 A, R3 B-grounded, R5 C-primary-grounded, R9 D-grounded (official_run_matrix.py:54)<br/>C-v2 test cell is registered as status post-hoc, not official"]:::shared
  JP["judge_panel.py main() :734 [USED BY A B C D]<br/>load_panel_items() :169 → plan_tasks() :569 → run_tasks() :622 → call_judge() :291<br/>judge-v2.3 prompt (judge_prompt_v2_3.build_messages :122), blind, temperature 0, max_tokens 2000<br/>3 judges via DeepInfra: Llama-3.3-70B, DeepSeek-V3.2, Qwen3-235B (panel-v2, judge_panel_config.py:114)<br/>A is judged with has_context False (llm_judge_hallucination_v2_2.py:62)"]:::shared
  AGG{"aggregate_labels() judge_panel_aggregate.py:78, 2-of-3<br/>labels ABSTAIN / FAKTUAL / HALUSINASI_SEBAGIAN / HALUSINASI_PENUH / UNRESOLVED<br/>panel_category() :116 → ABSTAIN / NOT_HALLUCINATED / HALLUCINATED<br/>hallucination rate EXCLUDES ABSTAIN (primary), second figure counts ABSTAIN as failed"}:::branch
  PAN[("results/panel_*.jsonl and *_panel.jsonl (per-judge and panel records)")]:::store
  REP["official_report.build() llm/evaluation/official_report.py:691 [USED BY A B C D]<br/>cosine mean/median (:420) · NF2 = share has_valid_citation (:459) · NF3 = p95 of end_to_end_latency_sec, C only, ≤ 15 s (nf3 :478)<br/>comparisons C vs A, C vs B, C vs D (R5 vs R1/R3/R9, :60) with McNemar exact :549"]:::shared
  LAT["latency_report.py read_latencies() :34 parses '[latency]' log lines<br/>p50 / p95 / max per condition"]:::shared
  OUT[("results/official_report/official_report.json and .md")]:::store
end

%% ====================================================================
%% EDGES: entry
%% ====================================================================
RUN -->|"CLI args n_sample, seed, model"| A1
RUN -->|"CLI args"| B1
RUN -->|"CLI args (v3 default!)"| C0
RUN -->|"CLI args"| D1
API -.->|"params dict"| A1
API -.->|"params dict"| B1
API -.->|"params dict"| C1
API -.->|"params dict"| D1

%% sampling
PQ -->|"parquet rows"| SAMP
SAMP -->|"DataFrame 384 rows"| VER
FROZEN -->|"frozen Id list"| VER
VER -->|"verified sample_df"| GT
PQ -->|"accepted answer bodies"| GT
A1 -->|"n_sample 384, seed 42, pool 1536, split test"| SAMP
B1 -->|"same parameters"| SAMP
C1 -->|"same parameters"| SAMP
D1 -->|"same parameters"| SAMP
GT -->|"sample_df + AcceptedAnswerBody"| A2
GT -->|"sample_df"| B2
GT -->|"sample_df + answer_ids per question (get_all_answer_ids_for_questions C:426 D:311)"| C1
GT -->|"sample_df + answer_ids per question"| D1

%% infra
KGBUILD -->|"export, read-only Cypher"| NEO
NEO -->|"Answer nodes"| KGBUILD
KGBUILD -->|"kg_answers.parquet + IndexFlatIP"| KGS
KGS -->|"index + parquet"| KGIDX
NEO --> CONN
CONN -->|"driver, database"| C2
CONN -->|"driver, database"| C3
CONN -->|"driver, database"| C4
CONN -->|"driver, database"| D2
CONN -->|"driver"| D3
CONN -->|"driver"| D4
FQ -->|"index, ids, embeddings"| LOADF
LOADF -->|"faiss_index, ids, embeddings, id_to_row"| C1
LOADF -->|"faiss_index, ids (expansion)"| C4
LOADF -->|"faiss_index, ids, embeddings"| D1
LOADF -->|"faiss_index, ids"| D2
LOADF -->|"embeddings (question_scores)"| D3
LOADF -->|"embeddings (question_scores)"| D4
TF -->|"SET trustScore on Answer nodes"| NEO
EMB -->|"encoder"| B2
EMB -->|"encoder (sim, expansion)"| C5
EMB -->|"encoder (sim)"| COS

%% leakage
GT -->|"eval question id, thread answer ids, AcceptedAnswerId"| EXCL
EXCL -->|"exclusion"| B3
EXCL -->|"exclusion (before the cut)"| C2
EXCL -->|"exclude_question_ids, exclude_answer_ids"| C3
EXCL -->|"exclude ids"| C4
EXCL -->|"exclude ids"| D2
EXCL -->|"exclude ids"| D3
EXCL -->|"exclude ids"| D4
B3 -->|"retrieved"| ASSERT
C5 -->|"retrieved"| ASSERT
D5 -->|"retrieved"| ASSERT
EXCL -->|"exclusion"| ASSERT
ASSERT -->|"ok"| B4
ASSERT -->|"ok"| C6
ASSERT -->|"ok"| D6

%% condition A
A1 --> A2
A2 -->|"title, body, tags"| PRM
PRM -->|"messages (A)"| LLM
LLM -->|"llm_answer + metadata"| A3
A3 -->|"llm_answer, ground truth"| COS

%% condition B
B1 --> KGIDX
B1 --> B2
KGIDX -->|"KGAnswerIndex"| B3
B2 -->|"query_emb [1,384]"| B3
B3 --> ASSERT
B4 --> B5
B5 -->|"retrieved list[5]"| PRM
PRM -->|"messages (B)"| LLM
LLM -->|"llm_answer"| CIT
CIT -->|"has_citation, valid ids (B)"| B6
B3 -->|"retrieved_context"| B6

%% condition C-v2
C0 -->|"passes, alpha 0.25"| C1
KGIDX -->|"KGAnswerIndex (same index as B)"| C2
C1 -->|"query_emb [1,384], exclusion"| C2
C2 -->|"anchor_ids list[3 question ids]"| C3
C2 -->|"b_candidates list[dict] (10 answers)"| C5
C3 -->|"graph_candidates list[dict]"| C4
C3 -->|"graph_candidates list[dict]"| C5
C4 -->|"expansion_candidates list[dict]"| C5
NEO -->|"trustScore, isAccepted, score, edge weights (Cypher)"| C3
C5 --> C6
C6 -->|"retrieved list[≤5]"| C7
C7 -->|"retrieved"| PRM
PRM -->|"messages (C)"| LLM
LLM -->|"llm_answer"| CIT
CIT -->|"has_citation, valid ids (C)"| C8

%% condition D
D1 --> D2
D2 -->|"anchors list[3]"| D3
D2 -->|"anchors list[3]"| D4
D3 -->|"low_level_candidates"| D4
D3 -->|"low_level_candidates"| D5
D4 -->|"high_level_candidates"| D5
D5 --> D6
D6 -->|"retrieved"| PRM
PRM -->|"messages (D)"| LLM
LLM -->|"llm_answer"| CIT
CIT -->|"has_citation, valid ids (D)"| D7

%% record writing
COS -->|"cosine_similarity"| B6
COS -->|"cosine_similarity"| C8
COS -->|"cosine_similarity"| D7
B6 --> REC
C8 --> REC
D7 --> REC
A3 --> REC
REC -->|"record + latency fields"| MAN
MAN -->|"1 JSONL line per question"| RES
MAN -->|"run summary, [latency] lines"| LOGS

%% evaluation
RES -->|"result file path"| REG
REG -->|"registered runs"| JP
RES -->|"llm_answer, retrieved_context, ground_truth"| JP
JP -->|"per-judge records"| AGG
AGG -->|"panel_label, panel_category"| PAN
PAN -->|"panel records"| REP
RES -->|"cosine, has_valid_citation, end_to_end_latency_sec"| REP
LOGS -->|"[latency] lines"| LAT
LAT -->|"p50 / p95"| REP
REP -->|"report"| OUT

%% ====================================================================
%% STYLES
%% ====================================================================
classDef shared fill:#ffcc80,stroke:#e65100,stroke-width:4px,color:#000;
classDef condA fill:#eceff1,stroke:#455a64,stroke-width:2px,color:#000;
classDef condB fill:#bbdefb,stroke:#1565c0,stroke-width:2px,color:#000;
classDef condC fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000;
classDef condD fill:#e1bee7,stroke:#6a1b9a,stroke-width:2px,color:#000;
classDef store fill:#fff9c4,stroke:#f9a825,stroke-width:2px,color:#000;
classDef branch fill:#ffcdd2,stroke:#c62828,stroke-width:2px,color:#000;
classDef offline fill:#f5f5f5,stroke:#757575,stroke-width:2px,stroke-dasharray: 5 4,color:#000;
classDef entry fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000;

```

Note on C-v2 naming: C-v2 is `c_retrieval_version = "v5"` in `llm/c_graphrag/c_graphrag.py` (Amendment 19). It is NOT the default (`C_RETRIEVAL_VERSION = "v4"`, c_graphrag.py:212) and it is a **post-hoc cell**, never an official run (c_graphrag.py:1695-1717, official_params.py:78).

## 2. Shared modules map

| Module | file:line | Used by |
|---|---|---|
| Sampling block (`get_candidate_questions`, `filter_by_token_limit`, `sample_questions[_split]`) | A a_baseline_replication.py:193/245/271; B b_condition_b_rag.py:232/254/275; C c_graphrag.py:317/338/375; D d_lightrag.py:245/266/283 (**four copies of the same code**, not one import) | A B C D |
| `sample_questions_split` (import version) | llm/sample_split.py:24 | A, B, D (non-test split only); C uses its own copy |
| `verify_sample` (frozen ID lists) | llm/sample_split.py:129 | A B C D |
| `get_accepted_answers` | A:301 B:290 C:409 D:294 (copies) | A B C D |
| `get_all_answer_ids_for_questions` | C:426, D:311 (copies) | C D (B reads thread answers from the KG parquet: kg_corpus.py:164) |
| `LeakageContext.exclusion_for` / `build_exclusion` / `assert_no_leakage` | llm/common/leakage.py:213 / :117 / :137 | B C D (not A) |
| `KGAnswerIndex` (`load_kg_answer_index`, `.search`, `.fetch_docs`) | llm/b_rag/kg_corpus.py:220 / :179 / :207 | B, C-v2 (not D, not C v4/v3) |
| `select_answer_level_anchors` | llm/common/anchors.py:103 | C-v2 only |
| `select_answerable_anchors` | llm/common/anchors.py:41 | D v5 (and C v4, not C-v2) |
| `load_faiss_cache` / `read_question_index` | C:465, D:350 (copies) / llm/common/question_index.py:21 | C D (C-v2 uses it for query vector + expansion) |
| `connect_neo4j` | C:449, D:334 (copies) | C D (B: only offline in build_kg_answer_index.py:125) |
| SentenceTransformer all-MiniLM-L6-v2 | `--embed-model` c_graphrag.py:1739, pinned official_run_matrix.py:45 | A B C D |
| Prompt builders, `PROMPT_VERSION = "v3"` | llm/prompts.py:97; A :215, B :356, C :234, D :302; shared helpers :153/:167/:191 | A B C D (B/C/D byte-identical context text) |
| LLM wrapper `get_llm_client`, `call_llm_openai_with_meta` | llm/client_factory.py:205 / :40 | A B C D |
| `extract_citations` | llm/citations.py:30 | B C D (not A) |
| `compute_similarity` (cosine vs accepted answer) | A:329 B:531 C:1158 D:823 (copies) | A B C D |
| Record schema r3 (`record_header`, `latency_fields`, `answer_timing`) | llm/record_schema.py:45/:49/:57 | A B C D |
| Config hash, resume, manifest, provenance | llm/manifest.py:120/:225; llm/common/resume.py:114; llm/common/provenance.py:112 | A B C D |
| Judge panel (`judge_panel.py`, `aggregate_labels`) | llm/evaluation/judge_panel.py:734; judge_panel_aggregate.py:78 | A B C D |
| `official_report.build`, `nf3`, `latency_report` | llm/evaluation/official_report.py:691/:478; llm/latency_report.py:34 | A B C D |
| Run registry | llm/run_registry.py:75 (file `results/run_registry.json`, :29) | A B C D |
| `trust_formulas.py` (trustScore) | 01_data_cleaning/trust_formulas.py:85 | offline; consumed by C-v2 via Neo4j property |

## 3. Condition A: pure LLM

**Steps**
1. `run.py:164` (or `python a_baseline_replication.py`) -> `main()` a_baseline_replication.py:480. Defaults: n_sample 384, seed 42, openai, gpt-4o-mini.
2. Sampling block: `get_candidate_questions()` :193 -> `filter_by_token_limit()` :245 -> `sample_questions()` :271 (test split; call :567) -> `verify_sample()` :575 -> `get_accepted_answers()` :582.
3. `process_sample()` :340. Per question: `build_base_messages(Title, Body, Tags)` :374 (prompts.py:215), `call_llm_fn` :377.
4. `compute_similarity()` :388 (cosine of the answer vs the accepted answer body).
5. Record written :420 to `results/condition_a_*.jsonl`; manifest + `run_history.jsonl`.

**Data shape** (from code): messages = 4 dicts (system, user, assistant, user). Record has `question_id, condition "A", prompt_messages, llm_answer, cosine_similarity, retrieval_latency_sec=None, generation_latency_sec, total_latency_sec, end_to_end_latency_sec`.

**Things to know**: no retrieval, no leakage filter, no citation fields (NF2 not defined for A: `official_report.py:304` sets `has_valid_citation` None for A in the mock; real A records have no such field). The judge treats A as "no context" (`llm_judge_hallucination_v2_2.py:62`).

## 4. Condition B: conventional RAG

**Steps**
0. Offline: `build_kg_answer_index.py --stage all` (:365): export every Answer from Neo4j (read-only, :149) -> `kg_answers.parquet`, encode (:246), `IndexFlatIP` (:323). Stored in `llm/b_rag/index_cache/kg_answers_v1_tok400_all-MiniLM-L6-v2`.
1. `main()` b_condition_b_rag.py:804. `--corpus kg_answers` (:829, default), `--top-k 5`, `--token-chunk-limit 400`.
2. Sampling block (:950-970), `load_kg_answer_index()` :989 (checks parquet/meta/index agree, kg_corpus.py:220).
3. `process_sample()` :542 (call :1037). `exclusion = leakage.exclusion_for(...)` :602 using `index.thread_answer_ids` :590.
4. Query: `build_query_text(Title, Body)` (Title + " " + Body[:1000], text.py:23) -> `encode_query()` kg_corpus.py:132 -> float32 [1,384].
5. `retrieve_context_kg()` :489 -> `kg.search(query_emb, 5, exclusion)` (kg_corpus.py:179) -> `fetch_docs` -> `add_vector_only_provenance` :434.
6. `assert_no_leakage` :615; `final_k_lt_k` flag :619.
7. `build_rag_messages(require_citation=True, require_grounding)` :633 (prompts.py:356). Generator call :638, `compute_similarity` :649, `extract_citations` :652, record write :715.

**Data shape**: each retrieved item = `{answer_id, question_id, question_title, chunk_text, score, is_accepted, source_stage:"vector_only", hop:None, rel_type:None, trust_weight:None}`.

**Things to know**: the index holds exactly the KG's Answer nodes (parity with C/D). Exclusion is applied **before** the top-k cut (kg_corpus.py:179-205), so B always gets 5 unless the corpus runs out. `--require-grounding` default is false (:858); the official run R3 is "B-grounded" (official_run_matrix.py:54-64). B's `retrieval_latency_sec` times only the search (:604-613), unlike C/D (see findings). A legacy `legacy_sample` corpus path still exists in the file.

## 5. Condition C-v2 (c_retrieval_version v5)

**Steps** (all in `llm/c_graphrag/c_graphrag.py` unless noted)
0. Command (by hand): `--c-retrieval-version v5 --alpha 0.25 --allow-posthoc-cv2-cell` (flag :1807). Gate: `official_role_for_args` :1695 -> `check_cv2_posthoc_run` official_params.py:78 (n=384, grounded, leakage `thread`, alpha from `c_v2_params.json`: 0.25). `V5_FUSION_PINS` :214 override any CLI fusion value.
1. `main()` :1720: sampling :1934-1949, `get_all_answer_ids_for_questions` :1954, `connect_neo4j` :1957, `load_faiss_cache` :1961, SentenceTransformer, `load_kg_answer_index` :1975 (B's index), `EmbeddingCache` :1980, `prepare_resume` :2002, `process_sample` :2014.
2. Per question (`process_sample` :1173): `exclusion` :1256; `query_emb = query_vector(faiss_embeddings, id_to_row[qid])` :1268.
3. **Stage a, Entity Anchoring**: `select_answer_level_anchors(kg_index, query_emb, 3, exclusion)` (anchors.py:103): B's answer search top `N_B_ANSWERS=10` (anchors.py:88) -> 3 best distinct parent questions by best-answer cosine (widen to `ANSWER_SCAN_MAX=50` if fewer). `fetch_answer_pool()` :619 turns B's 10 answers into candidate rows.
4. **Stage b, Graph Traversal**: `traverse_graph(..., max_hops=2, trust_weights=True)` :532. 1-hop: anchor -HAS_ACCEPTED_ANSWER|HAS_ANSWER-> Answer. 2-hop: anchor -IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM-> Question2 -> Answer, `LIMIT 50` (:605). Answer weight = 1.0 if accepted else `a.trustScore` (`_qa_weight_cypher` :223); 2-hop weight = `r2.weight * answer weight`.
5. **Stage c, Semantic Expansion**: `semantic_expansion()` :736. Seeds = first 3 unique `via_question`s of the traversal rows; 3 neighbours per seed from the question FAISS IVF; answerable-only with overfetch 20 (`_select_answerable_expansion` :675). B's pool is not a seed source.
6. **Fusion**: `fuse_and_rank()` :932 (v5 path): `trust = 1.0*min(edge_weight,1) + 0.0*intrinsic` (:995; expansion edge weight x 0.4, :1005); dedup by answer_id keeping highest trust (:1075); `sim` = cosine(query, truncated 400-token chunk) :1089; `sim_norm` = min-max over the pool :1090 (`min_max_normalize` :836); **`final_score = (1-alpha)*sim_norm + alpha*trust`** :1099; sort `(-final, answer_id)`; v5 filter: drop non-accepted answers with `answer_score < 0`, refill by similarity (:1107-1114, `_is_negative_unaccepted` :926). Top 5.
7. `assert_no_leakage` :1346; `build_graphrag_messages` :1402; call :1406; `extract_citations` :1417; `compute_similarity` :1423; write :1496.

**trustScore** (offline): `trust_answer` trust_formulas.py:85 = `0.5*norm_log(score;P99) + 0.3*is_accepted + 0.2*w_auth`; `norm_log = clip(log1p(max(score,0))/log1p(P99),0,1)` (:57); `w_auth` = same log-normalisation of author reputation (:76). Version `v3-logscore` (:28). Written to Neo4j by `01_data_cleaning/14_apply_logscore_trust.py:97`.

**Leakage layers in C-v2**: (1) `kg.search` filters with the exclusion before the cut; (2) `fetch_answer_pool`, `traverse_graph`, expansion Cypher all carry `NOT a.id IN $exclude_a` / `NOT q.id IN $exclude_q`; (3) `assert_no_leakage` raises on the final list.

**Real data example** (first record of `results/c_v5_devlarge_gen_alpha025/...n150...v5-alpha0-25_devlarge...jsonl`, dev-large, not the test run): anchors `[{26145350, sim 0.6832}, {32237526, 0.6364}, {31382519, 0.6318}]`; `n_b_answers=10`, `n_graph_candidates=10`, `n_expansion_candidates=11`, `candidate_pool_size=25`, `v5_n_filtered=1`, `v5_n_refilled=0`; top item: `answer_id 26145420, hop 1, rel_type HAS_ACCEPTED_ANSWER, source_stage graph_traversal, trust 1.0, sim 0.6832, sim_norm 1.0, final_score 1.0, alpha 0.25`; `leakage {mode thread, n_excluded_q 1, n_excluded_a 1, n_hits_filtered 4, final_k 5}`; `retrieval_latency_sec 7.586`, `end_to_end_latency_sec 13.927`; `cited_source_ids [2773896, 26145350]`, `has_valid_citation True`.

**Things to know**: differs from B in the scoring/candidate pool and the trust weight, not in the index or the prompt. With alpha=0.25 relevance has weight 0.75. Config hash includes a `v5` block (:1594).

## 6. Condition D: dual-level (v5)

**Steps** (`llm/d_lightrag/d_lightrag.py`)
1. `main()` :1152; sampling :1246-1264; `connect_neo4j` :1271; `load_faiss_cache` :1273; `process_sample` :1304 (def :846).
2. Per question: exclusion :896; `query_emb = query_vector(...)` :903.
3. Anchoring: `select_answerable_anchors(..., n=3, ...)` :910 (anchors.py:41): scan question FAISS list (depth `ANCHOR_SCAN_DEPTH=400`), keep questions with >=1 non-excluded answer.
4. Low level: `retrieve_low_level_v4()` :548 (call :923): 1-hop answers of `anchors[:3]`; `relevance_score` = cosine(query, anchor Question vector) via `question_scores` :533.
5. High level: `retrieve_high_level_v5()` :649 (call :928): neighbours via IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM having >=1 answer, cap `HIGH_LEVEL_CANDIDATE_CAP=100` (:205), top 3 by cosine, then extended until >=5 distinct answers (`select_high_level_fill` :634).
6. `fuse_dual_level()` :734 (call :950): dedup by highest `relevance_score`, sort `(-score, answer_id)`, top 5, truncate to 400 tokens; `trust_weight=None`.
7. `assert_no_leakage` :956; `build_lightrag_messages` :980; call :984; `extract_citations` :995; cosine :1001; write :1064.

**Things to know**: D reads the same Neo4j KG and FAISS cache as C but never reads `trustScore`, never uses semantic expansion, and has no accepted-answer bonus. Its "low/high level" are anchor questions and graph neighbours; there is no LLM entity extraction (docstring d_lightrag.py:12-24), so it is an adaptation, not LightRAG itself.

## 7. Evaluation (shared)

- Cosine similarity: in-run (`compute_similarity`), mean/median in `official_report.py:420`.
- Panel: `judge_panel.py:734` -> `load_panel_items` :169 -> `plan_tasks` :569 -> `run_tasks` :622 -> `call_judge` :291; judge-v2.3, temperature 0, three DeepInfra judges (Llama-3.3-70B, DeepSeek-V3.2, Qwen3-235B; `judge_panel_config.py:114`). `aggregate_labels` (judge_panel_aggregate.py:78): 2-of-3; ABSTAIN if >=2 judges abstain (:59). Hallucination rate excludes ABSTAIN (primary).
- NF2: share of answers with `has_valid_citation` (`official_report.py:459`); validity = cited `[SO-id]` is a `question_id` in `retrieved_context` (citations.py:30-60).
- Latency / NF3: per-answer timings in record schema r3 (record_schema.py:57); NF3 = p95 of `end_to_end_latency_sec`, Condition C only, <=15 s (`official_report.py:58`, `nf3` :478). File-log lines `[latency] cond=X ...` parsed by `latency_report.py:27/:34`.

## 8. Questions an examiner might ask

1. **Where is leakage prevented?** `llm/common/leakage.py:117` builds the exclusion (eval question + all its thread answers incl. accepted, mode `thread`, :37). It is applied in B at `kg.search` (kg_corpus.py:179), in C-v2 at the anchor search plus every Cypher (`c_graphrag.py:532-645`, `:736`), in D at anchors and both levels; verified by `assert_no_leakage` (leakage.py:137; B:615, C:1346, D:956).
2. **How is trustScore computed?** `trust_formulas.py:85`: `0.5*norm_log(score) + 0.3*accepted + 0.2*w_auth(reputation)`; stored on Answer nodes (`14_apply_logscore_trust.py:97`).
3. **Difference B vs C-v2?** Same index, same query text family, same exclusion and prompt text. C-v2 additionally adds graph traversal and expansion candidates and re-ranks the union with `(1-alpha)*sim_norm + alpha*trust` (c_graphrag.py:1099) plus the negative-score filter (:1107). B is plain top-5 cosine (b:489).
4. **Difference C-v2 vs D?** D has no trust, no expansion, no pool from B's search, anchors by question-level FAISS (anchors.py:41), score = cosine only (d_lightrag.py:734). C-v2 anchors from answer-level search (anchors.py:103) and ranks by relevance + trust.
5. **How is NF2 computed?** `extract_citations` (citations.py:30) -> `has_valid_citation`; aggregated at `official_report.py:459`. Extra breakdown: `compute_citation_report` (citations.py:118).
6. **Where is latency measured?** `t_query_start` / `t_answer_end` in each `process_sample` (A:373/378, B:601/639, C:1252/1407, D:893/985); stored via `latency_fields`/`answer_timing` (record_schema.py:49/57).
7. **How are samples kept nested and identical across conditions?** Same reservoir seed 42, pool 1536, token filter, permutation; test = positions 1..n; `verify_sample` checks against `llm/sample_ids/test_ids_v1.json` (sample_split.py:129).
8. **What does ABSTAIN mean and where is it handled?** It is a judge label (`judge_panel_aggregate.py:34`), when the answer does not attempt to answer (judge_binary.py:46). With empty context the grounded prompt asks the model to say no sources were found (prompts.py:145).
9. **Why can the same question get different top-5 in B and C-v2?** C-v2 mixes B's 10 answers with traversal/expansion items and re-ranks; trust adds weight alpha=0.25.
10. **Is C-v2 an official run?** No: post-hoc cell, alpha chosen on dev-large (docs/DEVLARGE_ALPHA_SELECTION.md), gated by `--allow-posthoc-cv2-cell`; official run R5 uses v4 alpha 0.5 (official_params.json).

## 9. Discrepancies / findings

1. **`run.py` does not launch C-v2.** `_condition_c_default_args()` (run.py:27) hard-codes `--c-retrieval-version v3`; the code default is v4 (c_graphrag.py:212). C-v2 needs a manual command.
2. **C-v2 test-cell output is empty.** `results/c_v2_posthoc_test/condition_c_..._v5-alpha0-25_...dc94ff58f6.jsonl` is 0 bytes; its `.invocations.jsonl` records one start at 2026-10-31T07:57:54Z. So no test-sample C-v2 results exist yet in that file; shapes above come from dev-large.
3. **Sampling code is copied, not shared**, in A, B, C, D (and `compute_similarity`, `connect_neo4j`, `load_faiss_cache`). Equality is by copy and by the frozen-ID check, not by a single import. C has its own `sample_questions_split` (c_graphrag.py:375) besides `llm/sample_split.py:24`; the devlarge offset exists in both (434 / 435-1).
4. **`docs/FROZEN_PARAMETERS.md` has no C-v2 section** (0 matches for c_v2) and several `c_graphrag.py` line refs there are stale (e.g. `LIMIT 50` listed at :583, actual :605; trust cap :218 vs :232; overfetch :224 vs :238). Its "official" C is v4, alpha 0.5; C-v2 uses `c_v2_params.json` (alpha 0.25, `selection_record.commit` null).
5. **C `pct_no_retrieval` counts `n_anchors == 0`** (c_graphrag.py:2112, :2137), not `len(retrieved) == 0`. The latter is counted separately as `n_no_context` (:1344).
6. **Latency definitions differ**: B's `retrieval_latency_sec` starts at `t_retrieval_start` (b:604, search only); C and D start at `t_query_start` (C:1252, D:893), so they include exclusion building and query-vector fetch. Compare retrieval latency across conditions with care; `end_to_end_latency_sec` is consistent.
7. **Query vector differs between B and C-v2**: B encodes `build_query_text(Title, parquet Body)` (b:606-607); C-v2 reads the cached question embedding (Neo4j title + body[:1000]). `llm/evaluation/analysis/check_query_parity.py` measures the difference; I did not run it and did not read its report.
8. **Neo4j database name**: `graphrag` is in `backend/.env.example:7` and docs; the code default is `'neo4j'` (c_graphrag.py:449+). The real value comes from `.env`, which I did not open.
9. **Citation label uses question_id** (`[SO-<question_id>]`, prompts.py:153-164), so a citation is "valid" if any retrieved answer belongs to that question, not that specific answer.
10. **Generator temperature/max_tokens are not sent** (client_factory.py:40-44): provider defaults.
11. **Cannot be confirmed from code**: actual panel results and rates (no paid/judge pipeline run), whether an official C v4 run exists on disk, and `.env` values.
12. FastAPI path `engine_service.run_condition_c` (:953) defaults `c_retrieval_version` to `"v2"` (:979) and no `kg_index` is passed in the lines I read, so v5 via the dashboard was **not confirmed** (ambiguous).
