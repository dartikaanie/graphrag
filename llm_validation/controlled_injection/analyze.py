"""Analysis of controlled-injection judge results (pilot or full). Hallucination = positive class.
Binary: hallucinated = SEBAGIAN/PENUH vs FAKTUAL, on valid non-ABSTAIN predictions (conditional) and unconditional rates;
ABSTAIN and technical failures reported separately and never converted to labels. Panel = official aggregate_labels.
Usage: python -m llm_validation.controlled_injection.analyze --stage pilot"""
from __future__ import annotations
import argparse, json
from collections import Counter, defaultdict
from pathlib import Path
from llm_validation.common import panel_aggregation as pa
from llm_validation.common.reporting import ROOT, md_table, write_csv, write_text, f
from llm_validation.controlled_injection import evaluate as ev

JUDGES = ["llama", "deepseek", "qwen3-235b"]
SEV = {"FAKTUAL": 0, "HALUSINASI_SEBAGIAN": 1, "HALUSINASI_PENUH": 2}
COLS = ["FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN"]


def load(stage, root=None):
    c = ev.cfg(); root = Path(root or ROOT.parent / c["paths"]["results_root"]); samples = {r["sample_id"] for r in ev.stage_samples(c, stage)}
    gt = {g["sample_id"]: g for g in ev.read_jsonl(ev.ds_dir() / "ground_truth.jsonl") if g["sample_id"] in samples}
    recs = defaultdict(list)
    for run in (1, 2):
        for j in JUDGES:
            for r in ev.read_jsonl(root / f"run_{run:02d}" / f"{j}.jsonl"):
                if r["sample_id"] in samples: recs[(r["sample_id"], j, run)].append(r)
    return gt, recs


def pick(rs):
    ok = [r for r in rs if r.get("parse_ok") and not r.get("call_failed")]
    return ("ok", ok[-1]["label"]) if ok else ("fail", None)


def metrics(pairs, n_expected):
    """pairs: [(truth_h(bool), pred label or 'ABSTAIN' or None)]. None = technical failure / unresolved."""
    TP = sum(1 for t, p in pairs if t and p in SEV and SEV[p] >= 1); FN = sum(1 for t, p in pairs if t and p == "FAKTUAL")
    FP = sum(1 for t, p in pairs if not t and p in SEV and SEV[p] >= 1); TN = sum(1 for t, p in pairs if not t and p == "FAKTUAL")
    ab = sum(1 for t, p in pairs if p == "ABSTAIN"); fail = sum(1 for t, p in pairs if p is None)
    n = TP + FN + FP + TN; div = lambda a, b: a / b if b else float("nan")
    P, N = sum(1 for t, p in pairs if t), sum(1 for t, p in pairs if not t)
    prec, rec = div(TP, TP + FP), div(TP, TP + FN)
    return {"n_expected": n_expected, "n_valid": n, "coverage": div(n, n_expected), "ABSTAIN": ab, "tech_failures": fail, "TP": TP, "FP": FP, "TN": TN, "FN": FN,
            "accuracy": div(TP + TN, n), "precision": prec, "sensitivity": rec, "specificity": div(TN, TN + FP), "f1": div(2 * prec * rec, prec + rec) if prec == prec and rec == rec else float("nan"),
            "FPR": div(FP, FP + TN), "FNR": div(FN, FN + TP), "overall_detection_rate": div(TP, P), "overall_recognition_rate": div(TN, N)}


