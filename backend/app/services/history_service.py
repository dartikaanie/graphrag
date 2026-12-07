"""Reads run_history.jsonl per condition and presents it as one unified,
paginated, filterable "transaction" table (PLAN_UI_UX.md §5.5/§7.7).

Deliberately reads ONLY the explicit active logs/run_history.jsonl per
condition folder -- never a recursive glob -- per the repo-audit note in
PLAN_UI_UX.md §1.5 / §4.5 (results_old/ and stray files must never leak in).
Lines that fail json.loads() are skipped, not fatal, so one corrupted line
never takes the whole endpoint down.
"""

import hashlib
import json
import math
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from app.archive import archive_paths
from app.services import archived_runs_service, invalid_runs_service, judge_lookup_service, superseded_runs_service

REPO_ROOT = Path(__file__).resolve().parents[3]

HISTORY_PATHS: dict[str, Path] = {
    "A": REPO_ROOT / "llm" / "a_pure_llm" / "logs" / "run_history.jsonl",
    "B": REPO_ROOT / "llm" / "b_rag" / "logs" / "run_history.jsonl",
    "C": REPO_ROOT / "llm" / "c_graphrag" / "logs" / "run_history.jsonl",
    "D": REPO_ROOT / "llm" / "d_lightrag" / "logs" / "run_history.jsonl",
}

# The moment PROMPT_VERSION="v2" (llm/prompts.py) and D_RETRIEVAL_VERSION="v2"
# (llm/d_lightrag.py, the EMBED_SIM fix) were introduced -- see docs/README.md
# §8. Neither field existed in run_history.jsonl before this instant, so a
# record with run_started_at strictly before this cutoff and MISSING the
# field can be reliably inferred as "v1"; a record after the cutoff but
# still missing the field is genuinely ambiguous (could be a stale cached
# .pyc, a manually edited record, etc.) and must show "--", never a guess.
PROMPT_V2_CUTOFF = "2026-09-28T19:06:21+00:00"

# The moment the SEPARATE determinism fix landed: D_RETRIEVAL_VERSION "v2"
# -> "v3" (LIMIT-before-answer-join fix + deterministic tie-breaks
# everywhere in D), and C_RETRIEVAL_VERSION "v2" introduced for the first
# time (C's retrieved_context changed for 7/10 pilot questions once
# deterministic tie-breaks were added -- see docs/README.md §8). A record
# missing c_retrieval_version/d_retrieval_version entirely and dated before
# THIS cutoff used the old non-deterministic-tie-break code, regardless of
# whether it also predates PROMPT_V2_CUTOFF.
C_D_RETRIEVAL_FIX_CUTOFF = "2026-09-28T22:08:24+00:00"


def _infer_version(record: dict[str, Any], field: str, cutoff: str = PROMPT_V2_CUTOFF) -> str | None:
    """value if the record has `field`; "v1 (inferred)" if it predates
    `cutoff` and doesn't; None (-> "--" in the UI) otherwise."""
    value = record.get(field)
    if value is not None:
        return value
    started_at = record.get("run_started_at")
    if started_at and str(started_at) < cutoff:
        return "v1 (inferred)"
    return None


def _history_id(condition: str, record: dict[str, Any]) -> str:
    """Stable synthetic id: CLI runs never had a run_id, so derive one
    deterministically from content that uniquely identifies a run (start
    time + output path) -- same record always hashes to the same id, so
    /api/history/{id} links stay valid across reloads.
    """
    basis = f"{condition}|{record.get('run_started_at')}|{record.get('output_path')}"
    return f"{condition}-{hashlib.md5(basis.encode()).hexdigest()[:10]}"


