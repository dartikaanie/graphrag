"""Three-run analysis of the frozen 100-question controlled-injection set (zero API calls).
Reuses: evaluate.read_jsonl, analyze.pick/metrics (Run 1-2 parity), panel_aggregation (official panel), common.metrics
(original alpha/Fleiss/kappa), inter_judge_agreement.analyze.agreement_for, test_retest_consistency.analyze.retest_for.
Question-level cluster bootstrap (B=2000, seed 42, same resampling scheme as final_extras). Run: LLMVAL_DATASET=controlled_injection_v2_100 python -m llm_validation.controlled_injection.three_run"""
from __future__ import annotations
import csv, json
from itertools import combinations
import numpy as np
from llm_validation.common import metrics as mt, panel_aggregation as pa
from llm_validation.common.label_mapper import CODE
from llm_validation.common.reporting import ROOT, f, md_table, write_csv, write_text
from llm_validation.controlled_injection import analyze as an, evaluate as ev
from llm_validation.inter_judge_agreement import analyze as ija
from llm_validation.test_retest_consistency import analyze as trt

J = an.JUDGES; UNITS = J + ["panel"]; RUNS = (1, 2, 3); B, SEED = 2000, 42
NAMES = {"llama": "Llama-3.3-70B", "deepseek": "DeepSeek-V3.2", "qwen3-235b": "Qwen3-235B", "panel": "Panel"}
SEVN = {"non_hallucination": 0, "partial_hallucination": 1, "full_hallucination": 2}


def build():
    c = ev.cfg(); root = ROOT.parent / c["paths"]["results_root"]
    gt = {g["sample_id"]: g for g in ev.read_jsonl(ev.ds_dir() / "ground_truth.jsonl")}; ids = sorted(gt); recs = {}
    for run in RUNS:
        for j in J:
            d = {}
            for r in ev.read_jsonl(root / f"run_{run:02d}" / f"{j}.jsonl"):
                d.setdefault(r["sample_id"], []).append(r)
            recs[(j, run)] = d
    pred = {}
    for run in RUNS:
        for j in J: pred[(j, run)] = {s: an.pick(recs[(j, run)].get(s, []))[1] for s in ids}
        pred[("panel", run)] = {}
        for s in ids:
            pl = pa.panel_label({j: pred[(j, run)][s] for j in J})["panel_label"]
            pred[("panel", run)][s] = None if pl == "UNRESOLVED" else ("HALUSINASI_SEBAGIAN" if pl == "HALUSINASI_SEVERITY_UNSPECIFIED" else pl)
    return gt, ids, pred, recs


def counts(gt, ids, pred, qs, u, runs):
    """per-question count matrix (nq, 10): TP FN FP TN part_det part_valid full_det full_valid abstain fail"""
    out = np.zeros((len(qs), 10)); qi = {q: i for i, q in enumerate(qs)}
    for s in ids:
        t = SEVN[gt[s]["label"]]; i = qi[gt[s]["question_id"]]
        for r in runs:
            p = pred[(u, r)][s]; h = p in an.SEV and an.SEV[p] >= 1; ok = p in an.SEV
            if p is None: out[i, 9] += 1; continue
            if p == "ABSTAIN": out[i, 8] += 1; continue
            if t >= 1: out[i, 0 if h else 1] += 1
            else: out[i, 2 if h else 3] += 1
            if t == 1: out[i, 4] += h; out[i, 5] += 1
            if t == 2: out[i, 6] += h; out[i, 7] += 1
    return out


def from_counts(c, n_expected):
    TP, FN, FP, TN, pd, pv, fd, fv, ab, fl = c; d = lambda a, b: a / b if b else float("nan"); n = TP + FN + FP + TN
    prec, rec = d(TP, TP + FP), d(TP, TP + FN)
    return {"accuracy": d(TP + TN, n), "sensitivity": rec, "specificity": d(TN, TN + FP), "precision": prec,
            "f1": d(2 * prec * rec, prec + rec) if prec == prec and rec == rec else float("nan"), "FPR": d(FP, FP + TN), "FNR": d(FN, FN + TP),
            "partial_detect": d(pd, pv), "full_detect": d(fd, fv), "coverage": n / n_expected, "ABSTAIN": int(ab), "failures": int(fl),
            "TP": int(TP), "FN": int(FN), "FP": int(FP), "TN": int(TN)}


