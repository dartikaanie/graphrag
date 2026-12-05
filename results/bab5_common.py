"""bab5_common.py -- shared loader for results/bab5_fill_in_v2.py (read-only; no API call, no generation, no judging).

Conditions: A, B, D = official runs (registry status `official`); C = c_retrieval v5, alpha 0.25 (post-hoc cell R10,
results/c_v2_posthoc_test + results/posthoc_cv2_panel).
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "llm" / "evaluation", ROOT, ROOT / "llm" / "c_graphrag"):
    sys.path.insert(0, str(p))

import official_report as O  # noqa: E402
from judge_binary import (CATEGORY_ABSTAIN as ABS, CATEGORY_HALLUCINATED as HAL,  # noqa: E402
                          CATEGORY_NOT_HALLUCINATED as NOH, category_of, severity_of)
from judge_panel_aggregate import aggregate_labels, panel_category  # noqa: E402

CONDS = ("A", "B", "C", "D")
JUDGES = O.JUDGES
RES = ROOT / "llm" / "evaluation" / "results"
C_DIR = ROOT / "results" / "c_v2_posthoc_test"
C_FILE = C_DIR / "condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl"
C_PANEL = ROOT / "results" / "posthoc_cv2_panel" / "panel_posthoc_cv2.jsonl"
SEC = ROOT / "results" / "official_secondary_panel"
SECP = ROOT / "results" / "posthoc_cv2_panel"


def jl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT))


def nlines(p):
    with open(p, "rb") as f:
        return sum(1 for _ in f)


reg = json.load(open(ROOT / "results" / "run_registry.json"))
gen = {r["condition"]: r for r in reg["runs"] if r["status"] == "official" and r["kind"] == "generation"}
sample = json.load(open(ROOT / "llm" / "sample_ids" / "test_ids_v1.json"))
CELL = {"A": "R1", "B": "R3", "D": "R9"}

FILES = {}
for c in "ABD":
    FILES[c] = dict(run=ROOT / gen[c]["files"]["output"], manifest=ROOT / gen[c]["files"]["manifest"],
                    judge=RES / f"panel_official_{CELL[c]}_judge-v2.3.jsonl",
                    panel=RES / f"panel_official_{CELL[c]}_judge-v2.3_panel.jsonl")
FILES["C"] = dict(run=C_FILE, manifest=Path(str(C_FILE) + ".manifest.json"), judge=C_PANEL,
                  panel=SECP / "panel_posthoc_cv2_panel.jsonl")

D = {}
for c in CONDS:
    f = FILES[c]
    ans = jl(f["run"])
    ans_by_q = {int(a["question_id"]): a for a in ans}
    judge = jl(f["judge"])
    by_q = defaultdict(dict)
    for r in judge:
        by_q[int(r["question_id"])][r["judge_id"]] = r
    qids = sorted(ans_by_q)
    cats, plabels, jcat = {}, {}, {j: {} for j in JUDGES}
    for q in qids:
        recs = by_q.get(q, {})
        for j in JUDGES:
            jcat[j][q] = category_of(recs[j]) if j in recs else None
        lab = {j: (recs[j]["label"] if j in recs and category_of(recs[j]) is not None else None) for j in JUDGES}
        plabels[q] = aggregate_labels(lab, O.PANEL_ID)
        cats[q] = panel_category(plabels[q]["panel_label"])
    D[c] = dict(ans=ans, ans_by_q=ans_by_q, judge=judge, by_q=by_q, qids=qids, cats=cats, plabels=plabels, jcat=jcat,
                man=json.load(open(f["manifest"])), files=f)

TEST_IDS = sorted(sample["ids"])


def ratio(a, b):
    return None if not b else a / b


def pct(x, d=1):
    return "n/a" if x is None else f"{100 * x:.{d}f}%".replace(".", ",")


def frac(n, d, dec=1):
    return f"{n}/{d} ({pct(ratio(n, d), dec)})" if d else f"{n}/{d}"


def num(x, d=3):
    return "n/a" if x is None else f"{x:.{d}f}".replace(".", ",")


def md_table(header, rows):
    out = ["| " + " | ".join(str(h) for h in header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def mcnemar_exact(b, c):
    from math import comb
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, p)
