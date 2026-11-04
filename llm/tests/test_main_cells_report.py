"""main_cells_report.py (Amendment 20): A, B, C-Acc, C-Acc+Vote only, counts and rates only. Unit tests with synthetic data,
and an anchor test on the real C-Acc run alone (skipped when its files are not on disk). No API call."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "llm" / "evaluation"))
import main_cells_report as mcr  # noqa: E402

CACC = ROOT / "llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl"
CACC_HALL = ROOT / "results/ablation_cv2_panel/panel_ablation_cv2_binarytrust.jsonl"
CTX_FILES = [ROOT / "results/official_secondary_panel/ctxrel_panel_official.jsonl", ROOT / "results/posthoc_cv2_panel/ctxrel_panel_posthoc.jsonl"]
have_real = CACC.exists() and CACC_HALL.exists() and all(p.exists() for p in CTX_FILES)
real = pytest.mark.skipif(not have_real, reason="C-Acc run / panel files not on disk")

FORBIDDEN = re.compile(r"p-value|p_value|p =|mcnemar|bootstrap|confidence|interval|significan|\bci95\b|LightRAG|C-v2|post-hoc cell", re.I)


# ---- synthetic -----------------------------------------------------------------------------------------------------

def _ans(q, ids):
    return {"question_id": q, "retrieved_context": [{"answer_id": i} for i in ids]}


def test_compare_counts_changed_labels_by_context():
    a = [_ans(1, [1, 2, 3, 4, 5]), _ans(2, [1, 2, 3, 4, 5]), _ans(3, [1, 2, 3, 4, 5]), _ans(4, [1, 2, 3, 4, 5])]
    b = [_ans(1, [1, 2, 3, 4, 5]), _ans(2, [1, 2, 3, 4, 5]), _ans(3, [1, 2, 3, 4, 9]), _ans(4, [5, 4, 3, 2, 1])]
    pa = {1: {"label": "FAKTUAL"}, 2: {"label": "ABSTAIN"}, 3: {"label": "FAKTUAL"}, 4: {"label": "ABSTAIN"}}
    pb = {1: {"label": "FAKTUAL"}, 2: {"label": "FAKTUAL"}, 3: {"label": "HALUSINASI_PENUH"}, 4: {"label": "ABSTAIN"}}
    c = mcr.compare_changed(a, pa, b, pb)
    assert c["n_questions_in_both"] == 4
    assert c["all"]["changed_label"] == 2 and c["all"]["unchanged_label"] == 2
    assert c["identical_context"]["n"] == 2 and c["identical_context"]["changed_label"] == 1      # q2
    assert c["different_context"]["n"] == 2 and c["different_context"]["changed_label"] == 1      # q3 (q4 = same set, other order)
    assert c["identical_context"]["transitions"] == {"ABSTAIN -> FAKTUAL": 1}
    assert c["different_context"]["changed_question_ids"] == [3]
    assert c["identical_context_as_set"] == 3
    assert not FORBIDDEN.search(json.dumps(c))


def test_only_the_four_labels_are_allowed():
    with pytest.raises(ValueError):
        mcr.build_report({"D": {"cond": "D", "run_file": "x"}}, allow_missing=True)
    with pytest.raises(ValueError):
        mcr.build_report({"C-v2": {"cond": "C", "run_file": "x"}}, allow_missing=True)
    with pytest.raises(ValueError):
        mcr.build_report({}, allow_missing=False)  # nothing found and not allowed to be missing


def test_missing_runs_render_as_not_available():
    rep = mcr.build_report({}, allow_missing=True)
    assert list(rep["runs"]) == list(mcr.RUN_LABELS) and all(not r["available"] for r in rep["runs"].values())
    md = mcr.to_markdown(rep)
    assert "not available" in md and not FORBIDDEN.search(md)
    assert rep["c_acc_vs_c_acc_vote"] is None


# ---- the real C-Acc run, alone ------------------------------------------------------------------------------------

def _spec(label="C-Acc"):
    return {"cond": "C", "run_file": str(CACC), "hall_files": [str(CACC_HALL)], "ansrel_files": [], "ctxrel_files": [str(p) for p in CTX_FILES]}


@real
def test_c_acc_numbers_match_the_stored_report():
    rep = mcr.build_report({"C-Acc": _spec()}, allow_missing=True)
    r = rep["runs"]["C-Acc"]
    h = r["hallucination_faithfulness"]
    assert r["n"] == 384 and h["n"] == 384
    assert h["panel"]["label_counts"]["FAKTUAL"] == 259 and h["panel"]["label_counts"]["ABSTAIN"] == 65
    assert h["panel"]["label_counts"]["HALUSINASI_SEBAGIAN"] + h["panel"]["label_counts"]["HALUSINASI_PENUH"] == 60
    assert h["panel"]["label_counts"]["other"] == 0
    assert h["panel"]["rate_excl_abstain"] == pytest.approx(60 / 319, abs=1e-4)
    assert h["panel"]["rate_abstain_as_failed"] == pytest.approx(125 / 384, abs=1e-4)
    assert h["faithfulness"]["micro_pooled"] == pytest.approx(0.5781, abs=1e-4)
    assert set(h["per_judge"]) == {"llama", "deepseek", "qwen3-235b"}
    assert sum(h["per_judge"]["llama"]["label_counts"].values()) == 384
    assert r["answer_relevance"] is None                                       # not run yet
    cx = r["context_relevance"]
    assert cx["n_keys"] == 1920 and cx["n_decided"] + cx["n_without_panel_label"] == 1920
    assert cx["n_without_panel_label"] == 53                                   # the 53 triples no panel has judged
    assert cx["questions"] == 384
    assert rep["c_acc_vs_c_acc_vote"] is None                                  # the other cell does not exist yet


@real
def test_c_acc_against_itself_changes_nothing_and_output_is_descriptive(tmp_path):
    rep = mcr.build_report({"C-Acc": _spec(), "C-Acc+Vote": _spec()}, allow_missing=True)
    c = rep["c_acc_vs_c_acc_vote"]
    assert c["all"]["n"] == 384 and c["all"]["changed_label"] == 0 and c["different_context"]["n"] == 0
    assert c["identical_context"]["n"] == 384 and c["mean_top5_overlap"] == 1.0
    assert not rep["runs"]["A"]["available"] and not rep["runs"]["B"]["available"]
    md = mcr.to_markdown(rep)
    for bad in (md, json.dumps(rep, default=str)):
        assert not FORBIDDEN.search(bad), FORBIDDEN.search(bad)
    assert "| | A | B | C-Acc | C-Acc+Vote |" in md
