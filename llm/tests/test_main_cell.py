"""Amendment 20 main C cells (C-Acc = --binary-trust, C-Acc+Vote = --vote-trust): generation gate, registry status and
reclassification, judge gate, secondary-panel paths/cache, dashboard variant label. Offline: no API call, no real registry."""

import argparse
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "llm" / "evaluation"))
sys.path.insert(0, str(ROOT / "llm" / "c_graphrag"))
sys.path.insert(0, str(ROOT / "backend"))
import judge_versions as jv  # noqa: E402
import main_cell_gate as gate  # noqa: E402
import secondary_panel as sp  # noqa: E402

import c_graphrag as cg  # noqa: E402
from llm import run_registry as rr  # noqa: E402
from llm.c_graphrag import official_params as op  # noqa: E402

CV2 = {"status": "selected", "alpha_c_v2": 0.25}
OFFICIAL = {"status": "selected", "c_retrieval_version": "v4", "alpha_primary": 0.5, "alpha_ablation": 0.25,
            "sample_split": "test", "max_hops": 2, "use_author_trust": False, "accepted_only": False,
            "edge_types": ["EMBED_SIM", "HAS_ACCEPTED_ANSWER", "HAS_ANSWER", "IS_RELATED_TO", "TAG_COOCCUR"]}
OK = dict(allow_flag=True, binary_trust=True, vote_trust=False, net_score_filter=False, c_retrieval_version="v5", alpha=0.25,
          n_sample=384, require_grounding=True, leakage_mode="thread", max_hops=2,
          edge_types=tuple(OFFICIAL["edge_types"]), use_author_trust=False, accepted_only=False)


# ---- generation gate -----------------------------------------------------------------------------------------------

def test_exactly_one_of_the_two_weights_is_accepted():
    assert op.check_main_cell_run(CV2, OFFICIAL, **OK) == "C-Acc"
    assert op.check_main_cell_run(CV2, OFFICIAL, **{**OK, "binary_trust": False, "vote_trust": True}) == "C-Acc+Vote"


@pytest.mark.parametrize("change", [
    dict(binary_trust=False, vote_trust=False),          # the C-v2 weight
    dict(binary_trust=True, vote_trust=True),            # both
    dict(c_retrieval_version="v4"), dict(c_retrieval_version="v3"),
    dict(net_score_filter=True),
    dict(alpha=0.1), dict(alpha=0.5), dict(alpha=None),
    dict(n_sample=100), dict(require_grounding=False), dict(leakage_mode="dup+neardup0.95"), dict(leakage_mode=None),
    dict(max_hops=1), dict(use_author_trust=True), dict(accepted_only=True),
    dict(edge_types=("HAS_ANSWER",)),
    dict(other_cell_flags=("--allow-ablation-cell",)), dict(other_cell_flags=("--allow-posthoc-cv2-cell",)),
    dict(allow_flag=False),
])
def test_every_other_mode_is_rejected(change):
    with pytest.raises(op.OfficialParamsError):
        op.check_main_cell_run(CV2, OFFICIAL, **{**OK, **change})


def test_gate_needs_a_selected_cv2_alpha():
    with pytest.raises(op.OfficialParamsError):
        op.check_main_cell_run({"status": "pending_selection", "alpha_c_v2": None}, OFFICIAL, **OK)


def _args(**kw):
    base = dict(sample_split="test", c_retrieval_version="v5", alpha=0.25, n_sample=384, require_grounding=True,
                max_hops=2, edge_types=None, use_author_trust=False, accepted_only=False, retrieval_only=False,
                net_score_filter=False, binary_trust=False, vote_trust=False, allow_main_cell=False,
                allow_ablation_cell=False, allow_posthoc_cv2_cell=False)
    return argparse.Namespace(**{**base, **kw})


