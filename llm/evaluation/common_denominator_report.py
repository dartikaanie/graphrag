"""Hallucination rate on a common denominator: A, B, C-Acc, C-Acc+Vote ONLY (Amendment 20), counts and rates only.

    python3 llm/evaluation/common_denominator_report.py [--out-dir results]

Writes results/common_denominator_report.md and .json, and results/check_hallucinationRate_noAblasi_forAllCondition.md (the question
ids of S). Read-only; no API call; no run or panel file is changed.

S = the test question ids whose panel label (panel-v2, judge-v2.3, 2-of-3) is NOT ABSTAIN in ALL of B, C-Acc and C-Acc+Vote.
The rate on S is hallucinated (SEBAGIAN + PENUH) / |S|, the same denominator for every condition. A is reference only.
Runs and hallucination records come from the same explicit registry paths as main_cells_report.py. Descriptive only: no tests,
no intervals, no p-values.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import main_cells_report as mcr  # noqa: E402
import official_report as orp  # noqa: E402
from judge_panel_aggregate import aggregate_labels  # noqa: E402

from llm import archive_paths  # noqa: E402

JUDGES = orp.JUDGES
LABELS = ("A", "B", "C-Acc", "C-Acc+Vote")
GATE = ("B", "C-Acc", "C-Acc+Vote")           # the conditions whose ABSTAIN defines S
NON_ABSTAIN = ("FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH")
HALLUCINATED = ("HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH")
SHOWN = NON_ABSTAIN + ("ABSTAIN",)
CHECK_NAME = "check_hallucinationRate_noAblasi_forAllCondition.md"


def _ratio(x, n):
    return round(x / n, 4) if n else None


def _pct(x):
    return "n/a" if x is None else f"{100 * x:.2f}%"


def labels_per_question(spec: dict) -> tuple[list[dict], dict]:
    """(answers, {question_id: {"panel": label, judge: own label or None}}) for one run, from its hallucination records."""
    answers = mcr._read(spec["run_file"])
    target = mcr._canon(spec["run_file"])
    recs = [r for f in spec.get("hall_files", []) for r in mcr._read(f)
            if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
            and mcr._canon(r.get("source_file", "")) == target]
    by_q: dict = {}
    for r in recs:
        by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    out = {}
    for a in answers:
        q = int(a["question_id"])
        rr = by_q.get(q, {})
        own = {j: (rr[j]["label"] if j in rr and mcr.category_of(rr[j]) is not None else None) for j in JUDGES}
        out[q] = {"panel": aggregate_labels(own, orp.PANEL_ID)["panel_label"], **own}
    return answers, out


def table(labels: dict, qids, key: str) -> dict:
    """Counts of each label over `qids` using `labels[q][key]`, hallucinated count and rate = hallucinated / len(qids)."""
    c = Counter(labels[q][key] for q in qids)
    n = len(qids)
    hall = sum(c.get(k, 0) for k in HALLUCINATED)
    return {"n": n, **{k: c.get(k, 0) for k in SHOWN}, "other": n - sum(c.get(k, 0) for k in SHOWN),
            "hallucinated": hall, "rate_common_denominator": _ratio(hall, n)}


def previous_rate(labels: dict, key: str = "panel") -> dict:
    """Rate on the full set, excluding that condition's own ABSTAIN."""
    c = Counter(v[key] for v in labels.values())
    hall = sum(c.get(k, 0) for k in HALLUCINATED)
    denom = sum(c.get(k, 0) for k in NON_ABSTAIN)
    return {"n": len(labels), "abstain": c.get("ABSTAIN", 0), "hallucinated": hall, "denominator": denom,
            "rate_excluding_own_abstain": _ratio(hall, denom)}


def build(specs: dict) -> dict:
    missing = [l for l in LABELS if l not in specs]
    if missing:
        raise ValueError(f"no run found for {missing}")
    answers, labels = {}, {}
    for lab in LABELS:
        answers[lab], labels[lab] = labels_per_question(specs[lab])
    all_q = set(labels["B"])
    for lab in GATE:
        if set(labels[lab]) != all_q:
            raise ValueError(f"{lab}: question ids differ from B")
    abstain = {lab: {q for q, v in labels[lab].items() if v["panel"] == "ABSTAIN"} for lab in GATE}
    unresolved = {lab: sorted(q for q, v in labels[lab].items() if v["panel"] not in SHOWN) for lab in LABELS}
    excluded = set().union(*abstain.values()) | {q for lab in GATE for q in unresolved[lab]}
    S = sorted(all_q - excluded)
    b, c, v = abstain["B"], abstain["C-Acc"], abstain["C-Acc+Vote"]
    overlap = {"only_B": len(b - c - v), "only_C-Acc": len(c - b - v), "only_C-Acc+Vote": len(v - b - c),
               "B_and_C-Acc_only": len((b & c) - v), "B_and_C-Acc+Vote_only": len((b & v) - c),
               "C-Acc_and_C-Acc+Vote_only": len((c & v) - b), "all_three": len(b & c & v), "union": len(b | c | v)}
    in_a = set(labels["A"])
    s_a = [q for q in S if q in in_a]
    panel = {lab: table(labels[lab], S, "panel") for lab in LABELS}
    per_judge = {j: {lab: table(labels[lab], S, j) for lab in LABELS} for j in JUDGES}
    for t in (*panel.values(), *(x for d in per_judge.values() for x in d.values())):
        t["rate_common_denominator"] = _ratio(t["hallucinated"], len(S))
    prev = {lab: previous_rate(labels[lab]) for lab in LABELS}
    sset = set(S)
    cmp_ = mcr.compare_changed([a for a in answers["C-Acc"] if int(a["question_id"]) in sset],
                               {q: {"label": labels["C-Acc"][q]["panel"]} for q in S},
                               [a for a in answers["C-Acc+Vote"] if int(a["question_id"]) in sset],
                               {q: {"label": labels["C-Acc+Vote"][q]["panel"]} for q in S})
    excluded_questions = [{"question_id": q, "abstain_in": [lab for lab in GATE if q in abstain[lab]],
                           "unresolved_in": [lab for lab in GATE if q in unresolved[lab]]} for q in sorted(excluded)]
    return {"title": "Hallucination rate on a common denominator: A, B, C-Acc, C-Acc+Vote (descriptive; Amendment 20)",
            "n_test_questions": len(all_q), "n_S": len(S), "A_questions_in_S": len(s_a), "S": S,
            "excluded_questions": excluded_questions,
            "abstain_counts": {lab: len(abstain[lab]) for lab in GATE}, "abstain_overlap": overlap,
            "unresolved_panel_label": {lab: len(x) for lab, x in unresolved.items()},
            "S_panel": panel, "S_per_judge": per_judge, "previous_rate_full_set": prev, "c_acc_vs_c_acc_vote_on_S": cmp_}