# Short names used ONLY inside run_label (e.g. "C-uniform-grounded") --
# fusion_mode itself is always stored/returned in full. MANUALLY SYNCED
# duplicate of llm/evaluation/_run_metadata.py::derive_run_label() -- see
# that module's docstring for why this is a duplicate, not an import
# (backend -> llm/ is the only allowed dependency direction; llm/
# evaluation/ CLI scripts must stay free of the FastAPI app context).
# If this formula ever changes, update BOTH copies, or the dashboard's
# run_label will stop lining up with judge-v1's -- the cross-check test
# (llm/evaluation/tests/test_run_id_matches_dashboard.py) guards this.
_FUSION_MODE_SHORT = {"uniform": "uniform", "trust_weighted": "trust"}
_B_LEGACY_FUSION_MODE_AS_GROUNDING = {"plain": "off", "grounded": "on"}
_HISTORICAL_DEFAULT_GROUNDING = {"A": None, "B": "off", "C": "on", "D": "on"}


def derive_variant(condition: str, record: dict[str, Any]) -> str | None:
    """Variant flag shown in History/Compare. B: "B-vec" (grounded, KG answer corpus), "B-Acc" / "B-Acc+Vote" (--rerank
    acc / acc_vote). C (Amendment 20; docs/ABLATION_CV2_BINARYTRUST.md). Kept apart from run_label on
    purpose (run_label is a synced copy of llm/evaluation/_run_metadata.py). "C-Acc" = binary answer weight (accepted = 1,
    else 0; formerly called C-noTrust); "C-Acc+Vote" = 0.7 * accepted + 0.3 * norm_log(upvote score). Net-score filter off;
    the filter-on retrieval-only run is a diagnostic."""
    if condition == "B":
        out = str(record.get("output_path") or "")
        rerank = record.get("rerank")
        if rerank == "acc_vote" or "rerank-acc-vote" in out:
            return "B-Acc+Vote"
        if rerank == "acc" or "rerank-acc" in out:
            return "B-Acc"
        if (record.get("corpus") == "kg_answers" or "kg_answers" in str(record.get("corpus_cache_key") or "")) \
                and record.get("require_grounding"):
            return "B-vec"
        return None
    if condition != "C" or not (record.get("binary_trust") or record.get("vote_trust")):
        return None
    name = "C-Acc+Vote" if record.get("vote_trust") else "C-Acc"
    return f"{name} (filter-on diagnostic)" if record.get("net_score_filter") else name


def _is_retrieval_only(record: dict[str, Any]) -> bool:
    """Retrieval-only runs (no generation, no metrics) write to a results dir named *_retrieval."""
    parent = Path(str(record.get("output_path") or "")).parent.name
    return parent.endswith("_retrieval")


def _is_cv2_reference(condition: str, record: dict[str, Any]) -> bool:
    """The single C-v2 test run (n=384, v5 retrieval, no binary/vote weight): the reference for C-Acc."""
    return (condition == "C" and record.get("c_retrieval_version") == "v5" and record.get("sample_split") == "test"
            and record.get("n_sample_target") == 384 and not record.get("binary_trust") and not record.get("vote_trust")
            and not _is_retrieval_only(record))


def default_visibility(condition: str, record: dict[str, Any]) -> str | None:
    """None = shown by default. Otherwise a short reason the run sits in the dev/diagnostic group (hidden unless
    show_dev). Visible by default: A, B (non-dev, except the exploratory B-Acc+Vote), C-Acc / C-Acc+Vote (test, n=384, v5, with generation), and the
    C-v2 reference. Display-only: no run data or run_history.jsonl line is changed."""
    if record.get("sample_split") in ("dev", "devlarge") or record.get("is_dev"):
        return "development-set run"
    if _is_retrieval_only(record):
        return "retrieval-only run"
    if record.get("net_score_filter"):
        return "filter-on diagnostic"
    if condition == "B" and (record.get("rerank") == "acc_vote" or "rerank-acc-vote" in str(record.get("output_path") or "")):
        return "B-Acc+Vote (exploratory)"
    if condition in ("A", "B"):
        return None
    if condition == "D":
        return "D (not a main cell)"
    if (record.get("c_retrieval_version") == "v5" and record.get("sample_split") == "test"
            and record.get("n_sample_target") == 384):
        return None
    return "earlier C version"


