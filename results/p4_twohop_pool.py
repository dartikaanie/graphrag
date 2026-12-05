"""P4: why 2-hop candidates rarely reach the context (C-Acc, C-Acc+Vote). No generator/judge call, no API cost.

The external drive that holds the parquet files and the FAISS question cache is not needed: the candidate pool is
reconstructed from stored data + read-only Neo4j + the local B answer index:
  - pool ids and doc texts: results/alpha0_sanity_work/*.pools.json (the pool does not depend on alpha; ids checked
    against stored selected + not_selected);
  - B pool: kg_index.search on the query embedding (title + body[:1000] from the Neo4j Question node) -> fetch_answer_pool;
  - graph rows: c_graphrag.traverse_graph on the stored anchors (1-hop and 2-hop, same weight Cypher as the run);
  - pool ids not found in B pool / graph rows = semantic expansion, weight min(w,1) * 0.4 (the run's own proxy rule);
  - dedup (highest combined_score, first wins ties), sim_norm = min-max of cosine over the pool, final = 0.75 * sim_norm
    + 0.25 * w_path, sort (-final, answer_id) -- as fuse_and_rank. The replayed top-5 is compared with the stored top-5.
Also compares the stored alpha = 0 top-5 (results/alpha0_sanity_work) with condition B's stored top-5.

    ~/.pyenv/versions/3.10.9/bin/python results/p4_twohop_pool.py [--out results/p4_twohop_pool.json]
"""
import argparse
import glob
import json
import os
import statistics as st
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "llm" / "c_graphrag"))
sys.path.insert(0, str(ROOT / "results"))

STORED = {"C-Acc": "llm/c_graphrag/results/ablation_cv2_binarytrust_test/*7048606315.jsonl",
          "C-Acc+Vote": "llm/c_graphrag/results/main_cells/cacc_vote/*b71a886f71.jsonl"}
B_RUN = "llm/b_rag/results/condition_b_*4313f6c578.jsonl"
W = "results/alpha0_sanity_work/"
ALPHA0 = {"C-Acc": W + "retrieval_only_alpha0_C-Acc.jsonl", "C-Acc+Vote": W + "retrieval_only_alpha0_C-Acc_Vote.jsonl"}
POOLS = {"C-Acc": W + "retrieval_only_alpha0_C-Acc.pools.json", "C-Acc+Vote": W + "retrieval_only_alpha0_C-Acc_Vote.pools.json"}
ALPHA = 0.25
CAP = 0.4


def read(pattern):
    f = [x for x in glob.glob(str(ROOT / pattern)) if not x.endswith("invocations.jsonl")]
    assert len(f) == 1, (pattern, f)
    return [json.loads(l) for l in open(f[0])]


def med(v):
    return round(float(st.median(v)), 4) if v else None


def mean(v):
    return round(float(st.mean(v)), 4) if v else None