def test_cli_routing_of_the_test_split():
    role = lambda **kw: cg.official_role_for_args(_args(**kw), OFFICIAL, CV2, leakage_mode="thread")  # noqa: E731
    assert role(binary_trust=True, allow_main_cell=True) is None
    assert role(vote_trust=True, allow_main_cell=True) is None
    with pytest.raises(op.OfficialParamsError):  # vote without the flag
        role(vote_trust=True)
    with pytest.raises(op.OfficialParamsError):  # the flag with neither weight (= C-v2)
        role(allow_main_cell=True)
    with pytest.raises(op.OfficialParamsError):  # the flag with both weights
        role(binary_trust=True, vote_trust=True, allow_main_cell=True)
    with pytest.raises(op.OfficialParamsError):  # another cell's flag next to it
        role(binary_trust=True, allow_main_cell=True, allow_ablation_cell=True)
    with pytest.raises(op.OfficialParamsError):  # v4
        role(binary_trust=True, allow_main_cell=True, c_retrieval_version="v4")


def test_past_cells_keep_their_own_gates():
    role = lambda **kw: cg.official_role_for_args(_args(**kw), OFFICIAL, CV2, leakage_mode="thread")  # noqa: E731
    assert role(binary_trust=True, allow_ablation_cell=True) is None            # the C-noTrust ablation run
    assert role(allow_posthoc_cv2_cell=True) is None                            # the C-v2 post-hoc cell
    with pytest.raises(op.OfficialParamsError):
        role(binary_trust=True)                                                 # binary without any flag
    with pytest.raises(op.OfficialParamsError):
        role()                                                                  # v5 test run without any flag
    assert cg.official_role_for_args(_args(sample_split="dev", vote_trust=True, allow_main_cell=False), OFFICIAL, CV2) is None


# ---- registry --------------------------------------------------------------------------------------------------------

def test_status_and_main_profile():
    assert rr.STATUS_MAIN == "main" and rr.STATUS_MAIN in rr.STATUSES and rr.STATUS_MAIN not in rr.DEFAULT_VIEW
    exp, wrong = rr.expected_generation_config_main({"binary_trust": True})
    assert not wrong and exp["binary_trust"] is True and "vote_trust" not in exp and exp["alpha"] == 0.25
    exp, wrong = rr.expected_generation_config_main({"vote_trust": True})
    assert not wrong and exp["vote_trust"] is True and "binary_trust" not in exp
    assert rr.expected_generation_config_main({})[1] and rr.expected_generation_config_main(
        {"binary_trust": True, "vote_trust": True})[1]
    assert "binary_trust" in rr.expected_generation_config_ablation_cv2()  # the ablation profile is unchanged


def _entry(rid, status="ablation", kind="judge"):
    return {"run_id": rid, "status": status, "kind": kind, "condition": None, "grounding": None, "alpha": None, "n": 384,
            "seed": None, "generator": None, "judge_config": None, "commit": None, "created_at": "x",
            "files": {"output": f"{rid}.jsonl"}, "cost_usd": 0.0, "cost_source": "t", "notes": "n"}


def test_reclassify_moves_ablation_to_main_with_a_note(tmp_path):
    path = tmp_path / "reg.json"
    for e in (_entry("j1"), _entry("j2", "post-hoc"), _entry("j3", "official")):
        rr.register(e, path)
    out = rr.reclassify_to_main(["j1"], "chosen after the C-v2 test results; same run, same file", path)
    assert out[0]["status"] == "main" and out[0]["reclassified"]["from"] == "ablation" and "same run" in out[0]["reclassified"]["note"]
    assert {r["run_id"]: r["status"] for r in rr.load(path)["runs"]} == {"j1": "main", "j2": "post-hoc", "j3": "official"}
    for bad in (["j2"], ["j3"], ["nope"]):
        with pytest.raises(rr.RegistryError):
            rr.reclassify_to_main(bad, "n", path)
    with pytest.raises(rr.RegistryError):
        rr.reclassify_to_main(["j1"], "n", path)  # already main
    with pytest.raises(rr.RegistryError):
        rr.reclassify_to_main(["j1"], "  ", path)


def test_reclassify_is_atomic(tmp_path):
    path = tmp_path / "reg.json"
    rr.register(_entry("a"), path)
    rr.register(_entry("b", "official"), path)
    with pytest.raises(rr.RegistryError):
        rr.reclassify_to_main(["a", "b"], "n", path)
    assert {r["run_id"]: r["status"] for r in rr.load(path)["runs"]} == {"a": "ablation", "b": "official"}


