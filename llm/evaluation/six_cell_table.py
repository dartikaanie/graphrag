"""Result table of the vector / graph x (no trust, Acc, Acc+vote) comparison, A as a separate reference row.

    python3 llm/evaluation/six_cell_table.py [--spec specs.json] [--out-dir results/six_cell_table] [--n-boot 10000] [--allow-missing]

                 | no trust | Acc     | Acc+vote
        vector   | B        | B-Acc   | B-Acc+Vote
        graph    | C-0      | C-Acc   | C-Acc+Vote           (A: reference row)

Every cell shows its value and the difference to B with a 95 % paired-bootstrap interval. Read-only; no API call.

Metrics = the ones already used in this project (llm/evaluation/main_cells_report.py): panel (2-of-3) hallucination rate excluding
ABSTAIN and with ABSTAIN as failure, ABSTAIN rate, faithfulness and citation support (micro, claims pooled over the 3 judges),
valid-citation rate, answer relevance (mean panel score), context relevance (share of questions with >= 1 RELEVANT item, mean
item panel score) and mean cosine similarity of the answer to the accepted answer.

Paired bootstrap: the questions are the resampling unit and are resampled jointly for the cell and B (same indices), so the
pairing is kept. Every metric is a ratio of sums over questions (numerator/denominator per question; a question without a usable
label has denominator 0), which makes rates, claim-level micro rates and means one code path. Percentile interval, seed 42.
The pairing is on the questions both runs have; a metric is skipped (n/a) when a part of its panel is missing.

NOTE: Amendment 20 made main_cells_report.py descriptive only (no intervals). This table is a separate, requested analysis and
leaves that report untouched.

Specs: A, B, C-Acc, C-Acc+Vote come from the run registry. Cells that are not (yet) registered are given with --spec, a JSON
file {"C-0": {"cond": "C", "run_file": ..., "hall_files": [...], "ansrel_files": [...], "ctxrel_files": [...]}, ...}; a spec of
the same label overrides the registry.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import main_cells_report as mcr  # noqa: E402
import official_report as orp  # noqa: E402
import secondary_panel as sp  # noqa: E402
from judge_binary import CATEGORY_ABSTAIN, CATEGORY_HALLUCINATED, CATEGORY_NOT_HALLUCINATED, category_of  # noqa: E402
from judge_panel_aggregate import aggregate_labels, panel_category  # noqa: E402

GRID = [("vector", ["B", "B-Acc", "B-Acc+Vote"]), ("graph", ["C-0", "C-Acc", "C-Acc+Vote"])]
COLS = ["no trust", "Acc", "Acc+vote"]
ALL_CELLS = ["A"] + [c for _, row in GRID for c in row]
METRICS = [  # key, label, "higher is better"?
    ("halluc_excl_abstain", "Hallucination rate (excl. ABSTAIN)", False),
    ("halluc_abstain_failed", "Hallucination rate (ABSTAIN = failure)", False),
    ("abstain_rate", "ABSTAIN rate", None),
    ("faithfulness", "Faithfulness (micro)", True),
    ("citation_support", "Citation support (micro)", True),
    ("valid_citation", "Answers with a valid citation", True),
    ("ansrel", "Answer relevance (mean panel score)", True),
    ("ctxrel_any", "Questions with >=1 RELEVANT context item", True),
    ("ctxrel_mean", "Context relevance (mean item panel score)", True),
    ("cosine", "Cosine similarity to accepted answer (mean)", True),
]


# ---------------------------------------------------------------------------
# Per-question units: {metric: {question_id: (numerator, denominator)}}
# ---------------------------------------------------------------------------

def _hall_units(answers, hall_recs) -> dict:
    by_q: dict = {}
    for r in hall_recs:
        by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    out = {k: {} for k in ("halluc_excl_abstain", "halluc_abstain_failed", "abstain_rate", "faithfulness", "citation_support")}
    for a in answers:
        q = int(a["question_id"])
        recs = by_q.get(q, {})
        labels = {j: (recs[j]["label"] if j in recs and category_of(recs[j]) is not None else None) for j in orp.JUDGES}
        cat = panel_category(aggregate_labels(labels, orp.PANEL_ID)["panel_label"])
        h, ok, ab = cat == CATEGORY_HALLUCINATED, cat == CATEGORY_NOT_HALLUCINATED, cat == CATEGORY_ABSTAIN
        out["halluc_excl_abstain"][q] = (int(h), int(h or ok))
        out["halluc_abstain_failed"][q] = (int(h or ab), int(h or ok or ab))
        out["abstain_rate"][q] = (int(ab), int(h or ok or ab))
        fy = fn = cy = cn = 0  # same denominators as official_report.claim_stats, claims pooled over the judges
        for r in recs.values():
            if orp.is_unusable(r) or not r.get("answer_attempted"):
                continue
            for cl in r.get("claims") or []:
                sup = str(cl.get("supported_by_context") or "").upper()
                if sup in ("YES", "NO"):
                    fn += 1
                    fy += sup == "YES"
                cs = str(cl.get("cited_item_supports") or "").upper()
                if cs in ("YES", "NO"):
                    cn += 1
                    cy += cs == "YES"
        out["faithfulness"][q] = (fy, fn)
        out["citation_support"][q] = (cy, cn)
    return out


def _secondary_panel(metric: str, spec: dict, files: list) -> list[dict]:
    runs = {spec["cond"]: (spec["cond"], str(spec["run_file"]))}
    expected = sp.expected_keys(metric, runs)
    recs, seen = [], set()
    for f in files:
        for r in sp.sm._read_tolerant(Path(f)):
            k = (sp.key_of(r, metric), r.get("judge_id"))
            if sp.key_of(r, metric) in expected and k not in seen and r.get("parse_ok") and r.get("label") is not None:
                seen.add(k)
                recs.append(r)
    return sp.build_panel_records(metric, recs, expected)


def _ansrel_units(spec: dict, files: list) -> dict:
    panel = _secondary_panel("ansrel", spec, files)
    return {"ansrel": {int(p["key"][1]): ((p["panel_score"], 1) if p["panel_score"] is not None else (0, 0)) for p in panel}}


def _ctxrel_units(spec: dict, files: list) -> dict:
    score = {tuple(p["key"]): p["panel_score"] for p in _secondary_panel("ctxrel", spec, files)}
    label = {tuple(p["key"]): p["panel_label"] for p in _secondary_panel("ctxrel", spec, files)}
    any_rel, mean = {}, {}
    for q, keys in mcr.ctx_items_by_question(spec["run_file"]).items():
        keys = list(keys)
        decided = [k for k in keys if score.get(k) is not None]
        mean[int(q)] = (sum(score[k] for k in decided), len(decided))
        any_rel[int(q)] = (int(any(label.get(k) == "RELEVANT" for k in keys)), 1) if len(decided) == len(keys) else (0, 0)
    return {"ctxrel_any": any_rel, "ctxrel_mean": mean}


def cell_units(spec: dict) -> dict:
    answers = mcr._read(spec["run_file"])
    units: dict = {"cosine": {int(a["question_id"]): (float(a["cosine_similarity"]), 1)
                              for a in answers if a.get("cosine_similarity") is not None}}
    if any(a.get("has_valid_citation") is not None for a in answers):
        units["valid_citation"] = {int(a["question_id"]): (int(bool(a["has_valid_citation"])), 1)
                                   for a in answers if a.get("has_valid_citation") is not None}
    target = mcr._canon(spec["run_file"])
    hall = [r for f in spec.get("hall_files", []) for r in mcr._read(f)
            if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
            and mcr._canon(r.get("source_file", "")) == target]
    if hall:
        units.update(_hall_units(answers, hall))
    ans_files = [f for f in spec.get("ansrel_files", []) if mcr.archive_paths.resolve(f).exists()]
    if ans_files:
        units.update(_ansrel_units(spec, ans_files))
    if spec["cond"] != "A":
        ctx_files = [f for f in spec.get("ctxrel_files", []) if mcr.archive_paths.resolve(f).exists()]
        if ctx_files:
            units.update(_ctxrel_units(spec, ctx_files))
    return units


# ---------------------------------------------------------------------------
# Paired bootstrap
# ---------------------------------------------------------------------------

def _ratio(units: dict, qs: list) -> float | None:
    num = sum(units[q][0] for q in qs)
    den = sum(units[q][1] for q in qs)
    return num / den if den else None


def paired_bootstrap(cell: dict, base: dict, n_boot: int = 10000, seed: int = 42, level: float = 0.95) -> dict | None:
    """cell, base: {question_id: (num, den)}. Estimates on the questions both have; diff = cell - base."""
    qs = sorted(set(cell) & set(base))
    if not qs:
        return None
    v, b = _ratio(cell, qs), _ratio(base, qs)
    if v is None or b is None:
        return None
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        s = [qs[rng.randrange(len(qs))] for _ in qs]
        x, y = _ratio(cell, s), _ratio(base, s)
        if x is not None and y is not None:
            diffs.append(x - y)
    diffs.sort()
    lo = diffs[int((1 - level) / 2 * len(diffs))]
    hi = diffs[min(len(diffs) - 1, int((1 + level) / 2 * len(diffs)))]
    return {"n": len(qs), "value": v, "base": b, "diff": v - b, "ci_low": lo, "ci_high": hi, "n_boot": len(diffs)}


def build_table(units: dict, n_boot: int = 10000, seed: int = 42) -> dict:
    """units: cell -> metric -> {q: (num, den)}. Returns {metric: {cell: result or None}}."""
    out: dict = {}
    for key, _label, _hi in METRICS:
        out[key] = {}
        base = units.get("B", {}).get(key)
        for cell, u in units.items():
            if key not in u:
                out[key][cell] = None
                continue
            if cell == "B" or base is None:
                qs = sorted(u[key])
                val = _ratio(u[key], qs)
                out[key][cell] = {"n": len(qs), "value": val, "base": val if cell == "B" else None, "diff": None}
            else:
                out[key][cell] = paired_bootstrap(u[key], base, n_boot, seed)
    return out


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def _fmt(res, pct: bool = True) -> str:
    if res is None:
        return "n/a"
    f = (lambda x: f"{100 * x:.1f}") if pct else (lambda x: f"{x:.3f}")
    s = f(res["value"]) + ("%" if pct else "")
    if res.get("diff") is not None:
        d = (lambda x: f"{100 * x:+.1f}") if pct else (lambda x: f"{x:+.3f}")
        s += f" ({d(res['diff'])}; {d(res['ci_low'])}..{d(res['ci_high'])})"
    return s


def to_markdown(table: dict, n_boot: int) -> str:
    lines = ["# vector / graph x trust: result table", "",
             "Cell = value (difference to B; 95 % paired-bootstrap interval, %-points; scores in score units). "
             f"Bootstrap: {n_boot} resamples of the questions, same indices for the cell and B, seed 42.", ""]
    for key, label, hi in METRICS:
        pct = key not in ("ansrel", "ctxrel_mean", "cosine")
        arrow = {True: "higher is better", False: "lower is better", None: "descriptive"}[hi]
        lines += [f"## {label} ({arrow})", "", "| | " + " | ".join(COLS) + " |", "|---|---|---|---|"]
        for name, row in GRID:
            lines.append(f"| {name} | " + " | ".join(_fmt(table[key].get(c), pct) for c in row) + " |")
        lines += ["", f"Reference A: {_fmt(table[key].get('A'), pct)}", ""]
    return "\n".join(lines)


def load_specs(spec_path: str | None) -> dict:
    specs = {}
    try:
        specs.update(mcr.specs_from_registry())
    except Exception as e:  # registry unavailable: only the explicit spec file is used
        print(f"[warn] registry specs not available: {e}")
    if spec_path:
        specs.update(json.loads(Path(spec_path).read_text()))
    return specs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec")
    ap.add_argument("--out-dir", default=str(REPO_ROOT / "results" / "six_cell_table"))
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--allow-missing", action="store_true")
    args = ap.parse_args(argv)
    specs = load_specs(args.spec)
    missing = [c for c in ALL_CELLS if c not in specs]
    if missing and not args.allow_missing:
        print(f"[ERROR] no run for {missing} (use --allow-missing to leave them as n/a)")
        return 2
    units = {c: cell_units(specs[c]) for c in ALL_CELLS if c in specs}
    if "B" not in units:
        print("[ERROR] B is the paired baseline and must be present")
        return 2
    table = build_table(units, args.n_boot)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "six_cell_table.json").write_text(json.dumps(table, indent=1, default=str))
    md = to_markdown(table, args.n_boot)
    (out / "six_cell_table.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