def to_markdown(rep: dict) -> str:
    n = rep["n_S"]
    L = [f"# {rep['title']}", "",
         "- Descriptive only: raw counts and rates; nothing is tested or estimated.",
         "- Panel label = 2-of-3 of the three judges (panel-v2, judge-v2.3). A is reference only.",
         f"- S = test questions whose panel label is not ABSTAIN in all three of B, C-Acc and C-Acc+Vote. "
         f"Rate on S = (SEBAGIAN + PENUH) / {n} for every condition.", "",
         "## 1. The set S", "", f"|S| = **{n}** of {rep['n_test_questions']} test questions.", "",
         "| condition | ABSTAIN (questions excluded by it) |", "|---|---|"]
    L += [f"| {lab} | {k} |" for lab, k in rep["abstain_counts"].items()]
    o = rep["abstain_overlap"]
    L += ["", "Overlap of the three ABSTAIN sets (questions excluded from S):", "", "| region | questions |", "|---|---|"]
    L += [f"| {k.replace('_', ' ')} | {v} |" for k, v in o.items()]
    if any(rep["unresolved_panel_label"].values()):
        L += ["", f"Questions without a resolved panel label (also excluded from S): {rep['unresolved_panel_label']}"]
    hdr = "| condition | n | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | hallucinated | rate (hallucinated / |S|) |"
    sep = "|---|---|---|---|---|---|---|---|"

    def rows(d):
        return [f"| {lab} | {t['n']} | {t['FAKTUAL']} | {t['HALUSINASI_SEBAGIAN']} | {t['HALUSINASI_PENUH']} | {t['ABSTAIN']} | "
                f"{t['hallucinated']} | {_pct(t['rate_common_denominator'])} |" for lab, t in d.items()]

    L += ["", "## 2. Panel labels on S", "", hdr, sep, *rows(rep["S_panel"])]
    L += ["", "## 3. Per judge on S (each judge's own labels)"]
    for j in JUDGES:
        L += ["", f"**{j}**", "", hdr, sep, *rows(rep["S_per_judge"][j])]
    L += ["", "## 4. Previous rate vs common-denominator rate", "",
          "| condition | previous: hallucinated / (384 - own ABSTAIN) | previous rate | common-denominator rate (S) |", "|---|---|---|---|"]
    for lab in LABELS:
        p, t = rep["previous_rate_full_set"][lab], rep["S_panel"][lab]
        L.append(f"| {lab} | {p['hallucinated']} / {p['denominator']} (ABSTAIN {p['abstain']}) | {_pct(p['rate_excluding_own_abstain'])} | "
                 f"{t['hallucinated']} / {t['n']} = {_pct(t['rate_common_denominator'])} |")
    c = rep["c_acc_vs_c_acc_vote_on_S"]
    L += ["", "## 5. C-Acc -> C-Acc+Vote on S: changed panel labels, counts only", "",
          f"Mean top-5 overlap of the retrieved contexts on S: {c['mean_top5_overlap']}; identical as a set: "
          f"{c['identical_context_as_set']} of {c['n_questions_in_both']}.", "",
          "| questions | n | label changed | label unchanged |", "|---|---|---|---|"]
    for name in ("all", "identical_context", "different_context"):
        s = c[name]
        L.append(f"| {name.replace('_', ' ')} | {s['n']} | {s['changed_label']} | {s['unchanged_label']} |")
    for name in ("identical_context", "different_context"):
        s = c[name]
        L += ["", f"**{name.replace('_', ' ')}** (C-Acc -> C-Acc+Vote), label counts: "
              + ", ".join(f"{k} {s['label_counts_c_acc'][k]} -> {s['label_counts_c_acc_vote'][k]}" for k in mcr.HALL_LABELS),
              "", *[f"- {t}: {k}" for t, k in s["transitions"].items()]]
    return "\n".join(L) + "\n"


def check_markdown(rep: dict) -> str:
    return (f"# Question ids of S (panel label not ABSTAIN in B, C-Acc and C-Acc+Vote)\n\n|S| = {rep['n_S']} of "
            f"{rep['n_test_questions']} test questions.\n\n" + ", ".join(str(q) for q in rep["S"]) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", default=str(mcr.OUT_DEFAULT))
    args = ap.parse_args(argv)
    rep = build(mcr.specs_from_registry())
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "common_denominator_report.json").write_text(json.dumps(rep, indent=1, default=str))
    (out / "common_denominator_report.md").write_text(to_markdown(rep))
    (out / CHECK_NAME).write_text(check_markdown(rep))
    print(to_markdown(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
