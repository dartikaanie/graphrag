"""Evaluate ONE demo record with the selected panel-v2 judges (1, 2 or 3), reusing the thesis judge code unchanged:

  hallucination      llm/evaluation/judge_panel.py   judge-v2.3 (prompt, blinding, parser, JSON mode, temperature 0)
  answer relevance   llm/evaluation/secondary_panel.py  ansrel-v1
  context relevance  llm/evaluation/secondary_panel.py  ctxrel-v2 (a (question, answer, text) triple already judged
                                                       in an official file is reused, never paid twice)

Only (key, judge) pairs without a stored usable result are called. Output: results/demo/judge/{halluc,ansrel,ctxrel}.jsonl
(failures in *_failures.jsonl). Official files are never written.
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.demo import records as rec_mod
from app.demo.presets import get_preset
from app.services import run_registry

REPO_ROOT = rec_mod.REPO_ROOT
EVAL_DIR = REPO_ROOT / "llm" / "evaluation"
METRICS = ("halluc", "ansrel", "ctxrel")
JUDGE_VERSION = "judge-v2.3"


def _eval_path() -> None:
    for p in (str(EVAL_DIR), str(REPO_ROOT)):
        if p not in sys.path:
            sys.path.insert(0, p)


def _cfg():
    _eval_path()
    import judge_panel_config as cfg
    return cfg


def available_judges() -> list[dict]:
    cfg = _cfg()
    return [{"judge_id": j.judge_id, "model": j.model, "family": j.family,
             "price_per_m_input": j.price_per_m_input, "price_per_m_output": j.price_per_m_output}
            for j in cfg.PANEL_V2_JUDGES]


def _metrics_for(raw: dict, requested: list[str]) -> list[str]:
    """Hallucination is always evaluated for a test question; a user-written question has no ground truth, and the
    hallucination judge (judge-v2.3) is reference-based, so only answer / context relevance apply there."""
    if raw.get("custom_question"):
        out = [m for m in METRICS if m in set(requested) and m != "halluc"]
        if not out:
            raise ValueError("pertanyaan buatan pengguna tidak punya ground truth: pilih answer relevance "
                             "dan/atau context relevance (judge halusinasi butuh accepted answer)")
        return out
    return [m for m in METRICS if m in set(requested) | {"halluc"}]


def _judges(selected: list[str]):
    cfg = _cfg()
    by = {j.judge_id: j for j in cfg.PANEL_V2_JUDGES}
    bad = [s for s in selected if s not in by]
    if bad or not selected:
        raise ValueError(f"pilih 1-3 judge dari {list(by)}; tidak dikenal: {bad}")
    return [by[s] for s in by if s in selected]  # panel order


# ---------------------------------------------------------------- aggregation

def panel_aggregate(labels: dict[str, str]) -> dict:
    _eval_path()
    from judge_panel_aggregate import aggregate_labels
    return aggregate_labels(dict(labels), _cfg().PANEL_V2_ID)


class secondary_aggregate:  # namespace
    @staticmethod
    def aggregate(labels: dict[str, str], metric: str) -> dict:
        _eval_path()
        import secondary_panel as sp
        return sp.aggregate_key(dict(labels), metric)

    @staticmethod
    def score(metric: str, label: str | None) -> float | None:
        _eval_path()
        import secondary_panel as sp
        return sp.METRICS[metric]["score"].get(label) if label else None


# ---------------------------------------------------------------- items

def _question_text(qid: int) -> str:
    _eval_path()
    from _judge_common import html_to_text
    html = rec_mod.question_body_html(qid)
    if html is None:
        raise RuntimeError(f"question body {qid} not found in QUESTIONS_PARQUET")
    return html_to_text(html)


def _halluc_item(preset, raw: dict, path: Path, demo_run_id: str) -> dict:
    _eval_path()
    from llm_judge_hallucination_v2_1 import format_tags
    run_id = f"demo-{demo_run_id}"
    qid = int(raw["question_id"])
    return {"run_id": run_id, "condition": preset.engine_condition, "run_label": preset.key,
            "source_file": str(path), "item_id": f"{run_id}:{qid}", "question_id": qid,
            "title": raw.get("title", ""), "tags": format_tags(raw.get("tags")),
            "ground_truth_answer_html": raw.get("ground_truth_answer", "") or "",
            "candidate": raw.get("llm_answer", "") or "", "retrieved_context": raw.get("retrieved_context") or [],
            "config_hash": raw.get("config_hash")}


def _halluc_tasks(item: dict, judges, done_ids: set[str]):
    _eval_path()
    import judge_panel as jp
    spec = jp.judge_version_spec(JUDGE_VERSION)
    done = {(item["item_id"], j.model, spec.prompt_version) for j in judges if j.judge_id in done_ids}
    tasks, prepared, _ = jp.plan_tasks([item], {item["question_id"]: _question_text(item["question_id"])}, done,
                                       spec, judges)
    return tasks, prepared, spec


def _ansrel_item(raw: dict, path: Path) -> dict:
    _eval_path()
    import llm_judge_answer_relevance as ar
    from _judge_common import html_to_text
    from judge_blinding import blind_candidate_v3
    qid = int(raw["question_id"])
    html = rec_mod.question_body_html(qid)
    body = html_to_text(html, 3000) if html else ""
    return {"source_file": str(path), "question_id": qid,
            "messages": ar.build_answer_relevance_prompt(raw.get("title", ""), body,
                                                         blind_candidate_v3(raw.get("llm_answer", "")))}


def _ctxrel_items(raw: dict) -> list[dict]:
    _eval_path()
    import llm_judge_context_relevance_v1 as cx
    from llm_judge_hallucination_v2_1 import format_tags
    import secondary_panel as sp
    qid = int(raw["question_id"])
    body = _question_text(qid)
    build = cx.get_prompt_builder(sp.METRICS["ctxrel"]["prompt"])
    seen, items = set(), []
    for it in raw.get("retrieved_context") or []:
        chunk = it.get("chunk_text", "") or ""
        key = (qid, it.get("answer_id"), rec_mod.text_hash(chunk))
        if key in seen:
            continue
        seen.add(key)
        items.append({"question_id": qid, "answer_id": it.get("answer_id"), "text_hash": key[2],
                      "messages": build(raw.get("title", ""), body, format_tags(raw.get("tags")), chunk)})
    return items


# ---------------------------------------------------------------- plan / estimate

def plan(condition_key: str, question_id: int, demo_run_id: str | None, judges_sel: list[str],
         metrics: list[str]) -> dict:
    """What would be called (pairs without a stored result) and its projected cost. Calls nothing."""
    preset = get_preset(condition_key)
    judges = _judges(judges_sel)
    raw, path = rec_mod.get_raw_record(condition_key, question_id, "demo", demo_run_id)
    metrics = _metrics_for(raw, metrics)
    demo_run_id = demo_run_id or path.stem.rsplit("_", 1)[-1]
    stored = rec_mod.stored_evaluation(condition_key, question_id, "demo", demo_run_id, raw=raw)
    _eval_path()
    import judge_panel as jp
    import secondary_panel as sp

    out: dict[str, Any] = {"condition": preset.key, "question_id": int(question_id), "demo_run_id": demo_run_id,
                           "judges": [j.judge_id for j in judges], "metrics": {}, "total_usd": 0.0}
    if "halluc" in metrics:
        item = _halluc_item(preset, raw, path, demo_run_id)
        tasks, _, _ = _halluc_tasks(item, judges, set(stored["halluc"]["judges"]))
        basis = rec_mod.read_jsonl(rec_mod.OFFICIAL_JUDGE[preset.key]["halluc"])
        proj = jp.project_cost(tasks, [], judges=judges, basis_records=basis) if tasks else {"total_usd": 0.0}
        out["metrics"]["halluc"] = {"calls": len(tasks), "cached": len(judges) - len(tasks),
                                    "usd": proj["total_usd"]}
    for m in ("ansrel", "ctxrel"):
        if m not in metrics:
            continue
        if m == "ctxrel" and preset.engine_condition == "A":
            out["metrics"][m] = {"calls": 0, "cached": 0, "usd": 0.0, "note": "kondisi A tanpa konteks"}
            continue
        tin, tout = sp.METRICS[m]["est_tokens"]
        if m == "ansrel":
            pending = [j for j in judges if j.judge_id not in stored["ansrel"]["judges"]]
            n_items = 1
            calls = len(pending)
            usd = sum((tin * j.price_per_m_input + tout * j.price_per_m_output) / 1e6 for j in pending)
        else:
            calls, usd, n_items = 0, 0.0, len(stored["ctxrel"]["items"])
            for it in stored["ctxrel"]["items"]:
                for j in judges:
                    if j.judge_id not in it["judges"]:
                        calls += 1
                        usd += (tin * j.price_per_m_input + tout * j.price_per_m_output) / 1e6
        out["metrics"][m] = {"calls": calls, "cached": n_items * len(judges) - calls, "usd": round(usd, 5)}
    out["total_usd"] = round(sum(v["usd"] for v in out["metrics"].values()), 5)
    out["total_calls"] = sum(v["calls"] for v in out["metrics"].values())
    out["note"] = ("estimasi (token hasil panggilan serupa / ukuran pesan); dengan retry terburuk bisa lebih tinggi. "
                   "Pasangan (item, judge) yang sudah punya hasil tidak dipanggil ulang.")
    return out


# ---------------------------------------------------------------- run

def start(condition_key: str, question_id: int, demo_run_id: str | None, judges_sel: list[str],
          metrics: list[str]) -> str:
    _judges(judges_sel)
    raw, _ = rec_mod.get_raw_record(condition_key, question_id, "demo", demo_run_id)
    _metrics_for(raw, metrics)
    return run_registry.create_run("EVAL", "single", {"demo": True, "condition_key": condition_key,
                                                      "question_id": int(question_id), "demo_run_id": demo_run_id,
                                                      "judges": judges_sel, "metrics": metrics, "mode": "single"})


def execute(job_id: str, condition_key: str, question_id: int, demo_run_id: str | None, judges_sel: list[str],
            metrics: list[str]) -> None:
    from app.services import settings_service

    started = datetime.now(timezone.utc)
    run_registry.update_run(job_id, status="running", started_at=started.isoformat())
    try:
        settings_service.apply_to_environment()
        stats = _evaluate(condition_key, int(question_id), demo_run_id, judges_sel, metrics)
        run_registry.update_run(job_id, status="completed", finished_at=datetime.now(timezone.utc).isoformat(),
                                summary=stats)
    except Exception as e:  # noqa: BLE001 -- surfaced to the UI
        run_registry.update_run(job_id, status="failed", finished_at=datetime.now(timezone.utc).isoformat(),
                                error=f"{type(e).__name__}: {e}")


def _evaluate(condition_key: str, question_id: int, demo_run_id: str | None, judges_sel: list[str],
              metrics: list[str]) -> dict:
    preset = get_preset(condition_key)
    judges = _judges(judges_sel)
    raw, path = rec_mod.get_raw_record(condition_key, question_id, "demo", demo_run_id)
    metrics = _metrics_for(raw, metrics)
    demo_run_id = demo_run_id or path.stem.rsplit("_", 1)[-1]
    stored = rec_mod.stored_evaluation(condition_key, question_id, "demo", demo_run_id, raw=raw)
    _eval_path()
    import judge_panel as jp
    import secondary_panel as sp

    files = rec_mod.DEMO_JUDGE_FILES
    files["halluc"].parent.mkdir(parents=True, exist_ok=True)
    clients = jp.make_clients(judges)
    stats: dict[str, Any] = {}

    if "halluc" in metrics:
        item = _halluc_item(preset, raw, path, demo_run_id)
        tasks, prepared, spec = _halluc_tasks(item, judges, set(stored["halluc"]["judges"]))
        new = jp.run_tasks(tasks, prepared, clients, files["halluc"], concurrency=3, spec=spec,
                           panel_id=_cfg().PANEL_V2_ID, record_extra={"demo": True}) if tasks else []
        stats["halluc"] = {"calls": len(new), "usd": round(sum(r.get("estimated_cost_usd") or 0 for r in new), 6)}
    if "ansrel" in metrics:
        pending = [j for j in judges if j.judge_id not in stored["ansrel"]["judges"]]
        s = sp.run_stage("ansrel", [_ansrel_item(raw, path)], clients, files["ansrel"], None, concurrency=3,
                         judges=pending) if pending else {"calls": 0}
        stats["ansrel"] = s
    if "ctxrel" in metrics and preset.engine_condition != "A":
        items = _ctxrel_items(raw)
        have = {(i["answer_id"], i["text_hash"]): set(i["judges"]) for i in stored["ctxrel"]["items"]}
        total = {"calls": 0, "usable": 0, "failed": 0}
        for j in judges:
            todo = [it for it in items if j.judge_id not in have.get((it["answer_id"], it["text_hash"]), set())]
            if todo:
                s = sp.run_stage("ctxrel", todo, clients, files["ctxrel"], None, concurrency=5, judges=[j])
                for k in total:
                    total[k] += s.get(k, 0)
        stats["ctxrel"] = total
    return stats
