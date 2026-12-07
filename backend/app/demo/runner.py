"""Single-question demo runner for the five thesis conditions.

Mirrors each condition's CLI main() step by step (llm/a_pure_llm, llm/b_rag, llm/c_graphrag) for ONE test question:

  1. the 384-question test sample is rebuilt with the condition module's own sampling functions and checked against
     the frozen ID list (verify_sample); the question row is taken from it, so its columns equal the official input;
  2. config is rebuilt with the module's build_config() from the CLI-equivalent arguments and must equal the frozen
     preset (app.demo.presets) -- the run refuses to start otherwise;
  3. process_sample() is called with the same arguments the CLI passes.

Output goes to results/demo/<cond>/, never to an official file. Records carry the official config/config_hash
(same configuration); they are told apart from official records by their path and run_id.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.demo.presets import ConditionPreset, get_preset
from app.services import engine_service as eng
from app.services import run_registry

REPO_ROOT = eng.REPO_ROOT
DEMO_DIR = REPO_ROOT / "results" / "demo"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
TOKEN_CHUNK_LIMIT = 400
LEAKAGE_MODE = "thread"

_SAMPLE_LOCK = threading.Lock()


class DemoError(ValueError):
    pass


# ---------------------------------------------------------------- test sample

def _module_for(engine_condition: str):
    return {"A": eng._condition_a_module, "B": eng._condition_b_module, "C": eng._condition_c_module}[engine_condition]()


@lru_cache(maxsize=3)
def _test_sample(engine_condition: str):
    """The official n=384 test sample (with AcceptedAnswerBody), built exactly as the condition's CLI builds it."""
    from llm.sample_split import verify_sample

    cond = _module_for(engine_condition)
    p = get_preset({"A": "A", "B": "B-vec", "C": "C-Acc"}[engine_condition]).config
    con = eng._duckdb_connect()
    candidates = cond.get_candidate_questions(con, eng._questions_parquet(), eng._answers_parquet(),
                                              p["oversample_pool"], p["seed"])
    candidates = cond.filter_by_token_limit(candidates)
    if engine_condition == "C":
        sample_df = cond.sample_questions_split(candidates, p["n_sample"], p["seed"], split="test")
    else:
        sample_df = cond.sample_questions(candidates, p["n_sample"], p["seed"])
    sample_check = verify_sample(sample_df["Id"], "test", p["n_sample"])
    accepted_ids = sample_df["AcceptedAnswerId"].dropna().unique().tolist()
    answers_df = cond.get_accepted_answers(con, eng._answers_parquet(), accepted_ids)
    sample_df = sample_df.merge(answers_df, on="AcceptedAnswerId", how="left")
    sample_df = sample_df.dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)
    return sample_df, sample_check


def test_question_ids() -> list[int]:
    """The 384 frozen test IDs (no DuckDB needed)."""
    from llm.sample_split import load_frozen_ids

    data = load_frozen_ids("test")
    ids = data.get("ids") if isinstance(data, dict) else data
    return [int(i) for i in ids]


def question_row(engine_condition: str, question_id: int):
    with _SAMPLE_LOCK:
        sample_df, sample_check = _test_sample(engine_condition)
    row = sample_df[sample_df["Id"].astype(int) == int(question_id)].reset_index(drop=True)
    if row.empty:
        raise DemoError(f"question {question_id} is not in the 384-question test sample")
    return row, sample_check


CUSTOM_ID_BASE = 900_000_000_000   # synthetic ids of user-written questions: far above any Stack Overflow id


def is_custom_id(question_id: int) -> bool:
    return int(question_id) >= CUSTOM_ID_BASE


def new_custom_id() -> int:
    import random
    import time
    return CUSTOM_ID_BASE + int(time.time()) * 1000 + random.randint(0, 999)


