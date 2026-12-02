"""
judge_consistency_extra3.py
---------------------------
T13 (exploratory): binary inter-run reliability on the fixed item set S (non-ABSTAIN in every cell and run, per unit), so
that all cells are judged on identical items, compared with T1 (own item set per cell). Read-only on all judge records, on
the old code and on the output of T1-T12.

Run order: judge_consistency_analysis.py --runs 1 2 3 -> judge_consistency_extra.py -> judge_consistency_extra2.py ->
judge_consistency_extra3.py (each script rewrites everything below its own marker, so run them in this order).
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import numpy as np

EVAL_DIR = Path(__file__).resolve().parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import judge_consistency_extra as x  # noqa: E402

OUT = x.OUT
CELLS, UNITS = x.CELLS, x.UNITS
SEED3 = 20261213
B = 2000
MARK2, MARK3 = "<!-- EXTRA2-START -->", "<!-- EXTRA3-START -->"
LEGEND = ("Conventions, not tests. Krippendorff: alpha >= 0.80 reliable, 0.667-0.80 tentative, < 0.667 unreliable; kappa "
          "(Landis & Koch): 0.61-0.80 substantial, 0.81-1.00 almost perfect.")
CAVEAT = ("A rise or fall between T1 and S can come from the change of item set (S drops the items that are often ABSTAIN and "
          "puts every cell on the same items), not from a change in the quality of the judge.")
INTERP3: dict[str, str] = {
    "T13a": "On S the panel has alpha 0.637-0.697 and kappa 0.636-0.697 across the five cells (CI widths about 0.15-0.18): 'tentative' "
            "by the alpha convention for A, B-Acc and C-Acc+Vote, below 0.667 for B-Vec and C-Acc, and 'substantial' by the kappa "
            "convention for all five. DeepSeek is at 0.665-0.748 and Qwen3-235B at 0.558-0.637 (all below 0.667), while Llama is at "
            "0.486-0.710 with wide CIs although its AC1 is 0.952-0.985. The differences between cells are smaller than the CI widths.",
    "T13b": "Moving from the own item set to S changes the panel's kappa by -0.050 (A) to +0.028 (C-Acc); over the 20 unit x cell pairs the "
            "kappa changes by -0.063 to +0.093 (alpha up to +0.114 for Llama B-Acc), 11 up and 9 down. A falls in all four units "
            "(-0.023 to -0.063) and is the cell that loses the most items (384 to 253-280), and the largest rises are for Llama B-Acc "
            "and C-Acc. For B-Vec, B-Acc, C-Acc and C-Acc+Vote the panel's kappa stays within 0.028 of its T1 value.",
    "T13c": "On S, 81-85% of the panel's items keep the same label in all 3 runs and the mean raw agreement between run pairs is "
            "87.4-89.9%, against a kappa and alpha of 0.636-0.697. For Llama the raw agreement is 95.7-98.6% although its alpha is "
            "0.486-0.710, because only 2-6% of its labels are hallucinated; DeepSeek is at 84.2-88.9% and Qwen3-235B at 80.6-83.9%.",
}


def sec(title, definition, body, key, note=""):
    parts = [f"## {title}", "", definition, "", body]
    if note:
        parts += ["", note]
    if INTERP3.get(key):
        parts += ["", INTERP3[key]]
    return "\n".join(parts) + "\n"


def kci(v, lo, hi):
    return x.kci(v, lo, hi)


# ----------------------------------------------------------------------------- step 0
def step0(Y):
    problems, info = [], {}
    sizes = {u: int(x.fixed_set(Y, u, CELLS).sum()) for u in UNITS}
    info["sizes"] = sizes
    if [sizes[u] for u in ("llama", "deepseek", "qwen3-235b", "panel")] != [280, 253, 261, 265]:
        problems.append(("|S|", sizes))
    # b. unit test of Fleiss kappa (10 items, 3 raters): 1-2 HHH, 3-7 TTT, 8 HHT, 9 HTT, 10 TTT
    n1 = np.array([3, 3, 0, 0, 0, 0, 0, 2, 1, 0], float)
    m = np.full(10, 3.0)
    pa, pi = x._pa_pi(n1, m)
    pe = pi ** 2 + (1 - pi) ** 2
    kap = float(x.fleiss_stat(n1, m))
    info["unit_test"] = (float(pa), float(pe), kap)
    if not (abs(pa - 0.8667) < 5e-4 and abs(pe - 0.58) < 5e-4 and abs(kap - 0.683) < 5e-4):
        problems.append(("Fleiss unit test", info["unit_test"]))
    # c. T1 reproduction (complete cases, own item set of each cell) against extra_T1_binary_reliability.csv
    rows = x.read_csv(OUT / "extra_T1_binary_reliability.csv")
    worst = 0.0
    for r in rows:
        Yc = Y[r["unit"]][r["cell"]]
        n1c = (Yc >= 1).sum(0).astype(float)
        mc = (Yc >= 0).sum(0).astype(float)
        for nm, fn in (("alpha", x.alpha_stat), ("fleiss", x.fleiss_stat), ("ac1", x.ac1_stat)):
            v = float(fn(n1c, mc))
            worst = max(worst, abs(v - float(r[nm])))
            if abs(v - float(r[nm])) > 1e-9:
                problems.append(("T1", r["unit"], r["cell"], nm, v, r[nm]))
    info["t1_worst_diff"] = worst
    spot = {(r["unit"], r["cell"]): float(r["fleiss"]) for r in rows}
    info["spot"] = [spot[("panel", "C-Acc")], spot[("llama", "A")], spot[("deepseek", "B-Acc")]]
    if [round(v, 3) for v in info["spot"]] != [0.608, 0.665, 0.697]:
        problems.append(("spot values", info["spot"]))
    return problems, info


# ----------------------------------------------------------------------------- T13
def t13(Y):
    rng = np.random.default_rng(SEED3)
    a_rows, c_rows = [], []
    for u in UNITS:
        S = x.fixed_set(Y, u, CELLS)
        n = int(S.sum())
        idx = rng.integers(0, n, (B, n))
        for c in CELLS:
            Hs = (Y[u][c][:, S] >= 1)
            n1 = Hs.sum(0).astype(float)
            m = np.full(n, 3.0)
            row = {"unit": u, "cell": c, "n_S": n}
            for nm, fn in (("alpha", x.alpha_stat), ("ac1", x.ac1_stat), ("fleiss", x.fleiss_stat)):
                v = float(fn(n1, m))
                lo, hi = x.ci(fn(n1[idx], m[idx]))
                row.update({nm: v, f"{nm}_lo": lo, f"{nm}_hi": hi})
            a_rows.append(row)
            unan = (n1 == 0) | (n1 == 3)
            raw = np.mean([(Hs[i] == Hs[j]).mean() for i, j in combinations(range(3), 2)])
            c_rows.append({"unit": u, "cell": c, "n_S": n, "unanimous_n": int(unan.sum()), "unanimous_share": float(unan.mean()),
                           "raw_agreement_pairwise_mean": float(raw), "rate_mean": float(Hs.mean())})
    x.save_csv("T13a_reliability_on_S", a_rows)
    x.save_csv("T13c_raw_agreement_on_S", c_rows)
    t1 = {(r["unit"], r["cell"]): r for r in x.read_csv(OUT / "extra_T1_binary_reliability.csv")}
    b_rows = []
    for r in a_rows:
        o = t1[(r["unit"], r["cell"])]
        b_rows.append({"unit": r["unit"], "cell": r["cell"], "n_T1_alpha": int(o["n_items_alpha"]),
                       "n_T1_complete": int(o["n_items_complete"]), "n_S": r["n_S"],
                       "alpha_T1": float(o["alpha"]), "alpha_S": r["alpha"], "alpha_diff": r["alpha"] - float(o["alpha"]),
                       "kappa_T1": float(o["fleiss"]), "kappa_S": r["fleiss"], "kappa_diff": r["fleiss"] - float(o["fleiss"])})
    x.save_csv("T13b_T1_vs_S", b_rows)
    tab_a = x.md(["unit", "cell", "|S|", "Krippendorff alpha [95% CI]", "Gwet AC1 [95% CI]", "Fleiss kappa [95% CI]"],
                 [[r["unit"], r["cell"], r["n_S"], kci(r["alpha"], r["alpha_lo"], r["alpha_hi"]),
                   kci(r["ac1"], r["ac1_lo"], r["ac1_hi"]), kci(r["fleiss"], r["fleiss_lo"], r["fleiss_hi"])] for r in a_rows])
    tab_b = x.md(["unit", "cell", "n T1 (alpha / kappa)", "n S", "alpha T1", "alpha S", "S - T1", "kappa T1", "kappa S", "S - T1"],
                 [[r["unit"], r["cell"], f"{r['n_T1_alpha']} / {r['n_T1_complete']}", r["n_S"], x.k3(r["alpha_T1"]),
                   x.k3(r["alpha_S"]), f"{r['alpha_diff']:+.3f}", x.k3(r["kappa_T1"]), x.k3(r["kappa_S"]),
                   f"{r['kappa_diff']:+.3f}"] for r in b_rows])
    tab_c = x.md(["unit", "cell", "|S|", "same label in 3 runs (share)", "mean raw agreement between run pairs",
                  "mean rate of the runs"],
                 [[r["unit"], r["cell"], r["n_S"], f"{r['unanimous_n']} ({x.pc(r['unanimous_share'])})",
                   x.pc(r["raw_agreement_pairwise_mean"]), x.pc(r["rate_mean"])] for r in c_rows])
    sec_a = sec("Binary reliability between runs on the fixed set S (T13a, exploratory)",
                "Raters = the 3 runs, label = hallucinated vs not, on S of the unit (items non-ABSTAIN in every cell and run; "
                f"|S| = 280 / 253 / 261 / 265 for llama / deepseek / qwen3-235b / panel), so every cell is rated on the same items "
                f"and all 3 labels exist for every item; 95% percentile CI from an item bootstrap (B = {B}, seed {SEED3}). S was chosen "
                "after seeing the data.", tab_a, "T13a", LEGEND)
    sec_b = sec("T1 (own item set per cell) versus S (T13b, exploratory)",
                "Alpha and kappa from T1 (items non-ABSTAIN in the cell itself: alpha with >= 2 valid runs, kappa with 3 valid runs) "
                "next to the same measures on S; S - T1 is the difference.", tab_b, "T13b", CAVEAT)
    sec_c = sec("Raw agreement between runs on S (T13c, exploratory)",
                "On S of the unit: share of items with the same binary label in all 3 runs, and the mean over the 3 run pairs of the "
                "share of items on which the two runs agree (no chance correction).", tab_c, "T13c")
    return [sec_a, sec_b, sec_c], a_rows, b_rows, c_rows


def main():
    Y, qids = x.load_arrays()
    probs, info = step0(Y)
    if probs:
        print("STEP 0 FAILED:", probs[:5])
        return 1
    ut = info["unit_test"]
    print(f"step 0 ok: |S| {info['sizes']}; unit test P-bar {ut[0]:.4f}, Pe {ut[1]:.2f}, kappa {ut[2]:.3f}; "
          f"T1 reproduced (max diff {info['t1_worst_diff']:.1e}); spot {[round(v, 3) for v in info['spot']]}")
    secs, *_ = t13(Y)
    head = sec("Reproduction check for T13 (step 0)",
               "The fixed sets, the Fleiss kappa function (hand-made example) and the T1 values were checked before the new analysis.",
               x.md(["check", "result", "expected"],
                    [["|S| llama / deepseek / qwen3-235b / panel", " / ".join(str(info["sizes"][u]) for u in x.JUDGES + ["panel"]),
                      "280 / 253 / 261 / 265"],
                     ["Fleiss unit test (10 items, 3 raters): P-bar / Pe / kappa", f"{ut[0]:.4f} / {ut[1]:.2f} / {ut[2]:.3f}",
                      "0.8667 / 0.58 / 0.683"],
                     ["T1 alpha, AC1 and kappa recomputed (20 unit x cell, 60 values): largest difference",
                      f"{info['t1_worst_diff']:.1e}", "< 1e-9"],
                     ["T1 kappa: panel C-Acc / llama A / deepseek B-Acc", " / ".join(f"{v:.3f}" for v in info["spot"]),
                      "0.608 / 0.665 / 0.697"]]), "STEP0")
    p = OUT / "summary.md"
    text = p.read_text(encoding="utf-8")
    assert MARK2 in text, "run judge_consistency_extra2.py first"
    text = text.split(MARK3)[0].rstrip() + "\n\n" + MARK3 + "\n\n" + "\n".join([head] + secs)
    p.write_text(text, encoding="utf-8")
    print("summary.md updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
