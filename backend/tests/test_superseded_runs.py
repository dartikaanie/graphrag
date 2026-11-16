"""Tests for logs/superseded_runs.jsonl -- run_history entries that were
genuinely valid but have since been replaced by a later re-run of the
identical config (e.g. the 2026-10-05 pilot's 3 real successes, re-run
under the config-hashed filename scheme). Hidden by default in
History/Compare, unlike invalid_runs.jsonl -- a caller can ask to see
them again. run_history.jsonl itself is never touched either way.
"""

import json

from app.services import history_service, superseded_runs_service


def test_mark_superseded_appends_without_overwriting(tmp_path, monkeypatch):
    path = tmp_path / "superseded_runs.jsonl"
    monkeypatch.setattr(superseded_runs_service, "SUPERSEDED_RUNS_PATH", path)

    superseded_runs_service.mark_superseded("C-aaa", "C", "reason one")
    superseded_runs_service.mark_superseded("D-bbb", "D", "reason two")

    assert superseded_runs_service.load_superseded_run_ids() == {"C-aaa", "D-bbb"}
    lines = path.read_text().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["reason"] == "reason one"


def test_load_superseded_run_ids_empty_when_file_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(superseded_runs_service, "SUPERSEDED_RUNS_PATH", tmp_path / "does_not_exist.jsonl")
    assert superseded_runs_service.load_superseded_run_ids() == set()


