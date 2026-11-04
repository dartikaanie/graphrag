"""C-Acc+Vote (docs/c_acc_vote_setup.md): --vote-trust gives w = 0.7 * accepted + 0.3 * norm_log(a.score; P99_A = 46), no
reputation, and leaves every other mode (C-v2, C-Acc = --binary-trust) untouched. Offline tests + opt-in live checks
(GRAPHRAG_INTEGRATION=1) of the Cypher expression against 01_data_cleaning/trust_formulas.norm_log."""

import math
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_graphrag as cg  # noqa: E402

from llm.manifest import compute_config_hash  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]


def _cfg(split="test", n=384, **kw):
    base = dict(provider="openai", model="gpt-4o-mini", n_sample=n, seed=42, oversample_pool=1536, top_k=5, n_anchor=3,
                n_semantic_expansion=3, fusion_mode="trust_weighted", fusion_w_path_trust=1.0, fusion_w_intrinsic=0.0,
                semantic_expansion_trust_cap=0.4, require_grounding=True, enable_semantic_expansion=True,
                c_retrieval_version="v5", alpha=0.25, sample_split=split, leakage_mode="thread",
                expansion_require_answer=True)
    return cg.build_config(**{**base, **kw})


def test_existing_modes_keep_their_hashes():
    assert compute_config_hash(_cfg("test")) == "dc94ff58f6"  # C-v2
    assert compute_config_hash(_cfg("devlarge", n=150)) == "a1c5494fee"  # C-v2 dev-large
    assert compute_config_hash(_cfg(binary_trust=True, net_score_filter=False)) == "7048606315"  # C-Acc (C-92b3dad87c)


def test_existing_weight_queries_are_unchanged():
    assert cg._qa_weight_cypher("r") == ("CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 "
                                         "ELSE coalesce(a.trustScore, 0.0) END")
    assert cg._qa_weight_cypher("r", True) == "CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE 0.0 END"
    assert cg._trust_col(True) == "null" and cg._trust_col(False) == "a.trustScore"


def test_vote_config_adds_its_own_keys_only():
    base, vote = _cfg(), _cfg(vote_trust=True, net_score_filter=False)
    assert "vote_trust" not in base and vote["vote_trust"] is True and "binary_trust" not in vote
    assert vote["v5"]["filter"] == "none" and "norm_log" in vote["v5"]["answer_weight"]
    assert {k: v for k, v in vote.items() if k not in ("vote_trust", "v5")} == \
           {k: v for k, v in base.items() if k != "v5"}
    hashes = {compute_config_hash(c) for c in (base, vote, _cfg(binary_trust=True, net_score_filter=False))}
    assert len(hashes) == 3


def test_vote_is_v5_only_and_exclusive_with_binary():
    with pytest.raises(ValueError):
        _cfg(c_retrieval_version="v4", vote_trust=True)
    with pytest.raises(ValueError):
        _cfg(vote_trust=True, binary_trust=True, net_score_filter=False)


def test_vote_query_reads_votes_only():
    q = cg._qa_weight_cypher("r", False, True)
    assert "a.score" in q and "0.7" in q and "0.3" in q and "log(1.0 + 46.0)" in q
    for banned in ("trustScore", "reputation", "AUTHOR_TRUST", "author"):
        assert banned not in q
    assert cg._trust_col(True) == "null"  # no query selects a.trustScore in vote mode (tcol uses binary_trust or vote_trust)


def test_output_name_is_separate():
    a = cg.build_output_path("out", "openai", "gpt-4o-mini", 384, 42, 1536, 5, 3, 3, "trust_weighted", 1.0, 0.0, 0.4,
                             True, True, c_retrieval_version="v5", alpha=0.25, sample_split="dev", leakage_mode="thread",
                             expansion_require_answer=True, vote_trust=True, net_score_filter=False)
    assert "_votetrust_" in a.name and "binarytrust" not in a.name


# ---- live: the Cypher expression equals trust_formulas.norm_log; bounds and ordering ---------------------------------

live = pytest.mark.skipif(os.getenv("GRAPHRAG_INTEGRATION") != "1", reason="reads Neo4j; set GRAPHRAG_INTEGRATION=1")


@pytest.fixture(scope="module")
def session():
    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    driver, db = cg.connect_neo4j(lambda *a, **k: None)
    try:
        with driver.session(database=db) as s:
            yield s
    finally:
        driver.close()


@live
def test_cypher_weight_equals_trust_formulas(session):
    sys.path.insert(0, str(REPO_ROOT / "01_data_cleaning"))
    import numpy as np
    import trust_formulas as tf

    expr = cg._qa_weight_cypher("r", False, True)
    rows = list(session.run(
        f"MATCH (q:Question)-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer) WITH r, a, rand() AS x ORDER BY x LIMIT 20000 "
        f"RETURN type(r) AS t, a.score AS score, {expr} AS w"))
    rows += list(session.run(
        f"MATCH (q:Question)-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer) WHERE a.score IN [-26, -1, 0, 1, 45, 46, 47, 6095] "
        f"WITH r, a LIMIT 4000 RETURN type(r) AS t, a.score AS score, {expr} AS w"))
    assert len(rows) > 1000
    scores = np.array([r["score"] if r["score"] is not None else 0 for r in rows], dtype=float)
    expect = tf.norm_log(scores, cg.VOTE_P99_A)
    acc = np.array([1.0 if r["t"] == "HAS_ACCEPTED_ANSWER" else 0.0 for r in rows])
    want = 0.7 * acc + 0.3 * expect
    got = np.array([r["w"] for r in rows])
    assert np.max(np.abs(got - want)) < 1e-9
    assert got.min() >= 0.0 and got.max() <= 1.0 + 1e-12


@live
def test_accepted_always_outrank_non_accepted_in_weight(session):
    expr = cg._qa_weight_cypher("r", False, True)
    r = session.run(
        f"MATCH (q:Question)-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer) "
        f"WITH type(r) AS t, {expr} AS w RETURN t, min(w) AS lo, max(w) AS hi, count(*) AS n").data()
    by = {x["t"]: x for x in r}
    assert by["HAS_ACCEPTED_ANSWER"]["lo"] >= 0.7 - 1e-12 and by["HAS_ACCEPTED_ANSWER"]["hi"] <= 1.0 + 1e-12
    assert by["HAS_ANSWER"]["lo"] >= 0.0 and by["HAS_ANSWER"]["hi"] <= 0.3 + 1e-12
    assert by["HAS_ACCEPTED_ANSWER"]["lo"] > by["HAS_ANSWER"]["hi"]
    assert math.isclose(cg.VOTE_W_ACCEPTED + cg.VOTE_W_VOTES, 1.0)
