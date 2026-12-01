"""C-0 (--uniform-trust) and B-Acc / B-Acc+Vote (--rerank): offline tests, no Neo4j, no FAISS, no API."""

import pytest

from llm.b_rag import b_condition_b_rag as b
from llm.c_graphrag import c_graphrag as cg
from llm.c_graphrag import official_params as op
from llm.evaluation import overlap_b_vs_c as ov


# ---- C-0: weight, config, hashes -------------------------------------------------------------------------------------

def test_uniform_weight_is_constant_one_and_reads_nothing():
    w = cg._qa_weight_cypher("r", uniform=True)
    assert w == "1.0"
    assert "isAccepted" not in w and "trustScore" not in w and "score" not in w


def test_existing_weights_unchanged():
    assert "HAS_ACCEPTED_ANSWER" in cg._qa_weight_cypher("r", binary=True)
    assert "0.7" in cg._qa_weight_cypher("r", vote=True)
    assert "trustScore" in cg._qa_weight_cypher("r")


def _cfg(**kw):
    import inspect
    sig = inspect.signature(cg.build_config)
    args = dict(provider="openai", model="gpt-4o-mini", n_sample=384, seed=42, oversample_pool=1536, top_k=5,
                require_citation=True, require_grounding=True, c_retrieval_version="v5", alpha=0.25)
    args = {k: v for k, v in args.items() if k in sig.parameters}
    for name, p in sig.parameters.items():  # any other required parameter: a neutral value
        if p.default is inspect.Parameter.empty and name not in args:
            args[name] = {"n_anchor": 3, "n_semantic_expansion": 3, "token_chunk_limit": 400, "embed_model": "all-MiniLM-L6-v2",
                          "fusion_mode": "trust_weighted", "fusion_w_path_trust": 1.0, "fusion_w_intrinsic": 0.0,
                          "semantic_expansion_trust_cap": 0.4, "enable_semantic_expansion": True,
                          "embed_model_name": "all-MiniLM-L6-v2", "token_limit": 400}.get(name, 0)
    args.update(kw)
    return cg.build_config(**args)


def test_config_hash_distinct_and_existing_unchanged():
    from llm.manifest import compute_config_hash
    h = {n: compute_config_hash(_cfg(**kw)) for n, kw in {
        "v2": {}, "acc": dict(binary_trust=True, net_score_filter=False),
        "vote": dict(vote_trust=True, net_score_filter=False), "c0": dict(uniform_trust=True, net_score_filter=False)}.items()}
    assert len(set(h.values())) == 4
    assert _cfg(uniform_trust=True, net_score_filter=False)["v5"]["answer_weight"] == "uniform=1.0"


def test_uniform_is_exclusive_and_v5_only():
    with pytest.raises(ValueError):
        _cfg(uniform_trust=True, binary_trust=True, net_score_filter=False)
    with pytest.raises(ValueError):
        _cfg(c_retrieval_version="v4", uniform_trust=True, net_score_filter=False)


def test_output_name_has_uniformtrust():
    p = cg.build_output_path("x", "openai", "gpt-4o-mini", 384, 42, c_retrieval_version="v5", alpha=0.25,
                             uniform_trust=True, net_score_filter=False)
    assert "_uniformtrust_" in p.name


def _gate(**kw):
    base = dict(allow_flag=True, binary_trust=False, vote_trust=False, uniform_trust=True, net_score_filter=False,
                c_retrieval_version="v5", alpha=0.25, n_sample=384, require_grounding=True, leakage_mode="thread",
                max_hops=2, edge_types=cg.DEFAULT_EDGE_TYPES, use_author_trust=False, accepted_only=False)
    base.update(kw)
    return op.check_main_cell_run(op.load_c_v2_params(), None, **base)


def test_gate_accepts_c0_and_rejects_combinations():
    try:
        assert _gate() == "C-0"
    except op.OfficialParamsError as e:  # frozen C-v2 parameters not present in this checkout
        pytest.skip(str(e))
    with pytest.raises(op.OfficialParamsError):
        _gate(binary_trust=True)
    with pytest.raises(op.OfficialParamsError):
        _gate(allow_flag=False)
    with pytest.raises(op.OfficialParamsError):
        _gate(alpha=0.5)


# ---- B-Acc / B-Acc+Vote: pure rerank --------------------------------------------------------------------------------

def _pool():
    # answer 1 is the most similar; answer 4 is accepted; 2 and 3 tie in similarity
    return [{"answer_id": a, "score": s} for a, s in [(1, 0.9), (2, 0.8), (3, 0.8), (4, 0.5)]]


def test_alpha_zero_keeps_b_order_and_cut():
    out = b.rerank_by_trust(_pool(), {4: 1.0}, 0.0, 3)
    assert [r["answer_id"] for r in out] == [1, 2, 3]  # sim only; tie 2/3 by answer id


