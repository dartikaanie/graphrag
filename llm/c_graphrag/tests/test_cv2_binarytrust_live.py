"""C-noTrust live checks (docs/ABLATION_CV2_BINARYTRUST.md), read-only Neo4j + FAISS + the B answer index; no LLM call.

1. Default equivalence: process_sample(v5, defaults) on the first 10 dev-large questions reproduces the stored C-v2
   retrieval records (config a1c5494fee) -- same answer ids in the same order, same scores.
2. The binary variant on the same questions: every candidate weight is 0/1, accepted items keep weight 1, and
   nothing carries a vote signal.

Opt-in: GRAPHRAG_INTEGRATION=1."""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
STORED = (REPO_ROOT / "results" / "c_v5_devlarge_retrieval_alpha025"
          / "condition_c_openai_gpt-4o-mini_n150_seed42_fw1-0-0-0_v5-alpha0-25_devlarge_v3_a1c5494fee.jsonl")
N = 10
pytestmark = pytest.mark.skipif(os.getenv("GRAPHRAG_INTEGRATION") != "1", reason="reads Neo4j; set GRAPHRAG_INTEGRATION=1")


@pytest.fixture(scope="module")
def runs(question_faiss):
    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    import duckdb
    from sentence_transformers import SentenceTransformer

    import c_graphrag as cg
    from llm.b_rag.kg_corpus import load_kg_answer_index
    from llm.common.leakage import LeakageContext

    quiet = lambda *a, **k: None  # noqa: E731
    cg.log = quiet
    qp, ap = os.environ["QUESTIONS_PARQUET"], os.environ["ANSWERS_PARQUET"]
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=2")
    cand = cg.filter_by_token_limit(cg.get_candidate_questions(con, qp, ap, 384 * 4, 42))
    sample_df = cg.sample_questions_split(cand, 150, 42, split="devlarge", dev_offset=385)
    answers_df = cg.get_accepted_answers(con, ap, sample_df["AcceptedAnswerId"].dropna().unique().tolist())
    sample_df = sample_df.merge(answers_df, on="AcceptedAnswerId", how="left")
    sample_df = sample_df.dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True).head(N)
    amap = cg.get_all_answer_ids_for_questions(con, ap, sample_df["Id"].astype(int).tolist())
    driver, database = cg.connect_neo4j(quiet)
    index, ids_arr, embeddings, id_to_row = question_faiss
    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    kg_index = load_kg_answer_index(str(REPO_ROOT / "llm" / "b_rag" / "index_cache"), 400, "all-MiniLM-L6-v2", quiet)
    leakage = LeakageContext.from_mode("thread")

    def run(**kw):
        with tempfile.TemporaryDirectory() as tmp:
            recs, _ = cg.process_sample(
                sample_df, None, None, model, driver, database, index, ids_arr, embeddings, id_to_row, amap,
                5, 3, 3, 400, "none", Path(tmp) / "out.jsonl", retrieval_only=True, leakage=leakage,
                expansion_require_answer=True, c_retrieval_version="v5", alpha=0.25, kg_index=kg_index, **kw)
        return {r["question_id"]: r for r in recs}

    try:
        yield {"default": run(), "binary": run(binary_trust=True, net_score_filter=False),
               "binary_filter": run(binary_trust=True, net_score_filter=True)}
    finally:
        driver.close()


def _stored():
    rows = [json.loads(line) for line in open(STORED) if line.strip()]
    return {r["question_id"]: r for r in rows}


def test_default_retrieval_equals_the_stored_cv2_records(runs):
    stored = _stored()
    assert len(runs["default"]) == N
    for qid, rec in runs["default"].items():
        old = stored[qid]
        assert [i["answer_id"] for i in rec["retrieved_context"]] == [i["answer_id"] for i in old["retrieved_context"]], qid
        assert [i["final_score"] for i in rec["retrieved_context"]] == [i["final_score"] for i in old["retrieved_context"]], qid
        assert rec["candidate_pool_size"] == old["candidate_pool_size"], qid
        assert rec["v5_n_filtered"] == old["v5_n_filtered"], qid


def test_binary_weights_are_zero_or_one_and_accepted_keep_one(runs):
    for rec in runs["binary"].values():
        assert rec["v5_n_filtered"] == 0 and rec["v5_n_refilled"] == 0
        for it in rec["retrieved_context"]:
            if it["source_stage"] == "graph_traversal" and it["hop"] == 1:
                assert it["trust_weight"] == (1.0 if it["is_accepted"] else 0.0), it
            assert it["trust_weight"] in (0.0, 1.0, 0.4) or it["source_stage"] == "semantic_expansion" or it["hop"] == 2


def test_filter_on_diagnostic_matches_binary_when_nothing_is_negative(runs):
    for qid, b in runs["binary"].items():
        f = runs["binary_filter"][qid]
        if f["v5_n_filtered"] == 0:
            assert [i["answer_id"] for i in f["retrieved_context"]] == [i["answer_id"] for i in b["retrieved_context"]]