def custom_body_html(body: str) -> str:
    """Plain text from the user -> the paragraph HTML a Stack Overflow body has (escaped)."""
    import html
    paras = [p.strip() for p in (body or "").split("\n\n") if p.strip()]
    return "".join(f"<p>{html.escape(p).replace(chr(10), '<br>')}</p>" for p in paras)


def custom_tags(tags: str) -> str:
    """"python, pandas" or "python pandas" -> "<python><pandas>" (the Stack Overflow tag format)."""
    import re
    parts = [t.strip().lower() for t in re.split(r"[,\s<>]+", tags or "") if t.strip()]
    return "".join(f"<{t}>" for t in parts)


def custom_question_row(engine_condition: str, question_id: int, title: str, body: str, tags: str):
    """One-row sample_df for a user-written question, with the columns process_sample reads. No accepted answer:
    AcceptedAnswerId 0 (excludes nothing) and an empty ground truth (cosine to it is meaningless and not shown)."""
    import pandas as pd

    cond = _module_for(engine_condition)
    df = pd.DataFrame([{"Id": int(question_id), "Title": title.strip(), "Body": custom_body_html(body),
                        "Tags": custom_tags(tags), "AcceptedAnswerId": 0, "ViewCount": 0, "Score": 0}])
    df = cond.filter_by_token_limit(df, limit=10**9)  # only to compute n_tokens, never to exclude
    df["AcceptedAnswerBody"] = ""
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- config

def build_config(preset: ConditionPreset) -> dict:
    """config from the module's own build_config(), CLI-equivalent arguments; must equal the frozen preset."""
    p = preset.config
    cond = _module_for(preset.engine_condition)
    if preset.engine_condition == "A":
        cfg = cond.build_config(p["provider"], p["model"], p["n_sample"], p["seed"], p["oversample_pool"], "test")
    elif preset.engine_condition == "B":
        cfg = cond.build_config(p["provider"], p["model"], p["n_sample"], p["seed"], p["oversample_pool"],
                                p["top_k"], True, True, "test", cond.CORPUS_KG, TOKEN_CHUNK_LIMIT, LEAKAGE_MODE,
                                rerank=(p.get("rerank") or {}).get("mode"))
    else:
        cfg = cond.build_config(
            p["provider"], p["model"], p["n_sample"], p["seed"], p["oversample_pool"], p["top_k"], p["n_anchor"],
            p["n_semantic_expansion"], p["fusion_mode"], p["fusion_w_path_trust"], p["fusion_w_intrinsic"],
            p["semantic_expansion_trust_cap"], p["require_grounding"], p["enable_semantic_expansion"],
            c_retrieval_version=p["c_retrieval_version"], alpha=p["alpha"], sample_split="test",
            max_hops=cond.DEFAULT_MAX_HOPS, edge_types=None, use_author_trust=cond.DEFAULT_USE_AUTHOR_TRUST,
            accepted_only=cond.DEFAULT_ACCEPTED_ONLY, leakage_mode=LEAKAGE_MODE,
            expansion_require_answer=p["expansion_require_answer"],
            **_c_trust_flags(p))
    if cfg != p:
        raise DemoError(f"{preset.key}: rebuilt config differs from the frozen preset -- refusing to run "
                        f"(rebuilt={json.dumps(cfg, sort_keys=True)})")
    return cfg


def _c_trust_flags(p: dict) -> dict:
    binary, vote = bool(p.get("binary_trust")), bool(p.get("vote_trust"))
    # CLI: net_score_filter = not (binary or vote or uniform) or --keep-net-score-filter (never passed for these cells)
    return {"binary_trust": binary, "vote_trust": vote, "uniform_trust": False,
            "net_score_filter": not (binary or vote)}


# ---------------------------------------------------------------- run

def output_path_for(preset: ConditionPreset, question_id: int, run_id: str) -> Path:
    safe = preset.key.replace("+", "_")
    return DEMO_DIR / safe / f"{safe}_q{question_id}_{run_id}.jsonl"


