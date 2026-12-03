import json, types
from pathlib import Path
import numpy as np, pytest
from llm_validation.common import cache as ch, judge_adapter as ja, label_mapper as lm, metrics as mt, panel_aggregation as pa
from llm_validation.controlled_injection import evaluate as ev

DS = Path(__file__).resolve().parents[1] / "datasets" / "controlled_injection"
REC = dict(sample_id="s1", question_id="1", title="t", body="b", tags="<python>", reference="r", candidate="c")


def test_label_mapping_and_unmapped_rejected():
    assert lm.to_code("HALUSINASI_PENUH") == 2 and lm.is_hallucinated(1) and not lm.is_hallucinated(0) and lm.is_abstain(-1)
    with pytest.raises(ValueError):
        lm.to_code("UNKNOWN")


def test_exclusion_disjoint_and_counts():
    ex = [json.loads(l) for l in open(DS / "excluded_questions.jsonl")]
    ids = {r["question_id"] for r in ex}
    assert len(ex) == 968 and len(ids) == 968
    order = {json.loads(l)["question_id"] for l in open(DS / "candidate_order.jsonl")}
    assert len(order) == 3000 and not (order & ids)


def test_judge_input_contract_rejects_labels():
    ja.check_input(REC)
    for extra in ("label", "ground_truth", "variant_id", "injection_category", "verification_evidence", "v2_subtype"):
        with pytest.raises(ValueError):
            ja.check_input({**REC, extra: "x"})


def test_prompt_has_no_label_leak():
    m, p = ja.build(REC)
    assert not p["has_context"] and "FAKTUAL" in m[0]["content"]          # labels only in the rubric, not in the user turn
    assert "HALUSINASI" not in m[1]["content"]


def test_cache_key_isolates_runs_judges_inputs():
    k = lambda **kw: ch.cache_key(*(dict(s="s", m="m", r=1, v="v", h="h", c={}) | kw).values())
    assert k() == k() and len({k(), k(r=2), k(m="x"), k(h="y"), k(s="z"), k(v="w"), k(c={"t": 1})}) == 7
    assert ch.run_file(Path("/x"), 1, "llama") != ch.run_file(Path("/x"), 2, "llama")