def derive_run_label(condition: str, record: dict[str, Any]) -> dict[str, Any]:
    """See llm/evaluation/_run_metadata.py::derive_run_label() -- EXACT
    SAME formula, kept here as a manually-synced duplicate."""
    if condition == "A":
        # Kept identical to llm/evaluation/_run_metadata.py::derive_run_label (A dev runs: "A [dev]").
        is_dev = record.get("sample_split") == "dev"
        return {"run_label": "A [dev]" if is_dev else "A", "fusion_mode": None, "grounding": None,
                "grounding_inferred": False, "is_dev": is_dev}

    fusion_mode = record.get("fusion_mode")
    grounding_inferred = False

    if record.get("grounding") in ("on", "off"):
        grounding = record["grounding"]
    elif record.get("require_grounding") is not None:
        grounding = "on" if record["require_grounding"] else "off"
    elif condition == "B" and fusion_mode in _B_LEGACY_FUSION_MODE_AS_GROUNDING:
        grounding = _B_LEGACY_FUSION_MODE_AS_GROUNDING[fusion_mode]
        fusion_mode = None
        grounding_inferred = True
    else:
        grounding = _HISTORICAL_DEFAULT_GROUNDING.get(condition)
        grounding_inferred = grounding is not None

    parts = [condition]
    if condition == "C" and fusion_mode:
        parts.append(_FUSION_MODE_SHORT.get(fusion_mode, fusion_mode))
    if condition == "C" and record.get("c_retrieval_version") in ("v3", "v4") and record.get("alpha") is not None:
        parts.append(f"a={record['alpha']}")
    if grounding is not None:
        parts.append("grounded" if grounding == "on" else "plain")

    is_dev = record.get("sample_split") == "dev"
    label = "-".join(parts)
    if is_dev:
        label += " [dev]"

    return {
        "run_label": label,
        "fusion_mode": fusion_mode,
        "grounding": grounding,
        "grounding_inferred": grounding_inferred,
        "is_dev": is_dev,
    }


def _history_sources(condition: str, include_archive: bool) -> list[tuple[Path, bool]]:
    """(path, archived) pairs: the active run_history.jsonl, plus its pre-official
    archive copy (2026-10-19) only when include_archive -- the "show archive" toggle."""
    active = HISTORY_PATHS[condition]
    sources = [(active, False)]
    if include_archive:
        archived = archive_paths.archived(active)
        if archived is not None:
            sources.append((archived, True))
    return sources


def resolve_output_path(output_path: str | None, condition: str | None = None) -> Path | None:
    """Where a run's output file is now: as recorded (absolute, or relative to the
    condition folder), or its pre-official archive location. None if not found."""
    if not output_path:
        return None
    p = Path(output_path)
    candidates = [p] if p.is_absolute() else [p, *( [HISTORY_PATHS[condition].parent.parent / p]
                                                   if condition in HISTORY_PATHS else [])]
    for c in candidates:
        found = archive_paths.resolve(c)
        if found.exists():
            return found
    return None


def _load_condition_history(condition: str, include_archive: bool = False) -> list[dict[str, Any]]:
    records = []
    for path, archived in _history_sources(condition, include_archive):
        if path.exists():
            records.extend(_read_history_file(path, condition, archived))
    # Archived from the dashboard (logs/archived_runs.jsonl): files stay in place, the entry is treated as archived.
    dash_archived = archived_runs_service.load_archived_run_ids()
    if dash_archived:
        for r in records:
            if r.get("history_id") in dash_archived:
                r["archived"] = True
        if not include_archive:
            records = [r for r in records if r.get("history_id") not in dash_archived]
    return records


def _read_history_file(path: Path, condition: str, archived: bool) -> list[dict[str, Any]]:
    records = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            record.setdefault("condition", condition)
            record["history_id"] = _history_id(condition, record)
            label_info = derive_run_label(condition, record)
            record["run_label"] = label_info["run_label"]
            record["grounding"] = label_info["grounding"]
            record["grounding_inferred"] = label_info["grounding_inferred"]
            # Overwrite with the CLEANED fusion_mode (derive_run_label()
            # nulls it out when it was actually B's legacy grounding-hack
            # value, "plain"/"grounded") -- never let that leak out as if
            # it were a real fusion_mode.
            record["fusion_mode"] = label_info["fusion_mode"]
            record["is_dev"] = label_info["is_dev"]
            record["archived"] = archived
            record["variant"] = derive_variant(condition, record)
            record["hide_reason"] = default_visibility(condition, record)
            record["hidden_by_default"] = record["hide_reason"] is not None
            record["reference_label"] = "C-v2 (reference)" if _is_cv2_reference(condition, record) else None
            records.append(record)
    return records