def start(condition_key: str, question_id: int | None = None, custom: dict | None = None) -> str:
    """Validates, registers the job and returns its run_id; the caller runs execute() in a thread.
    Either a test-set question_id, or custom = {title, body, tags} (a user-written question)."""
    preset = get_preset(condition_key)
    params: dict[str, Any] = {"demo": True, "condition_key": preset.key, "mode": "single"}
    if custom:
        title = (custom.get("title") or "").strip()
        if len(title) < 10:
            raise DemoError("judul pertanyaan minimal 10 karakter")
        params.update(custom_question={"title": title, "body": custom.get("body") or "", "tags": custom.get("tags") or ""},
                      question_id=new_custom_id())
    else:
        if question_id is None or int(question_id) not in set(test_question_ids()):
            raise DemoError(f"question {question_id} is not in the 384-question test sample")
        params["question_id"] = int(question_id)
    return run_registry.create_run(preset.engine_condition, "single", params)


def execute(run_id: str, condition_key: str, question_id: int | None = None) -> None:
    """Runs one question under the heavy-run lock shared with the rest of the dashboard."""
    preset = get_preset(condition_key)
    eng.settings_service.apply_to_environment()
    run_registry.update_run(run_id, status="queued")
    with eng._HEAVY_RUN_LOCK:
        if run_registry.is_cancelled(run_id):
            run_registry.update_run(run_id, status="cancelled", finished_at=_now())
            return
        params = (run_registry.get_run(run_id) or {}).get("params") or {}
        _execute_locked(run_id, preset, int(params.get("question_id") or question_id), params.get("custom_question"))


