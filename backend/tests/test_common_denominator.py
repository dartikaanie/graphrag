"""GET /api/compare/common-denominator (read-only): synthetic fixtures for the saved/recomputed logic and the endpoint, and
an anchor test on the real data (skipped when the run files are not on disk). No API call, nothing is written."""

import json
import os
import re
import sys
import time

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import common_denominator_service as svc

EVAL = svc.EVAL_DIR
if str(EVAL) not in sys.path:
    sys.path.insert(0, str(EVAL))
import common_denominator_report as cdr  # noqa: E402
import main_cells_report as mcr  # noqa: E402

client = TestClient(app)
FORBIDDEN = re.compile(r"p-value|p_value|mcnemar|bootstrap|confidence|interval|significan|LightRAG|C-v2", re.I)
F, S_, P, AB = "FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN"
PER = {"A": {1: F, 2: S_, 3: F, 4: P, 5: F, 6: F},
       "B": {1: F, 2: AB, 3: S_, 4: F, 5: AB, 6: F},
       "C-Acc": {1: P, 2: F, 3: F, 4: AB, 5: AB, 6: F},
       "C-Acc+Vote": {1: F, 2: F, 3: F, 4: AB, 5: F, 6: AB}}


@pytest.fixture
def synthetic(tmp_path, monkeypatch):
    run_files = {}
    for lab in PER:
        p = tmp_path / f"{lab}.jsonl"
        p.write_text("{}\n")
        run_files[lab] = p
    specs = {lab: {"cond": lab, "run_file": str(run_files[lab]), "hall_files": []} for lab in PER}
    registry = {"runs": [{"kind": "generation", "run_id": f"RID-{lab}", "files": {"output": str(run_files[lab])}} for lab in PER]}

    def fake(spec):
        lab = next(l for l, s in specs.items() if s["run_file"] == spec["run_file"])
        ans = [{"question_id": q, "retrieved_context": [{"answer_id": q}]} for q in PER[lab]]
        return ans, {q: {"panel": l, **{j: l for j in cdr.JUDGES}} for q, l in PER[lab].items()}

    monkeypatch.setattr(cdr, "labels_per_question", fake)
    monkeypatch.setattr(mcr, "specs_from_registry", lambda reg=None: specs)
    from llm import run_registry as rr
    monkeypatch.setattr(rr, "load", lambda path=None: registry)
    monkeypatch.setattr(svc, "REGISTRY_JSON", tmp_path / "no_registry.json")
    from app.services import history_service
    hist = [{"history_id": f"H-{lab}", "output_path": f"results/{lab}.jsonl", "is_dev": False} for lab in PER]
    monkeypatch.setattr(history_service, "list_history", lambda *a, **k: (hist, len(hist)))
    return tmp_path


def test_missing_saved_json_is_recomputed_and_says_so(synthetic):
    out = svc.common_denominator(saved_json=synthetic / "saved.json")
    assert out["available"] and out["source"] == "recomputed" and "missing" in out["stale_reason"]
    assert out["n_S"] == 2 and out["S"] == [1, 3]
    # run_id is History's history_id (what the Compare page selects), found by file name; the registry's own id is kept apart
    assert {k: v["run_id"] for k, v in out["runs"].items()} == {lab: f"H-{lab}" for lab in PER}
    assert {k: v["registry_run_id"] for k, v in out["runs"].items()} == {lab: f"RID-{lab}" for lab in PER}
    assert [e["question_id"] for e in out["excluded_questions"]] == [2, 4, 5, 6]
    assert out["excluded_questions"][1]["abstain_in"] == ["C-Acc", "C-Acc+Vote"]
    assert out["note"] == "S = questions not ABSTAIN in B, C-Acc and C-Acc+Vote. Descriptive only."
    assert not FORBIDDEN.search(json.dumps(out))


def test_fresh_saved_json_is_returned_as_saved_and_old_one_is_not(synthetic):
    rep = cdr.build({lab: {"run_file": str(synthetic / f"{lab}.jsonl"), "hall_files": []} for lab in PER})
    saved = synthetic / "saved.json"
    saved.write_text(json.dumps(rep))
    future = time.time() + 100
    os.utime(saved, (future, future))                       # newer than every dependency
    out = svc.common_denominator(saved_json=saved)
    assert out["source"] == "saved" and out["stale_reason"] is None and out["n_S"] == 2
    past = time.time() - 10_000
    os.utime(saved, (past, past))                           # older than the run files
    out = svc.common_denominator(saved_json=saved)
    assert out["source"] == "recomputed" and "older than" in out["stale_reason"]


def test_saved_json_without_required_fields_is_recomputed(synthetic):
    saved = synthetic / "saved.json"
    saved.write_text(json.dumps({"S": [1]}))
    future = time.time() + 100
    os.utime(saved, (future, future))
    out = svc.common_denominator(saved_json=saved)
    assert out["source"] == "recomputed" and "lacks fields" in out["stale_reason"]


def test_only_the_four_conditions_are_listed(synthetic):
    out = svc.common_denominator(saved_json=synthetic / "saved.json")
    assert set(out["S_panel"]) == {"A", "B", "C-Acc", "C-Acc+Vote"} == set(out["previous_rate_full_set"])


def test_endpoint_returns_the_service_payload(monkeypatch):
    monkeypatch.setattr(svc, "common_denominator", lambda *a, **k: {"available": True, "n_S": 278, "source": "saved"})
    r = client.get("/api/compare/common-denominator")
    assert r.status_code == 200 and r.json() == {"available": True, "n_S": 278, "source": "saved"}


def test_endpoint_reports_missing_runs(monkeypatch):
    monkeypatch.setattr(mcr, "specs_from_registry", lambda reg=None: {})
    body = client.get("/api/compare/common-denominator").json()
    assert body["available"] is False and "no run found" in body["reason"]


# ---- anchor on the real data ----------------------------------------------------------------------------------------

def _real_ready():
    try:
        specs = mcr.specs_from_registry()
        return all(l in specs for l in cdr.LABELS) and all(
            os.path.exists(specs[l]["run_file"]) or os.path.exists(str(svc.REPO_ROOT / specs[l]["run_file"])) for l in cdr.LABELS)
    except Exception:
        return False


@pytest.mark.skipif(not _real_ready(), reason="real run / panel files not on disk")
def test_real_numbers_reproduce():
    out = client.get("/api/compare/common-denominator").json()
    assert out["available"] and out["n_S"] == 278
    rates = {lab: round(100 * out["S_panel"][lab]["rate_common_denominator"], 2) for lab in cdr.LABELS}
    assert rates == {"A": 22.30, "B": 24.82, "C-Acc": 19.78, "C-Acc+Vote": 17.63}
    assert out["abstain_counts"] == {"B": 77, "C-Acc": 65, "C-Acc+Vote": 66} and out["abstain_overlap"]["union"] == 106
    assert len(out["excluded_questions"]) == 106 and all(out["runs"][l]["run_id"] for l in cdr.LABELS)
    assert out["runs"]["C-Acc"]["run_id"] == "C-92b3dad87c" and out["runs"]["A"]["run_id"].startswith("A-")
    assert not FORBIDDEN.search(json.dumps(out))
