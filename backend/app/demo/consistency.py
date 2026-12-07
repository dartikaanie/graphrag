"""Judge consistency: the hallucination panel repeated three times on the frozen answers ("penilaian ke-1/2/3").

Read-only, no recomputation of the aggregates: every figure comes from results/judge_consistency/analysis_3runs/
(the CSVs behind LAPORAN_KONSISTENSI_JUDGE.md), so the dashboard matches the report exactly.
Penilaian ke-1 = the official panel (06_hasil/2_judge/...), ke-2/ke-3 = results/judge_consistency/run_2, run_3.
run_4 (incomplete, not in the analysis) is never read.
"""

from __future__ import annotations

import csv
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.demo import records as rec_mod

REPO_ROOT = rec_mod.REPO_ROOT
JC_DIR = REPO_ROOT / "results" / "judge_consistency"
ANALYSIS = JC_DIR / "analysis_3runs"
REPEATS = (2, 3)                       # run_4 deliberately excluded
UNITS = ("panel", "llama", "deepseek", "qwen3-235b")

# dashboard condition key <-> name used in the consistency analysis / file name
CELL = {"A": "A", "B-vec": "B-Vec", "B-Acc": "B-Acc", "C-Acc": "C-Acc", "C-Acc+Vote": "C-Acc+Vote"}
CELL_FILE = {"A": "A", "B-vec": "B-Vec", "B-Acc": "B-Acc", "C-Acc": "C-Acc", "C-Acc+Vote": "C-AccplusVote"}
TO_KEY = {v: k for k, v in CELL.items()}


def _csv(name: str) -> list[dict[str, str]]:
    path = ANALYSIS / name
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _f(v: str | None) -> float | None:
    try:
        return None if v in (None, "") else float(v)
    except ValueError:
        return None


def _pct(v: float | None) -> float | None:
    """Fraction -> percent with one decimal, round half up (same rule as the rest of the dashboard)."""
    if v is None:
        return None
    from decimal import ROUND_HALF_UP, Decimal
    return float((Decimal(repr(v)) * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def available() -> bool:
    return (ANALYSIS / "rates.csv").exists()


def summary() -> dict[str, Any]:
    """Per condition and unit (panel + each judge): HR at penilaian ke-1/2/3, mean, min-max, run-1 minus mean,
    label stability and Fleiss kappa across the three; plus the per-penilaian ordering and Kendall tau."""
    rates = _csv("rates.csv")
    summ = {(r["cell"], r["unit"]): r for r in _csv("summary.csv")}
    out: dict[str, Any] = {"available": bool(rates), "units": list(UNITS), "conditions": []}
    for key, cell in CELL.items():
        per_unit = {}
        for unit in UNITS:
            runs = sorted((r for r in rates if r["cell"] == cell and r["unit"] == unit), key=lambda r: int(r["run"]))
            if not runs:
                continue
            s = summ.get((cell, unit), {})
            mean = _f(s.get("rate_mean"))
            run1 = _f(runs[0]["rate"])
            per_unit[unit] = {
                "runs": [{"penilaian": int(r["run"]), "hr_pct": _pct(_f(r["rate"])), "hallucinated": int(r["hallucinated"]),
                          "denominator": int(r["denominator"]), "abstain": int(r["abstain"])} for r in runs],
                "mean_pct": _pct(mean), "min_pct": _pct(_f(s.get("rate_min"))), "max_pct": _pct(_f(s.get("rate_max"))),
                "run1_minus_mean_pp": (round((run1 - mean) * 100, 1) if run1 is not None and mean is not None else None),
                "items_same_label": int(s["items_same_label_4class"]) if s.get("items_same_label_4class") else None,
                "n_items": int(s["n_items"]) if s.get("n_items") else None,
                "pct_same_label": _pct(_f(s.get("pct_same_label_4class"))),
                "kappa_4class": _f(s.get("kappa_4class")), "kappa_3class": _f(s.get("kappa_3class")),
            }
        out["conditions"].append({"key": key, "units": per_unit})
    out["ordering"] = [{"unit": r["unit"], "penilaian": int(r["run"]),
                        "order": [TO_KEY.get(c.strip(), c.strip()) for c in r["order_low_to_high"].split("<")]}
                       for r in _csv("ordering.csv")]
    out["kendall_tau"] = [{"unit": r["unit"], "ordering": r["ordering"], "tau_mean": _f(r["tau_mean"]),
                           "tau_1_2": _f(r["tau_1_2"]), "tau_1_3": _f(r["tau_1_3"]), "tau_2_3": _f(r["tau_2_3"])}
                          for r in _csv("extra_T5_kendall_tau.csv")]
    out["source"] = "results/judge_consistency/analysis_3runs (LAPORAN_KONSISTENSI_JUDGE.md)"
    return out


# ---------------------------------------------------------------- per item (record detail page)

@lru_cache(maxsize=16)
def _repeat_labels(condition_key: str, repeat: int, mtime: float) -> dict[int, dict[str, str]]:
    path = JC_DIR / f"run_{repeat}" / f"{CELL_FILE[condition_key]}.jsonl"
    out: dict[int, dict[str, str]] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("parse_ok") and not r.get("call_failed") and r.get("label"):
                out.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r["label"]  # last usable record wins
    return out


def item_labels(condition_key: str, question_id: int) -> dict[str, Any] | None:
    """Labels of one official record at penilaian ke-1/2/3: per judge and the 2-of-3 panel label."""
    if condition_key not in CELL:
        return None
    from app.demo.evaluation import panel_aggregate

    rows = []
    ev = rec_mod.stored_evaluation(condition_key, question_id, "official")
    first = {k: v["label"] for k, v in ev["halluc"]["judges"].items()}
    rows.append({"penilaian": 1, "judges": first, "panel": ev["halluc"]["panel"]["panel_label"]})
    for rep in REPEATS:
        path = JC_DIR / f"run_{rep}" / f"{CELL_FILE[condition_key]}.jsonl"
        if not path.exists():
            continue
        labs = _repeat_labels(condition_key, rep, path.stat().st_mtime).get(int(question_id), {})
        panel = panel_aggregate(labs)["panel_label"] if len(labs) >= 2 else (next(iter(labs.values())) if labs else None)
        rows.append({"penilaian": rep, "judges": labs, "panel": panel})
    panels = [r["panel"] for r in rows if r["panel"]]
    return {"rows": rows, "stable": len(panels) == 3 and len(set(panels)) == 1,
            "n_penilaian": len(rows)}