def _mark_custom(path: Path, body_html: str) -> None:
    """Adds custom_question / question_body_html to the record of a user-written question (the demo file only)."""
    recs = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for r in recs:
        r["custom_question"] = True
        r["question_body_html"] = body_html
    path.write_text("".join(json.dumps(r, default=str) + "\n" for r in recs), encoding="utf-8")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _execute_locked(run_id: str, preset: ConditionPreset, question_id: int, custom: dict | None = None) -> None:
    started = datetime.now(timezone.utc)
    run_registry.update_run(run_id, status="running", started_at=started.isoformat())
    cond = _module_for(preset.engine_condition)
    log_path = DEMO_DIR / "logs" / f"{preset.key.replace('+', '_')}_{run_id}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log = eng._make_run_logger(log_path)
    original_log = cond.log
    cond.log = log
    driver = None
    embedding_cache = None
    out = None
    try:
        p = preset.config
        config = build_config(preset)
        config_hash = eng._compute_config_hash(config)
        if config_hash != preset.config_hash:
            raise DemoError(f"{preset.key}: config_hash {config_hash} != official {preset.config_hash}")
        if custom:
            sample_df = custom_question_row(preset.engine_condition, question_id, custom["title"], custom["body"],
                                            custom["tags"])
        else:
            sample_df, _ = question_row(preset.engine_condition, question_id)
        out = output_path_for(preset, question_id, run_id)
        out.parent.mkdir(parents=True, exist_ok=True)
        run_registry.update_run(run_id, output_path=str(out), progress={"current": 0, "total": 1})
        log(f"[demo] {preset.key} q={question_id} config_hash={config_hash} -> {out}")

        llm_client, call_llm_fn = cond.get_llm_client(p["provider"], p["model"], log=log, with_meta=True)
        common = dict(on_progress=eng._make_on_progress(run_id),
                      check_cancel=lambda: run_registry.is_cancelled(run_id),
                      config=config, config_hash=config_hash, run_id=run_id)

        if preset.engine_condition == "A":
            results = cond.process_sample(sample_df, llm_client, call_llm_fn, eng._embed_model(), p["model"], out,
                                          set(), **common)
        elif preset.engine_condition == "B":
            index = eng._b_kg_index(str(REPO_ROOT / "llm" / "b_rag" / "index_cache"), TOKEN_CHUNK_LIMIT,
                                    EMBED_MODEL_NAME)
            rerank = (p.get("rerank") or {}).get("mode")
            neo4j_handle = None
            if rerank:
                neo4j_handle = eng._condition_c_module().connect_neo4j(log)
                driver = neo4j_handle[0]
            results = cond.process_sample(sample_df, llm_client, call_llm_fn, eng._embed_model(), index, None,
                                          p["top_k"], p["model"], out, set(), require_citation=True,
                                          require_grounding=True, log_full_candidates=False,
                                          leakage=eng._leakage_context(LEAKAGE_MODE), rerank=rerank,
                                          neo4j_handle=neo4j_handle, **common)
        else:
            from llm.c_graphrag.embedding_cache import EmbeddingCache, default_cache_path

            con = eng._duckdb_connect()
            all_answer_ids_map = cond.get_all_answer_ids_for_questions(con, eng._answers_parquet(), [question_id])
            driver, database = cond.connect_neo4j(log)
            kg_workspace_dir = eng.get_settings().resolved_kg_workspace_dir()
            faiss_index, faiss_ids, faiss_embeddings, id_to_row = eng._faiss_cache(str(kg_workspace_dir))
            kg_index = eng._b_kg_index(str(REPO_ROOT / "llm" / "b_rag" / "index_cache"), TOKEN_CHUNK_LIMIT,
                                       EMBED_MODEL_NAME)
            embedding_cache = EmbeddingCache(str(default_cache_path()))
            results, _stats = cond.process_sample(
                sample_df, llm_client, call_llm_fn, eng._embed_model_cpu(), driver, database,
                faiss_index, faiss_ids, faiss_embeddings, id_to_row, all_answer_ids_map,
                p["top_k"], p["n_anchor"], p["n_semantic_expansion"], TOKEN_CHUNK_LIMIT, p["model"], out, set(),
                fusion_mode=p["fusion_mode"], fusion_w_path_trust=p["fusion_w_path_trust"],
                fusion_w_intrinsic=p["fusion_w_intrinsic"],
                semantic_expansion_trust_cap=p["semantic_expansion_trust_cap"],
                require_grounding=p["require_grounding"], enable_semantic_expansion=p["enable_semantic_expansion"],
                log_full_candidates=False, c_retrieval_version=p["c_retrieval_version"], alpha=p["alpha"],
                max_hops=cond.DEFAULT_MAX_HOPS, edge_types=None, use_author_trust=cond.DEFAULT_USE_AUTHOR_TRUST,
                accepted_only=cond.DEFAULT_ACCEPTED_ONLY, embedding_cache=embedding_cache, retrieval_only=False,
                leakage=eng._leakage_context(LEAKAGE_MODE), expansion_require_answer=p["expansion_require_answer"],
                kg_index=kg_index, **_c_trust_flags(p), **common)

        if custom and results and out.exists():
            _mark_custom(out, sample_df.loc[0, "Body"])
        cancelled = run_registry.is_cancelled(run_id)
        status = "cancelled" if cancelled else ("completed" if results else "failed")
        run_registry.update_run(run_id, status=status, finished_at=_now(),
                                summary={"n_processed": len(results), "output_path": str(out),
                                         "duration_sec": round((datetime.now(timezone.utc) - started).total_seconds(), 1)},
                                **({} if results else {"error": "no record produced (see run log)"}))
    except Exception as e:  # noqa: BLE001 -- surfaced to the UI through the job status
        log(f"[demo][ERROR] {type(e).__name__}: {e}")
        run_registry.update_run(run_id, status="failed", finished_at=_now(), error=f"{type(e).__name__}: {e}")
    finally:
        try:  # a failed call leaves a 0-byte output file: remove it so the record list stays clean
            if out is not None and out.exists() and out.stat().st_size == 0:
                out.unlink()
        except OSError:
            pass
        if embedding_cache is not None:
            embedding_cache.close()
        if driver is not None:
            driver.close()
        cond.log = original_log
