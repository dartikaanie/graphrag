"""Retrieval-only variants that test where the graph adds value (no generation, no judge, no API).

    python3 llm/evaluation/graph_variants.py [--sample-split test] [--out-dir results/graph_variants]

Per question, B's answer search gives the anchors and B's top-10 answers (exactly as C v5). Variants, all with the C-Acc trust
weight (accepted 1 / else 0), the C-v5 ranking `0.75*sim_norm + 0.25*w`, top-5, 400-token chunks, net-score filter off:

  c_acc          full C-Acc: B pool + 1-hop + 2-hop + semantic expansion (must reproduce the recorded C-Acc contexts)
  join           NO GRAPH: B pool + all answers of the anchor questions, read from the answers parquet with a plain join
  c_1hop         graph database, 1 hop only, no expansion (must equal `join`: validates the join)
  c_noexp        graph with 2 hops, no semantic expansion
  alpha50/75     full C-Acc candidates, trust weight alpha 0.5 / 0.75 (less similarity)
  nopool         anchors' graph candidates and expansion only, B's other top-10 answers not added
  anchors10      10 anchors instead of 3 (more 1-hop, 2-hop and expansion supply)

Output: per-variant JSONL of the top-5, and a summary (composition, accepted items, overlap with B / C-Acc / join, and the
context-relevance of the new items where a cached judge panel already scored them).
"""

from __future__ import annotations

import argparse
import ast
import glob
import json
import os
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
for p in (REPO_ROOT, REPO_ROOT / "llm" / "c_graphrag", REPO_ROOT / "llm" / "evaluation"):
    sys.path.insert(0, str(p))

import time  # noqa: E402
import duckdb  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

load_dotenv(REPO_ROOT / ".env")
import c_graphrag as cg  # noqa: E402
from llm.b_rag import b_condition_b_rag as b  # noqa: E402
from llm.common.anchors import select_answer_level_anchors  # noqa: E402
from llm.common.leakage import LeakageContext  # noqa: E402

TOP_K, N_ANCHOR, N_EXP, TOK = 5, 3, 3, 400
VARIANTS = ["c_acc", "join", "c_1hop", "c_noexp", "alpha50", "alpha75", "nopool", "anchors10"]


def join_candidates(con, answers_pq, questions_pq, answer_ids=None, question_ids=None, exclude_a=(), exclude_q=()):
    """The 1-hop step as a relational join. Rows shaped like traverse_graph / fetch_answer_pool rows, binary weight."""
    ea = list(exclude_a) or [-1]
    if answer_ids is not None:
        cond, ids = "a.Id IN (%s)" % ",".join(str(int(i)) for i in answer_ids), None
        extra = " AND q.Id NOT IN (%s)" % ",".join(str(int(i)) for i in (list(exclude_q) or [-1]))
    else:
        cond, extra = "a.ParentId IN (%s)" % ",".join(str(int(i)) for i in question_ids), ""
    rows = con.execute(f"""
        SELECT q.Id AS qid, q.Title AS title, a.Id AS aid, a.Body AS body,
               (q.AcceptedAnswerId = a.Id) AS acc
        FROM read_parquet('{answers_pq}') a JOIN read_parquet('{questions_pq}') q ON a.ParentId = q.Id
        WHERE {cond} AND a.Id NOT IN ({",".join(str(int(i)) for i in ea)}){extra}
        QUALIFY row_number() OVER (PARTITION BY a.Id ORDER BY q.match_source) = 1
        ORDER BY a.Id ASC""").fetchall()
    out = []
    for qid, title, aid, body, acc in rows:
        w = 1.0 if acc else 0.0
        out.append({"via_question_id": qid, "via_question_title": title, "answer_id": aid, "answer_body": body,
                    "answer_trust_score": w, "is_accepted": bool(acc), "edge_weight": w, "hop": 1,
                    "rel_type": "HAS_ACCEPTED_ANSWER" if acc else "HAS_ANSWER", "anchor_id": qid})
    return out


