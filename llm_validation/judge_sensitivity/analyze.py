"""Method 4 - Judge sensitivity analysis on the EXISTING data. Zero API calls.
Reuse: ex.fixed_set (matched subset), ex.aggregate_two_binary (original LOJO rule), ex.t6 (paired item-bootstrap CI,
McNemar, Holm; run with outputs redirected). NEW definitions (reported separately): strict/lenient two-judge bounds,
relative change, direction-stability counts. Comparison direction everywhere: first minus second (negative = first lower)."""
from __future__ import annotations
import csv, sys
import numpy as np
from llm_validation.common import data_loader as dl, existing_analysis_adapter as ad
from llm_validation.common.reporting import ROOT, f, md_table, write_csv, write_text

ex = ad.ex
PRIMARY = [("A", "C-Acc"), ("A", "C-Acc+Vote"), ("B-Vec", "C-Acc"), ("B-Vec", "C-Acc+Vote"), ("C-Acc", "C-Acc+Vote")]
EXPLORATORY = [c for c in ex.CONTRASTS if c not in PRIMARY]
J = dl.JUDGES


def hrate(y, mask=None):
    y = y if mask is None else y[mask]
    den = (y >= 0).sum()
    return float((y >= 1).sum() / den) if den else float("nan")


def two_judge(Y, keep, cell, run, S, mode):
    """mode original|strict|lenient on items in S. Returns (rate, n_evaluable, n_excluded_abstain_involved)."""
    x, y = Y[keep[0]][cell][run][S], Y[keep[1]][cell][run][S]
    valid = (x >= 0) & (y >= 0)
    if mode == "original":
        ok, h = ex.aggregate_two_binary(x, y); n = int(ok.sum())
        return (float(h[ok].mean()) if n else float("nan")), n, int((~valid).sum())
    hx, hy = x >= 1, y >= 1
    h = (hx & hy) if mode == "strict" else (hx | hy)
    n = int(valid.sum())
    return (float(h[valid].mean()) if n else float("nan")), n, int((~valid).sum())


