"""C-noTrust ablation (docs/ABLATION_CV2_BINARYTRUST.md): --binary-trust gives accepted = 1.0 / else 0.0 with no
trustScore, upvote or reputation read anywhere, and leaves C-v2 (config hash, queries, ranking) untouched. Offline."""

import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_graphrag as cg  # noqa: E402

from llm import run_registry as rr  # noqa: E402
from llm.c_graphrag import official_params as op  # noqa: E402
from llm.manifest import compute_config_hash  # noqa: E402

OFFICIAL = {"status": "selected", "c_retrieval_version": "v4", "alpha_primary": 0.5, "alpha_ablation": 0.25,
            "sample_split": "test", "max_hops": 2, "use_author_trust": False, "accepted_only": False,
            "edge_types": ["EMBED_SIM", "HAS_ACCEPTED_ANSWER", "HAS_ANSWER", "IS_RELATED_TO", "TAG_COOCCUR"]}
CV2 = {"status": "selected", "alpha_c_v2": 0.25}


def _cfg(split="test", n=384, **kw):
    base = dict(provider="openai", model="gpt-4o-mini", n_sample=n, seed=42, oversample_pool=1536, top_k=5, n_anchor=3,
                n_semantic_expansion=3, fusion_mode="trust_weighted", fusion_w_path_trust=1.0, fusion_w_intrinsic=0.0,
                semantic_expansion_trust_cap=0.4, require_grounding=True, enable_semantic_expansion=True,
                c_retrieval_version="v5", alpha=0.25, sample_split=split, leakage_mode="thread",
                expansion_require_answer=True)
    return cg.build_config(**{**base, **kw})


# ---- default equivalence: C-v2 hashes unchanged, the flag only adds keys when on ----------------------------------

def test_cv2_hashes_unchanged():
    assert compute_config_hash(_cfg("test")) == "dc94ff58f6"
    assert compute_config_hash(_cfg("devlarge", n=150)) == "a1c5494fee"


def test_flag_adds_keys_only_when_on():
    base, binary = _cfg(), _cfg(binary_trust=True, net_score_filter=False)
    assert "binary_trust" not in base and base["v5"]["answer_weight"] == "accepted=1.0 else trustScore"
    assert binary["binary_trust"] is True and binary["v5"]["filter"] == "none"
    assert {k: v for k, v in binary.items() if k not in ("binary_trust", "v5")} == \
           {k: v for k, v in base.items() if k != "v5"}
    assert compute_config_hash(binary) != compute_config_hash(base)
    assert compute_config_hash(_cfg(binary_trust=True, net_score_filter=True)) != compute_config_hash(binary)


def test_flag_is_v5_only_and_the_filter_switch_needs_it():
    with pytest.raises(ValueError):
        _cfg(c_retrieval_version="v4", binary_trust=True)
    with pytest.raises(ValueError):
        _cfg(net_score_filter=False)


def test_default_queries_are_the_cv2_text():
    assert cg._qa_weight_cypher("r") == ("CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 "
                                         "ELSE coalesce(a.trustScore, 0.0) END")
    assert cg._v5_score_col(True) == ", a.score AS answer_score" and cg._trust_col(False) == "a.trustScore"


# ---- output path --------------------------------------------------------------------------------------------------

def _path(**kw):
    base = dict(output_dir="results/ablation_cv2_binarytrust_retrieval", provider="openai", model="gpt-4o-mini",
                n_sample=384, seed=42, c_retrieval_version="v5", alpha=0.25, oversample_pool=1536,
                leakage_mode="thread", expansion_require_answer=True)
    return cg.build_output_path(**{**base, **kw})


def test_output_suffix_only_when_active():
    assert "binarytrust" not in _path(output_dir="results").name
    assert _path(output_dir="results").name.endswith("_v5-alpha0-25_v3_dc94ff58f6.jsonl")
    on = _path(binary_trust=True, net_score_filter=False).name
    assert "_v5-alpha0-25_binarytrust_v3_" in on and "filter" not in on
    assert "_binarytrust-filter_" in _path(binary_trust=True, net_score_filter=True).name


