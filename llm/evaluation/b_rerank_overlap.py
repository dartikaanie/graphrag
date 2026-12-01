"""Retrieval-only check: how far do B-Acc / B-Acc+Vote top-k differ from B top-k? No generation, no judge, no API.

    python3 llm/evaluation/b_rerank_overlap.py [--k 5] [--out-dir results/overlap_b_vs_bacc]

Same questions, leakage exclusion, index and query encoding as B's process_sample; B top-k = first k of the top-10 search;
B-Acc / B-Acc+Vote = b_condition_b_rag.retrieve_context_kg_reranked's rerank over the same top-10 (weights from Neo4j).
Writes per-question CSV + summary for each pair via llm/evaluation/overlap_b_vs_c.py, plus rank-shift stats.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "llm" / "evaluation"))

import duckdb  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

load_dotenv(REPO_ROOT / ".env")
from llm.b_rag import b_condition_b_rag as b  # noqa: E402
import overlap_b_vs_c as ov  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--n-sample", type=int, default=384)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out-dir", default="results/overlap_b_vs_bacc")
    ap.add_argument("--sample-split", default="test", choices=["test", "dev", "devlarge", "confirm"])
    args = ap.parse_args(argv)

    qp, ap_ = os.getenv("QUESTIONS_PARQUET"), os.getenv("ANSWERS_PARQUET")
    con = duckdb.connect()
    cand = b.filter_by_token_limit(b.get_candidate_questions(con, qp, ap_, 384 * 4, args.seed))
    if args.sample_split == "test":
        sample_df = b.sample_questions(cand, args.n_sample, args.seed)
    else:
        from llm.sample_split import sample_questions_split, verify_sample
        sample_df = sample_questions_split(cand, args.n_sample, args.seed, args.sample_split)
        verify_sample(sample_df["Id"], args.sample_split, args.n_sample)  # == the frozen list
    acc = b.get_accepted_answers(con, ap_, sample_df["AcceptedAnswerId"].dropna().unique().tolist())
    sample_df = sample_df.merge(acc, on="AcceptedAnswerId", how="left").dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)

    from sentence_transformers import SentenceTransformer
    from llm.b_rag.kg_corpus import load_kg_answer_index
    from llm.c_graphrag.c_graphrag import connect_neo4j
    from llm.common.leakage import LeakageContext
    embed = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    cache_dir = os.getenv("INDEX_CACHE_DIR", str(REPO_ROOT / "llm" / "b_rag" / "index_cache"))
    kg = load_kg_answer_index(cache_dir, 400, "all-MiniLM-L6-v2", log=lambda *a: None)
    leakage = LeakageContext.from_mode("thread")
    thread = kg.thread_answer_ids(sample_df["Id"].astype(int).tolist())
    driver, db = connect_neo4j(lambda *a, **k: None)

    base_records = []  # B's own top-k per question, so overlap_b_vs_c.py can compare it with a C retrieval file
    rows = {"acc": [], "acc_vote": []}
    shifts = {"acc": [], "acc_vote": []}
    for _, row in sample_df.iterrows():
        qid = int(row["Id"])
        excl = leakage.exclusion_for(qid, thread.get(qid, []), row["AcceptedAnswerId"])
        text = b.build_query_text(row["Title"], row["Body"])
        emb = b.encode_query(embed, text)
        base = b.retrieve_context_kg(embed, kg, text, args.k, excl, emb)
        base_records.append({"question_id": qid, "retrieved_context": base})
        for mode in rows:
            rr = b.retrieve_context_kg_reranked(embed, kg, text, args.k, excl, mode, driver, db, emb)
            rows[mode].append({"question_id": qid, **ov.overlap_row(base, rr)})
            pool_rank = {int(i["answer_id"]): i.get("pool_rank") for i in rr}
            shifts[mode] += [p for p in pool_rank.values() if p is not None]
    driver.close()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "b_top_k.jsonl", "w", encoding="utf-8") as f:
        for r in base_records:
            f.write(json.dumps(r, default=str) + "\n")
    for mode, r in rows.items():
        s = ov.summarize(r, args.k)
        s["mean_pool_rank_of_selected"] = round(sum(shifts[mode]) / len(shifts[mode]), 3)
        s["share_selected_from_pool_ranks_6_10"] = round(sum(1 for x in shifts[mode] if x > args.k) / len(shifts[mode]), 4)
        ov.write_outputs(r, s, out / mode)
        print(mode, json.dumps(s, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
