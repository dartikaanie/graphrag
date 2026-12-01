# sumber: llm/c_graphrag/c_graphrag.py, baris 230-233, commit working tree (diubah vs HEAD b35b631); llm/c_graphrag/c_graphrag.py, baris 236-244, commit working tree (diubah vs HEAD b35b631); llm/c_graphrag/c_graphrag.py, baris 656-685, commit working tree (diubah vs HEAD b35b631); llm/c_graphrag/c_graphrag.py, baris 977-1192, commit working tree (diubah vs HEAD b35b631)
def _vote_norm_cypher(ans_var: str = "a") -> str:
    d = f"log(1.0 + {VOTE_P99_A})"
    return (f"(CASE WHEN {ans_var}.score IS NULL OR {ans_var}.score <= 0 THEN 0.0 "
            f"WHEN log(1.0 + {ans_var}.score) >= {d} THEN 1.0 ELSE log(1.0 + {ans_var}.score) / {d} END)")

def _qa_weight_cypher(rel_var: str, binary: bool = False, vote: bool = False, uniform: bool = False) -> str:
    if uniform:  # C-0 (docs/c_0_b_acc_setup.md): every answer weighs 1.0; accepted / score / trustScore are not read
        return "1.0"
    if vote:
        return (f"({VOTE_W_ACCEPTED} * CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END "
                f"+ {VOTE_W_VOTES} * {_vote_norm_cypher()})")
    if binary:
        return f"CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END"
    return f"CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END"

def fetch_answer_pool(driver, database, answer_ids: list, exclude_question_ids: set, exclude_answer_ids: set,
                      binary_trust: bool = False, net_score_filter: bool = True, vote_trust: bool = False, uniform_trust: bool = False) -> list:
    """v5: the candidates for B's top answers, shaped like traverse_graph()'s 1-hop rows (the answer's own question
    is its via question and anchor; w_qq' = 1, so edge_weight is the answer weight alone). The exclusion is applied
    again in the query, on top of the one the answer search already applied. `binary_trust`/`net_score_filter`: as in
    traverse_graph()."""
    if not answer_ids:
        return []
    tcol = _trust_col(binary_trust or vote_trust or uniform_trust)
    with driver.session(database=database) as session:
        result = session.run(
            f"""
            MATCH (q:Question)-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
            WHERE a.id IN $answer_ids AND NOT a.id IN $exclude_a AND NOT q.id IN $exclude_q
            RETURN q.id AS via_question_id, q.title AS via_question_title,
                   a.id AS answer_id, a.body AS answer_body, {tcol} AS answer_trust_score,
                   a.isAccepted AS is_accepted{_v5_score_col(net_score_filter)},
                   {_qa_weight_cypher("r", binary_trust, vote_trust, uniform_trust)} AS edge_weight, 1 AS hop,
                   type(r) AS rel_type
            ORDER BY a.id ASC
            """,
            answer_ids=[int(a) for a in answer_ids], exclude_a=list(exclude_answer_ids) or [-1],
            exclude_q=list(exclude_question_ids) or [-1],
        )
        out = []
        for record in result:
            c = dict(record)
            c["anchor_id"] = c["via_question_id"]
            out.append(c)
    return out

