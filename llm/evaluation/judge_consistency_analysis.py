"""
judge_consistency_analysis.py
-----------------------------
Descriptive analysis of the judge-consistency repeat (hallucination label only). No confidence intervals, no tests.
Runs: 1 = the official judge records, 2 and 3 = results/judge_consistency/run_N/ (whichever exist; use --runs).

Definitions (as in the repo): hallucinated = HALUSINASI_SEBAGIAN or HALUSINASI_PENUH; rate = hallucinated / (N - ABSTAIN);
panel label = official 2-of-3 aggregation (judge_panel_aggregate.aggregate_labels, panel-v2).
Fleiss' kappa over the runs as raters (with 2 runs it equals Scott's pi; with 3 runs it is Fleiss' kappa).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from judge_panel_aggregate import aggregate_labels  # noqa: E402
import judge_consistency as jc  # noqa: E402

JUDGES = ("llama", "deepseek", "qwen3-235b")
CELLS = list(jc.CELLS)
CORE4 = ["B-Vec", "B-Acc", "C-Acc", "C-Acc+Vote"]
HALL = {"HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH"}
CATS = ["FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN"]


def read(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def load(runs):
    """data[run][cell][judge][question_id] = label ; panel[run][cell][question_id] = panel label."""
    data, panel, missing = {}, {}, []
    for run in runs:
        data[run], panel[run] = {}, {}
        for cell in CELLS:
            p = (REPO / jc.CELLS[cell][1]) if run == 1 else jc.out_path(run, cell)
            recs = [r for r in read(p) if r.get("prompt_version") == "judge-v2.3" and r["parse_ok"]
                    and not r["call_failed"]]
            d = defaultdict(dict)
            for r in recs:
                d[r["judge_id"]][r["question_id"]] = r["label"]
            data[run][cell] = d
            qs = set.intersection(*(set(d[j]) for j in JUDGES))
            for j in JUDGES:
                for q in set(d[j]) - qs:
                    missing.append((run, cell, j, q))
            panel[run][cell] = {q: aggregate_labels({j: d[j].get(q) for j in JUDGES}, "panel-v2")["panel_label"]
                                for q in set().union(*(set(d[j]) for j in JUDGES))}
    return data, panel, missing


def rate(labels):
    n = len(labels)
    ab = sum(l == "ABSTAIN" for l in labels)
    h = sum(l in HALL for l in labels)
    den = n - ab
    return {"n": n, "abstain": ab, "hallucinated": h, "denominator": den,
            "rate": (h / den if den else None), "penuh": sum(l == "HALUSINASI_PENUH" for l in labels),
            "sebagian": sum(l == "HALUSINASI_SEBAGIAN" for l in labels)}


def fleiss(rows, cats):
    """rows: list of tuples of labels (one per rater). Returns (kappa|None, pbar, pe)."""
    N, n = len(rows), len(rows[0])
    if N == 0 or n < 2:
        return None, None, None
    counts = [Counter(r) for r in rows]
    pi = [(sum(c[k] ** 2 for k in cats) - n) / (n * (n - 1)) for c in counts]
    pbar = sum(pi) / N
    pj = [sum(c[k] for c in counts) / (N * n) for k in cats]
    pe = sum(x * x for x in pj)
    return (None if abs(1 - pe) < 1e-12 else (pbar - pe) / (1 - pe)), pbar, pe


def cat3(l):
    return "ABSTAIN" if l == "ABSTAIN" else ("HALLUCINATED" if l in HALL else "NOT_HALLUCINATED")


def units(data, panel, run, cell):
    u = {j: data[run][cell][j] for j in JUDGES}
    u["panel"] = panel[run][cell]
    return u


def analyse(runs):
    data, panel, missing = load(runs)
    out = defaultdict(list)
    names = JUDGES + ("panel",)
    # per-run rates
    for cell in CELLS:
        for who in names:
            for run in runs:
                lab = list(units(data, panel, run, cell)[who].values())
                out["rates"].append({"cell": cell, "unit": who, "run": run, **rate(lab)})
    # summary mean/min/max, stability, kappa
    for cell in CELLS:
        for who in names:
            rs = [r for r in out["rates"] if r["cell"] == cell and r["unit"] == who]
            vals = [r["rate"] for r in rs if r["rate"] is not None]
            u = {run: units(data, panel, run, cell)[who] for run in runs}
            common = sorted(set.intersection(*(set(u[r]) for r in runs)))
            same4 = sum(len({u[r][q] for r in runs}) == 1 for q in common)
            same3 = sum(len({cat3(u[r][q]) for r in runs}) == 1 for q in common)
            k4, pbar4, pe4 = fleiss([tuple(u[r][q] for r in runs) for q in common], CATS)
            k3, pbar3, pe3 = fleiss([tuple(cat3(u[r][q]) for r in runs) for q in common],
                                    ["NOT_HALLUCINATED", "HALLUCINATED", "ABSTAIN"])
            mark = ("undefined (all labels identical category)" if k4 is None else
                    ("high observed agreement but kappa sensitive to skewed marginals" if pbar4 > 0.8 and k4 < 0.6 else ""))
            out["summary"].append({
                "cell": cell, "unit": who, "n_items": len(common), "n_runs": len(runs),
                "rate_mean": sum(vals) / len(vals), "rate_min": min(vals), "rate_max": max(vals),
                "items_same_label_4class": same4, "pct_same_label_4class": same4 / len(common),
                "items_changed_4class": len(common) - same4,
                "items_same_category_3class": same3, "items_changed_3class": len(common) - same3,
                "kappa_4class": k4, "kappa_3class": k3, "pbar_4class": pbar4, "pe_4class": pe4,
                "kappa_note": mark})
    # ordering across configs (rate excl ABSTAIN, each config's own denominator): ascending = lowest rate first
    for who in names:
        for run in runs:
            rr = {c: next(r["rate"] for r in out["rates"] if r["cell"] == c and r["unit"] == who and r["run"] == run)
                  for c in CELLS}
            out["ordering"].append({"unit": who, "run": run, "order_low_to_high": " < ".join(sorted(rr, key=rr.get)),
                                    **{c: rr[c] for c in CELLS}})
    # common denominator over the four cells with ABSTAIN; fixed item set = non-ABSTAIN in all four cells in ALL runs
    for who in names:
        sets = [set(q for q, l in units(data, panel, run, c)[who].items() if l != "ABSTAIN")
                for run in runs for c in CORE4]
        common = set.intersection(*sets)
        for run in runs:
            for c in CORE4:
                lab = [units(data, panel, run, c)[who][q] for q in common]
                out["common"].append({"unit": who, "run": run, "cell": c, **rate(lab)})
        for run in runs:
            rr = {c: next(r["rate"] for r in out["common"] if r["unit"] == who and r["run"] == run and r["cell"] == c)
                  for c in CORE4}
            out["common_order"].append({"unit": who, "run": run, "n_common": len(common),
                                        "order_low_to_high": " < ".join(sorted(rr, key=rr.get))})
    # fixed item set S: non-ABSTAIN in ALL cells and ALL runs (per unit); one denominator |S| for every cell and run
    for who in names:
        S = set.intersection(*[set(q for q, l in units(data, panel, run, c)[who].items() if l != "ABSTAIN")
                               for run in runs for c in CELLS])
        for c in CELLS:
            hs = [sum(units(data, panel, run, c)[who][q] in HALL for q in S) for run in runs]
            rates = [h / len(S) for h in hs]
            out["fixed_set"].append({"unit": who, "cell": c, "n_S": len(S),
                                     **{f"run{r}_halluc": h for r, h in zip(runs, hs)},
                                     **{f"run{r}_rate": x for r, x in zip(runs, rates)},
                                     "rate_mean": sum(hs) / (len(runs) * len(S)),
                                     "range_pp": 100 * (max(rates) - min(rates))})
    # run-1 verification against the official panel files
    for cell in CELLS:
        off = {}
        for r in read(REPO / jc.CELLS[cell][1].replace(".jsonl", "_panel.jsonl")):
            off[r["question_id"]] = r["panel_label"]
        mine = panel[1][cell]
        diff = sum(off.get(q) != mine.get(q) for q in set(off) | set(mine))
        out["verify"].append({"cell": cell, "official_panel_items": len(off), "recomputed_items": len(mine),
                              "items_differing": diff,
                              "official_counts": json.dumps(dict(Counter(off.values()))),
                              "recomputed_counts": json.dumps(dict(Counter(mine.values())))})
    return out, missing


def fmt(x, nd=1, pct=True):
    return "n/a" if x is None else (f"{100 * x:.{nd}f}%" if pct else f"{x:.3f}")


def write_all(out, missing, runs, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    for name, rows in out.items():
        if rows:
            with open(outdir / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
    L = [f"# Judge consistency (hallucination), runs: {', '.join(map(str, runs))}", "",
         "Descriptive only. Rate = (SEBAGIAN + PENUH) / (N - ABSTAIN), as in the repo. Run 1 = official judge records.", ""]
    if len(runs) < 3:
        L += [f"> **Interim: {len(runs)} runs.** Fleiss' kappa with 2 raters equals Scott's pi. The 3-run analysis requires run_3.", ""]
    if missing:
        L += [f"> {len(missing)} judge result(s) without a parsed label were left out of that judge's unit (see CSV `n_items`).", ""]
    L += ["## Run 1 vs official results (verification)", "", "| cell | official items | recomputed | differing items |", "|---|---|---|---|"]
    L += [f"| {v['cell']} | {v['official_panel_items']} | {v['recomputed_items']} | {v['items_differing']} |" for v in out["verify"]]
    for who in JUDGES + ("panel",):
        L += ["", f"## {who}: rate (excl. ABSTAIN) per run", "",
              "| cell | " + " | ".join(f"run {r}" for r in runs) + " | mean | min | max | same label (4-class) | changed | kappa (4-class) | kappa (3-class) |",
              "|---|" + "---|" * (len(runs) + 7)]
        for c in CELLS:
            s = next(x for x in out["summary"] if x["cell"] == c and x["unit"] == who)
            rr = [next(r for r in out["rates"] if r["cell"] == c and r["unit"] == who and r["run"] == run) for run in runs]
            L.append(f"| {c} | " + " | ".join(f"{fmt(r['rate'])} ({r['hallucinated']}/{r['denominator']})" for r in rr)
                     + f" | {fmt(s['rate_mean'])} | {fmt(s['rate_min'])} | {fmt(s['rate_max'])} | "
                     f"{s['items_same_label_4class']}/{s['n_items']} ({fmt(s['pct_same_label_4class'])}) | "
                     f"{s['items_changed_4class']} | {fmt(s['kappa_4class'], pct=False)} | {fmt(s['kappa_3class'], pct=False)} |")
    L += ["", "## Order of configurations (lowest to highest rate, each config on its own denominator)", "",
          "| unit | run | order |", "|---|---|---|"]
    L += [f"| {o['unit']} | {o['run']} | {o['order_low_to_high']} |" for o in out["ordering"]]
    L += ["", "## Common denominator (non-ABSTAIN in B-Vec, B-Acc, C-Acc and C-Acc+Vote in every run)", "",
          "The repo reports each cell on its own non-ABSTAIN denominator; here one fixed item set is used for all four cells, so "
          "cells are compared on identical questions. This is not the repo's definition.", "",
          "| unit | run | n common | order (low to high) |", "|---|---|---|---|"]
    L += [f"| {o['unit']} | {o['run']} | {o['n_common']} | {o['order_low_to_high']} |" for o in out["common_order"]]
    L += ["", "## Fixed item set S (non-ABSTAIN in every cell and every run; rate = hallucinated / |S|)", "",
          "S is defined per unit after seeing the data and is smaller than n=384, so items that are often ABSTAIN are excluded "
          "from every number below. This is not the repo's definition (own denominator per cell).", ""]
    for who in ("panel",) + JUDGES:
        rows = [x for x in out["fixed_set"] if x["unit"] == who]
        L += [f"### {who} (|S| = {rows[0]['n_S']})", "",
              "| cell | " + " | ".join(f"run {r}" for r in runs) + " | mean | range (pp) |", "|---|" + "---|" * (len(runs) + 2)]
        for x in rows:
            L.append(f"| {x['cell']} | " + " | ".join(f"{fmt(x[f'run{r}_rate'])} ({x[f'run{r}_halluc']})" for r in runs)
                     + f" | {fmt(x['rate_mean'])} | {x['range_pp']:.1f} |")
        L.append("")
    L += ["", "## Severity (secondary): PENUH / SEBAGIAN counts per run, panel", "", "| cell | " +
          " | ".join(f"run {r} PENUH/SEBAGIAN" for r in runs) + " |", "|---|" + "---|" * len(runs)]
    for c in CELLS:
        rr = [next(r for r in out["rates"] if r["cell"] == c and r["unit"] == "panel" and r["run"] == run) for run in runs]
        L.append(f"| {c} | " + " | ".join(f"{r['penuh']}/{r['sebagian']}" for r in rr) + " |")
    L += ["", "Kappa notes (kappa is sensitive to skewed label distributions; undefined when expected agreement is 1):", ""]
    for s in out["summary"]:
        if s["kappa_note"]:
            L.append(f"- {s['cell']} / {s['unit']}: {s['kappa_note']} (observed agreement {s['pbar_4class']:.3f}, kappa {fmt(s['kappa_4class'], pct=False)})")
    (outdir / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    T = ["% generated by judge_consistency_analysis.py", "\\begin{table}[ht]\\centering\\small",
         "\\caption{Hallucination rate of the panel (excl. ABSTAIN) per judge run; run 1 is the official run.}",
         "\\begin{tabular}{l" + "r" * (len(runs) + 3) + "}\\hline",
         "Config & " + " & ".join(f"Run {r}" for r in runs) + " & Mean & Same label & $\\kappa$ \\\\ \\hline"]
    for c in CELLS:
        s = next(x for x in out["summary"] if x["cell"] == c and x["unit"] == "panel")
        rr = [next(r for r in out["rates"] if r["cell"] == c and r["unit"] == "panel" and r["run"] == run) for run in runs]
        k = "n/a" if s["kappa_4class"] is None else f"{s['kappa_4class']:.3f}"
        T.append(f"{c.replace('+', '+')} & " + " & ".join(f"{100 * r['rate']:.1f}\\%".replace('%', '\\%').replace('\\\\%', '\\%')
                                                       for r in rr)
                 + f" & {100 * s['rate_mean']:.1f}\\% & {100 * s['pct_same_label_4class']:.1f}\\% & {k} \\\\")
    T += ["\\hline\\end{tabular}", "\\end{table}"]
    (outdir / "tables.tex").write_text("\n".join(T).replace("\\\\%", "\\%") + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", type=int, default=[1, 2])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    outdir = Path(a.out) if a.out else REPO / "results" / "judge_consistency" / f"analysis_{len(a.runs)}runs"
    out, missing = analyse(a.runs)
    write_all(out, missing, a.runs, outdir)
    print(f"written to {outdir}")


if __name__ == "__main__":
    main()
