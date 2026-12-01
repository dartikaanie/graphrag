# sumber: llm/b_rag/b_condition_b_rag.py, baris 489-511, commit working tree (diubah vs HEAD b35b631); llm/b_rag/b_condition_b_rag.py, baris 522-528, commit working tree (diubah vs HEAD b35b631); llm/b_rag/b_condition_b_rag.py, baris 532-549, commit working tree (diubah vs HEAD b35b631); llm/b_rag/b_condition_b_rag.py, baris 552-565, commit working tree (diubah vs HEAD b35b631); llm/c_graphrag/c_graphrag.py, baris 881-892, commit working tree (diubah vs HEAD b35b631); llm/c_graphrag/official_params.py, baris 149-149, commit working tree (diubah vs HEAD b35b631)
def retrieve_context_kg(embed_model, kg: KGAnswerIndex, query_text: str, top_k: int, exclusion,
                        query_emb: np.ndarray | None = None, stats: dict | None = None) -> list[dict]:
    """Korpus KG: top_k jawaban (cosine, exact search) SETELAH exclusion per
    query (kg.search over-fetch lalu filter), teks diambil dari
    kg_answers.parquet via DuckDB -- doc_text = teks yang di-encode saat
    build, identik dgn chunk_text C utk answer_id yang sama. Tanpa Neo4j."""
    if query_emb is None:
        query_emb = encode_query(embed_model, query_text)
    hits = kg.search(query_emb, top_k, exclusion, stats=stats)
    docs = kg.fetch_docs([int(kg.answer_ids[row]) for row, _ in hits])
    results = []
    for row, score in hits:
        aid = int(kg.answer_ids[row])
        d = docs[aid]
        results.append({
            "answer_id": aid,
            "question_id": int(d["question_id"]),
            "question_title": d["question_title"],
            "chunk_text": d["doc_text"],
            "score": score,
            "is_accepted": bool(d["is_accepted"]),
        })
    return add_vector_only_provenance(results)

# (c_retrieval_version v5: score = (1 - alpha) * sim_norm + alpha * w, sim_norm = min-max cosine over the pool, w = the
# Cypher weight of c_graphrag._qa_weight_cypher via fetch_answer_pool; ties by answer id) over B's top-10 answers (the
# pool C v5 takes from B's search, llm.common.anchors.N_B_ANSWERS), keeping top_k. No traversal, no expansion.
# Opt-in (--rerank); the default path above is untouched. This path reads the weights from Neo4j (B proper never does).
# ---------------------------------------------------------------------
RERANK_MODES = ("acc", "acc_vote")  # acc = C-Acc weight (accepted 1/0), acc_vote = C-Acc+Vote weight
RERANK_POOL = 10                    # == llm.common.anchors.N_B_ANSWERS

def rerank_by_trust(pool: list[dict], weights: dict, alpha: float, top_k: int) -> list[dict]:
    """Pure: `pool` = B hits in cosine order (item["score"] = cosine), `weights` = answer_id -> w (missing = 0.0).
    Returns the top_k items by (-final_score, answer_id), each with sim_norm / trust / final_score / alpha / pool_rank."""
    from llm.c_graphrag.c_graphrag import min_max_normalize  # the very function C uses

    norms = min_max_normalize([float(r["score"]) for r in pool])
    scored = []
    for pool_rank, (r, sn) in enumerate(zip(pool, norms), start=1):
        w = float(weights.get(int(r["answer_id"]), 0.0))
        scored.append(((1 - alpha) * sn + alpha * w, r, sn, w, pool_rank))
    scored.sort(key=lambda t: (-t[0], int(t[1]["answer_id"])))
    out = []
    for fs, r, sn, w, pool_rank in scored[:top_k]:
        item = dict(r)
        item.update({"sim_norm": round(float(sn), 4), "trust": round(w, 4), "final_score": round(float(fs), 4),
                     "alpha": alpha, "pool_rank": pool_rank})
        out.append(item)
    return out

def retrieve_context_kg_reranked(embed_model, kg: KGAnswerIndex, query_text: str, top_k: int, exclusion, rerank: str,
                                 driver, database, query_emb: np.ndarray | None = None,
                                 stats: dict | None = None) -> list[dict]:
    from llm.c_graphrag.c_graphrag import fetch_answer_pool
    from llm.c_graphrag.official_params import MAIN_ALPHA

    if rerank not in RERANK_MODES:
        raise ValueError(f"rerank must be one of {RERANK_MODES}, got {rerank!r}")
    pool = retrieve_context_kg(embed_model, kg, query_text, max(RERANK_POOL, top_k), exclusion, query_emb, stats=stats)
    rows = fetch_answer_pool(driver, database, [r["answer_id"] for r in pool], set(), set(),
                             binary_trust=(rerank == "acc"), net_score_filter=False, vote_trust=(rerank == "acc_vote"))
    weights = {int(r["answer_id"]): float(r["edge_weight"] or 0.0) for r in rows}
    final = rerank_by_trust(pool, weights, MAIN_ALPHA, top_k)
    return add_vector_only_provenance(final)  # ranks 1..k = the reranked order

def min_max_normalize(values: list[float]) -> list[float]:
    """Per docs/DECISION_C_SCORING.md's sim_norm definition: min-max over
    the given pool. If all values are equal (including a single-item
    pool), every normalized value is 1 -- NOT 0 or NaN, so a uniformly
    irrelevant-but-tied pool doesn't get final_score=0 by a division
    artifact."""
    if not values:
        return []
    lo, hi = min(values), max(values)
    if hi - lo == 0:
        return [1.0 for _ in values]
    return [(v - lo) / (hi - lo) for v in values]

MAIN_ALPHA = 0.25  # inherited from the C-v2 dev-large selection, never re-selected for these weights
