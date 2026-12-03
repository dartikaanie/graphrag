"""Method 3 - Test-retest consistency on the EXISTING 3-run data (primary). Zero API calls.
retest_for() is reused for the 2-run controlled-injection data (supplementary, never merged with this one)."""
from __future__ import annotations
import sys
from itertools import combinations
import numpy as np
from llm_validation.common import data_loader as dl, metrics as mt
from llm_validation.common.reporting import ROOT, f, md_table, write_csv, write_text

CODES = [-1, 0, 1, 2]; NM = {-1: "ABSTAIN", 0: "FAKTUAL", 1: "SEBAGIAN", 2: "PENUH"}


def retest_for(Y, unit, group, nruns):
    """Y[unit][group]: (runs, items). Returns (summary rows, transition rows, inconsistent item indices)."""
    A = Y[unit][group][:nruns]
    rows = []
    for a, b in combinations(range(nruns), 2):
        x, y = A[a], A[b]
        p = mt.pairwise(x, y)
        both = (x >= 0) & (y >= 0)
        flips = int(((x >= 1) != (y >= 1))[both].sum())
        abs_change = int(((x == -1) != (y == -1)).sum())
        sev_change = int(((x != y) & both & ((x >= 1) == (y >= 1)) & (x >= 1)).sum())
        rows.append({"unit": unit, "group": group, "comparison": f"run{a+1}-run{b+1}", "n_matched": p["n"],
                     "pct_agree": p["pct_agree"], "kappa": p["kappa"], "binary_flips": flips,
                     "flip_rate": flips / p["n"] if p["n"] else float("nan"), "abstain_status_changes": abs_change,
                     "severity_changes_within_hallucinated": sev_change,
                     "label4_identical_pct": float((x == y).mean())})
    rates = [mt.rate(A[r])["rate"] for r in range(nruns)]
    row = {"unit": unit, "group": group, "comparison": f"all {nruns} runs", "rate_mean": float(np.mean(rates)),
           "rate_sd": float(np.std(rates, ddof=1)), "rate_min": float(min(rates)), "rate_max": float(max(rates)),
           "abstain_all_runs_same": float(((A == -1) == (A[0] == -1)).all(0).mean())}
    if nruns == 3:
        br = mt.binary_reliability(A)
        row.update({"n_matched": br["n_complete"], "alpha": br["alpha"], "ac1": br["ac1"], "fleiss": br["fleiss"],
                    "pct_all_agree": mt.full_agreement(A)["pct_all_agree"]})
    else:
        ok = (A >= 0).all(0); row.update({"n_matched": int(ok.sum()), "pct_all_agree": float(((A[:, ok] >= 1) == (A[0, ok] >= 1)).all(0).mean())})
    rows.append(row)
    T = np.zeros((4, 4), int)
    for x, y in zip(A[0], A[1]):
        T[CODES.index(x), CODES.index(y)] += 1
    trans = [{"unit": unit, "group": group, "from_run1": NM[c], **{f"to_run2_{NM[d]}": int(T[i, j]) for j, d in enumerate(CODES)}}
             for i, c in enumerate(CODES)]
    bad = np.where(~(A == A[0]).all(0))[0]
    return rows, trans, bad


def main():
    Y, qids = dl.load_existing()
    par = dl.parity_report()
    rows, trans, bad = [], [], []
    for u in dl.UNITS:
        for g in dl.CELLS:
            r, t, b = retest_for(Y, u, g, 3)
            rows += r; trans += t
            bad += [{"unit": u, "cell": g, "question_id": qids[i], "labels_run1_2_3": "/".join(dl.ex.CODE and [{-1: "ABS", 0: "F", 1: "SEB", 2: "PEN"}[int(Y[u][g][k][i])] for k in range(3)])} for i in b]
    OUT = ROOT / "results" / "test_retest_consistency" / "existing"
    write_csv(OUT / "consistency.csv", rows); write_csv(OUT / "transitions_run1_run2.csv", trans); write_csv(OUT / "inconsistent_items.csv", bad)
    pair = [r for r in rows if r["comparison"].startswith("run")]
    allr = [r for r in rows if r["comparison"].startswith("all")]
    md = ["# Method 3 - Test-retest consistency (existing 3-run data, PRIMARY)", "",
          "Zero API calls. Runs 1-3 judge the same frozen answers with the same prompt, model, temperature, max_tokens, response format and extra_body: "
          "verified on every (item, judge) pair of every cell (counts below). Binary view = hallucinated vs not; comparisons use items non-ABSTAIN in both runs (n_matched). "
          "ABSTAIN status changes are counted separately from label flips. Alpha/AC1/Fleiss are the repo's original functions. "
          "Identical outputs would be observed repeatability under this configuration only; flips here show the endpoint is not fully deterministic at temperature 0.", "",
          "## Input parity across runs", md_table(["cell", "(item,judge) pairs compared", "with any difference"], [[c, v["items_compared"], v["items_with_any_difference"]] for c, v in par.items()]), "",
          "## Pairwise run comparisons", md_table(["unit", "cell", "pair", "n_matched", "% agree", "kappa", "flips", "flip rate", "ABSTAIN changes", "severity changes"],
              [[r["unit"], r["group"], r["comparison"], r["n_matched"], f(r["pct_agree"]), f(r["kappa"]), r["binary_flips"], f(r["flip_rate"]), r["abstain_status_changes"], r["severity_changes_within_hallucinated"]] for r in pair]), "",
          "## All three runs", md_table(["unit", "cell", "n complete", "% all agree", "alpha", "AC1", "Fleiss", "rate mean", "sd", "min", "max", "ABSTAIN same all runs"],
              [[r["unit"], r["group"], r["n_matched"], f(r["pct_all_agree"]), f(r["alpha"]), f(r["ac1"]), f(r["fleiss"]), f(r["rate_mean"]), f(r["rate_sd"]), f(r["rate_min"]), f(r["rate_max"]), f(r["abstain_all_runs_same"])] for r in allr]), "",
          f"Items with any label difference across runs: {len(bad)} (unit x cell x item) in `inconsistent_items.csv`; transition matrices run 1 -> run 2 in `transitions_run1_run2.csv`."]
    write_text(ROOT / "reports" / "test_retest_existing.md", "\n".join(md) + "\n")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 4, figsize=(14, 3.2), sharey=False)
    for ax, u in zip(axs, dl.UNITS):
        for ci, g in enumerate(dl.CELLS):
            rs = [mt.rate(Y[u][g][k])["rate"] for k in range(3)]
            ax.plot([ci] * 3, rs, "o", alpha=.6); ax.plot([ci], [np.mean(rs)], "k_", ms=14)
        ax.set_xticks(range(5), dl.CELLS, rotation=30); ax.set_title(u); ax.set_ylabel("hallucination rate")
    fig.tight_layout(); (ROOT / "reports" / "figures").mkdir(parents=True, exist_ok=True)
    fig.savefig(ROOT / "reports" / "figures" / "rate_variation_existing.png", dpi=150)
    print("ok", len(rows), len(bad))


if __name__ == "__main__":
    sys.exit(main())