def _write_history(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")


def test_list_history_hides_superseded_by_default_but_shows_when_asked(tmp_path, monkeypatch):
    history_path = tmp_path / "c_graphrag" / "logs" / "run_history.jsonl"
    old = {
        "run_started_at": "2026-10-05T00:22:54.904247+00:00", "condition": "C", "status": "success",
        "provider": "openai", "model": "gpt-4o-mini", "n_sample_target": 10, "n_processed": 10,
        "seed": 42, "output_path": str(tmp_path / "old.jsonl"), "duration_sec": 1.0,
    }
    new = {
        "run_started_at": "2026-10-06T00:00:00+00:00", "condition": "C", "status": "success",
        "provider": "openai", "model": "gpt-4o-mini", "n_sample_target": 10, "n_processed": 10,
        "seed": 42, "output_path": str(tmp_path / "new.jsonl"), "duration_sec": 1.0,
    }
    _write_history(history_path, [old, new])
    monkeypatch.setitem(history_service.HISTORY_PATHS, "C", history_path)

    old_id = history_service._history_id("C", old)
    superseded_path = tmp_path / "superseded_runs.jsonl"
    monkeypatch.setattr(superseded_runs_service, "SUPERSEDED_RUNS_PATH", superseded_path)
    superseded_runs_service.mark_superseded(
        old_id, "C", "pilot 2026-10-05: re-run with config-hashed filenames and manifests",
    )

    items, total = history_service.list_history("C", None, None, 1, 25)
    assert total == 1
    assert all(item["history_id"] != old_id for item in items)

    items, total = history_service.list_history("C", None, None, 1, 25, show_superseded=True)
    assert total == 2
    assert any(item["history_id"] == old_id for item in items)


def _rec(**kw):
    base = {"condition": "C", "status": "success", "provider": "openai", "model": "gpt-4o-mini",
            "n_sample_target": 384, "n_processed": 384, "seed": 42, "duration_sec": 1.0,
            "sample_split": "test", "c_retrieval_version": "v5"}
    base.update(kw)
    return base


def _setup(tmp_path, monkeypatch, per_condition):
    for cond, recs in per_condition.items():
        path = tmp_path / cond / "logs" / "run_history.jsonl"
        _write_history(path, recs)
        monkeypatch.setitem(history_service.HISTORY_PATHS, cond, path)
    monkeypatch.setattr(superseded_runs_service, "SUPERSEDED_RUNS_PATH", tmp_path / "s.jsonl")


def test_default_group_keeps_only_a_b_cacc_cvote_and_cv2_reference(tmp_path, monkeypatch):
    t = str(tmp_path)
    ts = lambda n, **kw: _rec(run_started_at=f"2026-11-0{n}T00:00:00+00:00", output_path=f"{t}/x{n}/r{n}.jsonl", **kw)
    c = [
        ts(1, binary_trust=True),                                            # C-Acc 384 -> visible
        ts(2, vote_trust=True),                                              # C-Acc+Vote -> visible
        ts(3),                                                               # C-v2 reference -> visible
        ts(4, sample_split="devlarge", n_sample_target=150),                 # C-v2 dev n=150 -> hidden
        ts(5, sample_split="devlarge", n_sample_target=3),                   # smoke test -> hidden
        ts(6, sample_split="dev", n_sample_target=50, binary_trust=True),    # dev -> hidden
        ts(7, c_retrieval_version="v4"),                                     # Oct-26 style C -> hidden
        _rec(run_started_at="2026-11-08T00:00:00+00:00", binary_trust=True,  # retrieval-only twin of C-Acc -> hidden
             output_path=f"{t}/ablation_cv2_binarytrust_retrieval/r8.jsonl"),
        ts(9, binary_trust=True, net_score_filter=True),                     # filter-on diagnostic -> hidden
    ]
    a = [_rec(condition="A", run_started_at="2026-10-26T08:00:00+00:00", output_path=f"{t}/a.jsonl", c_retrieval_version=None)]
    b = [_rec(condition="B", run_started_at="2026-10-26T09:00:00+00:00", output_path=f"{t}/b.jsonl", c_retrieval_version=None)]
    d = [_rec(condition="D", run_started_at="2026-10-26T10:00:00+00:00", output_path=f"{t}/d.jsonl", c_retrieval_version=None)]
    _setup(tmp_path, monkeypatch, {"A": a, "B": b, "C": c, "D": d})

    shown, total = history_service.list_history(None, None, None, 1, 100, show_dev=False)
    assert sorted(r["output_path"].rsplit("/", 1)[1] for r in shown) == ["a.jsonl", "b.jsonl", "r1.jsonl", "r2.jsonl", "r3.jsonl"]
    labels = {r["output_path"].rsplit("/", 1)[1]: r["reference_label"] for r in shown}
    assert labels["r3.jsonl"] == "C-v2 (reference)" and labels["r1.jsonl"] is None

    everything, total_all = history_service.list_history(None, None, None, 1, 100, show_dev=True)
    assert total_all == 12  # nothing is dropped, only grouped
    assert sum(len(open(history_service.HISTORY_PATHS[k]).read().splitlines()) for k in "ABCD") == 12


def test_hiding_d_and_old_c_does_not_change_a_and_b(tmp_path, monkeypatch):
    t = str(tmp_path)
    a = [_rec(condition="A", run_started_at="2026-10-26T08:00:00+00:00", output_path=f"{t}/a.jsonl", c_retrieval_version=None)]
    b = [_rec(condition="B", run_started_at="2026-10-26T09:00:00+00:00", output_path=f"{t}/b.jsonl", c_retrieval_version=None)]
    d = [_rec(condition="D", run_started_at="2026-10-26T10:00:00+00:00", output_path=f"{t}/d.jsonl", c_retrieval_version=None)]
    c = [_rec(run_started_at="2026-10-26T09:50:00+00:00", output_path=f"{t}/c.jsonl", c_retrieval_version="v4")]
    _setup(tmp_path, monkeypatch, {"A": a, "B": b, "C": c, "D": d})

    def ab(show_dev):
        items, _ = history_service.list_history(None, None, None, 1, 100, show_dev=show_dev)
        return sorted((r for r in items if r["condition"] in "AB"), key=lambda r: r["condition"])

    assert ab(False) == ab(True)  # A and B records identical whether or not the dev/diagnostic group is shown
    assert {r["condition"] for r in history_service.list_history(None, None, None, 1, 100, show_dev=False)[0]} == {"A", "B"}
    # service default stays "everything" for batch grouping / judge / context-relevance callers
    assert history_service.list_history(None, None, None, 1, 100)[1] == 4
