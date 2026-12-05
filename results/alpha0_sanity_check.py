"""alpha = 0 sanity check on the TEST split: C-Acc (binary) vs C-Acc+Vote (0.7/0.3). NOT a parameter selection.

Retrieval only: calls c_graphrag.process_sample(retrieval_only=True, alpha=0.0) directly for both weights on the 384 frozen
test questions. No generator call, no registry/manifest/run_history write, the main-cell gate and every frozen config are left
untouched (the CLI gate is simply not involved: nothing here is registered or presented as a run). Everything else equals the
stored runs (v5, leakage thread, top_k 5, n_anchor 3, n_exp 3, filter off).

The per-question candidate pool (answer id -> doc text) is captured by wrapping compute_candidate_similarities in this process
only (the repo source is not changed), so "identical pool" means identical ids AND identical candidate texts.

    ~/.pyenv/versions/3.10.9/bin/python results/alpha0_sanity_check.py [--out results/alpha0_sanity.json] [--work-dir DIR]

Writes: --out (summary JSON), and the two retrieval-only JSONL files + a fresh embedding cache under --work-dir
(default: a new directory next to --out); existing run files and the shared embedding cache are not touched.
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "llm" / "c_graphrag"))
sys.path.insert(0, str(ROOT / "results"))

STORED = {"C-Acc": "7048606315", "C-Acc+Vote": "b71a886f71"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results" / "alpha0_sanity.json"))
    ap.add_argument("--work-dir", default=None)
    a = ap.parse_args()
    out = Path(a.out)
    work = Path(a.work_dir) if a.work_dir else out.with_name(out.stem + "_work")
    work.mkdir(parents=True, exist_ok=True)

    import duckdb
    from llm.c_graphrag import c_graphrag as cg
    from llm.common.leakage import LeakageContext
    from llm.sample_split import verify_sample
    from retrieval_profile import load_run, resolve_run, items

    cg.log = lambda *args, **k: None
    qp, ap_ = os.environ["QUESTIONS_PARQUET"], os.environ["ANSWERS_PARQUET"]
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")  # same DuckDB settings as c_graphrag.main()
    con.execute("SET threads=2")
    con.execute("SET preserve_insertion_order=false")
    cands = cg.filter_by_token_limit(cg.get_candidate_questions(con, qp, ap_, 384 * 4, 42))
    sample_df = cg.sample_questions_split(cands, 384, 42, split="test", dev_offset=385)
    verify_sample(sample_df["Id"], "test", 384, 385)  # == frozen test list
    acc_ids = sample_df["AcceptedAnswerId"].dropna().unique().tolist()
    sample_df = sample_df.merge(cg.get_accepted_answers(con, ap_, acc_ids), on="AcceptedAnswerId", how="left")
    sample_df = sample_df.dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)
    amap = cg.get_all_answer_ids_for_questions(con, ap_, sample_df["Id"].astype(int).tolist())
    assert len(sample_df) == 384, len(sample_df)

    driver, database = cg.connect_neo4j(lambda *x: None)
    kw = Path(os.environ["KG_WORKSPACE_DIR"])
    faiss_index, faiss_ids, faiss_emb, id_to_row = cg.load_faiss_cache(kw, lambda *x: None)
    from sentence_transformers import SentenceTransformer
    embed_model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    from llm.b_rag.kg_corpus import load_kg_answer_index
    index_dir = os.getenv("INDEX_CACHE_DIR", str(ROOT / "llm" / "b_rag" / "index_cache"))
    kg_index = load_kg_answer_index(index_dir, 400, "all-MiniLM-L6-v2", lambda *x: None)
    from embedding_cache import EmbeddingCache
    cache = EmbeddingCache(work / "embedding_cache_alpha0.sqlite3")  # fresh, separate from the shared cache

    captured = []
    orig = cg.compute_candidate_similarities

    def spy(embed_model_, query_emb, texts, answer_ids, cache=None):
        sims = orig(embed_model_, query_emb, texts, answer_ids, cache=cache)
        captured.append({int(i): t for i, t in zip(answer_ids, texts)})
        return sims
    cg.compute_candidate_similarities = spy

    new = {}
    for name, kwargs in (("C-Acc", {"binary_trust": True}), ("C-Acc+Vote", {"vote_trust": True})):
        path = work / f"retrieval_only_alpha0_{name.replace('+', '_')}.jsonl"
        pools_path = path.with_suffix(".pools.json")  # written only once a mode is complete, so a crash never leaves a half mode
        if pools_path.exists():  # resume: this mode finished in an earlier invocation
            recs = [json.loads(l) for l in path.read_text().splitlines()]
            saved = json.loads(pools_path.read_text())
            new[name] = {int(r["question_id"]): {"rec": r, "pool": {int(k): v for k, v in saved[str(r["question_id"])].items()}}
                         for r in recs}
            continue
        if path.exists():
            path.unlink()  # our own unfinished scratch file only
        captured.clear()
        cg.process_sample(
            sample_df, None, None, embed_model, driver, database, faiss_index, faiss_ids, faiss_emb, id_to_row, amap,
            5, 3, 3, 400, "none", path, set(), config={"alpha0_sanity": True}, config_hash="alpha0_sanity",
            c_retrieval_version="v5", alpha=0.0, max_hops=2, edge_types=None, embedding_cache=cache,
            retrieval_only=True, leakage=LeakageContext.from_mode("thread"), expansion_require_answer=True,
            kg_index=kg_index, net_score_filter=False, **kwargs)
        recs = [json.loads(l) for l in path.read_text().splitlines()]
        assert len(recs) == 384, len(recs)
        pools = iter(captured)
        res = {}
        for r in recs:  # questions with an empty pool never reach compute_candidate_similarities
            res[int(r["question_id"])] = {"rec": r, "pool": next(pools) if r.get("candidate_pool_size") else {}}
        assert next(pools, None) is None, "pool capture misaligned"
        pools_path.write_text(json.dumps({str(q): v["pool"] for q, v in res.items()}))
        new[name] = res
    cache.close()
    driver.close()

    qs = sorted(new["C-Acc"])
    seq = lambda r: [int(i["answer_id"]) for i in items(r)]
    A, V = new["C-Acc"], new["C-Acc+Vote"]
    summary = {"note": "alpha=0 sanity check on the test split (retrieval only); not a parameter selection", "n": len(qs)}

    same_pool = [q for q in qs if A[q]["pool"] == V[q]["pool"]]
    same_ids = [q for q in qs if set(A[q]["pool"]) == set(V[q]["pool"])]
    summary["a_pool_identical_ids_and_texts"] = len(same_pool)
    summary["a_pool_identical_ids_only"] = len(same_ids)
    set_eq = [q for q in qs if set(seq(A[q]["rec"])) == set(seq(V[q]["rec"]))]
    ord_eq = [q for q in qs if seq(A[q]["rec"]) == seq(V[q]["rec"])]
    summary["b_top5_identical_set_all"] = len(set_eq)
    summary["b_top5_identical_order_all"] = len(ord_eq)
    summary["b_within_identical_pool"] = {"n": len(same_pool),
                                          "identical_set": sum(q in set_eq for q in same_pool),
                                          "identical_order": sum(q in ord_eq for q in same_pool)}
    diff_pool = [q for q in qs if q not in same_pool]
    ndiff = {q: len(set(seq(A[q]["rec"])) - set(seq(V[q]["rec"]))) for q in qs}
    summary["c_questions_differing_set"] = [q for q in qs if q not in set_eq]
    summary["c_n_differing_set"] = len(qs) - len(set_eq)
    summary["c_differing_items_per_differing_q"] = {str(q): ndiff[q] for q in qs if ndiff[q]}
    summary["c_total_differing_items"] = sum(ndiff.values())
    summary["c_within_differing_pool"] = {"n": len(diff_pool), "qids": diff_pool,
                                          "identical_set": sum(q in set_eq for q in diff_pool),
                                          "differing_set": sum(q not in set_eq for q in diff_pool),
                                          "differing_items": sum(ndiff[q] for q in diff_pool)}
    summary["c_differing_set_but_identical_pool"] = [q for q in same_pool if q not in set_eq]
    d = {}
    for name in new:
        st = load_run(resolve_run(STORED[name]))["records"]
        n_set = n_ord = items_ch = 0
        for q in qs:
            s0, s25 = seq(new[name][q]["rec"]), seq(st[q])
            n_set += set(s0) != set(s25)
            n_ord += s0 != s25
            items_ch += len(set(s0) - set(s25))
        d[name] = {"questions_set_changes": n_set, "questions_order_or_set_changes": n_ord, "differing_items": items_ch,
                   "mean_differing_items_per_q": items_ch / len(qs)}
    summary["d_alpha0_vs_stored_alpha0.25"] = d
    summary["files"] = {"work_dir": str(work), "retrieval_only_jsonl": sorted(p.name for p in work.glob("*.jsonl"))}
    out.write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: v for k, v in summary.items() if k != "c_differing_items_per_differing_q"}, indent=1))


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    main()