def ids_of(items):
    return [int(i["answer_id"]) for i in items]


def load_relevance():
    """{(question_id, answer_id): panel score} from every ctxrel panel file that already exists (no new judging)."""
    out = {}
    for f in glob.glob(str(REPO_ROOT / "results" / "**" / "ctxrel*_panel*.jsonl"), recursive=True):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            k = r.get("key")
            if k and len(k) == 3 and r.get("panel_score") is not None:
                out[(int(k[0]), int(k[1]))] = r["panel_score"]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample-split", default="test", choices=["test", "confirm"])
    ap.add_argument("--n-sample", type=int, default=384)
    ap.add_argument("--out-dir", default=str(REPO_ROOT / "results" / "graph_variants"))
    ap.add_argument("--limit", type=int, default=0, help="debug: first N questions only")
    ap.add_argument("--c-acc-run", default=None, help="recorded C-Acc run to validate against (default: the test C-Acc run)")
    args = ap.parse_args(argv)

    qp, ap_ = os.getenv("QUESTIONS_PARQUET"), os.getenv("ANSWERS_PARQUET")
    con = duckdb.connect()
    cg.log = b.log = lambda *a, **k: None
    cand = b.filter_by_token_limit(b.get_candidate_questions(con, qp, ap_, 384 * 4, 42))
    from llm.sample_split import sample_questions_split, verify_sample
    sample_df = sample_questions_split(cand, args.n_sample, 42, args.sample_split)
    verify_sample(sample_df["Id"], args.sample_split, args.n_sample)
    acc = b.get_accepted_answers(con, ap_, sample_df["AcceptedAnswerId"].dropna().unique().tolist())
    sample_df = sample_df.merge(acc, on="AcceptedAnswerId", how="left").dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)
    if args.limit:
        sample_df = sample_df.head(args.limit)
    qids = sample_df["Id"].astype(int).tolist()
    all_ans = cg.get_all_answer_ids_for_questions(con, ap_, qids)

    from sentence_transformers import SentenceTransformer
    from llm.b_rag.kg_corpus import load_kg_answer_index
    from llm.common.question_index import query_vector
    embed = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    kg = load_kg_answer_index(os.getenv("INDEX_CACHE_DIR", str(REPO_ROOT / "llm/b_rag/index_cache")), TOK, "all-MiniLM-L6-v2", log=lambda *a: None)
    ws = Path(os.getenv("KG_WORKSPACE_DIR", str(REPO_ROOT.parent / "01_data_cleaning" / "_kg_workspace")))
    findex, fids, femb, id_to_row = cg.load_faiss_cache(ws, lambda *a, **k: None)
    driver, db = cg.connect_neo4j(lambda *a, **k: None)
    leakage = LeakageContext.from_mode("thread")
    req_ans = cg.expansion_require_answer_default()
    pins = cg.V5_FUSION_PINS
    from embedding_cache import EmbeddingCache, default_cache_path
    ecache = EmbeddingCache(default_cache_path())  # the cache the real C runs use (answer_id -> chunk embedding)

    def fuse(cands, exp, alpha, emb, trace=None):
        return cg.fuse_and_rank(cands, exp, TOP_K, TOK, fusion_mode="trust_weighted", w_path_trust=pins["w_path_trust"],
                                w_intrinsic=pins["w_intrinsic"], expansion_trust_cap=pins["expansion_trust_cap"],
                                c_retrieval_version="v5", alpha=alpha, embed_model=embed, query_emb=emb, embedding_cache=ecache,
                                accepted_only=False, use_author_trust=False, trace=trace, net_score_filter=False)[0]

    def graph_parts(emb, excl, n_anchor, stats):
        anchors, hits = select_answer_level_anchors(kg, emb, n_anchor, excl, stats=stats)
        exq, exa = set(excl.question_ids), set(excl.answer_ids)
        pool_ids = [int(kg.answer_ids[r]) for r, _ in hits]
        pool = cg.fetch_answer_pool(driver, db, pool_ids, exq, exa, binary_trust=True, net_score_filter=False)
        aids = [q for q, _ in anchors]
        gc = cg.traverse_graph(driver, db, aids, exq, exa, max_hops=2, edge_types=None, trust_weights=True,
                               binary_trust=True, net_score_filter=False) if aids else []
        return anchors, pool_ids, pool, gc, aids, exq, exa

    def expansion(gc, aids, exq, exa, stats):
        return cg.semantic_expansion(driver, db, gc, findex, fids, embed, N_EXP, exq | set(aids), exq, exa, edge_types=None,
                                     stats=stats, require_answer=req_ans, trust_weights=True, binary_trust=True,
                                     net_score_filter=False)

    out = Path(args.out_dir) / args.sample_split
    out.mkdir(parents=True, exist_ok=True)
    files = {v: open(out / f"{v}.jsonl", "w", encoding="utf-8") for v in VARIANTS}
    base = {}
    for n, (_, row) in enumerate(sample_df.iterrows(), start=1):
        qid = int(row["Id"])
        excl = leakage.exclusion_for(qid, all_ans.get(qid, []), row["AcceptedAnswerId"])
        emb = query_vector(femb, id_to_row[qid]) if qid in id_to_row else cg.embed_query(b.build_query_text(row["Title"], row["Body"]), embed)
        st1: dict = {}
        T = {}
        t0 = time.time()
        anchors, pool_ids, pool, gc, aids, exq, exa = graph_parts(emb, excl, N_ANCHOR, st1)
        T["graph"] = time.time() - t0; t0 = time.time()
        exp = expansion(gc, aids, exq, exa, st1)
        T["exp"] = time.time() - t0; t0 = time.time()
        gc1 = [c for c in gc if c.get("hop") == 1]
        jpool = join_candidates(con, ap_, qp, answer_ids=pool_ids, exclude_a=exa, exclude_q=exq)
        j1 = join_candidates(con, ap_, qp, question_ids=aids, exclude_a=exa) if aids else []
        base[qid] = [int(i["answer_id"]) for i in b.retrieve_context_kg(embed, kg, b.build_query_text(row["Title"], row["Body"]), TOP_K, excl, emb)]
        res = {"c_acc": fuse(pool + gc, exp, 0.25, emb), "join": fuse(jpool + j1, [], 0.25, emb),
               "c_1hop": fuse(pool + gc1, [], 0.25, emb), "c_noexp": fuse(pool + gc, [], 0.25, emb),
               "alpha50": fuse(pool + gc, exp, 0.5, emb), "alpha75": fuse(pool + gc, exp, 0.75, emb),
               "nopool": fuse(gc, exp, 0.25, emb)}
        T["fuse7"] = time.time() - t0; t0 = time.time()
        st2: dict = {}
        _a, _p, pool10, gc10, aids10, exq10, exa10 = graph_parts(emb, excl, 10, st2)
        res["anchors10"] = fuse(pool10 + gc10, expansion(gc10, aids10, exq10, exa10, st2), 0.25, emb)
        T["anchors10"] = time.time() - t0
        if n <= 3:
            print("  timing", {k: round(v, 1) for k, v in T.items()}, flush=True)
        for v, items in res.items():
            files[v].write(json.dumps({"question_id": qid, "n_anchors": len(anchors), "b_top5": base[qid],
                                       "retrieved_context": [{k: it.get(k) for k in ("answer_id", "question_id", "is_accepted", "hop", "rel_type",
                                                                                      "source_stage", "final_score", "chunk_text")} for it in items]},
                                      default=str) + "\n")
        if n % 25 == 0:
            print(f"  {n}/{len(sample_df)}", flush=True)
    for f in files.values():
        f.close()
    driver.close()
    print("retrieval done ->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
