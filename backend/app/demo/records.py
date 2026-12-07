"""Read side of the demo: official / demo generation records, normalised for the record-detail page, and every
stored judge result for a record (hallucination panel, answer relevance, context relevance).

Read-only on official files. Demo judge output lives in results/demo/judge/ (written by app.demo.evaluation).
"""

from __future__ import annotations

import hashlib
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.demo.presets import PRESETS, ConditionPreset, get_preset

REPO_ROOT = Path(__file__).resolve().parents[3]
DEMO_DIR = REPO_ROOT / "results" / "demo"
DEMO_JUDGE_DIR = DEMO_DIR / "judge"
J = REPO_ROOT / "06_hasil" / "2_judge"

# official judge files per condition (panel-v2; hallucination judge-v2.3, ansrel-v1, ctxrel-v2)
OFFICIAL_JUDGE = {
    "A": {"halluc": J / "panel_official" / "panel_official_R1_judge-v2.3.jsonl",
          "ansrel": J / "panel_sekunder_official" / "ansrel_panel_official.jsonl"},
    "B-vec": {"halluc": J / "panel_official" / "panel_official_R3_judge-v2.3.jsonl",
              "ansrel": J / "panel_sekunder_official" / "ansrel_panel_official.jsonl"},
    "B-Acc": {"halluc": J / "panel_main_cells" / "panel_main_bacc.jsonl",
              "ansrel": J / "panel_main_cells" / "ansrel_panel_main_bacc.jsonl"},
    "C-Acc": {"halluc": J / "panel_c_acc" / "panel_ablation_cv2_binarytrust.jsonl",
              "ansrel": J / "panel_main_cells" / "ansrel_panel_main_cacc.jsonl"},
    "C-Acc+Vote": {"halluc": J / "panel_main_cells" / "panel_main_cacc_vote.jsonl",
                   "ansrel": J / "panel_main_cells" / "ansrel_panel_main_cacc_vote.jsonl"},
}
# context relevance is keyed by (question, answer, text): one pool over every official ctxrel file
CTXREL_FILES = [J / "panel_sekunder_official" / "ctxrel_panel_official.jsonl",
                J / "panel_main_cells" / "ctxrel_panel_main_bacc.jsonl",
                J / "panel_main_cells" / "ctxrel_panel_main_cacc.jsonl",
                J / "panel_main_cells" / "ctxrel_panel_main_cacc_vote.jsonl"]

DEMO_JUDGE_FILES = {m: DEMO_JUDGE_DIR / f"{m}.jsonl" for m in ("halluc", "ansrel", "ctxrel")}

JUDGE_IDS = ("llama", "deepseek", "qwen3-235b")


# ---------------------------------------------------------------- file cache

def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


@lru_cache(maxsize=64)
def _cached(path_str: str, mtime: float, size: int) -> list[dict]:
    return _read_jsonl(Path(path_str))