# ---- judge gate ------------------------------------------------------------------------------------------------------

@pytest.fixture
def official_purpose(monkeypatch):
    monkeypatch.setattr(jv, "run_purpose", lambda files, calibration_paths=None: jv.PURPOSE_OFFICIAL)


def test_main_flag_replaces_the_cell_flag_only_with_the_frozen_judge(official_purpose):
    with pytest.raises(jv.JudgeVersionError, match="explicit --official"):
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v2")
    assert jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v2",
                                main_cell=True) == jv.PURPOSE_OFFICIAL
    with pytest.raises(jv.JudgeVersionError):
        jv.check_run_allowed("judge-v2.3", ["x"], lambda *a: None, panel_id="panel-v1", main_cell=True)
    with pytest.raises(jv.JudgeVersionError):
        jv.check_run_allowed("judge-v2.2", ["x"], lambda *a: None, panel_id="panel-v2", main_cell=True)


def _gen(status="main", **kw):
    return {"run_id": "r", "status": status, "kind": "generation", "condition": "C", "grounding": True, "alpha": 0.25,
            "n": 384, "seed": 42, "generator": "gpt-4o-mini", "files": {"output": "f.jsonl"}, **kw}


@pytest.fixture
def registry(monkeypatch):
    state = {"entry": _gen()}
    monkeypatch.setattr(rr, "assert_reportable", lambda files, allowed, include_archived=False, reg=None: (
        [state["entry"]] if state["entry"]["status"] in allowed else
        (_ for _ in ()).throw(rr.RegistryError(f"status {state['entry']['status']!r}"))))
    monkeypatch.setattr(rr, "generation_entry", lambda f, status: state.update(checked=(f, status)) or {})
    return state


def test_only_a_registered_main_cell_is_judged(registry):
    assert gate.assert_main_files(["f.jsonl"])["alpha"] == 0.25
    assert registry["checked"] == ("f.jsonl", "main")
    for bad in (_gen(alpha=0.1), _gen(n=100), _gen(condition="B"), _gen(status="official"), _gen(status="post-hoc"),
                _gen(status="ablation"), _gen(status="dev-stage2")):
        registry["entry"] = bad
        with pytest.raises(gate.MainCellGuardError):
            gate.assert_main_files(["f.jsonl"])
    registry["entry"] = _gen()
    with pytest.raises(gate.MainCellGuardError, match="exactly one"):
        gate.assert_main_files(["f.jsonl", "g.jsonl"])


def test_main_output_must_be_a_main_file(tmp_path):
    reg = {"runs": []}
    gate.assert_main_output(tmp_path / "panel_main_cacc_vote.jsonl", reg=reg)
    for name in ("panel_official.jsonl", "panel_posthoc_cv2.jsonl", "panel_ablation_cv2.jsonl", "panel_stage2.jsonl"):
        with pytest.raises(gate.MainCellGuardError):
            gate.assert_main_output(tmp_path / name, reg=reg)


# ---- secondary panel: own paths, shared ctxrel cache ---------------------------------------------------------------

def test_main_paths_are_separate_per_cell():
    a, v = sp.out_paths("ctxrel", tag="main", cell="cacc"), sp.out_paths("ctxrel", tag="main", cell="cacc_vote")
    assert a["records"].name == "ctxrel_panel_main_cacc.jsonl" and a["panel"].name == "ctxrel_panel_main_cacc_panel.jsonl"
    assert v["records"].name == "ctxrel_panel_main_cacc_vote.jsonl" and a["records"].parent == v["records"].parent == sp.MAIN_DIR
    assert a["records"] != v["records"]
    assert sp.out_paths("ansrel", tag="main", cell="cacc_vote")["records"].name == "ansrel_panel_main_cacc_vote.jsonl"
    with pytest.raises(ValueError):
        sp.out_paths("ctxrel", tag="main")  # no cell, no shared file
    assert sp.out_paths("ctxrel")["records"].parent == sp.OUT_DIR and sp.out_paths("ctxrel", tag="posthoc")["records"].parent == sp.POSTHOC_DIR