def main():
    Y, qids = dl.load_existing()
    S = {u: ex.fixed_set(Y, u, dl.CELLS) for u in dl.UNITS}
    Sp = S["panel"]
    # 1. rates
    rate_rows = []
    for u in dl.UNITS:
        for c in dl.CELLS:
            for r in range(3):
                y = Y[u][c][r]
                rate_rows.append({"unit": u, "cell": c, "run": r + 1, "rate_own_denominator": hrate(y),
                                  "n_own_denominator": int((y >= 0).sum()), "rate_matched_S": hrate(y, S[u]), "n_S": int(S[u].sum())})
    # 2/4. contrasts per unit x run on S (own denominator reported too)
    con_rows = []
    for kind, lst in (("primary", PRIMARY), ("exploratory", EXPLORATORY)):
        for X, Z in lst:
            for u in dl.UNITS:
                for r in range(3):
                    a, b = hrate(Y[u][X][r], S[u]), hrate(Y[u][Z][r], S[u])
                    ao, bo = hrate(Y[u][X][r]), hrate(Y[u][Z][r])
                    con_rows.append({"kind": kind, "contrast": f"{X} - {Z}", "unit": u, "run": r + 1, "n_S": int(S[u].sum()),
                                     "diff_pp_S": 100 * (a - b), "rel_change_pct_S": 100 * (a - b) / b if b else float("nan"),
                                     "diff_pp_own": 100 * (ao - bo), "direction": int(np.sign(round(100 * (a - b), 9)))})
    # 3. LOJO + strict / lenient on common evaluable subset S(panel)
    lo_rows = []
    configs = [("full panel", None)] + [(f"exclude {d}", [j for j in J if j != d]) for d in J]
    for X, Z in PRIMARY + EXPLORATORY:
        for name, keep in configs:
            modes = ["panel"] if keep is None else ["original", "strict", "lenient"]
            for mode in modes:
                ds, ns = [], []
                for r in range(3):
                    if keep is None:
                        a, b = hrate(Y["panel"][X][r], Sp), hrate(Y["panel"][Z][r], Sp); n = int(((Y["panel"][X][r][Sp] >= 0) & (Y["panel"][Z][r][Sp] >= 0)).sum()); ex_ab = 0
                    else:
                        a, na, ea = two_judge(Y, keep, X, r, Sp, mode); b, nb, eb = two_judge(Y, keep, Z, r, Sp, mode); n, ex_ab = min(na, nb), max(ea, eb)
                    ds.append(100 * (a - b)); ns.append((n, ex_ab))
                lo_rows.append({"kind": "primary" if (X, Z) in PRIMARY else "exploratory", "contrast": f"{X} - {Z}", "configuration": name, "rule": mode,
                                **{f"diff_pp_run{r+1}": ds[r] for r in range(3)}, "mean_diff_pp": float(np.nanmean(ds)),
                                "min_n_evaluable": min(n for n, _ in ns), "max_items_excluded_abstain_involved": max(e for _, e in ns), "n_common_S": int(Sp.sum())})
    # 5. direction stability across units x runs (own S per unit) and across LOJO configs x runs
    dir_rows = []
    for X, Z in PRIMARY + EXPLORATORY:
        sel = [r for r in con_rows if r["contrast"] == f"{X} - {Z}"]
        d = np.array([r["diff_pp_S"] for r in sel]); sg = np.array([r["direction"] for r in sel])
        per_unit = {u: [r["direction"] for r in sel if r["unit"] == u] for u in dl.UNITS}
        panel_d = np.array([r["diff_pp_S"] for r in sel if r["unit"] == "panel"])
        dir_rows.append({"kind": "primary" if (X, Z) in PRIMARY else "exploratory", "contrast": f"{X} - {Z}", "n_combinations": len(sel),
                         "n_decrease": int((sg < 0).sum()), "n_increase": int((sg > 0).sum()), "n_unchanged": int((sg == 0).sum()),
                         "mean_diff_pp": float(d.mean()), "min_diff_pp": float(d.min()), "max_diff_pp": float(d.max()), "sd_diff_pp": float(d.std(ddof=1)),
                         "panel_mean_diff_pp": float(panel_d.mean()),
                         **{f"{u}_dirs": "".join({-1: "-", 0: "0", 1: "+"}[x] for x in per_unit[u]) for u in dl.UNITS},
                         "sign_flips_in_lojo_original": sum(1 for l in lo_rows if l["contrast"] == f"{X} - {Z}" and l["rule"] == "original" and np.sign(l["mean_diff_pp"]) != np.sign(np.mean(panel_d)))})
    # 6. uncertainty: reuse original T6 with outputs redirected; verify against the reference CSV
    scratch = ROOT / "results" / "judge_sensitivity" / "_t6_scratch"; ad.redirect_outputs(scratch)
    ex.t6(Y); t6 = ex.CSV_OUT["T6_paired_contrasts"]
    ref = list(csv.DictReader(open(ad.REFERENCE_DIR / "extra_T6_paired_contrasts.csv")))
    mism = sum(1 for a_, b_ in zip(t6, ref) if abs(a_["mean_diff_pp"] - float(b_["mean_diff_pp"])) > 1e-9 or abs(a_["mcnemar_p_holm"] - float(b_["mcnemar_p_holm"])) > 1e-9)
    unc = [{**r, "kind": "primary" if tuple(r["contrast"].split(" - ")) in PRIMARY else "exploratory",
            "ci_excludes_zero": bool(r["ci_lo_pp"] > 0 or r["ci_hi_pp"] < 0)} for r in t6]
    OUT = ROOT / "results" / "judge_sensitivity"
    for n_, rows in (("rates", rate_rows), ("contrasts_per_run", con_rows), ("lojo_strict_lenient", lo_rows), ("direction_stability", dir_rows), ("uncertainty_T6", unc)):
        write_csv(OUT / f"{n_}.csv", rows)
    # report
    P = [r for r in dir_rows if r["kind"] == "primary"]; E_ = [r for r in dir_rows if r["kind"] == "exploratory"]
    U = [r for r in unc if r["unit"] == "panel"]
    md = ["# Method 4 - Judge sensitivity analysis (existing data)", "",
          "Zero API calls. Direction = first minus second cell (negative = first lower). Matched subset S = items non-ABSTAIN in all 5 cells and 3 runs, per unit "
          f"(Llama {S['llama'].sum()}, DeepSeek {S['deepseek'].sum()}, Qwen {S['qwen3-235b'].sum()}, panel {Sp.sum()}); own-denominator differences are in `contrasts_per_run.csv`. "
          "Judges, runs and panel are derived from the same items, so the 12 unit x run combinations are dependent observations; direction counts are descriptive evidence, not independent replications, and direction consistency is not statistical significance. "
          f"Uncertainty is the original T6 (3-run-mean difference, item bootstrap CI, McNemar on 3-run majority, Holm over 7 contrasts per unit), re-run with redirected output; reproduction mismatches vs reference CSV: {mism} of {len(t6)}.", "",
          "## Direction stability (12 combinations = 4 units x 3 runs; per-unit strings are runs 1-3)",
          md_table(["kind", "contrast", "dec", "inc", "0", "mean pp", "min", "max", "sd", "panel mean pp", "llama", "deepseek", "qwen", "panel"],
                   [[r["kind"], r["contrast"], r["n_decrease"], r["n_increase"], r["n_unchanged"], f(r["mean_diff_pp"], 2), f(r["min_diff_pp"], 2), f(r["max_diff_pp"], 2), f(r["sd_diff_pp"], 2), f(r["panel_mean_diff_pp"], 2),
                     r["llama_dirs"], r["deepseek_dirs"], r["qwen3-235b_dirs"], r["panel_dirs"]] for r in P + E_]), "",
          "## Paired uncertainty, panel (T6)", md_table(["kind", "contrast", "n_S", "mean diff pp", "95% CI", "CI excludes 0", "McNemar p", "Holm p"],
                   [[r["kind"], r["contrast"], r["n_S"], f(r["mean_diff_pp"], 2), f"[{r['ci_lo_pp']:.2f}, {r['ci_hi_pp']:.2f}]", r["ci_excludes_zero"], f(r["mcnemar_p"]), f(r["mcnemar_p_holm"])] for r in U]), "",
          "## Per-judge CIs excluding 0", md_table(["unit", "contrast", "mean diff pp", "95% CI", "Holm p"],
                   [[r["unit"], r["contrast"], f(r["mean_diff_pp"], 2), f"[{r['ci_lo_pp']:.2f}, {r['ci_hi_pp']:.2f}]", f(r["mcnemar_p_holm"])] for r in unc if r["ci_excludes_zero"]] or [["none", "", "", "", ""]]), "",
          "## Leave-one-judge-out and strict/lenient bounds (primary contrasts; mean over 3 runs of the difference in pp, common subset S(panel))",
          "Rules: `original` = repo 2-judge rule (item counts only if the two judges agree on hallucinated status); `strict` = hallucinated only if both are; `lenient` = if either is. strict/lenient use items with two non-ABSTAIN predictions; items with an ABSTAIN among the two are excluded and counted in the CSV (`max_items_excluded_abstain_involved`). These are CONDITIONAL bounds on the eligible subset (items with two non-ABSTAIN predictions in the compared cells); they are not bounds for the whole dataset, and the denominator (min n evaluable, of n_common_S) is shown per row. The original-rule rows preserve the repo's original handling and are the reproduction analysis. These rules are exploratory and do not replace the official panel.",
          md_table(["contrast", "configuration", "rule", "mean diff pp", "run1", "run2", "run3", "min n evaluable"],
                   [[r["contrast"], r["configuration"], r["rule"], f(r["mean_diff_pp"], 2), f(r["diff_pp_run1"], 2), f(r["diff_pp_run2"], 2), f(r["diff_pp_run3"], 2), r["min_n_evaluable"]] for r in lo_rows if r["kind"] == "primary"])]
    write_text(ROOT / "reports" / "judge_sensitivity_existing.md", "\n".join(md) + "\n")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    names = [f"{X} - {Z}" for X, Z in PRIMARY + EXPLORATORY]
    Zm = np.array([[np.mean([r["diff_pp_S"] for r in con_rows if r["contrast"] == n and r["unit"] == u]) for u in dl.UNITS] for n in names])
    fig, ax = plt.subplots(figsize=(6, 5)); v = np.abs(Zm).max(); im = ax.imshow(Zm, cmap="RdBu_r", vmin=-v, vmax=v)
    ax.set_xticks(range(4), dl.UNITS, rotation=20); ax.set_yticks(range(len(names)), names)
    for i in range(len(names)):
        for k in range(4): ax.text(k, i, f"{Zm[i,k]:+.1f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, label="mean diff pp (first - second)"); fig.tight_layout()
    (ROOT / "reports" / "figures").mkdir(parents=True, exist_ok=True); fig.savefig(ROOT / "reports" / "figures" / "direction_matrix_existing.png", dpi=150)
    print("ok; T6 mismatches", mism)


if __name__ == "__main__":
    sys.exit(main())