class Excl:
    def __init__(self, q, aids):
        self.question_ids, self.answer_ids = {q}, set(aids)

    def excludes(self, q, a):
        return q in self.question_ids or a in self.answer_ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results" / "p4_twohop_pool.json"))
    out = Path(ap.parse_args().out)
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from llm.c_graphrag import c_graphrag as cg
    from llm.common.text import answer_doc_text  # noqa: F401
    from retrieval_profile import neo4j_driver, thread_exclusion
    from sentence_transformers import SentenceTransformer
    from llm.b_rag.kg_corpus import load_kg_answer_index
    from llm.common.text import build_query_text

    embed_model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    kg = load_kg_answer_index(os.getenv("INDEX_CACHE_DIR", str(ROOT / "llm" / "b_rag" / "index_cache")), 400,
                              "all-MiniLM-L6-v2", lambda *x: None)
    drv, db = neo4j_driver()
    b_stored = {int(r["question_id"]): r for r in read(B_RUN)}
    qids = sorted(b_stored)
    excl_a = thread_exclusion(drv, db, qids)
    qtext = {}
    with drv.session(database=db) as s:
        for r in s.run("MATCH (q:Question) WHERE q.id IN $ids RETURN q.id AS id, q.title AS t, q.body AS b", ids=qids):
            qtext[int(r["id"])] = build_query_text(r["t"], r["b"])
    qemb = {q: cg.embed_query(qtext[q], embed_model) for q in qids}

    result = {"note": "pool reconstructed from stored data + Neo4j; alpha 0.25", "modes": {}}
    for name, kwargs in (("C-Acc", {"binary_trust": True}), ("C-Acc+Vote", {"vote_trust": True})):
        stored = {int(r["question_id"]): r for r in read(STORED[name])}
        pools = json.load(open(ROOT / POOLS[name]))
        pool_match = top5_match = 0
        n2l, nexl, nb_l = [], [], []
        q2 = q2_any = q2_sel = 0
        two = {"w": [], "s": [], "f": [], "r": []}
        one = {"w": [], "s": [], "f": [], "r": []}
        acc2 = n2tot = 0
        two_ranks_le5 = 0
        for q in qids:
            rec = stored[q]
            ex = Excl(q, excl_a[q])
            anchors = [int(a["question_id"]) for a in rec["anchor_question_ids"]]
            _, b_hits = cg.select_answer_level_anchors(kg, qemb[q], 3, ex) if hasattr(cg, "select_answer_level_anchors") else (None, None)
            b_ids = [int(kg.answer_ids[r]) for r, _ in b_hits]
            bc = cg.fetch_answer_pool(drv, db, b_ids, ex.question_ids, ex.answer_ids, net_score_filter=False, **kwargs)
            gc = cg.traverse_graph(drv, db, anchors, ex.question_ids, ex.answer_ids, max_hops=2, edge_types=None,
                                   trust_weights=True, net_score_filter=False, **kwargs)
            pool_texts = {int(k): v for k, v in pools[str(q)].items()}
            cands = []  # (aid, stage, hop, w, accepted) in fuse order
            for c in bc:
                cands.append((int(c["answer_id"]), "b_pool", 1, min(c["edge_weight"] or 0.0, 1.0), c.get("is_accepted")))
            for c in gc:
                cands.append((int(c["answer_id"]), "graph", c["hop"], min(c["edge_weight"] or 0.0, 1.0), c.get("is_accepted")))
            seen = {c[0] for c in cands}
            left = [a for a in pool_texts if a not in seen]
            if left:
                wc = cg._qa_weight_cypher("r", kwargs.get("binary_trust", False), kwargs.get("vote_trust", False))
                with drv.session(database=db) as s:
                    for r in s.run("UNWIND $ids AS aid MATCH (q:Question)-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer {id: aid}) "
                                   f"RETURN a.id AS aid, {wc} AS w, a.isAccepted AS acc", ids=left):
                        cands.append((int(r["aid"]), "expansion", 0, min(r["w"] or 0.0, 1.0) * CAP, r["acc"]))
            best = {}
            for c in cands:
                if c[0] not in pool_texts:
                    continue
                if c[0] not in best or c[3] > best[c[0]][3]:
                    best[c[0]] = c
            ids = sorted(pool_texts)
            pool_ok = set(best) == set(ids) == ({int(i["answer_id"]) for i in rec["retrieved_context"]} | set(rec["not_selected"]["answer_ids"]))
            pool_match += pool_ok
            if not ids:
                continue
            sims = cg.compute_candidate_similarities(embed_model, qemb[q], [pool_texts[i] for i in ids], ids)
            sn = cg.min_max_normalize(sims)
            rows = []
            for a_, s_, n_ in zip(ids, sims, sn):
                c = best.get(a_)
                if c is None:
                    continue
                rows.append((a_, c[1], c[2], c[3], bool(c[4]), float(n_), (1 - ALPHA) * float(n_) + ALPHA * c[3]))
            rows.sort(key=lambda t: (-t[6], t[0]))
            top5_match += [t[0] for t in rows[:5]] == [int(i["answer_id"]) for i in rec["retrieved_context"]]
            tw = [(rk, t) for rk, t in enumerate(rows, 1) if t[1] == "graph" and t[2] == 2]
            n2l.append(len(tw)); nexl.append(sum(t[1] == "expansion" for t in rows)); nb_l.append(sum(t[1] == "b_pool" for t in rows))
            n2tot += len(tw); acc2 += sum(t[4] for _, t in tw)
            q2 += bool(tw); q2_sel += any(rk <= 5 for rk, _ in tw)
            q2_any += any(c[2] == 2 for c in cands if c[0] in pool_texts)
            for rk, t in tw:
                two["w"].append(t[3]); two["s"].append(t[5]); two["f"].append(t[6]); two["r"].append(rk)
            for rk, t in enumerate(rows[:5], 1):
                if t[1] == "graph" and t[2] == 1:
                    one["w"].append(t[3]); one["s"].append(t[5]); one["f"].append(t[6]); one["r"].append(rk)
        n = len(qids)
        result["modes"][name] = {
            "n_questions": n, "validation": {"pool_ids_equal_stored": pool_match, "replayed_top5_equals_stored": top5_match},
            "mean_2hop_candidates_in_pool": mean(n2l), "mean_expansion_candidates_in_pool": mean(nexl),
            "mean_b_pool_candidates_in_pool": mean(nb_l),
            "mean_stored_n_expansion_candidates": mean([stored[q]["n_expansion_candidates"] for q in qids]),
            "pct_questions_pool_has_ge1_2hop": round(100 * q2 / n, 1), "n_questions_pool_has_ge1_2hop": q2,
            "n_questions_any_2hop_occurrence_in_pool": q2_any, "n_questions_with_2hop_in_top5": q2_sel,
            "total_2hop_candidates": n2tot, "share_2hop_candidates_accepted": round(acc2 / n2tot, 3) if n2tot else None,
            "twohop_in_pool": {"n": len(two["w"]), "median_w_path": med(two["w"]), "median_sim_norm": med(two["s"]),
                               "median_final_score": med(two["f"]), "median_final_rank": med(two["r"]),
                               "mean_w_path": mean(two["w"]), "mean_sim_norm": mean(two["s"])},
            "onehop_selected_graph_traversal": {"n": len(one["w"]), "median_w_path": med(one["w"]),
                                                "median_sim_norm": med(one["s"]), "median_final_score": med(one["f"]),
                                                "median_final_rank": med(one["r"])}}
        print(name, json.dumps(result["modes"][name]), flush=True)
    drv.close()

    b = {q: [int(i["answer_id"]) for i in r["retrieved_context"]] for q, r in b_stored.items()}
    res0 = {}
    for name, p in ALPHA0.items():
        c0 = {int(r["question_id"]): [int(i["answer_id"]) for i in r["retrieved_context"]] for r in read(p)}
        jac = [len(set(c0[q]) & set(b[q])) / len(set(c0[q]) | set(b[q])) for q in b]
        res0[name] = {"mean_jaccard": round(float(st.mean(jac)), 4), "n_identical_set": sum(j == 1.0 for j in jac), "n": len(jac)}
    result["alpha0_top5_vs_B_top5"] = res0
    out.write_text(json.dumps(result, indent=1))
    print(json.dumps(res0))


if __name__ == "__main__":
    main()
