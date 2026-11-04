"""C-noTrust vs C-v2 on the 384 test questions, hallucination panel only (docs/ABLATION_CV2_BINARYTRUST.md, Amendment 1).
EXPLORATORY / post-hoc; read-only; no API call. Never an official report.

    python llm/evaluation/ablation_cv2_report.py [--out-dir results/ablation_cv2_report]

Per judge record -> 3-category label (judge_binary.category_of) -> panel label (2-of-3, judge_panel_aggregate). Outcomes:
hallucination excluding ABSTAIN and with ABSTAIN counted as failed, ABSTAIN rate, exact McNemar on the discordant pairs
(official_report.mcnemar_exact, two-sided), and a paired question-level bootstrap (10,000 resamples, seed 20261103,
95 % percentile) of the faithfulness difference. Faithfulness of a question = supported claims / rated claims pooled over
the three judges (claim_stats definition, unrated claims left out); questions without a rated claim in either run are
dropped. Strata: contexts identical to C-v2 (ordered) vs different, from retrieval_comparison.json.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
for p in (REPO_ROOT, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import official_report as orp  # noqa: E402
from judge_binary import CATEGORY_ABSTAIN, CATEGORY_HALLUCINATED, category_of  # noqa: E402
from judge_panel_aggregate import aggregate_labels, panel_category  # noqa: E402

JUDGES = orp.JUDGES
SEED, N_BOOT = 20261103, 10_000
ABL = REPO_ROOT / "results/ablation_cv2_panel/panel_ablation_cv2_binarytrust.jsonl"
CV2 = REPO_ROOT / "results/posthoc_cv2_panel/panel_posthoc_cv2.jsonl"
CMP = REPO_ROOT / "llm/c_graphrag/results/ablation_cv2_binarytrust_report/retrieval_comparison.json"


def read(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def per_question(path):
    """{qid: {judge: record}} -> (panel category, pooled (supported, rated) claims, per-judge category)."""
    by = {}
    for r in read(path):
        by.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    out = {}
    for q, recs in by.items():
        cats = {j: (category_of(recs[j]) if j in recs else None) for j in JUDGES}
        labels = {j: (recs[j]["label"] if cats[j] is not None else None) for j in JUDGES}
        cat = panel_category(aggregate_labels(labels, orp.PANEL_ID)["panel_label"])
        fy = fn = 0
        for j in JUDGES:
            if j in recs and cats[j] is not None and recs[j].get("answer_attempted"):
                s = orp.claim_stats([recs[j]])["faithfulness"]
                fn += s["n_claims_rated"]
                fy += round((s["micro"] or 0) * s["n_claims_rated"])
        out[q] = {"cat": cat, "judge_cats": cats, "fy": fy, "fn": fn}
    return out


def faith(x):
    return x["fy"] / x["fn"] if x["fn"] else None


def bootstrap(pairs, rng):
    """pairs: [(faith_abl, faith_cv2)] -> mean difference (abl - cv2) and its 95 % percentile interval."""
    d = [a - b for a, b in pairs]
    if not d:
        return None
    n, means = len(d), []
    for _ in range(N_BOOT):
        means.append(sum(d[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return {"n_pairs": n, "mean_abl": round(sum(a for a, _ in pairs) / n, 4), "mean_cv2": round(sum(b for _, b in pairs) / n, 4),
            "mean_diff_abl_minus_cv2": round(sum(d) / n, 4),
            "ci95": [round(means[int(0.025 * N_BOOT)], 4), round(means[int(0.975 * N_BOOT) - 1], 4)]}


def section(qids, abl, cv2):
    qids = sorted(q for q in qids if q in abl and q in cv2)
    ca = {q: abl[q]["cat"] for q in qids}
    cc = {q: cv2[q]["cat"] for q in qids}
    res = {"n_questions": len(qids), "abl": orp.three_numbers(list(ca.values())), "cv2": orp.three_numbers(list(cc.values()))}
    for name, flag in (("excl_abstain", False), ("abstain_as_failed", True)):
        p = orp.paired_counts(ca, cc, abstain_as_failed=flag)  # first = C-noTrust, other = C-v2
        cells = p["cells"]
        res[name] = {**p, "mcnemar_exact": orp.mcnemar_exact(cells["only_c"], cells["only_other"]),
                     "note": "only_c = only C-noTrust hallucinated, only_other = only C-v2"}
    res["abstain"] = {"abl": res["abl"]["abstain"], "cv2": res["cv2"]["abstain"],
                      "both": sum(1 for q in qids if ca[q] == cc[q] == CATEGORY_ABSTAIN),
                      "only_abl": sum(1 for q in qids if ca[q] == CATEGORY_ABSTAIN != cc[q]),
                      "only_cv2": sum(1 for q in qids if cc[q] == CATEGORY_ABSTAIN != ca[q]),
                      "mcnemar_exact": orp.mcnemar_exact(
                          sum(1 for q in qids if ca[q] == CATEGORY_ABSTAIN != cc[q]),
                          sum(1 for q in qids if cc[q] == CATEGORY_ABSTAIN != ca[q]))}
    pairs = [(faith(abl[q]), faith(cv2[q])) for q in qids if faith(abl[q]) is not None and faith(cv2[q]) is not None]
    res["faithfulness_bootstrap_per_question_pooled_ratio"] = bootstrap(pairs, random.Random(SEED))
    tot = lambda m: (sum(m[q]["fy"] for q in qids), sum(m[q]["fn"] for q in qids))  # noqa: E731
    (ay, an), (cy, cn) = tot(abl), tot(cv2)
    res["faithfulness_micro_headline"] = {"definition": "sum YES / sum rated over all claims, 3 judges pooled (run-comparison table definition)", "abl": round(ay / an, 4) if an else None, "cv2": round(cy / cn, 4) if cn else None}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(REPO_ROOT / "results/ablation_cv2_report"))
    ap.add_argument("--abl-panel", default=str(ABL))
    ap.add_argument("--cv2-panel", default=str(CV2))
    a = ap.parse_args()
    abl, cv2 = per_question(a.abl_panel), per_question(a.cv2_panel)
    cmp_ = json.loads(CMP.read_text())["per_question"]
    ident = {int(r["question_id"]) for r in cmp_ if r["identical_ordered"]}
    diff = {int(r["question_id"]) for r in cmp_ if not r["identical_ordered"]}
    allq = set(abl) & set(cv2)
    out = {"label": "EXPLORATORY post-hoc; C-noTrust (binary trust, filter off) vs C-v2; hallucination panel only",
           "all_384": section(allq, abl, cv2),
           "identical_context": section(allq & ident, abl, cv2),
           "different_context": section(allq & diff, abl, cv2),
           "inputs": {"ablation_panel": str(a.abl_panel), "cv2_panel": str(a.cv2_panel), "retrieval_comparison": str(CMP)},
           "bootstrap": {"resamples": N_BOOT, "seed": SEED}}
    d = Path(a.out_dir)
    d.mkdir(parents=True, exist_ok=True)
    (d / "ablation_report.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
