"""Demo (thesis defence) API: the five thesis conditions, single-question runs, record detail, evaluation.

GET  /api/demo/conditions                         presets + official summary (HR, FR, citation, latency)
GET  /api/demo/questions?q=                        the 384 test questions (id, title, tags) for the picker
POST /api/demo/run            {condition, question_id | custom{title, body, tags}}  -> {job_id, question_id}  (paid)
GET  /api/demo/jobs/{job_id}                       status of a run / evaluation job
GET  /api/demo/history                             every demo run, newest first
GET  /api/demo/records?condition=&source=official|demo
GET  /api/demo/record?condition=&question_id=&source=&demo_run_id=
GET  /api/demo/question-records?question_id=       every record of a question (official + demo runs)
GET  /api/demo/compare?question_id=&refs=          selected records side by side, first = baseline
GET  /api/demo/judges                              panel-v2 judges for the checklist
POST /api/demo/evaluate/plan  {condition, question_id, demo_run_id, judges, metrics}   (no call)
POST /api/demo/evaluate       same body, plus confirm_usd (must be >= plan total)     -> {job_id}  (paid)
"""

from __future__ import annotations

import threading
from functools import lru_cache

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.demo import consistency, evaluation, records, runner
from app.demo.presets import PRESETS_BY_KEY
from app.services import run_registry

router = APIRouter(prefix="/api/demo", tags=["demo"])


def _check_condition(key: str) -> None:
    if key not in PRESETS_BY_KEY:
        raise HTTPException(404, f"kondisi {key!r} tidak dikenal; pilih dari {list(PRESETS_BY_KEY)}")


@router.get("/conditions")
def conditions():
    out = []
    for c in records.conditions():
        try:
            s = records.summary(c["key"])
        except Exception as e:  # noqa: BLE001
            s = {"error": str(e)}
        out.append({**c, "summary": s})
    return out


@lru_cache(maxsize=1)
def _questions() -> list[dict]:
    rows = records.read_jsonl(records.official_path(PRESETS_BY_KEY["A"]))
    order = {q: i for i, q in enumerate(runner.test_question_ids())}
    qs = [{"question_id": int(r["question_id"]), "title": r.get("title"), "tags": r.get("tags")} for r in rows]
    return sorted(qs, key=lambda q: order.get(q["question_id"], 10**9))


@router.get("/questions")
def questions(q: str | None = Query(None, description="filter judul / tag / id")):
    qs = _questions()
    if q:
        ql = q.lower()
        qs = [x for x in qs if ql in (x["title"] or "").lower() or ql in (x["tags"] or "").lower()
              or ql in str(x["question_id"])]
    return qs


class CustomQuestion(BaseModel):
    title: str = Field(min_length=10, max_length=300)
    body: str = Field("", max_length=8000)
    tags: str = Field("", max_length=200)


class RunBody(BaseModel):
    condition: str
    question_id: int | None = None          # one of the 384 test questions ...
    custom: CustomQuestion | None = None    # ... or a question written by the user


@router.post("/run")
def run(body: RunBody):
    _check_condition(body.condition)
    if (body.question_id is None) == (body.custom is None):
        raise HTTPException(400, "isi salah satu: question_id (soal uji) atau custom (pertanyaan sendiri)")
    try:
        job_id = runner.start(body.condition, body.question_id, body.custom.model_dump() if body.custom else None)
    except runner.DemoError as e:
        raise HTTPException(400, str(e)) from e
    threading.Thread(target=runner.execute, args=(job_id, body.condition), daemon=True).start()
    return {"job_id": job_id, "question_id": run_registry.get_run(job_id)["params"]["question_id"]}


@router.get("/jobs/{job_id}")
def job(job_id: str):
    j = run_registry.get_run(job_id)
    if not j or not (j.get("params") or {}).get("demo"):
        raise HTTPException(404, "job tidak ditemukan")
    demo_run_id = None
    if j.get("output_path"):
        demo_run_id = job_id
    return {k: j.get(k) for k in ("run_id", "condition", "status", "params", "created_at", "started_at",
                                  "finished_at", "progress", "summary", "error")} | {"demo_run_id": demo_run_id}


@router.get("/records")
def list_records(condition: str, source: str = Query("official", pattern="^(official|demo)$")):
    _check_condition(condition)
    return records.list_records(condition, source)


@router.get("/consistency")
def consistency_summary():
    """Hallucination panel repeated 3x on the frozen answers (penilaian ke-1/2/3), from analysis_3runs."""
    return consistency.summary()


@router.get("/consistency/item")
def consistency_item(condition: str, question_id: int):
    _check_condition(condition)
    out = consistency.item_labels(condition, question_id)
    if out is None:
        raise HTTPException(404, "tidak ada data konsistensi")
    return out


@router.get("/history")
def history():
    """Every demo run (all conditions), newest first."""
    rows = [row for key in PRESETS_BY_KEY for row in records.list_records(key, "demo")]
    return sorted(rows, key=lambda r: r.get("finished_at") or "", reverse=True)


@router.get("/record")
def record(condition: str, question_id: int, source: str = Query("official", pattern="^(official|demo)$"),
           demo_run_id: str | None = None):
    _check_condition(condition)
    try:
        return records.get_record(condition, question_id, source, demo_run_id)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@router.get("/question-records")
def question_records(question_id: int):
    """Every record of one question (official per condition + demo runs) for the compare picker."""
    return records.records_for_question(question_id)


@router.get("/compare")
def compare(question_id: int, refs: str | None = Query(None, description="kondisi|official|  atau  kondisi|demo|run_id, "
                                                                     "dipisah koma; yang pertama = baseline")):
    try:
        return records.compare_records(question_id, [r for r in (refs or "").split(",") if r])
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@router.get("/judges")
def judges():
    return evaluation.available_judges()


class EvalBody(BaseModel):
    condition: str
    question_id: int
    demo_run_id: str | None = None
    judges: list[str] = Field(min_length=1, max_length=3)
    metrics: list[str] = Field(default_factory=lambda: ["halluc"])
    confirm_usd: float | None = None


@router.post("/evaluate/plan")
def evaluate_plan(body: EvalBody):
    _check_condition(body.condition)
    try:
        return evaluation.plan(body.condition, body.question_id, body.demo_run_id, body.judges, body.metrics)
    except (KeyError, ValueError) as e:
        raise HTTPException(400, str(e)) from e


@router.post("/evaluate")
def evaluate(body: EvalBody):
    """Paid. The client must echo the plan's total as confirm_usd (the user saw and accepted it)."""
    _check_condition(body.condition)
    try:
        p = evaluation.plan(body.condition, body.question_id, body.demo_run_id, body.judges, body.metrics)
    except (KeyError, ValueError) as e:
        raise HTTPException(400, str(e)) from e
    if p["total_calls"] and (body.confirm_usd is None or body.confirm_usd + 1e-9 < p["total_usd"]):
        raise HTTPException(409, {"message": "konfirmasi biaya diperlukan", "plan": p})
    job_id = evaluation.start(body.condition, body.question_id, p["demo_run_id"], body.judges, body.metrics)
    threading.Thread(target=evaluation.execute,
                     args=(job_id, body.condition, body.question_id, p["demo_run_id"], body.judges, body.metrics),
                     daemon=True).start()
    return {"job_id": job_id, "plan": p}