def list_history(
    condition: str | None, date_from: str | None, date_to: str | None, page: int, page_size: int,
    show_superseded: bool = False, include_archive: bool = False, show_dev: bool = True, official_only: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    conditions = [condition.upper()] if condition else list(HISTORY_PATHS.keys())
    all_records: list[dict[str, Any]] = []
    for c in conditions:
        all_records.extend(_load_condition_history(c, include_archive))

    # Known-bad entries (logs/invalid_runs.jsonl, e.g. the 2026-10-05 pilot's
    # stale-file resume collisions) never appear in History or Compare --
    # run_history.jsonl itself is untouched, this is a display-time filter
    # only. See invalid_runs_service's module docstring.
    invalid_ids = invalid_runs_service.load_invalid_run_ids()
    if invalid_ids:
        all_records = [r for r in all_records if r["history_id"] not in invalid_ids]

    # Superseded entries (logs/superseded_runs.jsonl, e.g. the 2026-10-05
    # pilot's 3 real successes re-run under the config-hashed filename
    # scheme) are hidden BY DEFAULT, but -- unlike invalid runs -- a caller
    # can ask to see them again (show_superseded=True) since they were
    # never wrong, just outdated. See superseded_runs_service's docstring.
    if not show_superseded:
        superseded_ids = superseded_runs_service.load_superseded_run_ids()
        if superseded_ids:
            all_records = [r for r in all_records if r["history_id"] not in superseded_ids]

    # Dev-split runs and the filter-on diagnostic are display-hidden when show_dev=False (History page default);
    # run_history.jsonl and the run files are untouched.
    if not show_dev:
        all_records = [r for r in all_records if not r["hidden_by_default"]]

    # "Run resmi": only the five official n=384 thesis runs (A, B-vec, B-Acc, C-Acc, C-Acc+Vote), by config hash.
    if official_only:
        from app.demo.presets import PRESETS
        official = {p.config_hash for p in PRESETS}
        all_records = [r for r in all_records
                       if Path(str(r.get("output_path") or "")).stem.rsplit("_", 1)[-1] in official
                       and not _is_retrieval_only(r)]

    if date_from:
        all_records = [r for r in all_records if str(r.get("run_started_at", "")) >= date_from]
    if date_to:
        # inclusive of the whole day if only a date (no time) was given
        cutoff = date_to if "T" in date_to else date_to + "T23:59:59"
        all_records = [r for r in all_records if str(r.get("run_started_at", "")) <= cutoff]

    all_records.sort(key=lambda r: r.get("run_started_at", ""), reverse=True)

    total = len(all_records)
    start = (page - 1) * page_size
    page_records = all_records[start : start + page_size]
    return page_records, total


def get_history_detail(history_id: str) -> dict[str, Any] | None:
    condition = history_id.split("-", 1)[0]
    if condition not in HISTORY_PATHS:
        return None
    # By id, an archived run still resolves (its id is only listed behind the archive toggle).
    record = next((r for r in _load_condition_history(condition, include_archive=True)
                   if r["history_id"] == history_id), None)
    if not record:
        return None

    results: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    output_path = record.get("output_path")
    found = resolve_output_path(output_path, condition)
    if found is not None:
        with open(found) as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        # Refuse to summarize a file that mixes answers from genuinely
        # different configs/prompt_versions under one filename -- see
        # llm.manifest.assert_single_config_hash's docstring (raises
        # MixedConfigHashError, translated to a 409 by the router).
        import sys
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from llm.manifest import assert_single_config_hash
        assert_single_config_hash(rows, source_label=output_path)
        for i, row in enumerate(rows):
            results.append({
                "question_id": row.get("question_id"),
                "index": i,
                "total": record.get("n_processed", len(results) + 1),
                "status": "done",
                "similarity": row.get("cosine_similarity"),
                "error": None,
            })

    started_at = record.get("run_started_at")
    finished_at = None
    if started_at and record.get("duration_sec") is not None:
        try:
            finished_at = (
                datetime.fromisoformat(started_at) + timedelta(seconds=record["duration_sec"])
            ).isoformat()
        except ValueError:
            pass

    summary_keys = [
        "n_processed", "cosine_similarity_mean", "cosine_similarity_median",
        "pct_similarity_above_0_5", "pct_with_citation", "pct_with_valid_citation",
        "avg_retrieval_latency_sec", "duration_sec",
        # 3-way citation split (lihat docs/NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md)
        # -- NoCit%/InvOnly%/Fabric%/Precis columns di History Compare.
        "pct_citation_valid", "pct_citation_no_citation", "pct_citation_invalid_only",
        "fabricated_citation_rate", "citation_precision",
    ]
    summary = {k: record[k] for k in summary_keys if k in record}

    # Fallback: recompute the 3-way citation split straight from the
    # output file's records when run_history.jsonl doesn't already have
    # it (every dashboard-launched run before this fix, e.g. the
    # 2026-10-05 pilot re-run -- engine_service.py's run_condition_b/c/d
    # never called compute_citation_report() at all, only the CLI's
    # main() did). Only for records that actually attempted citations
    # (has "has_citation" key) -- Condition A's records never have it,
    # and compute_citation_report() would otherwise misreport 100%
    # "no_citation" for a condition that never had the concept at all.
    if "pct_citation_valid" not in summary and rows and "has_citation" in rows[0]:
        import sys
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from llm.citations import compute_citation_report
        citation_report = compute_citation_report(rows)
        summary["pct_citation_valid"] = citation_report["pct_valid"]
        summary["pct_citation_no_citation"] = citation_report["pct_no_citation"]
        summary["pct_citation_invalid_only"] = citation_report["pct_invalid_only"]
        summary["fabricated_citation_rate"] = citation_report["fabricated_citation_rate"]
        summary["citation_precision"] = citation_report["citation_precision"]

    # Mean per-question retrieval + LLM latency. run_history.jsonl never carried
    # it for CLI/official runs, so derive it from the output file's records.
    if "avg_end_to_end_latency_sec" not in summary:
        e2e = [row["end_to_end_latency_sec"] for row in rows
               if isinstance(row.get("end_to_end_latency_sec"), (int, float))]
        if e2e:
            summary["avg_end_to_end_latency_sec"] = round(sum(e2e) / len(e2e), 3)

    n_context_counts = [row["n_context_items_used"] for row in rows if isinstance(row.get("n_context_items_used"), int)]
    if n_context_counts:
        summary["n_context_items_used_mean"] = round(sum(n_context_counts) / len(n_context_counts), 2)
        summary["n_context_items_used_min"] = min(n_context_counts)

    return {
        "run_id": history_id,
        "condition": condition,
        "run_label": record.get("run_label"),
        "grounding": record.get("grounding"),
        "grounding_inferred": record.get("grounding_inferred"),
        "mode": "single" if "single" in str(output_path) else "batch",
        "status": record.get("status", "unknown"),
        "params": {
            "provider": record.get("provider"),
            "model": record.get("model"),
            "n_sample": record.get("n_sample_target"),
            "seed": record.get("seed"),
            "oversample_pool": record.get("oversample_pool"),
            "n_candidates_after_token_filter": record.get("n_candidates_after_token_filter"),
            "top_k": record.get("top_k"),
            "n_anchor": record.get("n_anchor"),
            "n_semantic_expansion": record.get("n_semantic_expansion"),
            "require_citation": record.get("require_citation"),
            # Was silently dropped before -- present in run_history.jsonl for
            # B/C (see engine_service.py) since it was first wired, but never
            # surfaced here, so Compare/History always showed "--" for it
            # regardless of what was actually used.
            "log_full_candidates": record.get("log_full_candidates"),
            "index_pool": record.get("index_pool"),
            # Condition B retrieval corpus (reports/b_corpus_parity.md): "kg_answers"
            # or "legacy_sample"; absent on runs from before the KG corpus existed
            # (all of them legacy_sample).
            "corpus": record.get("corpus"),
            "corpus_cache_key": record.get("corpus_cache_key"),
            # per-query leakage exclusion mode (llm/common/leakage.py); absent on
            # runs before Amendment 8, which all used the thread-level exclusion
            "leakage_mode": record.get("leakage_mode"),
            "fusion_mode": record.get("fusion_mode"),
            "fusion_w_path_trust": record.get("fusion_w_path_trust"),
            "fusion_w_intrinsic": record.get("fusion_w_answer_intrinsic_trust"),
            "semantic_expansion_trust_cap": record.get("semantic_expansion_trust_cap"),
            "enable_semantic_expansion": record.get("enable_semantic_expansion"),
            "n_low_level": record.get("n_low_level"),
            "n_high_level": record.get("n_high_level"),
            "require_grounding": record.get("require_grounding"),
            # "v1 (inferred)" only when reliably inferable from run_started_at
            # vs. PROMPT_V2_CUTOFF above -- never guessed otherwise ("--").
            "prompt_version": _infer_version(record, "prompt_version"),
            "d_retrieval_version": (
                _infer_version(record, "d_retrieval_version", C_D_RETRIEVAL_FIX_CUTOFF) if condition == "D" else None
            ),
            "c_retrieval_version": (
                _infer_version(record, "c_retrieval_version", C_D_RETRIEVAL_FIX_CUTOFF) if condition == "C" else None
            ),
            # C-noTrust ablation flag (absent/None for every other run)
            "binary_trust": bool(record.get("binary_trust")) if condition == "C" else None,
            "vote_trust": bool(record.get("vote_trust")) if condition == "C" else None,
            "net_score_filter": (record.get("net_score_filter")
                                 if condition == "C" and (record.get("binary_trust") or record.get("vote_trust")) else None),
            "variant": derive_variant(condition, record),
        },
        "created_at": started_at,
        "started_at": started_at,
        "finished_at": finished_at,
        "progress": {"current": record.get("n_processed", 0), "total": record.get("n_sample_target", 0)},
        "results": results,
        "summary": summary,
        "error": None if record.get("status") != "failed" else "See condition logs for details.",
        "output_path": output_path,
        "judge_evaluations": judge_lookup_service.get_judge_evaluations_for_input(output_path) if output_path else [],
    }


def get_history_result_detail(history_id: str, question_id: int) -> dict[str, Any] | None:
    detail = get_history_detail(history_id)
    if not detail or not detail.get("output_path"):
        return None
    output_path = resolve_output_path(detail["output_path"], history_id.split("-", 1)[0])
    if output_path is None:
        return None
    with open(output_path) as f:
        for line in f:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if record.get("question_id") == question_id:
                record["judge_results"] = judge_lookup_service.get_judge_results_for_question(
                    detail["output_path"], question_id,
                )
                return record
    return None


def delete_history_record(history_id: str) -> bool:
    """Remove one record from its condition's run_history.jsonl (rewrite the
    file without that line). Deliberately leaves the underlying results
    .jsonl (output_path) untouched -- this deletes the "transaction log"
    entry, which is what the History UI lists, not the raw experiment data
    itself, so a delete here can never lose the actual per-question results
    on disk. Returns False if the record/condition wasn't found."""
    condition = history_id.split("-", 1)[0]
    if condition not in HISTORY_PATHS:
        return False
    path = HISTORY_PATHS[condition]
    if not path.exists():
        return False

    kept_lines = []
    found = False
    with open(path) as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError:
                kept_lines.append(line if line.endswith("\n") else line + "\n")
                continue
            record.setdefault("condition", condition)
            if _history_id(condition, record) == history_id:
                found = True
                continue
            kept_lines.append(line if line.endswith("\n") else line + "\n")

    if not found:
        return False

    with open(path, "w") as f:
        f.writelines(kept_lines)
    return True


def total_pages(total: int, page_size: int) -> int:
    return max(1, math.ceil(total / page_size))


# ---------------------------------------------------------------------
# Phase 3 -- sample-consistency check for History -> Compare. The whole
# point of a paired comparison (this thesis's design) is that every
# condition evaluated the SAME question_ids -- this answers "did it
# actually?" directly from the result files, instead of trusting that
# seed/oversample_pool were entered identically (Phase 1/2 make that
# easier to get right, but this is the check that PROVES it per comparison).
# ---------------------------------------------------------------------

# (output_path -> (mtime, [question_id, ...])), process-lifetime, invalidated
# by mtime so a re-run of the same file (resume/force) is picked up.
#
# Reads the TOP-LEVEL "question_id" via json.loads(line)["question_id"] --
# NOT a regex over the raw line. A regex matching the first `"question_id":`
# substring would rely on it always being the first key in the dict, which
# is true of every condition script's record={...} literal TODAY but is not
# a contract anything enforces, and every record ALSO has one or more
# NESTED "question_id" keys inside retrieved_context items (a different
# field entirely -- the source thread id of that retrieved chunk, not the
# question being evaluated). A regex is one refactor away from silently
# reading the wrong number. json.loads() costs more per line than a regex
# would, but correctness here matters more than the difference at n<=384.
_QID_CACHE: dict[str, tuple[float, list[int]]] = {}


def _read_question_ids_cached(output_path: str) -> list[int]:
    path = resolve_output_path(output_path)
    if path is None:
        return []
    mtime = path.stat().st_mtime
    cached = _QID_CACHE.get(output_path)
    if cached is not None and cached[0] == mtime:
        return cached[1]

    ids: list[int] = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            qid = record.get("question_id")
            if qid is not None:
                ids.append(int(qid))
    _QID_CACHE[output_path] = (mtime, ids)
    return ids


def compute_sample_consistency(history_ids: list[str]) -> dict[str, Any]:
    """`sample_consistency`:
      - "identical"     : every run's question_id SET is exactly the same.
      - "subset_nested"  : not identical, but every run's set is a subset of
        the largest run's set (nested sampling -- e.g. an n=10 pilot inside
        the planned n=384 sample). Also reports `is_exact_prefix`: whether
        each smaller run's question_ids, IN ORDER, equal the first N
        entries of the largest run's question_ids (true nested sampling,
        not just "happens to be a subset").
      - "different"      : at least one run has a question_id the others
        (or the largest run) don't -- NOT a valid paired comparison.
    Runs whose output_path is missing/unreadable are silently excluded from
    the returned `runs` list (not fatal) -- fewer than 2 resolvable runs
    yields "different" with a `note` explaining why, so a caller always gets
    a directly-usable verdict rather than a crash.
    """
    runs: list[dict[str, Any]] = []
    for hid in history_ids:
        detail = get_history_detail(hid)
        if not detail or not detail.get("output_path"):
            continue
        qids = _read_question_ids_cached(detail["output_path"])
        runs.append({
            "history_id": hid,
            "condition": detail.get("condition"),
            "n": len(qids),
            "_question_ids": qids,
        })

    if len(runs) < 2:
        return {
            "sample_consistency": "different",
            "runs": [{k: v for k, v in r.items() if k != "_question_ids"} for r in runs],
            "intersection_size": len(runs[0]["_question_ids"]) if runs else 0,
            "is_exact_prefix": None,
            "note": "Fewer than 2 runs had a readable output_path -- cannot compare.",
        }

    sets = [set(r["_question_ids"]) for r in runs]
    intersection = set.intersection(*sets)
    identical = all(s == sets[0] for s in sets)

    is_exact_prefix = None
    if identical:
        consistency = "identical"
    else:
        largest_set = max(sets, key=len)
        nested = all(s <= largest_set for s in sets)
        if nested:
            consistency = "subset_nested"
            by_size = sorted(runs, key=lambda r: r["n"])
            largest_run = by_size[-1]
            is_exact_prefix = all(
                r["_question_ids"] == largest_run["_question_ids"][: r["n"]] for r in by_size[:-1]
            )
        else:
            consistency = "different"

    return {
        "sample_consistency": consistency,
        "runs": [{k: v for k, v in r.items() if k != "_question_ids"} for r in runs],
        "intersection_size": len(intersection),
        "is_exact_prefix": is_exact_prefix,
    }
