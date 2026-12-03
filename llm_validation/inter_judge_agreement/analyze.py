"""Method 2 - Inter-judge agreement on the EXISTING data (zero API calls). The controlled-injection data is analysed
by the same function (agreement_for) once its judge results exist."""
from __future__ import annotations
import sys
from itertools import combinations
import numpy as np
from llm_validation.common import data_loader as dl, metrics as mt
from llm_validation.common.reporting import ROOT, f, md_table, write_csv, write_text

OUT = ROOT / "results" / "inter_judge_agreement" / "existing"
J = dl.JUDGES


def agreement_for(Y, group, run_idx):
    """Y[unit][group] (runs, items). Returns list of metric rows for one group and one run index."""
    M = np.stack([Y[j][group][run_idx] for j in J])
    rows = []
    common = (M >= 0).all(0)
    nc = int(common.sum())
    for a, b in combinations(J, 2):
        # PRIMARY: common subset (non-ABSTAIN for all three judges), as in the original T2
        p = mt.pairwise(Y[a][group][run_idx][common], Y[b][group][run_idx][common])
        rows.append({"scope": f"{a}-{b}", "metric": "binary pairwise [PRIMARY: common subset]", "n": p["n"], "n_excluded": M.shape[1] - p["n"], "pct_agree": p["pct_agree"], "kappa": p["kappa"]})
        # SECONDARY: pairwise subset (non-ABSTAIN for the two judges compared)
        p = mt.pairwise(Y[a][group][run_idx], Y[b][group][run_idx])
        rows.append({"scope": f"{a}-{b}", "metric": "binary pairwise [secondary: pairwise subset]", "n": p["n"], "n_excluded": M.shape[1] - p["n"], "pct_agree": p["pct_agree"], "kappa": p["kappa"]})
    fa = mt.full_agreement(M); br = mt.binary_reliability(M); ab = mt.abstain_reliability(M)
    rows += [{"scope": "3 judges", "metric": "binary full agreement", "n": fa["n"], "pct_agree": fa["pct_all_agree"]},
             {"scope": "3 judges", "metric": "binary alpha/AC1/Fleiss", "n": br["n_complete"], "n_alpha": br["n_alpha"],
              "alpha": br["alpha"], "ac1": br["ac1"], "fleiss": br["fleiss"]},
             {"scope": "3 judges", "metric": "severity (NEW definitions)", "n": int((M >= 0).all(0).sum()),
              "alpha_ordinal": mt.ordinal_alpha(M), "ac2": mt.gwet_ac2(M)},
             {"scope": "3 judges", "metric": "ABSTAIN vs not", "n": ab["n"], "pct_agree": ab["pct_all_agree"],
              "alpha": ab["alpha"], "ac1": ab["ac1"], "fleiss": ab["fleiss"]}]
    for r in rows:
        r.update({"group": group, "run": run_idx + 1})
    return rows


def main():
    Y, qids = dl.load_existing()
    rows, dist, dis = [], [], []
    for g in dl.CELLS:
        for r in range(3):
            rows += agreement_for(Y, g, r)
            for u in dl.UNITS:
                d = mt.distribution(Y[u][g][r]); d.update({"group": g, "run": r + 1, "unit": u, **{"rate": mt.rate(Y[u][g][r])["rate"]}})
                dist.append(d)
        # disagreement analysis (run 1): how many items split 2-1 / 3 different, by judge pattern
        M = np.stack([Y[j][g][0] for j in J]); ok = (M >= 0).all(0); H = (M[:, ok] >= 1)
        split = ~(H == H[0]).all(0)
        pat = {}
        for col in H[:, split].T:
            odd = [J[i] for i in range(3) if (col[i] != col).sum() == 1 and col[i] != np.bool_(col.sum() >= 2)]
            pat[",".join(odd) or "n/a"] = pat.get(",".join(odd) or "n/a", 0) + 1
        dis.append({"group": g, "n_complete": int(ok.sum()), "n_split": int(split.sum()), **{f"odd_one_out_{k}": v for k, v in pat.items()}})
    write_csv(OUT / "agreement.csv", rows); write_csv(OUT / "label_distribution.csv", dist); write_csv(OUT / "disagreement.csv", dis)
    tab = lambda metric, cols: md_table(["cell", "run", "scope", "n"] + cols,
        [[r["group"], r["run"], r["scope"], r["n"]] + [f(r.get(c)) for c in cols] for r in rows if r["metric"] == metric])
    md = ["# Method 2 - Inter-judge agreement (existing 5-cell, 3-run data)", "",
          "Zero API calls. Denominators: binary rows use items non-ABSTAIN for all raters concerned (pairwise: both judges); alpha uses items with >= 2 non-ABSTAIN judges; AC1/Fleiss use complete cases. Statistics are the repo's original functions. Severity metrics (ordinal alpha, AC2 linear weights) are **new definitions**, reported separately. Agreement is not evidence of factual correctness.", "",
          "## Binary pairwise (percent agreement, Cohen kappa). Primary = common subset (non-ABSTAIN for all 3 judges, as original T2); secondary = pairwise subset. n = evaluated items; excluded counts in CSV (n_excluded)", tab("binary pairwise [PRIMARY: common subset]", ["pct_agree", "kappa"]) + "\n\n### Secondary: pairwise subset\n\n" + tab("binary pairwise [secondary: pairwise subset]", ["pct_agree", "kappa"]), "",
          "## Binary, 3 judges", tab("binary full agreement", ["pct_agree"]), "", tab("binary alpha/AC1/Fleiss", ["alpha", "ac1", "fleiss"]), "",
          "## Severity (NEW: ordinal alpha, Gwet AC2), complete cases", tab("severity (NEW definitions)", ["alpha_ordinal", "ac2"]), "",
          "## ABSTAIN decisions", tab("ABSTAIN vs not", ["pct_agree", "alpha", "ac1", "fleiss"]), "",
          "## Label distribution per judge and panel", md_table(["cell", "run", "unit", "FAKTUAL", "SEBAGIAN", "PENUH", "ABSTAIN", "rate"],
              [[d["group"], d["run"], d["unit"], d["FAKTUAL"], d["SEBAGIAN"], d["PENUH"], d["ABSTAIN"], f(d["rate"])] for d in dist])]
    write_text(ROOT / "reports" / "inter_judge_agreement_existing.md", "\n".join(md) + "\n")
    # heatmap: mean pairwise kappa per cell
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    pairs = [f"{a}-{b}" for a, b in combinations(J, 2)]
    Z = np.array([[np.mean([r["kappa"] for r in rows if r["group"] == g and r["scope"] == p and r["metric"] == "binary pairwise [PRIMARY: common subset]"]) for p in pairs] for g in dl.CELLS])
    fig, ax = plt.subplots(figsize=(6, 3.5)); im = ax.imshow(Z, vmin=0, vmax=1, cmap="viridis")
    ax.set_xticks(range(3), pairs, rotation=20); ax.set_yticks(range(5), dl.CELLS)
    for i in range(5):
        for k in range(3): ax.text(k, i, f"{Z[i, k]:.2f}", ha="center", va="center", color="w")
    fig.colorbar(im, label="Cohen kappa (mean of 3 runs)"); fig.tight_layout()
    (ROOT / "reports" / "figures").mkdir(parents=True, exist_ok=True); fig.savefig(ROOT / "reports" / "figures" / "agreement_heatmap_existing.png", dpi=150)
    print("ok", len(rows))


if __name__ == "__main__":
    sys.exit(main())