KEYS = ["accuracy", "sensitivity", "specificity", "precision", "f1", "partial_detect", "full_detect"]


def validity(gt, ids, pred, qs, runs, rng_seed=SEED):
    """point estimates + cluster-bootstrap CI for every unit on the pooled runs; panel-minus-judge paired differences."""
    C = {u: counts(gt, ids, pred, qs, u, runs) for u in UNITS}; nexp = len(ids) * len(runs)
    point = {u: from_counts(C[u].sum(0), nexp) for u in UNITS}
    rng = np.random.default_rng(rng_seed); boot = {u: {k: [] for k in KEYS} for u in UNITS}; diff = {j: {k: [] for k in ("accuracy", "sensitivity", "specificity")} for j in J}
    for _ in range(B):
        idx = rng.choice(len(qs), len(qs)); st = {u: from_counts(C[u][idx].sum(0), nexp) for u in UNITS}
        for u in UNITS:
            for k in KEYS: boot[u][k].append(st[u][k])
        for j in J:
            for k in diff[j]: diff[j][k].append(st["panel"][k] - st[j][k])
    ci = lambda v: tuple(np.nanpercentile(np.array(v, float), [2.5, 97.5]))
    return point, {u: {k: ci(boot[u][k]) for k in KEYS} for u in UNITS}, {j: {k: (point["panel"][k] - point[j][k], *ci(v)) for k, v in diff[j].items()} for j in J}


def ci_s(p, c, k, nd=2): return f"{f(p[k], nd)} [{f(c[k][0], nd)}, {f(c[k][1], nd)}]"