def _run_file(tmp_path, name, **cfg):
    f = tmp_path / name
    f.write_text(json.dumps({"question_id": 1, "config": cfg}) + "\n")
    return f


def test_cell_name_comes_from_the_run_files_own_config(tmp_path):
    assert gate.main_cell_name(_run_file(tmp_path, "a.jsonl", binary_trust=True)) == "cacc"
    assert gate.main_cell_name(_run_file(tmp_path, "b.jsonl", vote_trust=True)) == "cacc_vote"
    for bad in ({}, {"binary_trust": True, "vote_trust": True}):
        with pytest.raises(gate.MainCellGuardError):
            gate.main_cell_name(_run_file(tmp_path, "c.jsonl", **bad))


def test_a_second_cell_is_not_refused_as_foreign_records(tmp_path, monkeypatch):
    """The old shared file made the second cell fail assert_no_foreign_records; per-cell files do not."""
    monkeypatch.setattr(sp, "MAIN_DIR", tmp_path)
    ka, kv = {(1, 10, "h10"), (1, 11, "h11")}, {(1, 11, "h11"), (1, 12, "h12")}
    fa = sp.out_paths("ctxrel", tag="main", cell="cacc")["records"]
    fa.write_text("".join(json.dumps({"metric": "ctxrel", "judge_id": "llama", "question_id": q, "answer_id": a, "text_hash": h,
                                      "label": "RELEVANT", "parse_ok": True}) + "\n" for q, a, h in ka))
    fv = sp.out_paths("ctxrel", tag="main", cell="cacc_vote")["records"]
    monkeypatch.setattr(sp, "expected_keys", lambda m, r: kv)
    sp.assert_no_foreign_records("ctxrel", {}, fv)            # its own (not yet existing) file: fine
    with pytest.raises(sp.sm.SecondaryGuardError):
        sp.assert_no_foreign_records("ctxrel", {}, fa)        # the other cell's keys in the wrong file are still refused


def test_the_other_cells_triples_are_reused_but_not_its_own_file(tmp_path, monkeypatch):
    monkeypatch.setattr(sp, "MAIN_DIR", tmp_path)
    monkeypatch.setattr(sp, "OUT_DIR", tmp_path / "none_official")
    monkeypatch.setattr(sp, "POSTHOC_DIR", tmp_path / "none_posthoc")
    def rec(aid):
        return {"metric": "ctxrel", "judge_id": "llama", "question_id": 1, "answer_id": aid, "text_hash": f"h{aid}",
                "label": "PARTIAL", "parse_ok": True, "estimated_cost_usd": 0.01}
    fa = sp.out_paths("ctxrel", tag="main", cell="cacc")["records"]
    fv = sp.out_paths("ctxrel", tag="main", cell="cacc_vote")["records"]
    fa.write_text(json.dumps(rec(10)) + "\n")
    (tmp_path / "ctxrel_panel_main_cacc_panel.jsonl").write_text("{}\n")        # aggregated files are not sources
    (tmp_path / "ctxrel_panel_main_cacc_failures.jsonl").write_text("{}\n")
    assert sp.main_cell_ctxrel_files(exclude=fv) == [fa]
    assert sp.main_cell_ctxrel_files(exclude=fa) == []
    hits = sp.main_cache_hits("ctxrel", {(1, 10, "h10"), (1, 99, "h99")}, fv)
    assert [h["answer_id"] for h in hits] == [10]
    assert sp.seed_main_cache("ctxrel", {(1, 10, "h10")}, fv) == 1 and sp.seed_main_cache("ctxrel", {(1, 10, "h10")}, fv) == 0


