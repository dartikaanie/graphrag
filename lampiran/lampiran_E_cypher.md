# Lampiran E: query Cypher dan pembobot (verbatim dari llm/c_graphrag/c_graphrag.py)

## _vote_norm_cypher  (baris 230-233)
```python
def _vote_norm_cypher(ans_var: str = "a") -> str:
    d = f"log(1.0 + {VOTE_P99_A})"
    return (f"(CASE WHEN {ans_var}.score IS NULL OR {ans_var}.score <= 0 THEN 0.0 "
            f"WHEN log(1.0 + {ans_var}.score) >= {d} THEN 1.0 ELSE log(1.0 + {ans_var}.score) / {d} END)")
```

## _qa_weight_cypher  (baris 236-244)
```python
def _qa_weight_cypher(rel_var: str, binary: bool = False, vote: bool = False, uniform: bool = False) -> str:
    if uniform:  # C-0 (docs/c_0_b_acc_setup.md): every answer weighs 1.0; accepted / score / trustScore are not read
        return "1.0"
    if vote:
        return (f"({VOTE_W_ACCEPTED} * CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END "
                f"+ {VOTE_W_VOTES} * {_vote_norm_cypher()})")
    if binary:
        return f"CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END"
    return f"CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END"
```

## traverse_graph  (baris 565-653)
```python
def traverse_graph(driver, database, anchor_ids: list, exclude_question_ids: set,
                    exclude_answer_ids: set, max_hops: int = DEFAULT_MAX_HOPS,
                    edge_types: tuple | None = None, trust_weights: bool = False, binary_trust: bool = False,
                    net_score_filter: bool = True, vote_trust: bool = False, uniform_trust: bool = False) -> list:
    """`trust_weights` (v5 only; default False = the stored edge weights, the query text of v4 unchanged): the
    answer weight is 1.0 for HAS_ACCEPTED_ANSWER and a.trustScore otherwise (also in the 2-hop product and its
    LIMIT 50 ordering), and a.score is returned as answer_score for the net-score filter.
    `binary_trust` (with trust_weights): 0.0 instead of a.trustScore, everywhere above. `net_score_filter=False`: a.score
    is not returned.

    CATATAN: traversal saat ini FIXED di 1-hop (jawaban langsung anchor)
    + 2-hop (anchor -> Question terkait -> jawabannya). Tidak digeneralisasi
    ke N-hop sembarang -- kalau nanti butuh >2 hop, tulis query tambahan
    dgn pola yang sama (JANGAN pakai variable-length path [*1..N] tanpa
    exclusion per-hop, karena leakage exclusion HARUS diterapkan di
    SETIAP node yang dilewati, bukan cuma titik akhir).

    `max_hops`/`edge_types` (C retrieval v3 exploratory switches, Step
    4b): default (2, every type below) reproduces the query exactly as
    it always ran. `max_hops=1` skips the 2-hop query entirely.
    `edge_types` filters which relationship types each query's MATCH may
    traverse -- the two 1-hop fetch types (HAS_ACCEPTED_ANSWER,
    HAS_ANSWER) and the three 2-hop relation types (IS_RELATED_TO,
    TAG_COOCCUR, EMBED_SIM) are each intersected with `edge_types`
    independently, so e.g. edge_types=("HAS_ACCEPTED_ANSWER",) alone
    disables HAS_ANSWER's 1-hop fetch AND (having no 2-hop relation
    types left) the entire 2-hop query.
    """
    edge_types = set(edge_types) if edge_types is not None else set(DEFAULT_EDGE_TYPES)
    fetch_types = [t for t in ("HAS_ACCEPTED_ANSWER", "HAS_ANSWER") if t in edge_types]
    relation_types = [t for t in ("IS_RELATED_TO", "TAG_COOCCUR", "EMBED_SIM") if t in edge_types]

    exclude_q = list(exclude_question_ids) or [-1]
    exclude_a = list(exclude_answer_ids) or [-1]

    candidates = []
    if not fetch_types:
        return candidates

    fetch_pattern = "|".join(fetch_types)
    w1, w3, sc = (_qa_weight_cypher("r", binary_trust, vote_trust, uniform_trust), _qa_weight_cypher("r3", binary_trust, vote_trust, uniform_trust),
                  _v5_score_col(net_score_filter)) if trust_weights else ("r.weight", "r3.weight", "")
    tcol = _trust_col(trust_weights and (binary_trust or vote_trust or uniform_trust))
    with driver.session(database=database) as session:
        # 1-hop: jawaban langsung milik anchor
        result = session.run(
            f"""
            UNWIND $anchor_ids AS anchor_id
            MATCH (anchor:Question {{id: anchor_id}})-[r:{fetch_pattern}]->(a:Answer)
            WHERE NOT a.id IN $exclude_a
            RETURN anchor_id AS via_question_id, anchor.title AS via_question_title,
                   a.id AS answer_id, a.body AS answer_body, {tcol} AS answer_trust_score,
                   a.isAccepted AS is_accepted{sc}, {w1} AS edge_weight, 1 AS hop,
                   type(r) AS rel_type
            ORDER BY a.id ASC
            """,
            anchor_ids=anchor_ids, exclude_a=exclude_a,
        )
        for record in result:
            c = dict(record)
            c["anchor_id"] = c["via_question_id"]  # provenance: a 1-hop item's anchor IS its via_question
            candidates.append(c)

        # 2-hop: anchor -> Question terkait (IS_RELATED_TO/TAG_COOCCUR/EMBED_SIM)
        # -> jawaban Question terkait tsb. EXCLUDE eval question sbg Question
        # terkait (leakage prevention #2) DAN exclude jawabannya.
        if max_hops >= 2 and relation_types:
            relation_pattern = "|".join(relation_types)
            result = session.run(
                f"""
                UNWIND $anchor_ids AS anchor_id
                MATCH (anchor:Question {{id: anchor_id}})-[r2:{relation_pattern}]->(q2:Question)
                WHERE NOT q2.id IN $exclude_q
                MATCH (q2)-[r3:{fetch_pattern}]->(a:Answer)
                WHERE NOT a.id IN $exclude_a
                WITH anchor_id, q2, a, r2, r3, (r2.weight * {w3}) AS edge_weight
                ORDER BY edge_weight DESC, a.id ASC
                LIMIT 50
                RETURN q2.id AS via_question_id, q2.title AS via_question_title,
                       a.id AS answer_id, a.body AS answer_body, {tcol} AS answer_trust_score,
                       a.isAccepted AS is_accepted{sc}, edge_weight, 2 AS hop,
                       (type(r2) + '->' + type(r3)) AS rel_type,
                       anchor_id
                """,
                anchor_ids=anchor_ids, exclude_q=exclude_q, exclude_a=exclude_a,
            )
            candidates.extend(dict(record) for record in result)

    return candidates
```