def main():
    gt, ids, pred, recs = build(); qs = sorted({gt[s]["question_id"] for s in ids}); by_q = {q: [s for s in ids if gt[s]["question_id"] == q] for q in qs}
    OUT = ROOT / "results" / "controlled_injection"; REP = ROOT / "reports"
    # ---------- integrity ----------
    allrec = [r for d in recs.values() for rs in d.values() for r in rs]; n_pred = len(UNITS[:3]) * len(RUNS) * len(ids)
    per_run = {run: [r for j in J for rs in recs[(j, run)].values() for r in rs] for run in RUNS}
    cost3 = sum(r.get("estimated_cost_usd") or 0 for r in per_run[3]); att3 = sum(r.get("n_paid_attempts") or (0 if r.get("call_failed") else 1) for r in per_run[3])
    valid = {j: {r: sum(pred[(j, r)][s] in an.SEV for s in ids) for r in RUNS} for j in J}
    fails = {(j, r): sum(pred[(j, r)][s] is None for s in ids) for j in J for r in RUNS}; abst = {(j, r): sum(pred[(j, r)][s] == "ABSTAIN" for s in ids) for j in J for r in RUNS}
    mism3 = sum(1 for r in per_run[3] if r.get("served_model_mismatch")); think3 = sum(1 for r in per_run[3] if r.get("reasoning_present"))
    integ = {"predictions": n_pred, "ids": len(ids), "questions": len(qs), "failures": sum(fails.values()), "abstain": sum(abst.values()), "cost3": cost3, "attempts3": att3,
             "mismatch3": mism3, "reasoning3": think3, "gt": {k: sum(SEVN[g["label"]] == k for g in gt.values()) for k in (0, 1, 2)}}
    # ---------- Method 1 ----------
    P3, C3, D3 = validity(gt, ids, pred, qs, RUNS); P2, C2, D2 = validity(gt, ids, pred, qs, (1, 2))
    perrun = {r: {u: from_counts(counts(gt, ids, pred, qs, u, (r,)).sum(0), len(ids)) for u in UNITS} for r in RUNS}
    # regression: recompute runs 1-2 and compare with the stored two-run results
    stored = {r["unit"]: r for r in csv.DictReader(open(OUT / "final_metrics_ci_combined100.csv"))}; reg = []
    for u in UNITS:
        for k, sk in (("accuracy", "accuracy"), ("sensitivity", "sensitivity"), ("specificity", "specificity"), ("precision", "precision"), ("f1", "f1"), ("partial_detect", "partial_detect_cond"), ("full_detect", "full_detect_cond")):
            d = abs(P2[u][k] - float(stored[u][sk])); reg.append((u, k, P2[u][k], float(stored[u][sk]), d, abs(C2[u][k][0] - float(stored[u][sk + "_lo"])), abs(C2[u][k][1] - float(stored[u][sk + "_hi"]))))
    reg_max = max(max(x[4:]) for x in reg)
    # severity confusion + binary confusion over three runs
    def sevconf(u):
        out = {}
        for tv in (0, 1, 2):
            cnt = {}
            for s in ids:
                if SEVN[gt[s]["label"]] == tv:
                    for r in RUNS:
                        p = pred[(u, r)][s]; cnt["FAILURE" if p is None else p] = cnt.get("FAILURE" if p is None else p, 0) + 1
            out[tv] = cnt
        return out
    SC = {u: sevconf(u) for u in UNITS}
    v12 = {}
    for u in UNITS:
        for v in ("V1", "V2"):
            pv = [pred[(u, r)][s] for r in RUNS for s in ids if gt[s]["variant"] == v and gt[s]["label"] == "non_hallucination"]; ok = [p for p in pv if p in an.SEV]
            v12[(u, v)] = (sum(p == "FAKTUAL" for p in ok), len(ok))
    cat = {}
    for u in UNITS:
        for cname in sorted({gt[s].get("error_category") for s in ids if gt[s].get("error_category")}):
            pv = [pred[(u, r)][s] for r in RUNS for s in ids if gt[s].get("error_category") == cname]; ok = [p for p in pv if p in an.SEV]
            cat[(u, cname)] = (sum(an.SEV[p] >= 1 for p in ok), len(ok))
    # ---------- Method 2 / 3 arrays ----------
    code = lambda p: CODE[p] if p in CODE else -1
    Y = {u: {"c": np.array([[code(pred[(u, r)][s]) for s in ids] for r in RUNS], dtype=np.int8)} for u in UNITS}
    agree = []
    for r in range(3): agree += ija.agreement_for({j: Y[j] for j in J}, "c", r)
    rt, trans = [], []
    for u in UNITS:
        a, t, bad = trt.retest_for(Y, u, "c", 3); rt += a
    # panel-level Method 2 is over the three judges only (the panel is derived from them)
    # per-question cluster bootstrap for run-pair agreement and HR (Method 3/4)
    # ---------- Method 4 ----------
    flag = {(u, r): np.array([[1 if pred[(u, r)][s] in an.SEV and an.SEV[pred[(u, r)][s]] >= 1 else 0, 1 if pred[(u, r)][s] in an.SEV else 0] for s in ids]) for u in UNITS for r in RUNS}
    qix = {q: [i for i, s in enumerate(ids) if gt[s]["question_id"] == q] for q in qs}
    truth_h = np.array([SEVN[gt[s]["label"]] >= 1 for s in ids]); GT = float(truth_h.mean())
    def hr_q(u, r):  # per-question [flagged, valid]
        return np.array([flag[(u, r)][qix[q]].sum(0) for q in qs])
    HQ = {(u, r): hr_q(u, r) for u in UNITS for r in RUNS}
    hr = {u: [HQ[(u, r)][:, 0].sum() / HQ[(u, r)][:, 1].sum() for r in RUNS] for u in UNITS}
    rng = np.random.default_rng(SEED); bm = {u: [] for u in UNITS}
    for _ in range(B):
        idx = rng.choice(len(qs), len(qs))
        for u in UNITS: bm[u].append(np.mean([HQ[(u, r)][idx, 0].sum() / HQ[(u, r)][idx, 1].sum() for r in RUNS]))
    sens = {}
    for u in UNITS:
        m = float(np.mean(hr[u])); lo, hi = np.percentile(np.array(bm[u]) - GT, [2.5, 97.5]); sens[u] = {"runs": hr[u], "mean": m, "sd": float(np.std(hr[u], ddof=1)), "min": min(hr[u]), "max": max(hr[u]), "diff_pp": (m - GT) * 100, "lo_pp": lo * 100, "hi_pp": hi * 100}
    # leave-one-judge-out (exploratory): strict/lenient two-judge rules, evaluable = both kept judges non-ABSTAIN
    lojo = []
    for left in J:
        keep = [j for j in J if j != left]
        for r in RUNS:
            a, b = flag[(keep[0], r)], flag[(keep[1], r)]; ev_ = (a[:, 1] == 1) & (b[:, 1] == 1)
            for mode in ("strict", "lenient"):
                h = (a[:, 0] & b[:, 0]) if mode == "strict" else (a[:, 0] | b[:, 0]); n = int(ev_.sum())
                lojo.append({"left_out": left, "run": r, "rule": mode, "n_eval": n, "n_excl": len(ids) - n, "rate": float(h[ev_].mean()) if n else float("nan"), "gt_cond": float(truth_h[ev_].mean()) if n else float("nan")})
    # ---------- test-retest extra: 3-run consistency ----------
    cons = {}
    for u in UNITS:
        A = Y[u]["c"]; ok = (A >= 0).all(0); h = A[:, ok] >= 1
        same = (h == h[0]).all(0); cons[u] = {"n": int(ok.sum()), "same_binary_all3": float(same.mean()), "same4_all3": float((A == A[0]).all(0).mean())}
    # question-level CI for pairwise test-retest agreement
    pairs = list(combinations(range(3), 2)); rt_ci = {}
    rng = np.random.default_rng(SEED)
    PA = {(u, p): np.array([[float(((Y[u]["c"][p[0]][qix[q]] >= 1) == (Y[u]["c"][p[1]][qix[q]] >= 1)).sum()), len(qix[q])] for q in qs]) for u in UNITS for p in pairs}
    boots = {k: [] for k in PA}
    for _ in range(B):
        idx = rng.choice(len(qs), len(qs))
        for k, v in PA.items(): boots[k].append(v[idx, 0].sum() / v[idx, 1].sum())
    rt_ci = {k: tuple(np.percentile(v, [2.5, 97.5])) for k, v in boots.items()}
    # ---------- csv ----------
    write_csv(OUT / "three_run_metrics_ci.csv", [{"unit": u, "runs": "1-3", **{k: P3[u][k] for k in P3[u]}, **{f"{k}_lo": C3[u][k][0] for k in KEYS}, **{f"{k}_hi": C3[u][k][1] for k in KEYS}} for u in UNITS])
    write_csv(OUT / "three_run_judge_sensitivity.csv", [{"unit": u, "run1": s["runs"][0], "run2": s["runs"][1], "run3": s["runs"][2], **{k: s[k] for k in ("mean", "sd", "min", "max", "diff_pp", "lo_pp", "hi_pp")}, "GT": GT} for u, s in sens.items()])
    write_csv(OUT / "three_run_lojo.csv", lojo)
    R = dict(gt=gt, ids=ids, qs=qs, P3=P3, C3=C3, D3=D3, P2=P2, C2=C2, perrun=perrun, reg=reg, reg_max=reg_max, SC=SC, v12=v12, cat=cat, agree=agree, rt=rt, cons=cons, rt_ci=rt_ci,
             sens=sens, lojo=lojo, GT=GT, integ=integ, fails=fails, abst=abst, valid=valid)
    return R


if __name__ == "__main__":
    R = main()
    print("regression max abs diff (runs 1-2 vs stored):", R["reg_max"]); print(R["integ"])
    for u in UNITS: print(u, {k: round(R["P3"][u][k], 3) for k in KEYS})
    for u, s in R["sens"].items(): print(u, [round(x, 3) for x in s["runs"]], round(s["diff_pp"], 1))