def test_trust_promotes_accepted_answer():
    out = b.rerank_by_trust(_pool(), {4: 1.0}, 0.25, 3)
    # sim_norm: 1 -> 1.0, 2/3 -> 0.75, 4 -> 0.0; final: 1 -> 0.75, 2/3 -> 0.5625, 4 -> 0.25
    assert [r["answer_id"] for r in out] == [1, 2, 3]
    out = b.rerank_by_trust(_pool(), {4: 1.0}, 1.0, 3)
    assert out[0]["answer_id"] == 4 and out[0]["trust"] == 1.0
    assert {"sim_norm", "trust", "final_score", "alpha", "pool_rank"} <= set(out[0])


def test_missing_weight_is_zero_and_pool_not_mutated():
    pool = _pool()
    out = b.rerank_by_trust(pool, {}, 0.25, 4)
    assert all(r["trust"] == 0.0 for r in out)
    assert "final_score" not in pool[0]


def test_b_config_hash_unchanged_without_rerank():
    base = b.build_config("openai", "gpt-4o-mini", 384, 42, 1536, 5, True, True)
    assert "rerank" not in base
    assert b.build_config("openai", "gpt-4o-mini", 384, 42, 1536, 5, True, True, rerank="acc")["rerank"]["mode"] == "acc"
    with pytest.raises(ValueError):
        b.build_config("openai", "gpt-4o-mini", 384, 42, 1536, 5, True, True, corpus=b.CORPUS_LEGACY, rerank="acc")


def test_output_names_differ():
    names = {b.build_output_path("x", "openai", "gpt-4o-mini", 384, 42, True, True, rerank=r).name
             for r in (None, "acc", "acc_vote")}
    assert len(names) == 3


# ---- overlap ---------------------------------------------------------------------------------------------------------

def _items(*pairs):
    return [{"answer_id": a, "is_accepted": acc, "source_stage": "vector"} for a, acc in pairs]


def test_overlap_row():
    r = ov.overlap_row(_items((1, False), (2, False), (3, True)), _items((1, False), (4, True), (5, False)))
    assert r["jaccard_at_k"] == round(1 / 5, 6)
    assert r["n_new"] == 2 and r["new_pct"] == round(100 * 2 / 3, 4)
    assert r["new_accepted_pct"] == 50.0
    assert not r["identical_set"]


def test_overlap_identical_has_no_new_and_undefined_accepted_share():
    r = ov.overlap_row(_items((1, True), (2, False)), _items((2, False), (1, True)))
    assert r["jaccard_at_k"] == 1.0 and r["n_new"] == 0 and r["new_accepted_pct"] is None
    assert r["identical_set"] and not r["identical_ordered"]
    s = ov.summarize([{"question_id": 1, **r}], 2)
    assert s["mean_new_accepted_pct"] is None and s["n_questions_identical_set"] == 1


# ---- copy-B seeding and paired bootstrap ----------------------------------------------------------------------------

def test_seed_from_b_only_identical_ordered_context():
    from llm.evaluation import c0_seed_from_b as sd
    ctx = [{"answer_id": 1, "chunk_text": "a"}, {"answer_id": 2, "chunk_text": "b"}]
    b = {"question_id": 7, "run_id": "rb", "config_hash": "hb", "retrieved_context": ctx, "llm_answer": "ans",
         "prompt_messages": ["m"], "generation_latency_sec": 1.5, "total_latency_sec": 2.0, "config": {"condition": "B"}}
    c0 = {"question_id": 7, "run_id": "rc", "config_hash": "hc", "retrieved_context": [dict(i) for i in ctx],
          "generation_latency_sec": None, "total_latency_sec": 0.3, "config": {"condition": "C"}}
    assert sd.identical_context(b, c0)
    assert not sd.identical_context(b, {**c0, "retrieved_context": ctx[::-1]})  # same set, other order: not identical
    assert not sd.identical_context(b, {**c0, "retrieved_context": [ctx[0], {"answer_id": 2, "chunk_text": "x"}]})
    rec = sd.seed_record(b, c0, "b.jsonl")
    assert rec["llm_answer"] == "ans" and rec["prompt_messages"] == ["m"]
    assert rec["config_hash"] == "hc" and rec["run_id"] == "rc" and rec["config"] == {"condition": "C"}  # C-0's identity
    assert rec["generation_latency_sec"] == 1.5 and rec["total_latency_sec"] == 0.3
    assert rec["copied_from_b"]["b_run_id"] == "rb"


def test_paired_bootstrap_detects_shift_and_is_deterministic():
    from llm.evaluation import six_cell_table as st
    base = {q: (1 if q % 2 else 0, 1) for q in range(200)}         # 50 % rate
    cell = {q: (0, 1) for q in range(200)}                         # 0 % rate
    r = st.paired_bootstrap(cell, base, n_boot=500)
    assert r["diff"] == -0.5 and r["ci_high"] < 0 and r["n"] == 200
    assert r == st.paired_bootstrap(cell, base, n_boot=500)
    same = st.paired_bootstrap(base, base, n_boot=200)
    assert same["diff"] == 0 and same["ci_low"] == same["ci_high"] == 0  # identical cells: zero-width interval
    assert st.paired_bootstrap({1: (0, 0)}, {1: (0, 0)}, n_boot=10) is None  # no usable question
