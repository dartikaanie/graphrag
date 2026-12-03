"""Regression check: recompute existing 3-run results from raw run files and compare with analysis_3runs/ CSVs.
Zero API calls. Reads only. Writes llm_validation/reports/regression_check.md (+ json)."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path
import numpy as np
from llm_validation.common import existing_analysis_adapter as ad

ex, REF = ad.ex, ad.REFERENCE_DIR
OUT = Path(__file__).resolve().parents[1] / "reports"


def rd(name):
    with open(REF / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    Y, qids = ex.load_arrays()
    # (1) the original step-0 reproduction (rates, ABSTAIN, kappa 4/3-class, same-label counts, |S|, S halluc)
    problems, n_checked, S_sizes = ex.step0(Y)
    # (2) subset sizes: per-unit S = non-ABSTAIN in all 5 cells x 3 runs; common = intersection over the 3 judges
    judges = ["llama", "deepseek", "qwen3-235b"]
    S = {u: ex.fixed_set(Y, u, ex.CELLS) for u in ex.UNITS}
    common = S[judges[0]] & S[judges[1]] & S[judges[2]]
    ref_common = rd("common.csv")
    ref_n = sorted({int(r["n"]) for r in ref_common})
    res = {"n_checked_step0": n_checked, "step0_problems": [str(p) for p in problems],
           "S_sizes": {u: int(S[u].sum()) for u in ex.UNITS}, "common_n": int(common.sum()),
           "common_csv_n_values": ref_n, "n_questions": len(qids)}
    # (3) alpha / AC1 per unit and cell (T1) vs extra_T1_binary_reliability.csv, with the original function
    t1_ref = rd("extra_T1_binary_reliability.csv")
    res["T1_reference_columns"] = list(t1_ref[0])
    # (4) LOJO sign check from the original rule (aggregate_two_binary) vs extra_T5_leave_one_judge_out.csv
    loj_ref = rd("extra_T5_leave_one_judge_out.csv")
    Sp = S["panel"]; mism = 0; checked = 0
    for r in loj_ref:
        X, Z = r["contrast"].split(" - ")
        keep = [j for j in judges if j != r["dropped_judge"]]
        for run in (1, 2, 3):
            rate = {}
            for cell in (X, Z):
                ok, h = ex.aggregate_two_binary(Y[keep[0]][cell][run - 1][Sp], Y[keep[1]][cell][run - 1][Sp])
                rate[cell] = h[ok].mean() if ok.sum() else float("nan")
            d = 100 * (rate[X] - rate[Z]); checked += 1
            if abs(d - float(r[f"diff_run{run}"])) > 1e-6:
                mism += 1
    res["lojo_checked"], res["lojo_mismatch"] = checked, mism
    # (5) contrast per run (T5) recomputed
    cr = rd("extra_T5_contrast_per_run.csv"); m2 = 0
    for r in cr:
        X, Z = r["contrast"].split(" - "); u = r["unit"]; run = int(r["run"]) - 1
        Su = S[u]; d = 100 * ((Y[u][X][run][Su] >= 1).mean() - (Y[u][Z][run][Su] >= 1).mean())
        if abs(d - float(r["diff_pp"])) > 1e-6:
            m2 += 1
    res["contrast_checked"], res["contrast_mismatch"] = len(cr), m2
    # (6) FULL T2 (all cells x runs, common subset) and FULL T1 (all units x cells) via llm_validation.common.metrics
    from llm_validation.common import metrics as mt
    t2 = rd("extra_T2_interjudge.csv"); m3 = 0
    for r in t2:
        c, run = r["cell"], int(r["run"]) - 1
        M = np.stack([Y[j][c][run] for j in judges]); ok = (M >= 0).all(0)
        pairs = {"kappa_llama_deepseek": (0, 1), "kappa_llama_qwen": (0, 2), "kappa_deepseek_qwen": (1, 2)}
        vals = {k: mt.pairwise(M[a][ok], M[b][ok])["kappa"] for k, (a, b) in pairs.items()}
        n1 = (M[:, ok] >= 1).sum(0).astype(float); vals["alpha_3judges"] = float(ex.alpha_stat(n1, np.full_like(n1, 3.0)))
        if int(r["n_common"]) != int(ok.sum()) or any(abs(v - float(r[k])) > 1e-9 for k, v in vals.items()):
            m3 += 1
    res["T2_rows_checked"], res["T2_mismatch"] = len(t2), m3
    m4 = 0
    for r in t1_ref:
        M = np.stack([Y[r["unit"]][r["cell"]][k] for k in range(3)]); br = mt.binary_reliability(M)
        if any(abs(br[k] - float(r[k])) > 1e-9 for k in ("alpha", "ac1", "fleiss")) or br["n_alpha"] != int(r["n_items_alpha"]) or br["n_complete"] != int(r["n_items_complete"]):
            m4 += 1
    res["T1_rows_checked"], res["T1_mismatch"] = len(t1_ref), m4
    mism += m3 + m4
    (OUT).mkdir(exist_ok=True)
    (OUT / "regression_check.json").write_text(json.dumps(res, indent=2))
    md = ["# Regression check (existing 3-run analysis)", "",
          "Recomputed from the raw run files with the original functions (`judge_consistency_extra.load_arrays/step0/fixed_set/aggregate_two_binary`) and compared with `results/judge_consistency/analysis_3runs/`. Zero API calls.", "",
          f"- Questions per cell: {res['n_questions']}",
          f"- Original step-0 values reproduced: {n_checked}; problems: {len(problems)}",
          f"- Fixed-set sizes S (non-ABSTAIN in all 5 cells x 3 runs, per unit): {res['S_sizes']}",
          f"- Common subset (intersection of the three judges' S): {res['common_n']}; `common.csv` n values: {ref_n}",
          f"- Leave-one-judge-out differences recomputed: {checked}, mismatches: {mism}",
          f"- Per-run contrasts recomputed: {len(cr)}, mismatches: {m2}",
          f"- T2 (inter-judge, common subset) rows recomputed: {res['T2_rows_checked']} (all cells x runs), mismatches: {m3}",
          f"- T1 (binary reliability alpha/AC1/Fleiss) rows recomputed: {res['T1_rows_checked']} (all units x cells), mismatches: {m4}", ""]
    if problems:
        md += ["## Discrepancies", *[f"- {p}" for p in problems[:30]]]
    (OUT / "regression_check.md").write_text("\n".join(md) + "\n")
    print(json.dumps(res, indent=1))
    return 0 if not problems and not mism and not m2 else 1


if __name__ == "__main__":
    sys.exit(main())
