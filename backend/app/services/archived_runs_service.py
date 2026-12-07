"""logs/archived_runs.jsonl -- run_history entries archived from the dashboard WITHOUT moving any file.

The pre-official archive (2026-10-19) moved files into results/_archive/. An entry listed here is treated the same
way in History (marked archived, listed only behind the "Show archive" toggle, still reachable by id), but its
generation / judge files stay where they are, so every script that reads them by path keeps working.
run_history.jsonl is never rewritten. Append-only, like superseded_runs.jsonl.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
ARCHIVED_RUNS_PATH = REPO_ROOT / "logs" / "archived_runs.jsonl"


def load_archived_run_ids() -> set[str]:
    if not ARCHIVED_RUNS_PATH.exists():
        return set()
    ids: set[str] = set()
    with open(ARCHIVED_RUNS_PATH) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                ids.add(json.loads(line)["run_id"])
            except Exception:
                continue
    return ids


def mark_archived(run_id: str, condition: str, reason: str, **extra: Any) -> None:
    """Appends one record -- never overwrites/removes an existing one."""
    ARCHIVED_RUNS_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {"run_id": run_id, "condition": condition, "reason": reason,
              "archived_at": datetime.now(timezone.utc).isoformat(), **extra}
    with open(ARCHIVED_RUNS_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")
