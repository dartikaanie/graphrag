"""Narrow post-hoc exception for judging the C-v2 test cell (Amendment 19). Mocked: no judge call, no real registry."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import judge_versions as jv  # noqa: E402
import posthoc_cv2_gate as gate  # noqa: E402
import secondary_panel as sp  # noqa: E402

from llm import run_registry as rr  # noqa: E402

CV2 = {"status": "selected", "alpha_c_v2": 0.25}


@pytest.fixture
def official_purpose(monkeypatch):
    monkeypatch.setattr(jv, "run_purpose", lambda files, calibration_paths=None: jv.PURPOSE_OFFICIAL)


def test_amendment14_guard_unchanged_for_every_other_test_sample_file(official_purpose):
    with pytest.raises(jv.JudgeVersionError, match="explicit --official"):
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v2")
    with pytest.raises(jv.JudgeVersionError, match="explicit --official"):
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, official=False, panel_id="panel-v2", posthoc_cv2=False)
    assert jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, official=True, panel_id="panel-v2") == jv.PURPOSE_OFFICIAL


def test_posthoc_flag_still_needs_the_frozen_judge_and_panel(official_purpose):
    ok = jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v2", posthoc_cv2=True)
    assert ok == jv.PURPOSE_OFFICIAL
    with pytest.raises(jv.JudgeVersionError):  # not the official panel
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v1", posthoc_cv2=True)
    with pytest.raises(jv.JudgeVersionError):  # not the frozen judge version
        jv.check_run_allowed("judge-v2.2", ["x"], lambda *a: None, panel_id="panel-v2", posthoc_cv2=True)


def _entry(status="post-hoc", **kw):
    return {"run_id": "r", "status": status, "kind": "generation", "condition": "C", "grounding": True, "alpha": 0.25,
            "n": 384, "seed": 42, "generator": "gpt-4o-mini", "files": {"output": "f.jsonl"}, **kw}


@pytest.fixture
def registry(monkeypatch):
    state = {"entry": _entry()}
    monkeypatch.setattr(rr, "assert_reportable", lambda files, allowed, include_archived=False, reg=None: (
        [state["entry"]] if state["entry"]["status"] in allowed else
        (_ for _ in ()).throw(rr.RegistryError(f"status {state['entry']['status']!r}"))))
    monkeypatch.setattr(rr, "generation_entry", lambda f, status: state.update(checked=(f, status)) or {})
    return state


def test_only_the_exact_cv2_cell_is_accepted(registry):
    assert gate.assert_posthoc_cv2_files(["f.jsonl"], c_v2=CV2)["alpha"] == 0.25
    assert registry["checked"] == ("f.jsonl", "post-hoc")  # the frozen config is re-checked on the records
    for bad in (_entry(alpha=0.1), _entry(n=100), _entry(condition="B"), _entry(status="official"), _entry(status="dev-stage2")):
        registry["entry"] = bad
        with pytest.raises(gate.PosthocGuardError):
            gate.assert_posthoc_cv2_files(["f.jsonl"], c_v2=CV2)
    registry["entry"] = _entry()
    with pytest.raises(gate.PosthocGuardError, match="exactly one"):
        gate.assert_posthoc_cv2_files(["f.jsonl", "g.jsonl"], c_v2=CV2)
    with pytest.raises(gate.PosthocGuardError, match="selected"):
        gate.assert_posthoc_cv2_files(["f.jsonl"], c_v2={"status": "pending_selection", "alpha_c_v2": None})


def test_a_wrong_config_in_the_records_is_refused(monkeypatch, registry):
    def boom(f, status):
        raise rr.RegistryError("config differs from the frozen values")
    monkeypatch.setattr(rr, "generation_entry", boom)
    with pytest.raises(gate.PosthocGuardError, match="not the registered post-hoc"):
        gate.assert_posthoc_cv2_files(["f.jsonl"], c_v2=CV2)


def test_output_must_be_posthoc_and_not_an_official_panel_file(tmp_path):
    reg = {"runs": []}
    gate.assert_posthoc_output(tmp_path / "ctxrel_panel_posthoc.jsonl", reg=reg)
    for name in ("ctxrel_panel_official.jsonl", "panel_stage2.jsonl", "ctxrel_posthoc_official.jsonl"):
        with pytest.raises(gate.PosthocGuardError):
            gate.assert_posthoc_output(tmp_path / name, reg=reg)
    off = tmp_path / "official_secondary_panel"
    off.mkdir()
    with pytest.raises(gate.PosthocGuardError):
        gate.assert_posthoc_output(off / "x_posthoc.jsonl", reg=reg)


def test_secondary_paths_are_separate_and_official_paths_unchanged():
    a, b = sp.out_paths("ctxrel"), sp.out_paths("ctxrel", tag="posthoc")
    assert a["records"].name == "ctxrel_panel_official.jsonl" and a["records"].parent == sp.OUT_DIR
    assert b["records"].name == "ctxrel_panel_posthoc.jsonl" and b["records"].parent == sp.POSTHOC_DIR
    assert sp.out_paths("ansrel", "/tmp/x", "posthoc")["panel"].name == "ansrel_panel_posthoc_panel.jsonl"


def test_cached_official_triples_are_reused_and_not_rebilled(tmp_path, monkeypatch):
    official = tmp_path / "official.jsonl"
    rows = []
    for j in ("llama", "deepseek", "qwen3-235b"):
        for aid in (1, 2):
            rows.append({"metric": "ctxrel", "judge_id": j, "question_id": 7, "answer_id": aid, "text_hash": f"h{aid}",
                         "label": "RELEVANT", "parse_ok": True, "estimated_cost_usd": 0.01})
    rows.append({"metric": "ctxrel", "judge_id": "llama", "question_id": 7, "answer_id": 3, "text_hash": "h3",
                 "label": None, "parse_ok": False})  # unusable: never a cache hit
    official.write_text("".join(json.dumps(r) + "\n" for r in rows))
    keys = {(7, 1, "h1"), (7, 3, "h3"), (7, 9, "h9")}  # the cell needs: one cached, one unusable, one new
    assert len(sp.official_cache_hits("ctxrel", keys, official)) == 3  # triple (7,1,h1) x 3 judges
    out = tmp_path / "ctxrel_panel_posthoc.jsonl"
    assert sp.seed_posthoc_cache("ctxrel", keys, out, official) == 3
    assert sp.seed_posthoc_cache("ctxrel", keys, out, official) == 0  # idempotent
    seeded = [json.loads(x) for x in out.read_text().splitlines()]
    assert all(r["estimated_cost_usd"] == 0.0 and r["cached_from"] for r in seeded)
    assert sp._stored_cost(out) == 0  # not re-billed, and the ledger reconciliation books nothing for them
    assert {(sp.key_of(r, "ctxrel"), r["judge_id"]) for r in seeded} == sp.done_keys("ctxrel", out)
    assert sp.official_cache_hits("ansrel", keys, official) == []  # answer relevance has no cache
    # plan: the cached pairs are not pending
    monkeypatch.setattr(sp, "expected_keys", lambda m, r: keys)
    full = sp.plan("ctxrel", {}, out=None)
    cached = sp.plan("ctxrel", {}, out=None, extra_done=sp.done_keys("ctxrel", out))
    assert full["per_judge"]["llama"]["pending"] == 3 and cached["per_judge"]["llama"]["pending"] == 2
    assert cached["pending_projected_usd"] < full["pending_projected_usd"]