def test_ctxrel_cache_is_shared_from_official_and_posthoc_and_not_rebilled(tmp_path, monkeypatch):
    def rec(aid, judge, cost=0.01):
        return {"metric": "ctxrel", "judge_id": judge, "question_id": 7, "answer_id": aid, "text_hash": f"h{aid}",
                "label": "RELEVANT", "parse_ok": True, "estimated_cost_usd": cost}
    off, post = tmp_path / "official.jsonl", tmp_path / "posthoc.jsonl"
    off.write_text("".join(json.dumps(rec(1, j)) + "\n" for j in ("llama", "deepseek", "qwen3-235b")))
    post.write_text("".join(json.dumps(rec(2, j)) + "\n" for j in ("llama", "deepseek", "qwen3-235b")))
    monkeypatch.setattr(sp, "main_cache_sources", lambda exclude=None: [off, post])
    keys = {(7, 1, "h1"), (7, 2, "h2"), (7, 3, "h3")}
    assert len(sp.main_cache_hits("ctxrel", keys)) == 6
    assert sp.main_cache_hits("ansrel", keys) == []
    out = tmp_path / "main" / "ctxrel_panel_main.jsonl"
    assert sp.seed_main_cache("ctxrel", keys, out) == 6 and sp.seed_main_cache("ctxrel", keys, out) == 0
    seeded = [json.loads(x) for x in out.read_text().splitlines()]
    assert all(r["estimated_cost_usd"] == 0.0 and r["cached_from"] in ("official.jsonl", "posthoc.jsonl") for r in seeded)
    assert sp._stored_cost(out) == 0


# ---- dashboard ---------------------------------------------------------------------------------------------------

def test_dashboard_variant_labels():
    from app.services import history_service as hs
    assert hs.derive_variant("C", {"binary_trust": True, "net_score_filter": False}) == "C-Acc"
    assert hs.derive_variant("C", {"vote_trust": True, "net_score_filter": False}) == "C-Acc+Vote"
    assert hs.derive_variant("C", {"binary_trust": True, "net_score_filter": True}) == "C-Acc (filter-on diagnostic)"
    assert hs.derive_variant("C", {"c_retrieval_version": "v5"}) is None  # C-v2
    assert hs.derive_variant("B", {"binary_trust": True}) is None


def test_dashboard_reads_the_main_directory_only_by_explicit_name():
    from app.services import panel_results_service as ps
    assert ps.MAIN_DIR == ROOT / "results" / "main_cells_panel"
    src = (ROOT / "backend" / "app" / "services" / "panel_results_service.py").read_text()
    assert "rglob" not in src and '"**' not in src


def test_dashboard_glob_reads_each_main_cell_file_only(tmp_path, monkeypatch):
    from app.services import panel_results_service as ps
    monkeypatch.setattr(ps, "MAIN_DIR", tmp_path)
    monkeypatch.setattr(ps, "SECONDARY_DIR", tmp_path / "none1")
    monkeypatch.setattr(ps, "POSTHOC_DIR", tmp_path / "none2")
    monkeypatch.setattr(ps, "HALL_PANEL_DIR", tmp_path / "none3")
    monkeypatch.setattr(ps, "ABLATION_DIR", tmp_path / "none4")
    names = ["ctxrel_panel_main_cacc.jsonl", "ctxrel_panel_main_cacc_vote.jsonl", "ansrel_panel_main_cacc_vote.jsonl",
             "ctxrel_panel_main_cacc_panel.jsonl", "ctxrel_panel_main_cacc_vote_failures.jsonl", "panel_main_cacc_vote.jsonl",
             "panel_main_cacc_vote_panel.jsonl", "other.jsonl"]
    for n in names:
        (tmp_path / n).write_text("")
    assert [p.name for p in ps._secondary_files("ctxrel")] == ["ctxrel_panel_main_cacc.jsonl", "ctxrel_panel_main_cacc_vote.jsonl"]
    assert sorted(p.name for p in ps._secondary_files()) == sorted(
        ["ansrel_panel_main_cacc_vote.jsonl", "ctxrel_panel_main_cacc.jsonl", "ctxrel_panel_main_cacc_vote.jsonl"])
    assert [p.name for p in ps._hall_panel_files()] == ["panel_main_cacc_vote_panel.jsonl"]
    assert [p.name for p in ps._hall_raw_files()] == ["panel_main_cacc_vote.jsonl"]
