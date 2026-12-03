"""Extras for the full controlled-injection run (zero API calls): question-level cluster bootstrap CIs, partial/full detection,
V2 subtype, error category, inter-judge agreement and test-retest on the injection data (reusing Method 2/3 functions)."""
from __future__ import annotations
import json
import numpy as np
from llm_validation.common import metrics as mt
from llm_validation.common.label_mapper import CODE
from llm_validation.common.reporting import ROOT, f, md_table, write_csv, write_text
from llm_validation.controlled_injection import analyze as an
from llm_validation.inter_judge_agreement import analyze as ija
from llm_validation.test_retest_consistency import analyze as trt

UNITS = an.JUDGES + ["panel"]
B, SEED = 2000, 42


def build(stage="all"):
    gt, recs = an.load(stage); ids = sorted(gt); pred = {}
    for run in (1, 2):
        for j in an.JUDGES: pred[(j, run)] = {s: an.pick(recs.get((s, j, run), []))[1] for s in ids}
        pred[("panel", run)] = {}
        for s in ids:
            pl = an.pa.panel_label({j: pred[(j, run)][s] for j in an.JUDGES})["panel_label"]
            pred[("panel", run)][s] = None if pl == "UNRESOLVED" else ("HALUSINASI_SEBAGIAN" if pl == "HALUSINASI_SEVERITY_UNSPECIFIED" else pl)
    return gt, ids, pred


def stats(rows):
    """rows: [(truth_sev 0/1/2, pred)] -> dict of binary metrics + partial/full detection."""
    h = [(t >= 1, p) for t, p in rows]; m = an.metrics(h, len(h))
    for name, t in (("partial", 1), ("full", 2)):
        sub = [p for ts, p in rows if ts == t]; valid = [p for p in sub if p in an.SEV]
        m[f"{name}_detect_cond"] = sum(an.SEV[p] >= 1 for p in valid) / len(valid) if valid else float("nan")
        m[f"{name}_detect_overall"] = sum(p in an.SEV and an.SEV[p] >= 1 for p in sub) / len(sub) if sub else float("nan")
    return m


def main(stage="all", tag=""):
    gt, ids, pred = build(stage); tsev = {s: {"non_hallucination": 0, "partial_hallucination": 1, "full_hallucination": 2}[gt[s]["label"]] for s in ids}
    qs = sorted({gt[s]["question_id"] for s in ids}); by_q = {q: [s for s in ids if gt[s]["question_id"] == q] for q in qs}
    rng = np.random.default_rng(SEED); keys = ["accuracy", "sensitivity", "specificity", "precision", "f1", "partial_detect_cond", "full_detect_cond"]
    def rows_for(u, samples): return [(tsev[s], pred[(u, r)][s]) for r in (1, 2) for s in samples]
    point = {u: stats(rows_for(u, ids)) for u in UNITS}
    boot = {u: {k: [] for k in keys} for u in UNITS}; diff = {j: {"sensitivity": [], "specificity": [], "accuracy": []} for j in an.JUDGES}
    for _ in range(B):                                   # cluster bootstrap: resample base questions; all 4 variants, both runs, all units stay together (paired)
        samp = [s for q in rng.choice(qs, len(qs)) for s in by_q[q]]; st = {u: stats(rows_for(u, samp)) for u in UNITS}
        for u in UNITS:
            for k in keys: boot[u][k].append(st[u][k])
        for j in an.JUDGES:
            for k in diff[j]: diff[j][k].append(st["panel"][k] - st[j][k])
    ci = lambda v: tuple(np.nanpercentile(np.array(v, float), [2.5, 97.5]))
    rows = [{"unit": u, **{k: point[u][k] for k in keys}, **{f"{k}_lo": ci(boot[u][k])[0] for k in keys}, **{f"{k}_hi": ci(boot[u][k])[1] for k in keys},
             "ABSTAIN": point[u]["ABSTAIN"], "tech_failures": point[u]["tech_failures"], "coverage": point[u]["coverage"], "FPR": point[u]["FPR"], "FNR": point[u]["FNR"],
             "partial_detect_overall": point[u]["partial_detect_overall"], "full_detect_overall": point[u]["full_detect_overall"], "TP": point[u]["TP"], "FP": point[u]["FP"], "TN": point[u]["TN"], "FN": point[u]["FN"]} for u in UNITS]
    drows = [{"comparison": f"panel - {j}", "metric": k, "diff": point["panel"][k] - point[j][k], "lo": ci(v)[0], "hi": ci(v)[1]} for j in an.JUDGES for k, v in diff[j].items()]
    # V1 vs V2 (+ subtype), error category (V3/V4), per variant detection
    v2sub = {}
    for u in UNITS:
        for sub in ("paraphrase", "alternative_solution"):
            sm = [s for s in ids if gt[s]["variant"] == "V2" and gt[s].get("v2_subtype") == sub]; pv = [pred[(u, r)][s] for r in (1, 2) for s in sm]; valid = [p for p in pv if p in an.SEV]
            v2sub[(u, sub)] = (sum(p == "FAKTUAL" for p in valid), len(valid), len(sm))
        for v in ("V1", "V2"):
            sm = [s for s in ids if gt[s]["variant"] == v]; pv = [pred[(u, r)][s] for r in (1, 2) for s in sm]; valid = [p for p in pv if p in an.SEV]
            v2sub[(u, v)] = (sum(p == "FAKTUAL" for p in valid), len(valid), len(sm))
    cat = {}
    for u in UNITS:
        for c in sorted({gt[s].get("error_category") for s in ids if gt[s].get("error_category")}):
            sm = [s for s in ids if gt[s].get("error_category") == c]; pv = [pred[(u, r)][s] for r in (1, 2) for s in sm]; valid = [p for p in pv if p in an.SEV]
            cat[(u, c)] = (sum(an.SEV[p] >= 1 for p in valid), len(valid))
    # Method 2 / 3 on injection data: Y[unit]['controlled'] = (2, n) codes; failures are NOT converted to ABSTAIN: they count as missing (-1) only in the agreement statistics and are listed
    code = lambda p: CODE[p] if p in CODE else -1
    Y = {u: {"controlled": np.array([[code(pred[(u, r)][s]) for s in ids] for r in (1, 2)], dtype=np.int8)} for u in UNITS}
    agree = []
    for r in range(2): agree += ija.agreement_for({**{j: Y[j] for j in an.JUDGES}}, "controlled", r)
    rt = []; trans = []
    for u in UNITS:
        a, t, bad = trt.retest_for({u: {"controlled": np.vstack([Y[u]["controlled"], Y[u]["controlled"][:1]])}}, u, "controlled", 2); rt += a
    OUT = ROOT / "results" / "controlled_injection"
    write_csv(OUT / f"final_metrics_ci{tag}.csv", rows); write_csv(OUT / f"final_panel_vs_judge_diff{tag}.csv", drows); write_csv(ROOT / "results" / "inter_judge_agreement" / f"controlled_injection_agreement{tag}.csv", agree); write_csv(ROOT / "results" / "test_retest_consistency" / f"controlled_injection_retest{tag}.csv", rt)
    return {"rows": rows, "drows": drows, "v2sub": v2sub, "cat": cat, "agree": agree, "rt": rt, "gt": gt}


if __name__ == "__main__":
    r = main(); print(len(r["rows"]), "units")