def read_jsonl(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    st = path.stat()
    return _cached(str(path), st.st_mtime, st.st_size)


def text_hash(chunk_text: str) -> str:  # == llm_judge_context_relevance_v1._text_hash
    return hashlib.sha256((chunk_text or "").encode("utf-8")).hexdigest()


def _usable(r: dict) -> bool:
    return str(r.get("parse_ok")) in ("True", "true", "1") or r.get("parse_ok") is True


# ---------------------------------------------------------------- generation records

def official_path(preset: ConditionPreset) -> Path:
    return REPO_ROOT / preset.official_file


def demo_files(preset: ConditionPreset) -> list[Path]:
    d = DEMO_DIR / preset.key.replace("+", "_")
    return sorted(d.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if d.exists() else []


def _file_for(condition_key: str, source: str, demo_run_id: str | None) -> Path:
    preset = get_preset(condition_key)
    if source == "official":
        return official_path(preset)
    for p in demo_files(preset):
        if demo_run_id is None or p.stem.endswith(f"_{demo_run_id}"):
            return p
    raise KeyError(f"no demo record for {condition_key} run {demo_run_id}")


def get_raw_record(condition_key: str, question_id: int, source: str = "official",
                   demo_run_id: str | None = None) -> tuple[dict, Path]:
    path = _file_for(condition_key, source, demo_run_id)
    for r in read_jsonl(path):
        if int(r.get("question_id", -1)) == int(question_id):
            return r, path
    raise KeyError(f"question {question_id} not in {path.name}")


def list_records(condition_key: str, source: str = "official") -> list[dict]:
    """Rows for the record table, with the stored hallucination-panel label when there is one."""
    preset = get_preset(condition_key)
    rows = []
    if source == "official":
        path = official_path(preset)
        panel = {int(p["question_id"]): p for p in read_jsonl(_panel_path(OFFICIAL_JUDGE[preset.key]["halluc"]))}
        for r in read_jsonl(path):
            rows.append(_row(r, preset, "official", None, panel.get(int(r["question_id"]))))
    else:
        for path in demo_files(preset):
            run_id = path.stem.rsplit("_", 1)[-1]
            for r in read_jsonl(path):
                ev = stored_evaluation(preset.key, int(r["question_id"]), "demo", run_id)
                rows.append(_row(r, preset, "demo", run_id, ev["halluc"]["panel"] if ev["halluc"]["judges"] else None))
    return rows


def _row(r: dict, preset: ConditionPreset, source: str, demo_run_id: str | None, panel: dict | None) -> dict:
    return {
        "condition": preset.key, "source": source, "demo_run_id": demo_run_id,
        "question_id": int(r["question_id"]), "title": r.get("title"), "tags": r.get("tags"),
        "has_valid_citation": r.get("has_valid_citation"), "n_context_items": len(r.get("retrieved_context") or []),
        "custom_question": bool(r.get("custom_question")),
        "stages": sorted({_stage_of(it) for it in r.get("retrieved_context") or []}),
        "total_latency_sec": r.get("total_latency_sec"), "retrieval_latency_sec": r.get("retrieval_latency_sec"),
        "finished_at": r.get("answer_finished_at_utc"),
        "panel_label": panel.get("panel_label") if panel else None,
        "evaluated": panel is not None,
    }


@lru_cache(maxsize=512)
def question_body_html(question_id: int) -> str | None:
    try:
        from llm.evaluation._judge_common import load_question_bodies
    except ImportError:
        import sys
        sys.path.insert(0, str(REPO_ROOT / "llm" / "evaluation"))
        from _judge_common import load_question_bodies
    qp = os.getenv("QUESTIONS_PARQUET")
    if not qp:
        return None
    try:
        return load_question_bodies(qp, [int(question_id)]).get(int(question_id))
    except Exception:  # noqa: BLE001 -- the page still renders without the body
        return None


def _stage_of(item: dict) -> str:
    st = item.get("source_stage")
    if st == "vector_only":
        return "vector"
    if st == "semantic_expansion":
        return "expansion"
    if st == "graph_traversal":
        return "hop2" if item.get("hop") == 2 else "hop1"
    return st or "other"


STAGE_LABELS = {"vector": "Retrieval vektor (FAISS)", "hop1": "Traversal graf 1-hop", "hop2": "Traversal graf 2-hop",
                "expansion": "Semantic expansion", "other": "Lainnya"}


def normalise(r: dict, preset: ConditionPreset, source: str, path: Path, demo_run_id: str | None) -> dict:
    cited = {str(x) for x in (r.get("valid_cited_source_ids") or [])}
    ctx = []
    for it in r.get("retrieved_context") or []:
        ctx.append({
            "rank": it.get("rank"), "stage": _stage_of(it), "hop": it.get("hop"), "rel_type": it.get("rel_type"),
            "question_id": it.get("question_id"), "answer_id": it.get("answer_id"),
            "question_title": it.get("question_title"), "anchor_id": it.get("anchor_id"),
            "via_question_id": it.get("via_question_id"), "path": it.get("path") or [],
            "chunk_text": it.get("chunk_text"), "is_accepted": it.get("is_accepted"),
            "sim": it.get("sim", it.get("score")), "sim_norm": it.get("sim_norm"), "trust": it.get("trust"),
            "trust_weight": it.get("trust_weight"), "final_score": it.get("final_score"), "alpha": it.get("alpha"),
            "pool_rank": it.get("pool_rank"), "seed_similarity": it.get("seed_similarity"),
            "cited": str(it.get("question_id")) in cited or str(it.get("answer_id")) in cited,
            "text_hash": text_hash(it.get("chunk_text") or ""),
        })
    groups = []
    for st in ("vector", "hop1", "hop2", "expansion", "other"):
        items = [c for c in ctx if c["stage"] == st]
        if items:
            groups.append({"stage": st, "label": STAGE_LABELS[st], "items": items})
    cfg = r.get("config") or {}
    alpha = cfg.get("alpha") if preset.engine_condition == "C" else (0.25 if cfg.get("rerank") else None)
    return {
        "condition": preset.key, "condition_label": preset.label, "description": preset.description,
        "source": source, "demo_run_id": demo_run_id, "file": str(path.relative_to(REPO_ROOT)),
        "run_id": r.get("run_id"), "config_hash": r.get("config_hash"), "config": cfg,
        "custom_question": bool(r.get("custom_question")),
        "question": {"id": int(r["question_id"]), "title": r.get("title"), "tags": r.get("tags"),
                     "body_html": (r.get("question_body_html") if r.get("custom_question")
                                   else question_body_html(int(r["question_id"]))),
                     "n_tokens": r.get("n_tokens"),
                     "ground_truth_html": None if r.get("custom_question") else r.get("ground_truth_answer"),
                     "accepted_answer_id": r.get("accepted_answer_id")},
        "anchors": r.get("anchor_question_ids") or [],
        "context_groups": groups,
        "score_formula": ("final = (1 − α) · sim_norm + α · trust" if alpha is not None else None),
        "alpha": alpha,
        "not_selected": r.get("not_selected"),
        "below_cutoff": [{"answer_id": b[0], "rank": b[1], "final_score": b[2]} for b in (r.get("below_cutoff") or [])
                         if isinstance(b, (list, tuple)) and len(b) >= 3],
        "retrieval_counts": {k: r.get(k) for k in ("n_anchors", "n_b_answers", "n_graph_candidates",
                                                    "n_expansion_candidates", "candidate_pool_size",
                                                    "n_context_items_used", "answers_scanned") if r.get(k) is not None},
        "query_text": r.get("query_text"),
        "prompt_messages": r.get("prompt_messages") or [],
        "answer": r.get("llm_answer"),
        "citations": {"has_citation": r.get("has_citation"), "cited_source_ids": r.get("cited_source_ids"),
                      "has_valid_citation": r.get("has_valid_citation"),
                      "valid_cited_source_ids": r.get("valid_cited_source_ids")},
        "metrics": {"cosine_similarity": None if r.get("custom_question") else r.get("cosine_similarity"),
                    "retrieval_latency_sec": r.get("retrieval_latency_sec"),
                    "generation_latency_sec": r.get("generation_latency_sec"),
                    "total_latency_sec": r.get("total_latency_sec"),
                    "end_to_end_latency_sec": r.get("end_to_end_latency_sec"),
                    "prompt_tokens": (r.get("usage_full") or {}).get("prompt_tokens"),
                    "completion_tokens": (r.get("usage_full") or {}).get("completion_tokens"),
                    "finish_reason": r.get("finish_reason"), "response_model": r.get("response_model"),
                    "answered_at": r.get("answer_finished_at_utc")},
    }


def get_record(condition_key: str, question_id: int, source: str = "official",
               demo_run_id: str | None = None) -> dict:
    preset = get_preset(condition_key)
    r, path = get_raw_record(condition_key, question_id, source, demo_run_id)
    if source == "demo" and demo_run_id is None:
        demo_run_id = path.stem.rsplit("_", 1)[-1]
    rec = normalise(r, preset, source, path, demo_run_id)
    rec["evaluation"] = stored_evaluation(condition_key, question_id, source, demo_run_id, raw=r)
    return rec


# ---------------------------------------------------------------- stored judge results

def _panel_path(records_path: Path) -> Path:
    return records_path.with_name(records_path.stem + "_panel.jsonl")


def _hash_of(source_file: str | None) -> str | None:
    if not source_file:
        return None
    stem = Path(str(source_file)).stem
    return stem.rsplit("_", 1)[-1]


def _judge_view(r: dict) -> dict:
    def _num(v):
        try:
            return None if v in (None, "None", "") else float(v)
        except (TypeError, ValueError):
            return None
    claims = r.get("claims")
    if isinstance(claims, str):
        try:
            import ast
            claims = ast.literal_eval(claims)
        except (ValueError, SyntaxError):
            claims = None
    return {"judge_id": r.get("judge_id"), "judge_model": r.get("judge_model"), "label": r.get("label"),
            "score": _num(r.get("score")), "faithfulness": _num(r.get("faithfulness")),
            "citation_support": _num(r.get("citation_support")), "completeness": r.get("completeness"),
            "reasoning": r.get("reasoning"), "claims": claims, "raw_response": r.get("raw_response"),
            "prompt_version": r.get("prompt_version"), "latency_s": _num(r.get("latency_s")),
            "estimated_cost_usd": _num(r.get("estimated_cost_usd")), "timestamp_utc": r.get("timestamp_utc")}


def _halluc_records(condition_key: str, question_id: int, source: str, demo_file: str | None) -> list[dict]:
    if source == "official":
        preset = get_preset(condition_key)
        recs = read_jsonl(OFFICIAL_JUDGE[condition_key]["halluc"])
        want = preset.config_hash
        return [r for r in recs if int(r["question_id"]) == question_id and _hash_of(r.get("source_file")) == want
                and _usable(r)]
    return [r for r in read_jsonl(DEMO_JUDGE_FILES["halluc"])
            if r.get("source_file") == demo_file and int(r["question_id"]) == question_id and _usable(r)]


def _ansrel_records(condition_key: str, question_id: int, source: str, demo_file: str | None) -> list[dict]:
    if source == "official":
        want = get_preset(condition_key).config_hash
        recs = read_jsonl(OFFICIAL_JUDGE[condition_key]["ansrel"])
        return [r for r in recs if int(r["question_id"]) == question_id and _hash_of(r.get("source_file")) == want
                and _usable(r)]
    return [r for r in read_jsonl(DEMO_JUDGE_FILES["ansrel"])
            if r.get("source_file") == demo_file and int(r["question_id"]) == question_id and _usable(r)]


def _ctxrel_records(keys: set[tuple]) -> list[dict]:
    out = []
    for path in [*CTXREL_FILES, DEMO_JUDGE_FILES["ctxrel"]]:
        for r in read_jsonl(path):
            k = (int(r["question_id"]), int(r["answer_id"]) if r.get("answer_id") not in (None, "None") else None,
                 r.get("text_hash"))
            if k in keys and _usable(r):
                out.append(r)
    return out


def _latest_per_judge(recs: list[dict]) -> dict[str, dict]:
    by: dict[str, dict] = {}
    for r in recs:
        jid = r.get("judge_id")
        if jid not in by or str(r.get("timestamp_utc")) > str(by[jid].get("timestamp_utc")):
            by[jid] = r
    return by


def aggregate_halluc(labels: dict[str, str]) -> dict:
    """Agreed rule (dashboard demo): 1 judge -> its label; 2 judges -> the 2-judge rule of the panel
    (agree -> label, disagree -> UNRESOLVED / "tidak sepakat"); 3 judges -> the thesis 2-of-3 panel rule.
    Uses llm/evaluation/judge_panel_aggregate.aggregate_labels for 2 and 3 judges."""
    from app.demo.evaluation import panel_aggregate

    n = len(labels)
    if n == 0:
        return {"panel_label": None, "n_judges": 0, "is_thesis_panel": False}
    if n == 1:
        lab = next(iter(labels.values()))
        return {"panel_label": lab, "n_judges": 1, "is_thesis_panel": False, "rule": "1 judge: label judge"}
    agg = panel_aggregate(labels)
    return {"panel_label": agg["panel_label"], "n_judges": n, "is_thesis_panel": n == 3,
            "rule": "2-dari-3 (panel tesis)" if n == 3 else "2 judge: sepakat -> label, berbeda -> UNRESOLVED",
            "vote_breakdown": agg.get("vote_breakdown"), "unanimous": len(set(labels.values())) == 1}


def aggregate_secondary(labels: dict[str, str], metric: str) -> dict:
    from app.demo.evaluation import secondary_aggregate

    if not labels:
        return {"panel_label": None, "n_judges": 0}
    if len(labels) == 1:
        lab = next(iter(labels.values()))
        return {"panel_label": lab, "n_judges": 1, "score": secondary_aggregate.score(metric, lab)}
    agg = secondary_aggregate.aggregate(labels, metric)
    return {**agg, "n_judges": len(labels), "score": secondary_aggregate.score(metric, agg["panel_label"])}


def stored_evaluation(condition_key: str, question_id: int, source: str = "official",
                      demo_run_id: str | None = None, raw: dict | None = None) -> dict:
    question_id = int(question_id)
    demo_file = None
    if source == "demo":
        if raw is None:
            raw, path = get_raw_record(condition_key, question_id, "demo", demo_run_id)
        else:
            path = _file_for(condition_key, "demo", demo_run_id)
        demo_file = str(path)
    halluc = {k: _judge_view(v) for k, v in _latest_per_judge(_halluc_records(condition_key, question_id, source,
                                                                                 demo_file)).items()}
    ansrel = {k: _judge_view(v) for k, v in _latest_per_judge(_ansrel_records(condition_key, question_id, source,
                                                                                 demo_file)).items()}
    ctx_items = []
    if raw is None and get_preset(condition_key).engine_condition != "A":
        raw, _ = get_raw_record(condition_key, question_id, source, demo_run_id)
    for it in (raw or {}).get("retrieved_context") or []:
        ctx_items.append((question_id, int(it["answer_id"]) if it.get("answer_id") is not None else None,
                          text_hash(it.get("chunk_text") or ""), it.get("rank")))
    ctx_recs = _ctxrel_records({k[:3] for k in ctx_items})
    by_key: dict[tuple, list[dict]] = {}
    for r in ctx_recs:
        by_key.setdefault((int(r["question_id"]), int(r["answer_id"]), r.get("text_hash")), []).append(r)
    ctxrel_items = []
    for q, a, h, rank in ctx_items:
        per = {k: _judge_view(v) for k, v in _latest_per_judge(by_key.get((q, a, h), [])).items()}
        ctxrel_items.append({"rank": rank, "answer_id": a, "text_hash": h, "judges": per,
                             "panel": aggregate_secondary({k: v["label"] for k, v in per.items()}, "ctxrel")})
    scores = [i["panel"]["score"] for i in ctxrel_items if i["panel"].get("score") is not None]
    return {
        "halluc": {"judges": halluc, "panel": aggregate_halluc({k: v["label"] for k, v in halluc.items()})},
        "ansrel": {"judges": ansrel, "panel": aggregate_secondary({k: v["label"] for k, v in ansrel.items()}, "ansrel")},
        "ctxrel": {"items": ctxrel_items, "mean_score": round(sum(scores) / len(scores), 4) if scores else None,
                   "n_items": len(ctxrel_items), "n_scored": len(scores)},
        "judges_available": sorted(set(halluc) | set(ansrel)),
    }


def conditions() -> list[dict]:
    return [{"key": p.key, "label": p.label, "description": p.description, "config_hash": p.config_hash,
             "engine_condition": p.engine_condition, "config": p.config} for p in PRESETS]


# ---------------------------------------------------------------- per-condition summary (official runs)

def pct(num: int, den: int) -> float | None:
    """Percentage, 1 decimal, round half up (31.25 -> 31.3), computed from the counts: no earlier rounding."""
    from decimal import ROUND_HALF_UP, Decimal
    if not den:
        return None
    return float((Decimal(num) * 100 / Decimal(den)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def summary(condition_key: str) -> dict:
    """HR = H / (N - A - U), FR = (H + A) / (N - U) over the official panel file (panel-v2, judge-v2.3).
    H: panel label hallucinated (full or partial), A: ABSTAIN, U: UNRESOLVED / incomplete."""
    preset = get_preset(condition_key)
    panel = read_jsonl(_panel_path(OFFICIAL_JUDGE[condition_key]["halluc"]))
    n = len(panel)
    a = sum(1 for p in panel if p.get("panel_label") == "ABSTAIN")
    u = sum(1 for p in panel if p.get("panel_label") == "UNRESOLVED")
    h = sum(1 for p in panel if p.get("panel_hallucinated") is True)
    gen = read_jsonl(official_path(preset))
    lat = [r["total_latency_sec"] for r in gen if r.get("total_latency_sec") is not None]
    ret = [r["retrieval_latency_sec"] for r in gen if r.get("retrieval_latency_sec") is not None]
    cit = sum(1 for r in gen if r.get("has_valid_citation"))
    return {"condition": preset.key, "label": preset.label, "description": preset.description,
            "config_hash": preset.config_hash, "n": n, "H": h, "A": a, "U": u,
            "hr_pct": pct(h, n - a - u), "fr_pct": pct(h + a, n - u), "abstain_pct": pct(a, n),
            "citation_valid_pct": pct(cit, len(gen)) if preset.engine_condition != "A" else None,
            "mean_total_latency_sec": round(sum(lat) / len(lat), 2) if lat else None,
            "mean_retrieval_latency_sec": round(sum(ret) / len(ret), 2) if ret else None,
            "mean_generation_latency_sec": (round(sum(g) / len(g), 2) if (g := [r["generation_latency_sec"] for r in gen
                                            if r.get("generation_latency_sec") is not None]) else None),
            "mean_prompt_tokens": (round(sum(t) / len(t)) if (t := [(r.get("usage_full") or {}).get("prompt_tokens")
                                   for r in gen if (r.get("usage_full") or {}).get("prompt_tokens")]) else None),
            "per_judge_hr_pct": _per_judge_hr(condition_key),
            **secondary_summary(condition_key)}


def _per_judge_hr(condition_key: str) -> dict[str, float | None]:
    """HR of each judge alone over its own labels: hallucinated / (N - ABSTAIN)."""
    preset = get_preset(condition_key)
    out = {}
    recs = [r for r in read_jsonl(OFFICIAL_JUDGE[condition_key]["halluc"]) if _hash_of(r.get("source_file")) == preset.config_hash
            and _usable(r)]
    for j in JUDGE_IDS:
        labs = [r["label"] for r in recs if r.get("judge_id") == j]
        h = sum(1 for lab in labs if lab in ("HALUSINASI_PENUH", "HALUSINASI_SEBAGIAN"))
        a = sum(1 for lab in labs if lab == "ABSTAIN")
        out[j] = pct(h, len(labs) - a)
    return out


# ---------------------------------------------------------------- comparison of records of one question

def records_for_question(question_id: int) -> list[dict]:
    """Every record of one question: the official record of each condition and every demo run, newest first."""
    out = []
    for p in PRESETS:
        for r in read_jsonl(official_path(p)):
            if int(r["question_id"]) == int(question_id):
                out.append({"ref": f"{p.key}|official|", "condition": p.key, "source": "official", "demo_run_id": None,
                            "finished_at": r.get("answer_finished_at_utc")})
                break
        for path in demo_files(p):
            run_id = path.stem.rsplit("_", 1)[-1]
            for r in read_jsonl(path):
                if int(r["question_id"]) == int(question_id):
                    out.append({"ref": f"{p.key}|demo|{run_id}", "condition": p.key, "source": "demo",
                                "demo_run_id": run_id, "finished_at": r.get("answer_finished_at_utc")})
    return out


def parse_ref(ref: str) -> tuple[str, str, str | None]:
    """"<condition>|<official|demo>|<demo_run_id or empty>"."""
    parts = ref.split("|")
    if len(parts) != 3 or parts[1] not in ("official", "demo"):
        raise KeyError(f"ref tidak valid: {ref!r} (format: kondisi|official|  atau  kondisi|demo|run_id)")
    get_preset(parts[0])
    return parts[0], parts[1], parts[2] or None


def compare_records(question_id: int, refs: list[str]) -> dict:
    """The selected records side by side; the first is the baseline and every other one carries its difference
    to it (panel label, context items shared / new / dropped, citation, latency)."""
    if not refs:
        refs = [f"{p.key}|official|" for p in PRESETS]
    cols = []
    for ref in refs:
        cond, source, run = parse_ref(ref)
        rec = get_record(cond, question_id, source, run)
        ev = rec["evaluation"]
        items = [it for g in rec["context_groups"] for it in g["items"]]
        cols.append({
            "ref": ref, "condition": cond, "source": source, "demo_run_id": rec["demo_run_id"],
            "answer": rec["answer"], "context_groups": rec["context_groups"], "citations": rec["citations"],
            "metrics": rec["metrics"], "config_hash": rec["config_hash"],
            "halluc_panel": ev["halluc"]["panel"],
            "halluc_judges": {k: v["label"] for k, v in ev["halluc"]["judges"].items()},
            "faithfulness": {k: v["faithfulness"] for k, v in ev["halluc"]["judges"].items()},
            "citation_support": {k: v["citation_support"] for k, v in ev["halluc"]["judges"].items()},
            "ansrel_judges": {k: v["label"] for k, v in ev["ansrel"]["judges"].items()},
            "ctxrel_labels": {lab: sum(1 for i in ev["ctxrel"]["items"] if i["panel"].get("panel_label") == lab)
                              for lab in ("RELEVANT", "PARTIAL", "IRRELEVANT")},
            "ctxrel_n_scored": ev["ctxrel"]["n_scored"], "n_context_items": len(items),
            "custom_question": rec.get("custom_question", False), "run_id": rec["run_id"],
            "ansrel_panel": ev["ansrel"]["panel"], "ctxrel_mean": ev["ctxrel"]["mean_score"],
            "_ctx": [(it["answer_id"], it["text_hash"]) for it in items],
        })
    base = cols[0]
    base_list = list(base["_ctx"])
    base_ctx = set(base_list)
    for c in cols:
        ctx = set(c["_ctx"])
        c["diff"] = None if c is base else {
            "same_label": c["halluc_panel"].get("panel_label") == base["halluc_panel"].get("panel_label"),
            "ctx_shared": len(ctx & base_ctx), "ctx_new": len(ctx - base_ctx), "ctx_dropped": len(base_ctx - ctx),
            "ctx_identical_order": c["_ctx"] == base_list,
            "same_answer": (c["answer"] or "") == (base["answer"] or ""),
            "latency_delta_sec": (round(c["metrics"]["total_latency_sec"] - base["metrics"]["total_latency_sec"], 2)
                                  if c["metrics"]["total_latency_sec"] is not None
                                  and base["metrics"]["total_latency_sec"] is not None else None),
        }
        c["ctx_in_baseline"] = [k in base_ctx for k in c["_ctx"]]
    for c in cols:
        del c["_ctx"]
    q = get_record(cols[0]["condition"], question_id, cols[0]["source"], cols[0]["demo_run_id"])["question"]
    return {"question_id": int(question_id), "question": q, "baseline": base["ref"], "columns": cols}


def _panel_key_hash(key) -> str | None:
    return _hash_of(key[0]) if isinstance(key, list) and key else None


@lru_cache(maxsize=1)
def _ctxrel_panel_index() -> dict[tuple, dict]:
    idx: dict[tuple, dict] = {}
    for path in CTXREL_FILES:
        for p in read_jsonl(_panel_path(path)):
            k = p.get("key")
            if isinstance(k, list) and len(k) == 3:
                idx[(int(k[0]), int(k[1]), k[2])] = p
    return idx


def secondary_summary(condition_key: str) -> dict:
    """Answer relevance = mean panel score over the run's answers; context relevance = mean panel score over the
    retrieved items (every item of every record, as in main_cells_report.md), plus the label shares."""
    preset = get_preset(condition_key)
    ans = [p for p in read_jsonl(_panel_path(OFFICIAL_JUDGE[condition_key]["ansrel"]))
           if _panel_key_hash(p.get("key")) == preset.config_hash and p.get("panel_score") is not None]
    out: dict[str, Any] = {
        "ansrel_mean": round(sum(p["panel_score"] for p in ans) / len(ans), 4) if ans else None,
        "ansrel_labels": {lab: sum(1 for p in ans if p["panel_label"] == lab)
                          for lab in ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB")} if ans else None,
        "ctxrel_mean": None, "ctxrel_labels": None, "questions_with_relevant_pct": None, "mean_context_items": None,
    }
    if preset.engine_condition == "A":
        return out
    idx = _ctxrel_panel_index()
    scores, labels, q_rel, n_ctx = [], {"RELEVANT": 0, "PARTIAL": 0, "IRRELEVANT": 0}, 0, []
    gen = read_jsonl(official_path(preset))
    for r in gen:
        qid, any_rel = int(r["question_id"]), False
        n_ctx.append(len(r.get("retrieved_context") or []))
        for it in r.get("retrieved_context") or []:
            p = idx.get((qid, int(it["answer_id"]), text_hash(it.get("chunk_text") or "")))
            if p and p.get("panel_score") is not None:
                scores.append(p["panel_score"])
                labels[p["panel_label"]] = labels.get(p["panel_label"], 0) + 1
                any_rel = any_rel or p["panel_label"] == "RELEVANT"
        q_rel += any_rel
    out.update(ctxrel_mean=round(sum(scores) / len(scores), 4) if scores else None, ctxrel_labels=labels,
               questions_with_relevant_pct=pct(q_rel, len(gen)),
               mean_context_items=round(sum(n_ctx) / len(n_ctx), 2) if n_ctx else None)
    return out
