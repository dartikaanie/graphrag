"""Filter-on exploratory cells (docs/filter_cell_setup.md): gate, seeding and merge. Offline: no Neo4j, FAISS, API or judge."""

import sys
from pathlib import Path

import pytest

from llm.c_graphrag import c_graphrag as cg
from llm.c_graphrag import official_params as op

EVAL = Path(__file__).resolve().parents[2] / "evaluation"
sys.path.insert(0, str(EVAL))
import filter_cell_panel as fcp  # noqa: E402
import filter_cell_seed as fcs  # noqa: E402


def _gate(**kw):
    base = dict(allow_flag=True, filter_cell=True, binary_trust=True, vote_trust=False, uniform_trust=False,
                net_score_filter=True, c_retrieval_version="v5", alpha=0.25, n_sample=384, require_grounding=True,
                leakage_mode="thread", max_hops=2, edge_types=cg.DEFAULT_EDGE_TYPES, use_author_trust=False,
                accepted_only=False)
    base.update(kw)
    return op.check_main_cell_run(op.load_c_v2_params(), None, **base)


def test_filter_gate_accepts_both_cells_and_rejects_the_rest():
    try:
        assert _gate() == "C-Acc-filter"
    except op.OfficialParamsError as e:  # frozen C-v2 parameters not present in this checkout
        pytest.skip(str(e))
    assert _gate(binary_trust=False, vote_trust=True) == "C-Acc+Vote-filter"
    for bad in (dict(allow_flag=False), dict(net_score_filter=False), dict(alpha=0.5), dict(uniform_trust=True),
                dict(vote_trust=True), dict(binary_trust=False)):
        with pytest.raises(op.OfficialParamsError):
            _gate(**bad)


def test_main_gate_still_refuses_filter_on():
    try:
        with pytest.raises(op.OfficialParamsError):
            _gate(filter_cell=False, net_score_filter=True)
        assert _gate(filter_cell=False, net_score_filter=False) == "C-Acc"
    except op.OfficialParamsError as e:
        pytest.skip(str(e))


def test_filter_on_output_names_differ_from_the_main_cells():
    kw = dict(c_retrieval_version="v5", alpha=0.25)
    on = cg.build_output_path("x", "openai", "gpt-4o-mini", 384, 42, binary_trust=True, net_score_filter=True, **kw)
    off = cg.build_output_path("x", "openai", "gpt-4o-mini", 384, 42, binary_trust=True, net_score_filter=False, **kw)
    assert "_binarytrust-filter_" in on.name and "_binarytrust_" in off.name and on.name != off.name


def _rec(q, ids, run="r", **extra):
    return {"question_id": q, "run_id": run, "config_hash": "h", "retrieved_context": [
        {"answer_id": i, "chunk_text": f"t{i}"} for i in ids], "llm_answer": f"ans{q}", **extra}


def test_classify_unchanged_and_changed():
    base = {1: _rec(1, [1, 2]), 2: _rec(2, [3, 4]), 3: _rec(3, [5, 6])}
    retr = {1: _rec(1, [1, 2]), 2: _rec(2, [3, 9]), 3: _rec(3, [6, 5]), 4: _rec(4, [7])}
    same, changed = fcs.classify(base, retr)
    assert same == [1] and changed == [2, 3, 4]  # a different item, a different order, and a question the base lacks


def test_seed_record_keeps_filter_cell_retrieval_and_base_generation():
    r = fcs.seed_filter_record(_rec(1, [1], run="base", cosine_similarity=0.5, usage_full={"x": 1}),
                               {"question_id": 1, "run_id": "new", "config_hash": "hn", "retrieved_context": [{"answer_id": 1}]},
                               "base.jsonl")
    assert r["run_id"] == "new" and r["config_hash"] == "hn" and r["llm_answer"] == "ans1" and r["cosine_similarity"] == 0.5
    assert r["copied_from_base"]["base_run_id"] == "base" and "copied_from_b" not in r


def test_merge_takes_new_for_changed_and_marked_copies_for_the_rest():
    base = [{"question_id": q, "run_id": "old", "item_id": f"old:{q}", "panel_label": "FAKTUAL"} for q in (1, 2, 3)]
    new = [{"question_id": 2, "run_id": "new", "item_id": "new:2", "panel_label": "HALUSINASI_PENUH"}]
    out = {r["question_id"]: r for r in fcp.merge_records(base, new, {2}, "new")}
    assert sorted(out) == [1, 2, 3]
    assert out[2]["panel_label"] == "HALUSINASI_PENUH" and "copied_from_base" not in out[2]
    assert out[1]["run_id"] == "new" and out[1]["copied_from_base"]["run_id"] == "old" and out[1]["panel_label"] == "FAKTUAL"