def fuse_and_rank(graph_candidates: list, expansion_candidates: list, top_k: int,
                   token_chunk_limit: int, fusion_mode: str = "trust_weighted",
                   w_path_trust: float = DEFAULT_FUSION_W_PATH_TRUST,
                   w_intrinsic: float = DEFAULT_FUSION_W_ANSWER_INTRINSIC_TRUST,
                   expansion_trust_cap: float = DEFAULT_SEMANTIC_EXPANSION_TRUST_CAP,
                   c_retrieval_version: str = "v2", alpha: float | None = None,
                   embed_model=None, query_emb: np.ndarray | None = None,
                   embedding_cache=None, accepted_only: bool = DEFAULT_ACCEPTED_ONLY,
                   use_author_trust: bool = DEFAULT_USE_AUTHOR_TRUST,
                   trace: dict | None = None, net_score_filter: bool = True) -> tuple[list, dict]:
    """Fusi graph_candidates + expansion_candidates -> top-K unified context.
    Returns (final_context_items, meta) -- `meta` is {} for
    c_retrieval_version="v2" (nothing new to report); for "v3" it carries
    {"candidate_pool_size": N} (Step 3.5's required per-question pool
    size), per docs/DECISION_C_SCORING.md.

    `fusion_mode` (c_retrieval_version="v2" ONLY -- ignored entirely for
    "v3", where `alpha` supersedes it):
      - "trust_weighted" (default): PERSIS perilaku asli -- combined_score
        dari w_path_trust*edge_weight + w_intrinsic*answer_trust_score
        (proxy expansion_trust_cap utk kandidat expansion-only), dedup by
        answer_id keep HIGHEST score, ranked by combined_score desc.
      - "uniform": ablasi utk mengisolasi kontribusi trust-weighting --
        combined_score TIDAK dipakai utk ranking. Urutan final murni dari
        urutan penemuan (graph_traversal dulu baru semantic_expansion, hop 1
        sebelum hop 2 dalam tiap grup, urutan asli traverse_graph()/
        semantic_expansion() dipertahankan di dalam grup itu). Dedup by
        answer_id keep kemunculan PERTAMA (bukan skor tertinggi -- tidak ada
        skor yang relevan dibandingkan pada mode ini). combined_score tetap
        dihitung & diisi di record (skema JSONL tetap konsisten dgn mode
        trust_weighted) tapi diabaikan untuk urutan/seleksi top-K.

    v3 (c_retrieval_version="v3"): final_score = (1-alpha)*sim_norm +
    alpha*trust, where trust is the SAME combined_score computed below
    (optionally author-trust-adjusted, see `use_author_trust`), and
    sim_norm is min_max_normalize() of each candidate's cosine
    similarity to `query_emb`, computed on the FINAL, post-truncation
    chunk_text (the text actually shown to the LLM) -- see
    docs/DECISION_C_SCORING.md's Definitions section for why. alpha=1 is
    mathematically identical to v2 trust_weighted's own ranking (same
    trust, sim term weighted to 0); alpha=0 ranks purely by sim_norm.

    PROVENANCE (llm/common/item_provenance.py; capture only -- no selection,
    score or order depends on it): every item carries `path`, `anchor_id`,
    `via_question_id`, `rank` and `alt_paths`. When one answer_id is reachable
    by several paths the dedup rule is the one above, unchanged: the candidate
    with the highest combined_score wins, a tie going to the one seen first
    (graph candidates in traverse_graph() order -- hop 1, then hop 2 by edge
    weight desc / answer_id asc -- then expansion); in "uniform" mode the
    first seen wins. The winner's path is `path`; every other distinct path to
    that answer is kept in `alt_paths`, ordered by combined_score desc, then
    stage/hop, then node ids (deterministic whatever the input order).

    `trace` (optional dict, filled in place): record-level `not_selected` and
    `below_cutoff` (iprov.build_trace) from the candidates and the ranking this
    function already holds; nothing is computed or queried for it.

    `net_score_filter` (v5 only; default True = Amendment 19): False (C-noTrust) skips the filter and its refill, so
    the top_k is the plain final-score ranking.
    """
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")

    all_candidates = []
    for c in graph_candidates:
        intrinsic = c.get("answer_trust_score") or 0.0
        score = (w_path_trust * min(c["edge_weight"] or 0.0, 1.0)
                 + w_intrinsic * intrinsic)
        c = dict(c)
        c["combined_score"] = score
        c["source_stage"] = "graph_traversal"
        c["_path"] = _candidate_path(c)
        all_candidates.append(c)

    for c in expansion_candidates:
        intrinsic = c.get("answer_trust_score") or 0.0
        proxy_weight = min(c["edge_weight"] or 0.0, 1.0) * expansion_trust_cap
        c = dict(c)
        c["edge_weight"] = proxy_weight
        c["combined_score"] = (w_path_trust * proxy_weight
                                + w_intrinsic * intrinsic)
        c["source_stage"] = "semantic_expansion"
        c["_path"] = _candidate_path(c)
        all_candidates.append(c)

    if not alpha_ranking(c_retrieval_version):
        if fusion_mode == "uniform":
            # Ablasi: ranking TIDAK memprioritaskan trust. Dedup keep FIRST
            # occurrence (urutan penemuan asli, bukan skor tertinggi), lalu
            # potong ke top_k tanpa sort by combined_score.
            best_by_answer = {}
            for c in all_candidates:
                aid = c["answer_id"]
                if aid not in best_by_answer:
                    best_by_answer[aid] = c
            ordered = list(best_by_answer.values())
            top, rest = ordered[:top_k], ordered[top_k:]
        else:
            # Dedup by answer_id, keep highest combined_score occurrence
            best_by_answer = {}
            for c in all_candidates:
                aid = c["answer_id"]
                if aid not in best_by_answer or c["combined_score"] > best_by_answer[aid]["combined_score"]:
                    best_by_answer[aid] = c

            # Secondary key answer_id ASC breaks ties deterministically (combined_score
            # can tie -- e.g. identical edge_weight/trustScore candidates) -- without it,
            # Python's stable sort falls back to `all_candidates` insertion order, which
            # itself depends on Neo4j's MATCH return order (not guaranteed stable run to
            # run without an explicit ORDER BY upstream).
            ranked = sorted(best_by_answer.values(), key=lambda c: (-c["combined_score"], c["answer_id"]))
            top, rest = ranked[:top_k], ranked[top_k:]

        final = []
        for rank, c in enumerate(top, start=1):
            doc_text = answer_doc_text(c['via_question_title'], c['answer_body'])
            doc_text = _truncate_doc_text(enc, doc_text, token_chunk_limit)
            final.append({
                **_provenance(c, rank, all_candidates),
                "question_id": int(c["via_question_id"]),
                "answer_id": int(c["answer_id"]),
                "chunk_text": doc_text,
                "trust_weight": round(float(c["edge_weight"] or 0.0), 4),
                "combined_score": round(float(c["combined_score"]), 4),
                "hop": c["hop"],
                "rel_type": c.get("rel_type"),
                "source_stage": c["source_stage"],
                "is_accepted": bool(c.get("is_accepted")) if c.get("is_accepted") is not None else None,
            })
        if trace is not None:
            trace.update(iprov.build_trace(all_candidates, final, [
                [c["answer_id"], top_k + 1 + i, c["combined_score"]] for i, c in enumerate(rest[:iprov.TRACE_CAP_BELOW_CUTOFF])]))
        return final, {}

    # --- v3 ---
    if accepted_only:
        all_candidates = [c for c in all_candidates if c.get("is_accepted")]

    # Dedup by answer_id, keep highest combined_score occurrence (same
    # policy as v2 trust_weighted's dedup -- the trust term feeding
    # final_score is this SAME combined_score).
    best_by_answer = {}
    for c in all_candidates:
        aid = c["answer_id"]
        if aid not in best_by_answer or c["combined_score"] > best_by_answer[aid]["combined_score"]:
            best_by_answer[aid] = c
    pool = sorted(best_by_answer.values(), key=lambda c: c["answer_id"])
    candidate_pool_size = len(pool)

    if not pool:
        if trace is not None:
            trace.update(iprov.build_trace([], [], []))
        return [], {"candidate_pool_size": 0}

    doc_texts = []
    for c in pool:
        doc_text = answer_doc_text(c['via_question_title'], c['answer_body'])
        doc_texts.append(_truncate_doc_text(enc, doc_text, token_chunk_limit))

    answer_ids = [int(c["answer_id"]) for c in pool]
    sims = compute_candidate_similarities(embed_model, query_emb, doc_texts, answer_ids, cache=embedding_cache)
    sim_norms = min_max_normalize(sims)

    alpha_val = 1.0 if alpha is None else alpha
    scored = []
    for c, doc_text, sim, sim_norm in zip(pool, doc_texts, sims, sim_norms):
        trust = c["combined_score"]
        if use_author_trust:
            author_weight = c.get("author_weight") or 0.0
            trust = (1 - AUTHOR_TRUST_BETA) * trust + AUTHOR_TRUST_BETA * author_weight
        final_score = (1 - alpha_val) * sim_norm + alpha_val * trust
        scored.append((c, doc_text, sim, sim_norm, trust, final_score))

    scored.sort(key=lambda t: (-t[5], t[0]["answer_id"]))
    v5_meta = {}
    if c_retrieval_version == "v5" and not net_score_filter:
        top, rest = scored[:top_k], scored[top_k:]
        v5_meta = {"n_filtered": 0, "n_refilled": 0}
    elif c_retrieval_version == "v5":
        # Amendment 19 filter: drop non-accepted answers with net score < 0; refill from the dropped by similarity
        # (sim desc, answer id asc) when fewer than top_k remain. No parameter.
        kept = [t for t in scored if not _is_negative_unaccepted(t[0])]
        dropped = [t for t in scored if _is_negative_unaccepted(t[0])]
        refill = sorted(dropped, key=lambda t: (-t[2], t[0]["answer_id"]))[:max(0, top_k - len(kept))]
        top = kept[:top_k] + refill
        taken = {t[0]["answer_id"] for t in top}
        rest = [t for t in kept[top_k:] if t[0]["answer_id"] not in taken] + \
               [t for t in dropped if t[0]["answer_id"] not in taken]
        v5_meta = {"n_filtered": len(dropped), "n_refilled": len(refill)}
    else:
        top, rest = scored[:top_k], scored[top_k:]

    final = []
    for rank, (c, doc_text, sim, sim_norm, trust, final_score) in enumerate(top, start=1):
        final.append({
            **_provenance(c, rank, all_candidates),
            "question_id": int(c["via_question_id"]),
            "answer_id": int(c["answer_id"]),
            "chunk_text": doc_text,
            "trust_weight": round(float(c["edge_weight"] or 0.0), 4),
            "combined_score": round(float(c["combined_score"]), 4),
            "hop": c["hop"],
            "rel_type": c.get("rel_type"),
            "source_stage": c["source_stage"],
            "is_accepted": bool(c.get("is_accepted")) if c.get("is_accepted") is not None else None,
            "sim": round(float(sim), 4),
            "sim_norm": round(float(sim_norm), 4),
            "trust": round(float(trust), 4),
            "final_score": round(float(final_score), 4),
            "alpha": alpha_val,
            "rank": rank,
        })
    if trace is not None:
        trace.update(iprov.build_trace(all_candidates, final, [
            [t[0]["answer_id"], top_k + 1 + i, t[5]] for i, t in enumerate(rest[:iprov.TRACE_CAP_BELOW_CUTOFF])]))
    return final, {"candidate_pool_size": candidate_pool_size, **v5_meta}
