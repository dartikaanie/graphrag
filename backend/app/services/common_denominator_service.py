"""Read-only dashboard view of the common-denominator hallucination analysis (llm/evaluation/common_denominator_report.py).

The computation is imported, not duplicated. Inputs are the explicit paths the report itself uses: the registry
(results/run_registry.json) and, from it, the four run files and the hallucination panel files. Nothing is written.

If results/common_denominator_report.json exists, is newer than every file it depends on and carries every field this view
needs, it is returned as saved ("source": "saved"). Otherwise the numbers are recomputed in memory ("source": "recomputed",
with the reason in "stale_reason"). Conditions: A, B, C-Acc, C-Acc+Vote only.
"""

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
EVAL_DIR = REPO_ROOT / "llm" / "evaluation"
for _p in (EVAL_DIR, REPO_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

SAVED_JSON = REPO_ROOT / "results" / "common_denominator_report.json"
REGISTRY_JSON = REPO_ROOT / "results" / "run_registry.json"
REQUIRED_KEYS = ("S", "excluded_questions", "abstain_counts", "abstain_overlap", "S_panel", "S_per_judge",
                 "previous_rate_full_set", "c_acc_vs_c_acc_vote_on_S")
NOTE = "S = questions not ABSTAIN in B, C-Acc and C-Acc+Vote. Descriptive only."


def _mtime(p: Path) -> float | None:
    try:
        return p.stat().st_mtime
    except OSError:
        return None


def _absolute(specs: dict) -> dict:
    """Registry paths are repo-relative; make them independent of the server's working directory."""
    def ab(p):
        return str(p) if Path(str(p)).is_absolute() else str(REPO_ROOT / str(p))

    return {lab: {**spec, "run_file": ab(spec["run_file"]), "hall_files": [ab(f) for f in spec.get("hall_files", [])]}
            for lab, spec in specs.items()}


def _dependencies(specs: dict) -> list[Path]:
    from llm import archive_paths

    deps = [REGISTRY_JSON]
    for spec in specs.values():
        deps.append(archive_paths.resolve(spec["run_file"]))
        deps += [archive_paths.resolve(f) for f in spec.get("hall_files", [])]
    return deps


def _run_ids(specs: dict, registry: dict) -> dict[str, dict[str, str | None]]:
    """label -> {run_id, registry_run_id, run_file}. `run_id` is History's history_id (what the Compare page selects), found by the
    run file's name (it carries the config hash); `registry_run_id` is the registry's own id, which differs."""
    from app.services import history_service

    def key(p):
        q = Path(str(p))
        return str((q if q.is_absolute() else REPO_ROOT / q).resolve())

    reg = {key(e["files"]["output"]): e["run_id"]
           for e in registry["runs"] if e.get("kind") == "generation" and "output" in (e.get("files") or {})}
    items, _ = history_service.list_history(None, None, None, page=1, page_size=100000, show_superseded=True,
                                            include_archive=True, show_dev=True)
    by_name: dict[str, list[dict]] = {}
    for it in items:
        by_name.setdefault(Path(str(it.get("output_path") or "")).name, []).append(it)
    out = {}
    for lab, spec in specs.items():
        cands = by_name.get(Path(spec["run_file"]).name, [])
        cands = [c for c in cands if not c.get("is_dev")] or cands
        out[lab] = {"run_id": cands[0]["history_id"] if cands else None,
                    "registry_run_id": reg.get(key(spec["run_file"])), "run_file": str(spec["run_file"])}
    return out


def common_denominator(saved_json: Path | None = None, registry_path: Path | None = None) -> dict[str, Any]:
    import common_denominator_report as cdr
    import main_cells_report as mcr
    from llm import run_registry as rr

    saved_json = Path(saved_json or SAVED_JSON)
    registry = rr.load(registry_path)
    specs = _absolute(mcr.specs_from_registry(registry))
    missing = [lab for lab in cdr.LABELS if lab not in specs]
    if missing:
        return {"available": False, "reason": f"no run found in the registry for {missing}", "note": NOTE}
    runs = _run_ids(specs, registry)

    reason = None
    saved_t = _mtime(saved_json)
    if saved_t is None:
        reason = "results/common_denominator_report.json is missing"
    else:
        newer = [p.name for p in _dependencies(specs) if (_mtime(p) or 0) > saved_t]
        if newer:
            reason = f"saved JSON is older than: {', '.join(sorted(set(newer)))}"
        else:
            try:
                rep = json.loads(saved_json.read_text())
            except (OSError, json.JSONDecodeError):
                rep, reason = None, "saved JSON could not be read"
            else:
                if any(k not in rep for k in REQUIRED_KEYS):
                    reason = "saved JSON lacks fields this view needs (re-run common_denominator_report.py to refresh it)"
    if reason is None:
        return {"available": True, "source": "saved", "stale_reason": None, "runs": runs, "note": NOTE, **rep}
    rep = cdr.build(specs)
    return {"available": True, "source": "recomputed", "stale_reason": reason, "runs": runs, "note": NOTE, **rep}
