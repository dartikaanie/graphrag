"""Mock test for judge_consistency.py: a fake client replays the OFFICIAL raw responses; no API, no key.
Needs the questions parquet (QUESTIONS_PARQUET); skipped otherwise."""
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

EVAL = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EVAL), str(EVAL.parents[1])]
from dotenv import load_dotenv  # noqa: E402

load_dotenv(EVAL.parents[1] / ".env")
import judge_consistency as jc  # noqa: E402
import judge_panel as jp  # noqa: E402

pq = os.getenv("QUESTIONS_PARQUET")
pytestmark = pytest.mark.skipif(not pq or not Path(pq).exists(), reason="questions parquet not available")


class _Dump:
    def __init__(self, d): self.d = d
    def model_dump(self): return self.d


class FakeClient:
    """Replays the official raw response of the same prompt hash; records requests."""
    def __init__(self, replay): self.replay, self.requests = replay, []
    @property
    def chat(self): return SimpleNamespace(completions=self)
    def create(self, **req):
        self.requests.append(req)
        o = self.replay[jp._messages_sha256(req["messages"])][req["model"]]
        msg = _Dump({"role": "assistant", "content": o["raw_response"]})
        return SimpleNamespace(choices=[SimpleNamespace(message=msg, finish_reason="stop")],
                               usage=_Dump({"prompt_tokens": 100, "completion_tokens": 50}),
                               model=req["model"], id="mock")


def _replay(cells, limit):
    spec = jp.judge_version_spec("judge-v2.3")
    rep = {}
    for c in cells:
        _, tasks, _, official = jc.build_cell(c, spec, jc.PANELS["panel-v2"], limit)
        for it, j, m in tasks:
            rep.setdefault(jp._messages_sha256(m), {})[j.model] = official[(it["item_id"], j.model)]
    return rep


def test_end_to_end_mock_and_resume(tmp_path):
    root = tmp_path / "judge_consistency"
    cells = ["A", "C-Acc+Vote"]
    fake = FakeClient(_replay(cells, 2))
    argv = ["--run", "2", "--cells", *cells, "--limit", "2", "--max-cost-usd", "1", "--out-root", str(root)]
    assert jc.main(argv, clients_factory=lambda judges: {j.judge_id: fake for j in judges}) == 0
    assert len(fake.requests) == 2 * 3 * 2
    r0 = fake.requests[0]
    assert set(r0) <= {"model", "messages", "temperature", "max_tokens", "response_format", "extra_body"}
    assert r0["temperature"] == 0.0 and r0["max_tokens"] == 2000 and r0["response_format"] == {"type": "json_object"}
    recs = jp.read_jsonl(root / "run_2" / "A.jsonl")
    assert len(recs) == 6 and all(r["consistency_run"] == 2 and r["messages_sha256"] and r["label"] for r in recs)
    # resume: nothing left to call
    assert jc.main(argv, clients_factory=lambda judges: {j.judge_id: fake for j in judges}) == 0
    assert len(fake.requests) == 12


def test_parity_abort_on_hash_difference():
    spec = jp.judge_version_spec("judge-v2.3")
    _, tasks, _, official = jc.build_cell("A", spec, jc.PANELS["panel-v2"], 1)
    it, j, m = tasks[0]
    bad = [dict(m[0], content=m[0]["content"] + " ")] + list(m[1:])
    with pytest.raises(jc.ParityError):
        jc.check_parity("A", [(it, j, bad)], official, spec)


def test_refuses_out_root_outside_judge_consistency(tmp_path):
    assert jc.main(["--run", "2", "--max-cost-usd", "1", "--out-root", str(tmp_path / "x"), "--dry-run"]) == 2
