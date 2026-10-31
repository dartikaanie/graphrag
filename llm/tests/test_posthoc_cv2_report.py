"""Row R10 (post-hoc C-v2) next to the official rows. Mocked: synthetic MockStore data, no real registry, no API call."""

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))
import official_report as orp  # noqa: E402
import posthoc_cv2_gate as gate  # noqa: E402
import posthoc_cv2_report as pr  # noqa: E402

from llm import run_registry as rr  # noqa: E402

CV2 = {"status": "selected", "alpha_c_v2": 0.25}
CELL = "results/c_v2_posthoc_test/cell.jsonl"


def _entry(status="post-hoc", **kw):
    return {"run_id": "cv2", "status": status, "kind": "generation", "condition": "C", "grounding": True, "alpha": 0.25,
            "n": 384, "seed": 42, "generator": "gpt-4o-mini", "commit": "x", "config_hash": "h",
            "files": {"output": CELL, "manifest": CELL + ".manifest.json"}, **kw}


@pytest.fixture
def registry(monkeypatch):
    state = {"entry": _entry()}
    monkeypatch.setattr(rr, "assert_reportable", lambda files, allowed, include_archived=False, reg=None: (
        [state["entry"]] if state["entry"]["status"] in allowed else
        (_ for _ in ()).throw(rr.RegistryError(f"status {state['entry']['status']!r}"))))
    monkeypatch.setattr(rr, "generation_entry", lambda f, status: {})
    return state


def _panels(tmp_path):
    return {k: tmp_path / v for k, v in pr.PANEL_FILES.items()}


def test_r10_is_accepted_only_for_the_exact_cell(registry, tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "assert_posthoc_output", lambda out, reg=None: None)
    monkeypatch.setattr("llm.c_graphrag.official_params.load_c_v2_params", lambda: CV2)
    assert pr.assert_r10_inputs(CELL, _panels(tmp_path), c_v2=CV2)["alpha"] == 0.25
    for bad in (_entry(alpha=0.1), _entry(n=100), _entry(condition="B"), _entry(status="official"),
                _entry(status="dev-stage2"), _entry(status="archived"), _entry(status="post-hoc", grounding=True, alpha=0.5)):
        registry["entry"] = bad  # other post-hoc / dev / archived / official runs
        with pytest.raises(gate.PosthocGuardError):
            pr.assert_r10_inputs(CELL, _panels(tmp_path), c_v2=CV2)
    registry["entry"] = _entry()
    with pytest.raises(pr.R10Error, match="invocations"):
        pr.assert_r10_inputs(CELL + ".invocations.jsonl", _panels(tmp_path), c_v2=CV2)


def test_official_panel_files_are_not_accepted_as_r10_inputs(registry, tmp_path):
    off = tmp_path / "official_secondary_panel"
    off.mkdir()
    with pytest.raises(gate.PosthocGuardError):
        pr.assert_r10_inputs(CELL, {"ctxrel": off / "ctxrel_panel_posthoc_panel.jsonl"}, reg={"runs": []}, c_v2=CV2)
    with pytest.raises(gate.PosthocGuardError):
        pr.assert_r10_inputs(CELL, {"ctxrel": tmp_path / "ctxrel_panel_official_panel.jsonl"}, reg={"runs": []}, c_v2=CV2)


def test_assert_reportable_is_not_lifted_for_a_post_hoc_run():
    reg = {"runs": [_entry()]}
    with pytest.raises(rr.RegistryError, match="post-hoc"):
        rr.assert_reportable([CELL], reg=reg)  # default view: official runs only
    assert rr.STATUS_POSTHOC not in rr.DEFAULT_VIEW


# --- synthetic data -------------------------------------------------------------------------------------------