def test_panel_aggregation_official_rule_and_failures():
    lab = lambda a, b, c: pa.panel_label({"llama": a, "deepseek": b, "qwen3-235b": c})
    assert lab("HALUSINASI_PENUH", "FAKTUAL", "FAKTUAL")["panel_label"] == "FAKTUAL"        # 2-of-3 median
    assert lab("HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "FAKTUAL")["panel_label"] == "HALUSINASI_SEBAGIAN"
    assert lab("ABSTAIN", "ABSTAIN", "FAKTUAL")["panel_label"] == "ABSTAIN"
    assert lab(None, None, "FAKTUAL")["panel_label"] == "UNRESOLVED"                          # failure never becomes a label


def test_metrics_sanity():
    M = np.array([[0, 1, 2, 0, 1, 2] * 5] * 3)
    assert mt.ordinal_alpha(M) == pytest.approx(1.0) and mt.gwet_ac2(M) == pytest.approx(1.0)
    X = np.array([[0, 1, -1, 2], [0, 1, 1, 2], [1, 1, 1, 2]])
    assert mt.pairwise(X[0], X[1])["n"] == 3 and mt.full_agreement(X)["n"] == 3
    assert mt.rate(np.array([0, 1, -1, 2]))["denominator"] == 3


def test_planned_calls_from_config():
    c = ev.cfg()
    assert ev.planned_calls(c, "pilot")["calls"] == 120 and ev.planned_calls(c, "evaluate")["calls"] == 600
    assert ev.planned_calls(c, "all")["calls"] == 720


def test_execute_refused_without_approval(monkeypatch, tmp_path):
    c = ev.cfg(); monkeypatch.setattr(ev, "approved", lambda *a: False)
    with pytest.raises(PermissionError):
        ev.execute(c, "pilot", 5.0, root=tmp_path)


class _Resp:
    def __init__(self):
        self.model = None; self.id = "r"
        msg = types.SimpleNamespace(model_dump=lambda: {"content": json.dumps({"answer_attempted": True, "completeness": "FULL", "approach_match": "SAME", "claims": [{"claim": "c", "verdict": "SUPPORTED", "severity": None, "reference_conflict": False, "supported_by_context": "N/A", "cited_items": [], "cited_item_supports": None, "evidence": "[R] \"r\""}], "reasoning": "x", "label": "FAKTUAL"})})
        self.choices = [types.SimpleNamespace(message=msg, finish_reason="stop")]
        self.usage = types.SimpleNamespace(model_dump=lambda: {"prompt_tokens": 100, "completion_tokens": 50})


def test_execute_resume_and_run_isolation_with_fake_client(monkeypatch, tmp_path):
    c = ev.cfg(); calls = []
    monkeypatch.setattr(ev, "approved", lambda *a: True)
    monkeypatch.setattr(ev, "stage_samples", lambda c, s: [dict(REC, sample_id=f"s{i}", question_id=str(i)) for i in range(2)])
    def mk(judges):
        def create(**req):
            calls.append((req["model"],)); r = _Resp(); r.model = req["model"]; return r
        cl = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
        return {j.judge_id: cl for j in judges}
    out = ev.execute(c, "pilot", 100.0, make_clients=mk, root=tmp_path)
    assert out["executed"] == 2 * 3 * 2 == len(calls)                       # 2 samples x 3 judges x 2 runs, each its own request
    assert len(list((tmp_path / "run_01").glob("*.jsonl"))) == 3 and len(list((tmp_path / "run_02").glob("*.jsonl"))) == 3
    out2 = ev.execute(c, "pilot", 100.0, make_clients=mk, root=tmp_path)    # resume: nothing pending
    assert out2["executed"] == 0 and out2["cached"] == 12 and len(calls) == 12
    recs = [json.loads(l) for l in open(tmp_path / "run_01" / "llama.jsonl")]
    assert all(r["validation_run"] == 1 and r["label"] == "FAKTUAL" and "raw_response" in r for r in recs)


def _mk(tmp, n=1, bad=None):
    from llm_validation.controlled_injection import dataset_integrity as di
    w = lambda f, rows: (tmp / f).write_text("".join(json.dumps(r) + "\n" for r in rows))
    w("excluded_questions.jsonl", [{"question_id": 999}])
    base, inp, gt, ev, led = [], [], [], [], []
    for k in range(n):
        q = str(100 + k); base.append({"question_id": q}); led.append({"rank": k, "question_id": q, "status": "accepted"})
        ev.append({"question_id": q, "sample_id": f"{q}:reference", **{x: "x" for x in di.EVID if x not in ("question_id", "sample_id")}, "result": "verified"})
        for v, lab in di.LABELS.items():
            sid = f"{q}-{v}"
            inp.append(dict(sample_id=sid, question_id=q, title="t", body="b", tags="x", reference="r", candidate=f"cand {sid}"))
            gt.append({"sample_id": sid, "question_id": q, "variant": v, "label": lab, **({"v2_subtype": "paraphrase"} if v == "V2" else {})})
            ev.append({"question_id": q, "sample_id": sid, **{x: "x" for x in di.EVID if x not in ("question_id", "sample_id")}, "result": "verified"})
    if bad == "overlap": base[0]["question_id"] = "999"
    if bad == "dupcand": inp[1]["candidate"] = inp[0]["candidate"]
    if bad == "label": gt[3]["label"] = "partial_hallucination"
    if bad == "judge": ev[1]["method"] = "llm_judge"
    for f, r in (("base_questions.jsonl", base), ("judge_inputs.jsonl", inp), ("ground_truth.jsonl", gt), ("verification_evidence.jsonl", ev), ("candidate_ledger.jsonl", led)): w(f, r)


def test_integrity_batch_pass_and_failures(tmp_path):
    from llm_validation.controlled_injection import dataset_integrity as di
    _mk(tmp_path, 3); assert di.check(tmp_path, final=False) == []
    assert any("need 30" in e for e in di.check(tmp_path, final=True))                 # final requires exactly 30/120
    for bad in ("overlap", "dupcand", "label", "judge"):
        d = tmp_path / bad; d.mkdir(); _mk(d, 3, bad); assert di.check(d, final=False), bad


def test_ledger_is_sequential(monkeypatch, tmp_path):
    from llm_validation.controlled_injection import dataset_builder as db
    (tmp_path / "candidate_order.jsonl").write_text("".join(json.dumps({"rank": i, "question_id": 10 + i}) + "\n" for i in range(3)))
    monkeypatch.setattr(db, "DS", tmp_path)
    with pytest.raises(ValueError): db.decide(11, "accepted", method="doc")           # cannot skip rank 0
    db.decide(10, "rejected", reason="unverifiable"); db.decide(11, "accepted", method="doc")
    with pytest.raises(ValueError): db.decide(12, "rejected", reason="not a reason")