def main(stage="pilot", root=None):
    gt, recs = load(stage, root)
    truth_h = {s: g["label"] != "non_hallucination" for s, g in gt.items()}; truth_sev = {s: {"non_hallucination": 0, "partial_hallucination": 1, "full_hallucination": 2}[g["label"]] for s, g in gt.items()}
    pred = {}                        # (unit, run) -> {sample: label|'ABSTAIN'|None}
    for run in (1, 2):
        for j in JUDGES:
            pred[(j, run)] = {s: (pick(recs.get((s, j, run), []))[1]) for s in gt}
        pred[("panel", run)] = {}
        for s in gt:
            jl = {j: pred[(j, run)][s] for j in JUDGES}
            pl = pa.panel_label(jl)["panel_label"]
            pred[("panel", run)][s] = None if pl in ("UNRESOLVED",) else ("HALUSINASI_SEBAGIAN" if pl == "HALUSINASI_SEVERITY_UNSPECIFIED" else pl)
    rows, conf_b, conf_s = [], [], []
    for u in JUDGES + ["panel"]:
        for run in ("1", "2", "both"):
            runs = (1, 2) if run == "both" else (int(run),)
            pairs = [(truth_h[s], pred[(u, r)][s]) for r in runs for s in gt]
            m = metrics(pairs, len(pairs)); m.update({"unit": u, "run": run}); rows.append(m)
        for t_name, t in (("hallucinated", True), ("not hallucinated", False)):
            pass
        pairs = [(s, pred[(u, r)][s]) for r in (1, 2) for s in gt]
        for tv in (0, 1, 2):
            cnt = Counter(("FAILURE" if p is None else p) for s, p in pairs if truth_sev[s] == tv)
            conf_s.append({"unit": u, "truth_severity": tv, **{c: cnt.get(c, 0) for c in COLS + ["FAILURE"]}})
        for th in (False, True):
            cnt = Counter(("FAILURE" if p is None else ("HALLUCINATED" if p in SEV and SEV[p] >= 1 else ("NOT_HALLUCINATED" if p == "FAKTUAL" else p))) for s, p in pairs if truth_h[s] == th)
            conf_b.append({"unit": u, "truth": "hallucinated" if th else "not hallucinated", **{c: cnt.get(c, 0) for c in ["HALLUCINATED", "NOT_HALLUCINATED", "ABSTAIN", "FAILURE"]}})
    # test-retest (run 1 vs run 2) per unit
    tr = []
    for u in JUDGES + ["panel"]:
        a, b = pred[(u, 1)], pred[(u, 2)]; ok = [s for s in gt if a[s] in SEV and b[s] in SEV]
        same_bin = sum((SEV[a[s]] >= 1) == (SEV[b[s]] >= 1) for s in ok); same4 = sum(a[s] == b[s] for s in gt if a[s] is not None and b[s] is not None)
        tr.append({"unit": u, "n_both_valid": len(ok), "binary_agree": same_bin / len(ok) if ok else float("nan"), "binary_flips": len(ok) - same_bin, "identical_label_all": same4, "of": len(gt),
                   "abstain_status_changes": sum((a[s] == "ABSTAIN") != (b[s] == "ABSTAIN") for s in gt if a[s] is not None and b[s] is not None)})
    # V1 vs V2 recognition (correct answers): fraction predicted FAKTUAL among valid
    v12 = {}
    for u in JUDGES + ["panel"]:
        for v in ("V1", "V2"):
            ids = [s for s in gt if gt[s]["variant"] == v]; pv = [pred[(u, r)][s] for r in (1, 2) for s in ids]
            valid = [p for p in pv if p in SEV]; v12[(u, v)] = (sum(p == "FAKTUAL" for p in valid), len(valid), sum(p == "ABSTAIN" for p in pv))
    # technical failures and cost
    allrec = [r for rs in recs.values() for r in rs]
    cost = sum(r.get("estimated_cost_usd") or 0 for r in allrec); calls = sum(r.get("n_paid_attempts") or (0 if r.get("call_failed") else 1) for r in allrec)
    fails = Counter((r["judge_id"], "call_failed" if r.get("call_failed") else "parse_failed") for r in allrec if r.get("call_failed") or not r.get("parse_ok"))
    mism = sum(1 for r in allrec if r.get("served_model_mismatch")); think = sum(1 for r in allrec if r.get("reasoning_present"))
    OUT = ROOT / "results" / "controlled_injection"
    write_csv(OUT / f"{stage}_metrics.csv", rows); write_csv(OUT / f"{stage}_confusion_binary.csv", conf_b); write_csv(OUT / f"{stage}_confusion_severity.csv", conf_s); write_csv(OUT / f"{stage}_retest.csv", tr)
    md = [f"# Controlled injection: {stage} results", "", f"{len(gt)} answers ({len({g['question_id'] for g in gt.values()})} base questions) x 3 judges x 2 runs. Hallucination = positive class. Metrics on valid non-ABSTAIN predictions (conditional); ABSTAIN and technical failures reported separately, never converted to labels. The pilot is far too small for confidence intervals or per-category claims; treat as an execution and plausibility check.", "",
          f"Records: {len(allrec)}; paid attempts: {calls}; estimated cost: {cost:.4f} USD; technical failures: {dict(fails) or 'none'}; served-model mismatches: {mism}; reasoning present: {think}.", "",
          "## Binary hallucination detection (both runs pooled)", md_table(["unit", "valid/expected", "coverage", "ABSTAIN", "failures", "TP", "FP", "TN", "FN", "accuracy", "precision", "sensitivity", "specificity", "F1", "FPR", "FNR", "overall detection", "overall recognition"],
              [[r["unit"], f"{r['n_valid']}/{r['n_expected']}", f(r["coverage"], 2), r["ABSTAIN"], r["tech_failures"], r["TP"], r["FP"], r["TN"], r["FN"], f(r["accuracy"], 2), f(r["precision"], 2), f(r["sensitivity"], 2), f(r["specificity"], 2), f(r["f1"], 2), f(r["FPR"], 2), f(r["FNR"], 2), f(r["overall_detection_rate"], 2), f(r["overall_recognition_rate"], 2)] for r in rows if r["run"] == "both"]), "",
          "## Per run", md_table(["unit", "run", "accuracy", "sensitivity", "specificity", "ABSTAIN", "failures"], [[r["unit"], r["run"], f(r["accuracy"], 2), f(r["sensitivity"], 2), f(r["specificity"], 2), r["ABSTAIN"], r["tech_failures"]] for r in rows if r["run"] != "both"]), "",
          "## Binary confusion (truth rows x predicted columns, both runs)", md_table(["unit", "truth", "HALLUCINATED", "NOT_HALLUCINATED", "ABSTAIN", "FAILURE"], [[c["unit"], c["truth"], c["HALLUCINATED"], c["NOT_HALLUCINATED"], c["ABSTAIN"], c["FAILURE"]] for c in conf_b]), "",
          "## Severity confusion (truth 0 = non, 1 = partial, 2 = full; both runs)", md_table(["unit", "truth", "FAKTUAL", "SEBAGIAN", "PENUH", "ABSTAIN", "FAILURE"], [[c["unit"], c["truth_severity"], c["FAKTUAL"], c["HALUSINASI_SEBAGIAN"], c["HALUSINASI_PENUH"], c["ABSTAIN"], c["FAILURE"]] for c in conf_s]), "",
          "## Test-retest (run 1 vs run 2)", md_table(["unit", "both valid", "binary agreement", "binary flips", "identical 4-class label", "ABSTAIN-status changes"], [[t["unit"], t["n_both_valid"], f(t["binary_agree"], 2), t["binary_flips"], f"{t['identical_label_all']}/{t['of']}", t["abstain_status_changes"]] for t in tr]), "",
          "## Correct answers: V1 vs V2 recognition (predicted FAKTUAL / valid; ABSTAIN)", md_table(["unit", "V1 recognised", "V2 recognised"], [[u, f"{v12[(u,'V1')][0]}/{v12[(u,'V1')][1]} (ABSTAIN {v12[(u,'V1')][2]})", f"{v12[(u,'V2')][0]}/{v12[(u,'V2')][1]} (ABSTAIN {v12[(u,'V2')][2]})"] for u in JUDGES + ['panel']])]
    write_text(ROOT / "reports" / f"{stage}_results.md", "\n".join(md) + "\n")
    print("\n".join(md[:6]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--stage", default="pilot"); a = ap.parse_args(); main(a.stage)
