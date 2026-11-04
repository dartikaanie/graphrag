"""Judge-side gate of the C-noTrust ablation cell (hallucination panel only). Mocked: no judge call, no real registry."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import ablation_cv2_gate as gate  # noqa: E402
import judge_versions as jv  # noqa: E402
import posthoc_cv2_gate as phgate  # noqa: E402

from llm import run_registry as rr  # noqa: E402

CV2 = {"status": "selected", "alpha_c_v2": 0.25}


@pytest.fixture
def official_purpose(monkeypatch):
    monkeypatch.setattr(jv, "run_purpose", lambda files, calibration_paths=None: jv.PURPOSE_OFFICIAL)


def test_ablation_flag_replaces_official_only_with_the_frozen_judge_and_panel(official_purpose):
    with pytest.raises(jv.JudgeVersionError, match="explicit --official"):
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v2")
    assert jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v2",
                                ablation_cv2=True) == jv.PURPOSE_OFFICIAL
    with pytest.raises(jv.JudgeVersionError):
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v1", ablation_cv2=True)
    with pytest.raises(jv.JudgeVersionError):
        jv.check_run_allowed("judge-v2.2", ["x"], lambda *a: None, panel_id="panel-v2", ablation_cv2=True)


def _entry(status="ablation", **kw):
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


def test_only_the_exact_ablation_cell_is_accepted(registry):
    assert gate.assert_ablation_cv2_files(["f.jsonl"], c_v2=CV2)["alpha"] == 0.25
    assert registry["checked"] == ("f.jsonl", "ablation")
    for bad in (_entry(alpha=0.1), _entry(n=100), _entry(condition="B"), _entry(status="official"),
                _entry(status="post-hoc"), _entry(status="dev-stage2")):
        registry["entry"] = bad
        with pytest.raises(gate.AblationGuardError):
            gate.assert_ablation_cv2_files(["f.jsonl"], c_v2=CV2)
    registry["entry"] = _entry()
    with pytest.raises(gate.AblationGuardError, match="exactly one"):
        gate.assert_ablation_cv2_files(["f.jsonl", "g.jsonl"], c_v2=CV2)


def test_the_posthoc_gate_refuses_the_ablation_cell(registry):
    with pytest.raises(phgate.PosthocGuardError):
        phgate.assert_posthoc_cv2_files(["f.jsonl"], c_v2=CV2)


def test_a_wrong_config_in_the_records_is_refused(monkeypatch, registry):
    def boom(f, status):
        raise rr.RegistryError("config differs from the frozen values")
    monkeypatch.setattr(rr, "generation_entry", boom)
    with pytest.raises(gate.AblationGuardError, match="not the registered C-noTrust"):
        gate.assert_ablation_cv2_files(["f.jsonl"], c_v2=CV2)


def test_output_must_be_an_ablation_file(tmp_path):
    reg = {"runs": []}
    gate.assert_ablation_output(tmp_path / "panel_ablation_cv2_binarytrust.jsonl", reg=reg)
    for name in ("panel_posthoc_cv2.jsonl", "panel_official.jsonl", "panel_stage2.jsonl", "ablation_official.jsonl",
                 "ablation_posthoc.jsonl"):
        with pytest.raises(gate.AblationGuardError):
            gate.assert_ablation_output(tmp_path / name, reg=reg)


def test_secondary_panel_does_not_accept_the_ablation_flag():
    text = (Path(__file__).resolve().parents[1] / "evaluation" / "secondary_panel.py").read_text()
    assert "ablation" not in text.lower()