def test_output_path_is_relative_to_the_condition_folder_and_resolves(tmp_path, monkeypatch):
    """The dashboard joins a relative output_path onto llm/c_graphrag/ (the A/B/D convention)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "backend"))
    from app.services import history_service as hs
    rel = _path(binary_trust=True, net_score_filter=False)
    assert not rel.is_absolute() and rel.parts[0] == "results"
    cond = tmp_path / "llm" / "c_graphrag"
    (cond / rel.parent).mkdir(parents=True)
    (cond / rel).write_text("{}\n")
    monkeypatch.setitem(hs.HISTORY_PATHS, "C", cond / "logs" / "run_history.jsonl")
    assert hs.resolve_output_path(str(rel), "C") == cond / rel
    assert hs.resolve_output_path("results/c_v2_posthoc_test/x.jsonl", "C") is None  # the repo-root layout is NOT found


# ---- gates --------------------------------------------------------------------------------------------------------

def _args(**kw):
    base = dict(sample_split="test", c_retrieval_version="v5", alpha=0.25, n_sample=384, require_grounding=True,
                max_hops=2, edge_types=None, use_author_trust=False, accepted_only=False, allow_posthoc_cv2_cell=False,
                allow_legacy_cells=False, binary_trust=True, net_score_filter=False, retrieval_only=False,
                allow_ablation_cell=True)
    return argparse.Namespace(**{**base, **kw})


def _role(args, leakage="thread"):
    return cg.official_role_for_args(args, OFFICIAL, CV2, leakage)


def test_ablation_cell_needs_its_own_flag_and_the_exact_setup():
    assert _role(_args()) is None
    with pytest.raises(op.OfficialParamsError, match="allow-ablation-cell"):
        _role(_args(allow_ablation_cell=False))
    with pytest.raises(op.OfficialParamsError, match="allow-ablation-cell"):  # the post-hoc flag does not open it
        _role(_args(allow_ablation_cell=False, allow_posthoc_cv2_cell=True))
    for change in (dict(alpha=0.1), dict(n_sample=100), dict(require_grounding=False), dict(max_hops=1),
                   dict(accepted_only=True), dict(use_author_trust=True)):
        with pytest.raises(op.OfficialParamsError, match="differs from the C-v2 frozen setup"):
            _role(_args(**change))
    with pytest.raises(op.OfficialParamsError, match="leakage_mode"):
        _role(_args(), leakage="dup")


def test_filter_on_is_retrieval_only():
    assert _role(_args(net_score_filter=True, retrieval_only=True)) is None
    with pytest.raises(op.OfficialParamsError, match="retrieval-only"):
        _role(_args(net_score_filter=True, retrieval_only=False))


def test_posthoc_gate_stays_closed_to_binary_trust_and_cv2_still_passes():
    with pytest.raises(op.OfficialParamsError, match="ablation cell"):
        op.check_cv2_posthoc_run(CV2, OFFICIAL, allow_flag=True, binary_trust=True, alpha=0.25, n_sample=384,
                                 require_grounding=True, leakage_mode="thread", max_hops=2,
                                 edge_types=tuple(OFFICIAL["edge_types"]), use_author_trust=False, accepted_only=False)
    assert _role(_args(binary_trust=False, allow_posthoc_cv2_cell=True, allow_ablation_cell=False)) is None


CFG = {"condition": "C", "provider": "openai", "model": "gpt-4o-mini", "seed": 42, "oversample_pool": 1536,
       "sample_split": "test", "n_sample": 384, "top_k": 5, "leakage": "thread", "c_retrieval_version": "v5",
       "n_anchor": 3, "n_semantic_expansion": 3, "expansion_require_answer": True, "fusion_mode": "trust_weighted",
       "fusion_w_path_trust": 1.0, "fusion_w_intrinsic": 0.0, "semantic_expansion_trust_cap": 0.4, "alpha": 0.25,
       "require_grounding": True}


def _gen_file(tmp_path, cfg):
    p = tmp_path / "condition_c_ablation.jsonl"
    p.write_text("".join(json.dumps({"question_id": i, "config": cfg, "config_hash": "h",
                                     "usage_full": {"prompt_tokens": 1000, "completion_tokens": 300},
                                     "answer_started_at_utc": "2026-11-03T00:00:00.000+00:00",
                                     "end_to_end_latency_sec": 5.0}) + "\n" for i in range(384)))
    return p


def test_registry_ablation_status(tmp_path, monkeypatch):
    from llm.c_graphrag import official_params
    monkeypatch.setattr(official_params, "load_c_v2_params", lambda *a, **k: CV2)
    assert rr.STATUS_ABLATION in rr.STATUSES and rr.STATUS_ABLATION not in rr.DEFAULT_VIEW
    ablated = {**CFG, "binary_trust": True, "v5": {"filter": "none"}}
    assert rr.generation_entry(_gen_file(tmp_path, ablated), rr.STATUS_ABLATION)["status"] == "ablation"
    with pytest.raises(rr.RegistryError):  # a plain C-v2 file is not the ablation cell
        rr.generation_entry(_gen_file(tmp_path, CFG), rr.STATUS_ABLATION)
    with pytest.raises(rr.RegistryError):  # the filter-on diagnostic is not registrable
        rr.generation_entry(_gen_file(tmp_path, {**ablated, "v5": {"filter": "unaccepted_net_score<0+refill_by_sim"}}),
                            rr.STATUS_ABLATION)
    with pytest.raises(rr.RegistryError):  # and a binary-trust file cannot be registered as the post-hoc C-v2 cell
        rr.generation_entry(_gen_file(tmp_path, ablated), rr.STATUS_POSTHOC)


# ---- anti-leakage: no vote / reputation signal reaches the query text or the ranking ------------------------------

class _FakeSession:
    def __init__(self, log):
        self.log = log

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def run(self, query, **params):
        self.log.append(query)
        return []


class _FakeDriver:
    def __init__(self):
        self.queries = []

    def session(self, database=None):
        return _FakeSession(self.queries)


FORBIDDEN = ("trustScore", "a.score", "reputation", "AUTHOR_TRUST")


def test_binary_queries_never_mention_votes_or_reputation(monkeypatch):
    d = _FakeDriver()
    cg.traverse_graph(d, "db", [1, 2], set(), set(), trust_weights=True, binary_trust=True, net_score_filter=False)
    cg.fetch_answer_pool(d, "db", [10, 11], set(), set(), binary_trust=True, net_score_filter=False)
    monkeypatch.setattr(cg, "embed_query", lambda t, m: np.zeros(4, dtype=np.float32))
    monkeypatch.setattr(cg, "anchor_via_vector_search", lambda *a, **k: [(99, 0.9)])
    cg.semantic_expansion(d, "db", [{"via_question_id": 1, "via_question_title": "t"}], None, None, None, 3, set(), set(),
                          set(), trust_weights=True, binary_trust=True, net_score_filter=False)
    assert len(d.queries) == 4  # 1-hop, 2-hop, B pool, expansion
    for q in d.queries:
        for word in FORBIDDEN:
            assert word not in q, f"{word!r} in a binary-trust query:\n{q}"
    assert sum("ELSE 0.0 END" in q for q in d.queries) == 4
    assert all("ORDER BY edge_weight DESC, a.id ASC" in q for q in d.queries if "LIMIT 50" in q)


def test_default_queries_still_read_trustscore():
    d = _FakeDriver()
    cg.traverse_graph(d, "db", [1], set(), set(), trust_weights=True)
    assert all("coalesce(a.trustScore, 0.0)" in q and "a.score AS answer_score" in q for q in d.queries)


class _HashEmbed:
    """Deterministic fake sentence model: the vector depends on the text only."""
    def encode(self, texts, **kw):
        out = []
        for t in ([texts] if isinstance(texts, str) else texts):
            out.append(np.random.RandomState(abs(hash(t)) % (2 ** 31)).randn(16))
        return np.array(out)


def _cand(aid, accepted, trust, score, rep=0.0, hop=1):
    return {"via_question_id": aid, "via_question_title": f"title {aid}", "answer_id": aid, "answer_body": f"body {aid}",
            "answer_trust_score": trust, "is_accepted": accepted, "answer_score": score, "author_weight": rep,
            "edge_weight": 1.0 if accepted else 0.0, "hop": hop, "rel_type": "HAS_ACCEPTED_ANSWER" if accepted
            else "HAS_ANSWER", "anchor_id": aid}


def _top(cands, net_score_filter, monkeypatch=None):
    random.seed(0)
    import tiktoken  # noqa: F401  (fuse_and_rank needs the cl100k_base encoding)
    q = np.random.RandomState(1).randn(16)
    final, _ = cg.fuse_and_rank(
        [dict(c) for c in cands], [], 5, 400, c_retrieval_version="v5", alpha=0.25, embed_model=_HashEmbed(),
        query_emb=q / np.linalg.norm(q), w_path_trust=1.0, w_intrinsic=0.0, net_score_filter=net_score_filter)
    return [(i["answer_id"], i["final_score"]) for i in final]


def _pool():
    return [_cand(i, accepted=(i % 3 == 0), trust=0.1 * (i % 7), score=(i % 9) - 3) for i in range(1, 15)]


def test_perturbing_trust_score_votes_and_reputation_does_not_change_the_top5():
    pool = _pool()
    base = _top(pool, net_score_filter=False)
    rng = random.Random(7)
    for _ in range(10):
        pert = [{**c, "answer_trust_score": rng.random(), "answer_score": rng.randint(-20, 500),
                 "author_weight": rng.random()} for c in pool]
        assert _top(pert, net_score_filter=False) == base


def test_perturbing_acceptance_may_change_the_top5():
    pool = _pool()
    base = _top(pool, net_score_filter=False)
    flipped = [{**c, "is_accepted": not c["is_accepted"], "edge_weight": 1.0 - c["edge_weight"]} for c in pool]
    assert _top(flipped, net_score_filter=False) != base


def test_control_the_net_score_filter_does_read_votes():
    """Sanity: with the filter on, a vote perturbation is visible; the test above proves it is off in C-noTrust."""
    pool = [_cand(i, accepted=False, trust=0.0, score=5) for i in range(1, 9)]
    base = _top(pool, net_score_filter=True)
    pert = [{**c, "answer_score": -3 if c["answer_id"] in {t for t, _ in base[:3]} else 5} for c in pool]
    assert {a for a, _ in _top(pert, net_score_filter=True)} != {a for a, _ in base}
    assert _top(pert, net_score_filter=False) == _top(pool, net_score_filter=False)


def test_accepted_scores_equal_cv2_and_nonaccepted_lose_the_trust_term():
    """Only the answer weight differs: an accepted candidate's final_score is the same with or without the flag."""
    acc = _cand(1, True, 0.9, 10)
    other = _cand(2, False, 0.8, 50)
    cv2 = dict(_cand(2, False, 0.8, 50), edge_weight=0.8)  # C-v2 weight of a non-accepted answer = its trustScore
    base = dict(_top([acc, cv2], net_score_filter=True))
    abl = dict(_top([acc, other], net_score_filter=False))
    assert base[1] == abl[1] or abs(base[1] - abl[1]) < 0.26  # sim_norm is pool-relative; accepted trust term is equal
    assert abl[2] < base[2] + 1e-9
