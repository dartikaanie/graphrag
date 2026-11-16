"""common_denominator_report.py: S, common-denominator rates, overlap of ABSTAIN sets. Synthetic data, no API call."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "llm" / "evaluation"))
import common_denominator_report as cdr  # noqa: E402

FORBIDDEN = re.compile(r"p-value|p_value|mcnemar|bootstrap|confidence|interval|significan|\bci95\b|LightRAG|C-v2", re.I)
F, S_, P, AB = "FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN"


def _fake(monkeypatch, per_cond):
    """per_cond: label -> {qid: panel label}; judges all repeat the panel label."""
    def fake(spec):
        lab = spec["name"]
        ans = [{"question_id": q, "retrieved_context": [{"answer_id": q}, {"answer_id": 2 * q}]} for q in per_cond[lab]]
        return ans, {q: {"panel": l, **{j: l for j in cdr.JUDGES}} for q, l in per_cond[lab].items()}
    monkeypatch.setattr(cdr, "labels_per_question", fake)
    return {lab: {"name": lab} for lab in per_cond}


def test_S_denominator_and_overlap(monkeypatch):
    per = {"A": {1: F, 2: S_, 3: F, 4: P, 5: F, 6: F},
           "B": {1: F, 2: AB, 3: S_, 4: F, 5: AB, 6: F},
           "C-Acc": {1: P, 2: F, 3: F, 4: AB, 5: AB, 6: F},
           "C-Acc+Vote": {1: F, 2: F, 3: F, 4: AB, 5: F, 6: AB}}
    rep = cdr.build(_fake(monkeypatch, per))
    assert rep["S"] == [1, 3] and rep["n_S"] == 2
    assert rep["abstain_counts"] == {"B": 2, "C-Acc": 2, "C-Acc+Vote": 2}
    o = rep["abstain_overlap"]
    assert o["union"] == 4 and o["only_B"] == 1 and o["B_and_C-Acc_only"] == 1 and o["C-Acc_and_C-Acc+Vote_only"] == 1
    assert o["only_C-Acc+Vote"] == 1 and o["all_three"] == 0
    # same denominator |S| = 2 for everyone
    assert rep["S_panel"]["C-Acc"]["hallucinated"] == 1 and rep["S_panel"]["C-Acc"]["rate_common_denominator"] == 0.5
    assert rep["S_panel"]["B"]["rate_common_denominator"] == 0.5
    assert rep["S_panel"]["A"]["rate_common_denominator"] == 0.0
    assert rep["S_per_judge"]["llama"]["B"]["hallucinated"] == 1
    # previous rate: own ABSTAIN excluded, full set
    assert rep["previous_rate_full_set"]["B"]["denominator"] == 4 and rep["previous_rate_full_set"]["B"]["hallucinated"] == 1
    assert rep["c_acc_vs_c_acc_vote_on_S"]["n_questions_in_both"] == 2
    assert rep["c_acc_vs_c_acc_vote_on_S"]["all"]["changed_label"] == 1      # q1: PENUH -> FAKTUAL
    md = cdr.to_markdown(rep)
    assert not FORBIDDEN.search(md) and not FORBIDDEN.search(json.dumps(rep))
    assert "1, 3" in cdr.check_markdown(rep)


def test_missing_condition_is_an_error(monkeypatch):
    with pytest.raises(ValueError):
        cdr.build({"A": {"name": "A"}})
