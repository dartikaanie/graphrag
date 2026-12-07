"""Demo read side and aggregation rules (no API call, no DuckDB/Neo4j)."""

import pytest

from app.demo import records as R
from app.demo.check_equivalence import compare


def test_pct_round_half_up():
    assert R.pct(120, 384) == 31.3          # 31.25 -> 31.3 (spec), not 31.2
    assert R.pct(0, 0) is None


def test_aggregate_one_judge_is_its_label():
    agg = R.aggregate_halluc({"llama": "HALUSINASI_PENUH"})
    assert agg["panel_label"] == "HALUSINASI_PENUH" and agg["n_judges"] == 1 and not agg["is_thesis_panel"]


@pytest.mark.parametrize("labels,expected", [
    ({"llama": "FAKTUAL", "deepseek": "FAKTUAL"}, "FAKTUAL"),
    ({"llama": "FAKTUAL", "deepseek": "HALUSINASI_PENUH"}, "UNRESOLVED"),
    ({"llama": "ABSTAIN", "deepseek": "FAKTUAL"}, "UNRESOLVED"),
])
def test_aggregate_two_judges(labels, expected):
    assert R.aggregate_halluc(labels)["panel_label"] == expected


def test_aggregate_three_judges_majority():
    agg = R.aggregate_halluc({"llama": "FAKTUAL", "deepseek": "FAKTUAL", "qwen3-235b": "HALUSINASI_PENUH"})
    assert agg["panel_label"] == "FAKTUAL" and agg["is_thesis_panel"]


def test_compare_flags_context_and_prompt_differences():
    base = {"config_hash": "x", "prompt_messages": [{"role": "user", "content": "q"}],
            "retrieved_context": [{"rank": 1, "answer_id": 5, "chunk_text": "t", "final_score": 0.5}]}
    assert compare(base, dict(base)) == []
    other = {**base, "retrieved_context": [{"rank": 1, "answer_id": 6, "chunk_text": "t", "final_score": 0.5}]}
    assert any("answer_id" in d for d in compare(base, other))
    other = {**base, "prompt_messages": [{"role": "user", "content": "different"}]}
    assert any("prompt_messages[0]" in d for d in compare(base, other))


@pytest.mark.skipif(not R.official_path(R.get_preset("C-Acc+Vote")).exists(), reason="official files not present")
def test_summary_matches_thesis_counts():
    s = R.summary("C-Acc+Vote")
    assert (s["n"], s["H"], s["A"], s["U"]) == (384, 54, 66, 0)
    assert s["hr_pct"] == 17.0 and s["fr_pct"] == 31.3


def test_parse_ref():
    assert R.parse_ref("C-Acc+Vote|demo|abc") == ("C-Acc+Vote", "demo", "abc")
    assert R.parse_ref("A|official|") == ("A", "official", None)
    with pytest.raises(KeyError):
        R.parse_ref("A|other|")
    with pytest.raises(KeyError):
        R.parse_ref("D|official|")


@pytest.mark.skipif(not R.official_path(R.get_preset("C-Acc+Vote")).exists(), reason="official files not present")
def test_compare_baseline_and_diff():
    out = R.compare_records(38118194, ["C-Acc+Vote|official|", "C-Acc+Vote|official|", "A|official|"])
    base, same, a = out["columns"]
    assert out["baseline"] == "C-Acc+Vote|official|" and base["diff"] is None
    assert same["diff"]["ctx_identical_order"] and same["diff"]["same_answer"] and same["ctx_in_baseline"] == [True] * 5
    assert a["diff"]["ctx_shared"] == 0 and a["diff"]["ctx_dropped"] == 5 and a["ctx_in_baseline"] == []


def test_custom_question_helpers():
    from app.demo import runner
    assert runner.custom_tags("Python, pandas  dataframe") == "<python><pandas><dataframe>"
    assert runner.custom_body_html("a <b>\nline2\n\npara2") == "<p>a &lt;b&gt;<br>line2</p><p>para2</p>"
    qid = runner.new_custom_id()
    assert runner.is_custom_id(qid) and not runner.is_custom_id(38118194)


def test_custom_question_metrics():
    from app.demo.evaluation import _metrics_for
    assert _metrics_for({}, ["ansrel"]) == ["halluc", "ansrel"]
    assert _metrics_for({"custom_question": True}, ["halluc", "ansrel", "ctxrel"]) == ["ansrel", "ctxrel"]
    with pytest.raises(ValueError):
        _metrics_for({"custom_question": True}, ["halluc"])


def test_run_body_requires_exactly_one_question_source():
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    assert c.post("/api/demo/run", json={"condition": "A"}).status_code == 400
    assert c.post("/api/demo/run", json={"condition": "A", "question_id": 38118194,
                                         "custom": {"title": "How do I sort a dict by value?"}}).status_code == 400
    assert c.post("/api/demo/run", json={"condition": "A", "custom": {"title": "short"}}).status_code == 422