## fetch_answer_pool  (baris 656-685)
```python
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
```

## semantic_expansion  (baris 777-874)
```python
def semantic_expansion(driver, database, traversal_candidates: list, index, ids_arr: np.ndarray,
                        sbert_model, n_expansion: int, already_seen_qids: set,
                        exclude_question_ids: set, exclude_answer_ids: set,
                        edge_types: tuple | None = None, stats: dict | None = None,
                        require_answer: bool = False, overfetch: int = EXPANSION_OVERFETCH,
                        trust_weights: bool = False, binary_trust: bool = False,
                        net_score_filter: bool = True, vote_trust: bool = False, uniform_trust: bool = False) -> list:
    """`trust_weights` (v5 only): same answer weight as traverse_graph(trust_weights=True); `binary_trust`/
    `net_score_filter` likewise.

    Ambil s.d. 3 via_question unik dari hasil traversal sbg query baru
    (F4: "simpul hasil Graph Traversal sebagai anchor pencarian vektor").
    Utk tiap query baru, cari n_expansion Question tetangga (vector search)
    yang BELUM pernah muncul, lalu ambil jawaban 1-hop-nya saja (TIDAK
    traversal lebih jauh lagi -- dibatasi supaya latency tetap terkendali,
    NF3 <=15 detik).

    `edge_types` (C retrieval v3 exploratory switch, Step 4b): filters
    the 1-hop fetch types the same way traverse_graph() does. Default
    (every type) reproduces the query exactly as it always ran. If
    neither HAS_ACCEPTED_ANSWER nor HAS_ANSWER survives the filter,
    expansion can fetch nothing and returns [] immediately.

    `require_answer` (Amendment 9; default False = the expansion every run
    before it used, unchanged): per seed, fetch overfetch*n_expansion +
    |excluded| FAISS candidates, keep only Questions with >= 1 Answer not in
    exclude_answer_ids (ONE Cypher EXISTS round-trip for all seeds), and take
    the first n_expansion of them by (similarity desc, id asc) not taken by an
    earlier seed. stats gets n_expansion_requested / n_expansion_answerable."""
    edge_types = set(edge_types) if edge_types is not None else set(DEFAULT_EDGE_TYPES)
    fetch_types = [t for t in ("HAS_ACCEPTED_ANSWER", "HAS_ANSWER") if t in edge_types]
    if not traversal_candidates or not fetch_types:
        return []

    seed_questions = {}
    for c in traversal_candidates:
        qid = c["via_question_id"]
        if qid not in seed_questions:
            seed_questions[qid] = c["via_question_title"] or ""
        if len(seed_questions) >= 3:
            break

    expansion_qids = set()
    seed_of: dict = {}  # provenance: expanded question id -> (seed question id, cosine). One seed per expanded Question
    #                     (both branches exclude Questions already taken by an earlier seed).
    if require_answer:
        expansion_qids = _select_answerable_expansion(
            driver, database, seed_questions, index, ids_arr, sbert_model, n_expansion,
            already_seen_qids | exclude_question_ids, exclude_answer_ids, fetch_types, overfetch, stats, seed_of)
    else:
        for qid, title in seed_questions.items():
            q_emb = embed_query(title, sbert_model)
            found = anchor_via_vector_search(
                q_emb, index, ids_arr, top_n=n_expansion,
                exclude_ids=already_seen_qids | exclude_question_ids | expansion_qids | {qid},
                stats=stats,
            )
            expansion_qids.update(fid for fid, _ in found)
            for fid, score in found:
                seed_of[fid] = (qid, score)

    if not expansion_qids:
        return []

    exclude_a = list(exclude_answer_ids) or [-1]
    fetch_pattern = "|".join(fetch_types)
    w1, sc = (_qa_weight_cypher("r", binary_trust, vote_trust, uniform_trust), _v5_score_col(net_score_filter)) if trust_weights \
        else ("r.weight", "")
    tcol = _trust_col(trust_weights and (binary_trust or vote_trust or uniform_trust))
    candidates = []
    with driver.session(database=database) as session:
        result = session.run(
            f"""
            UNWIND $qids AS qid
            MATCH (q:Question {{id: qid}})-[r:{fetch_pattern}]->(a:Answer)
            WHERE NOT a.id IN $exclude_a
            RETURN qid AS via_question_id, q.title AS via_question_title,
                   a.id AS answer_id, a.body AS answer_body, {tcol} AS answer_trust_score,
                   a.isAccepted AS is_accepted{sc}, {w1} AS edge_weight, 'semantic' AS hop,
                   type(r) AS rel_type
            ORDER BY a.id ASC
            """,
            qids=list(expansion_qids), exclude_a=exclude_a,
        )
        for record in result:
            c = dict(record)
            seed = seed_of.get(int(c["via_question_id"]))
            c["seed_id"] = None if seed is None else int(seed[0])
            c["seed_similarity"] = None if seed is None else round(float(seed[1]), 4)
            candidates.append(c)

    if stats is not None:
        # leakage audit: expansion Questions that contributed no answer
        # (all their answers excluded, or none at all) -- counted, not acted on
        contributed = {c["via_question_id"] for c in candidates}
        stats["expansion_qids"] = sorted(expansion_qids)
        stats["expansion_qids_empty"] = sorted(expansion_qids - contributed)
    return candidates
```

## Pembobot terender (hasil eksekusi _qa_weight_cypher)

C-Acc+Vote (vote_trust, rel=r / r3):

```cypher
(0.7 * CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END + 0.3 * (CASE WHEN a.score IS NULL OR a.score <= 0 THEN 0.0 WHEN log(1.0 + a.score) >= log(1.0 + 46.0) THEN 1.0 ELSE log(1.0 + a.score) / log(1.0 + 46.0) END))
```
```cypher
(0.7 * CASE WHEN type(r3) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END + 0.3 * (CASE WHEN a.score IS NULL OR a.score <= 0 THEN 0.0 WHEN log(1.0 + a.score) >= log(1.0 + 46.0) THEN 1.0 ELSE log(1.0 + a.score) / log(1.0 + 46.0) END))
```

C-Acc (binary_trust, r3):

```cypher
CASE WHEN type(r3) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END
```
