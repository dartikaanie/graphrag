"""Read-only adapter over the existing T-series analysis (llm/evaluation/judge_consistency_extra*.py).

Imports the original modules without editing them. Their outputs are redirected away from
results/judge_consistency/analysis_3runs/ by rebinding the module-level OUT after import (nothing is written
unless a caller invokes a t-function; this adapter only calls the pure loaders and statistics).
"""
from __future__ import annotations
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVAL = REPO / "llm" / "evaluation"
for p in (EVAL, REPO):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import judge_consistency_extra as ex  # noqa: E402
import judge_consistency_analysis as an  # noqa: E402
import judge_consistency as jc  # noqa: E402
import judge_panel_aggregate as agg  # noqa: E402

REFERENCE_DIR = REPO / "results" / "judge_consistency" / "analysis_3runs"   # read-only regression references


def redirect_outputs(scratch: Path) -> None:
    """Point the original modules' output dir at a validation-specific directory."""
    scratch.mkdir(parents=True, exist_ok=True)
    ex.OUT = scratch