def _inputs():
    store = orp.MockStore(n=24)
    runs = {r["_label"]: r for r in store.generation_runs()}
    rows = [orp.run_section(store, r, None) for r in runs.values()]
    official = {"meta": {"mock": False, "generated_at": "t0"}, "runs": rows}
    other = orp.MockStore(n=24, seed=11)
    src = next(r for r in other.generation_runs() if r["_label"] == "R5")
    out = "MOCK/c_v2.jsonl"
    entry = {**_entry(), "n": 24, "files": {"output": out}}
    records = [{**r, "source_file": out} for r in other.judge_records(src)]
    qids = [int(a["question_id"]) for a in store.answers(src)]
    ctx = lambda f, panel: {"mean_relevance_score": 0.3, "pct_questions_with_relevant": 40.0, "n_items_judged": 100}  # noqa: E731
    return {
        "official_report": official, "entry": entry, "generated_at": "t1", "ctx_fn": ctx,
        "r10_answers": other.answers(src), "r10_records": records, "r10_manifest": other.manifest(src),
        "r10_ctx_panel": [{"key": [1, 2, "h"], "panel_label": "RELEVANT", "judge_labels": {j: "RELEVANT" for j in pr.JUDGES}}],
        "r10_ansrel_panel": [{"key": [out, q], "panel_label": "MENJAWAB", "panel_score": 1.0,
                              "judge_labels": {j: "MENJAWAB" for j in pr.JUDGES}} for q in qids],
        "official_answers": {l: store.answers(r) for l, r in runs.items()},
        "official_judge_cats": {l: pr.judge_maps(store.judge_records(r), qids) for l, r in runs.items()},
        "official_ctx": {l: ctx(None, None) for l in ("R3", "R5", "R9")},
        "official_ansrel_panel": [],
        "official_targets": {l: str(pr.archive_paths.canonical(r["files"]["output"])) for l, r in runs.items()},
    }


def test_official_rows_are_unchanged_with_and_without_r10():
    inp = _inputs()
    before = copy.deepcopy(inp["official_report"])
    rep = pr.build(inp)
    assert inp["official_report"] == before  # inputs never modified
    assert rep["runs"][:4] == before["runs"] and [r["label"] for r in rep["runs"][:4]] == ["R1", "R3", "R5", "R9"]
    assert rep["runs"][4]["label"] == pr.R10_LABEL and rep["runs"][4]["status"] == "post-hoc"
    assert rep["meta"]["r10_registry_status"] == "post-hoc"
    assert rep["meta"]["official_rows_sha256"] == pr.sha256_json(before["runs"])
    text = pr.markdown(rep)
    stub = {"meta": {"mock": False, "generated_at": "t1", "panel": "panel-v2", "judge_version": "judge-v2.3",
                     "wording": "w"}, "runs": before["runs"], "comparisons": [],
            "alpha_selection": {"stage1": {"top_two": None}, "stage2": None, "official_params_status": None},
            "budget": {"budget": None, "spent_usd": None, "remaining_usd": None}}
    without = orp.markdown(stub)
    for label in ("R1", "R3", "R5", "R9"):  # the official rows render identically in every table of the report
        pick = lambda t: [l for l in t.splitlines() if l.startswith(f"| {label} |")]  # noqa: E731
        assert pick(text)[:len(pick(without))] == pick(without) and pick(without)
    assert any(l.startswith(f"| {pr.R10_LABEL} |") for l in text.splitlines())
    assert "Post-hoc comparisons for R10 (exploratory)" in text and "no multiplicity" in text.lower()


def test_posthoc_comparisons_are_paired_exact_and_labelled():
    rep = pr.build(_inputs())
    comps = rep["comparisons_posthoc"]
    assert [c["other"] for c in comps] == ["R1", "R3", "R5", "R9"]
    for c in comps:
        assert c["n_shared_questions"] == 24 and "POST-HOC" in c["label"]
        for v in ("primary_excl_abstain", "abstain_as_failed"):
            cells = c["paired"][v]["cells"]
            assert c["mcnemar_exact"][v] == orp.mcnemar_exact(cells["only_c"], cells["only_other"])
        assert set(c["per_judge"]) == set(pr.JUDGES)
        assert all(d["direction"] in ("C-v2 lower", "C-v2 higher", "equal", "n/a") for d in c["per_judge"].values())
    sbs = rep["side_by_side"]["R10"]
    assert sbs["nf2_all"]["n"] >= sbs["nf2_excl_abstain"]["n"] and sbs["end_to_end_p95_sec"] is not None
    assert set(sbs["unusable_per_judge_hallucination"]) == set(pr.JUDGES)
    assert rep["r10_unusable"]["ansrel"]["llama"]["within_2pct"] is True


def test_a_mock_or_non_official_report_is_refused():
    inp = _inputs()
    inp["official_report"]["meta"]["mock"] = True
    with pytest.raises(pr.R10Error, match="MOCK"):
        pr.build(inp)
    inp = _inputs()
    inp["official_report"]["runs"][0]["status"] = "post-hoc"
    with pytest.raises(pr.R10Error, match="not official"):
        pr.build(inp)
