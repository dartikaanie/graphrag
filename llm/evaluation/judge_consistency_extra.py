"""
judge_consistency_extra.py
--------------------------
Additional descriptive/inferential analysis of the judge-consistency repeat (T1-T9) plus tidy-up of
results/judge_consistency/analysis_3runs/summary.md. Read-only on all judge records and on the old code.

Run order:  python llm/evaluation/judge_consistency_analysis.py --runs 1 2 3     (regenerates summary.md + CSV)
            python llm/evaluation/judge_consistency_extra.py                     (adds sections below a marker, idempotent)

Definitions (same as the repo): hallucinated = HALUSINASI_SEBAGIAN or HALUSINASI_PENUH; ABSTAIN = NA (dropped);
rate = hallucinated / (N - ABSTAIN). Panel label = official 2-of-3 aggregation (judge_panel_aggregate.aggregate_labels).
Seeds are fixed (SEED); bootstrap B = 2000 for reliability CIs (T1, T4) and B = 10000 for contrasts (T6).
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

EVAL_DIR = Path(__file__).resolve().parent
REPO = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import judge_consistency_analysis as a  # noqa: E402  (read-only reuse of the loader / panel aggregation)
import judge_consistency as jc  # noqa: E402

OUT = REPO / "results" / "judge_consistency" / "analysis_3runs"
MARK = "<!-- EXTRA-ANALYSIS-START -->"
SEED = 20261202
B_CI, B_CONTRAST = 2000, 10000
RUNS = [1, 2, 3]
CELLS = list(jc.CELLS)
CORE4 = a.CORE4
UNITS = ["llama", "deepseek", "qwen3-235b", "panel"]
JUDGES = ["llama", "deepseek", "qwen3-235b"]
CODE = {"FAKTUAL": 0, "HALUSINASI_SEBAGIAN": 1, "HALUSINASI_PENUH": 2, "ABSTAIN": -1}
CONTRASTS = [("A", "C-Acc"), ("A", "C-Acc+Vote"), ("B-Vec", "B-Acc"), ("B-Vec", "C-Acc"), ("B-Vec", "C-Acc+Vote"),
             ("B-Acc", "C-Acc"), ("C-Acc", "C-Acc+Vote")]
# Descriptive text, written after reading the numbers of the final 3-run data (panel-v2, judge-v2.3). If any run file
# changes, re-check these sentences against the tables.
INTERP: dict[str, str] = {
    "T1": "Binary inter-run agreement of the panel is moderate to substantial (alpha 0.61-0.73, AC1 0.81-0.86), and the CIs are "
          "wide (for example alpha 0.52-0.69 for C-Acc). Llama has a high AC1 (0.96-0.97) but a low alpha / kappa (0.43-0.67): it "
          "flags only about 3% of the items, so chance-corrected agreement is low although most of its labels repeat. DeepSeek "
          "(alpha 0.66-0.75) is more repeatable than Qwen3-235B (0.56-0.66).",
    "T2": "Llama agrees with DeepSeek and with Qwen only at chance level (kappa 0.00-0.15), while DeepSeek and Qwen agree moderately "
          "(0.34-0.53); the 3-judge alpha is 0.14-0.23. The panel agrees most with DeepSeek (0.64-0.80) and Qwen (0.58-0.77) and "
          "least with Llama (0.11-0.29), a pattern that repeats in every cell and run.",
    "T3": "On S, 81-85% of the panel's items carry the same binary label in all 3 runs (Llama 94-98%, DeepSeek 76-83%, Qwen 71-76%). "
          "The rate inside the unanimous subset (panel 14.8-19.1%) is lower than the mean rate of the runs (21.0-24.9%), so the "
          "2-1 items hold a large part of the hallucinated labels. The 3-run majority rate on S is within 1.2 pp of the mean of "
          "the runs for every panel cell.",
    "T4": "Averaged over the cells, the item x judge component (33.5%) and the residual (28.7%) are the largest, followed by the item "
          "(21.1%) and the judge (16.6%) components; the run-within-judge component is 0.0-0.1%. The estimates of the five cell "
          "effects (23.2-25.3%) have overlapping CIs about 6-7 pp wide.",
    "T5": "B-Vec is above B-Acc, C-Acc and C-Acc+Vote in 11, 11 and 12 of the 12 unit x run combinations and for the panel in every run "
          "(+1.5 to +6.4 pp, McNemar p between 0.04 and 0.71); the other contrasts change sign across runs or units (C-Acc vs "
          "C-Acc+Vote: 5 negative, 6 positive, 1 zero). Panel order Kendall tau between runs averages 0.60 (own denominator) and "
          "0.56 (S); DeepSeek 0.20 and 0.33. Leaving one judge out keeps the sign of every B-Vec contrast in all 3 runs, but only "
          "1/3 runs for C-Acc vs C-Acc+Vote when DeepSeek or Qwen is left out.",
    "T6": "For the panel, all 7 CIs of the 3-run mean difference include 0; the largest is B-Vec - C-Acc+Vote at +3.90 pp "
          "[-0.88, +8.68] (P(diff < 0) = 0.066; McNemar p = 0.098, Holm 0.689). The smallest Holm-adjusted p of any unit is 0.445 "
          "(Llama, A vs C-Acc and B-Vec vs C-Acc); for Llama the CIs of A - C-Acc and A - C-Acc+Vote exclude 0 and the CIs of B-Vec - C-Acc "
          "of Llama and of DeepSeek have a lower bound of +0.00; all other CIs include 0.",
    "T7": "ABSTAIN is repeatable (kappa ABSTAIN vs not 0.93-0.97 for the panel, 0.90-0.99 for the judges) and A has none, whereas "
          "the other cells have 16-20% panel ABSTAIN. Counting ABSTAIN as not hallucinated, the panel rate is 25.8-27.1% for A "
          "and 14.1-19.8% for the other four cells.",
    "T8": "Run 1 is below the 3-run mean for 4 of the 5 panel cells on the own denominator and for all 5 on S, most for C-Acc+Vote "
          "(-3.0 and -2.5 pp), mainly through DeepSeek (-3.4 pp for C-Acc+Vote, -2.9 for B-Acc). The contrast B-Vec - C-Acc+Vote of "
          "the panel is +7.8 pp in run 1 and +3.7 pp on the 3-run mean (own denominator), +6.4 and +3.9 pp on S.",
    "T9": "For A the correlation is about 0 (r between -0.06 and +0.02); for the four cells with retrieval it is positive (r +0.01 to "
          "+0.18), and in 7 of those 12 cell-run pairs p < 0.05 (15 tests, no multiplicity correction). Hallucinated answers are "
          "on average 3-39 words longer than the others in these cells.",
}
CSV_OUT: dict[str, list[dict]] = {}


# ----------------------------------------------------------------------------- data
def load_arrays():
    data, panel, missing = a.load(RUNS)
    assert not missing, f"judge results without label: {missing[:3]}"
    qids = sorted(panel[1]["A"])
    Y = {u: {} for u in UNITS}
    for c in CELLS:
        for u in UNITS:
            rows = []
            for r in RUNS:
                src = panel[r][c] if u == "panel" else data[r][c][u]
                assert sorted(src) == qids, (r, c, u, len(src))
                rows.append([CODE[src[q]] for q in qids])
            Y[u][c] = np.array(rows, dtype=np.int8)
    return Y, qids


def fixed_set(Y, u, cells):
    ok = np.ones(len(next(iter(Y[u].values()))[0]), bool)
    for c in cells:
        ok &= (Y[u][c] >= 0).all(0)
    return ok


# ----------------------------------------------------------------------------- statistics
def fleiss_multi(rows, k):
    """rows (N, n_raters) integer category codes 0..k-1 -> Fleiss kappa (pooled marginals); mirrors the old script."""
    N, n = rows.shape
    cnt = np.stack([(rows == j).sum(1) for j in range(k)], 1).astype(float)
    pbar = ((cnt ** 2).sum(1) - n).sum() / (n * (n - 1) * N)
    pj = cnt.sum(0) / (N * n)
    pe = (pj ** 2).sum()
    return (pbar - pe) / (1 - pe) if abs(1 - pe) > 1e-12 else np.nan


def _w(n1, m, need):
    w = (m >= 2) if need == "alpha" else (m == 3)
    return w.astype(float)


def alpha_stat(n1, m):
    """Krippendorff alpha (nominal, binary), missing allowed (items with >= 2 ratings). Arrays (..., n)."""
    w = _w(n1, m, "alpha")
    mm = np.where(w > 0, m, 2.0)
    n0 = m - n1
    N = (m * w).sum(-1)
    T1 = (n1 * w).sum(-1)
    T0 = (n0 * w).sum(-1)
    disc = (w * 2 * n1 * n0 / (mm - 1)).sum(-1)
    den = 2 * T1 * T0
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den > 0, 1 - disc * (N - 1) / den, np.nan)


def _pa_pi(n1, m):
    w = _w(n1, m, "full")
    n0 = 3 - n1
    sw = w.sum(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        pa = (w * (n1 * (n1 - 1) + n0 * (n0 - 1)) / 6).sum(-1) / sw
        pi = (w * n1).sum(-1) / (3 * sw)
    return pa, pi


def ac1_stat(n1, m):
    pa, pi = _pa_pi(n1, m)
    pe = 2 * pi * (1 - pi)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(pe < 1 - 1e-12, (pa - pe) / (1 - pe), np.nan)


def fleiss_stat(n1, m):
    pa, pi = _pa_pi(n1, m)
    pe = pi ** 2 + (1 - pi) ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(pe < 1 - 1e-12, (pa - pe) / (1 - pe), np.nan)


def cohen(x, y):
    if len(x) == 0:
        return np.nan
    po = (x == y).mean()
    px, py = x.mean(), y.mean()
    pe = px * py + (1 - px) * (1 - py)
    return (po - pe) / (1 - pe) if pe < 1 - 1e-12 else np.nan


def ci(vals):
    v = vals[~np.isnan(vals)]
    return (np.nan, np.nan) if len(v) < 50 else tuple(np.percentile(v, [2.5, 97.5]))


def holm(ps):
    order = np.argsort(ps)
    adj = np.empty(len(ps))
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def mcnemar(x, y):
    b = int((x & ~y).sum())
    c = int((~x & y).sum())
    p = 1.0 if b + c == 0 else float(stats.binomtest(min(b, c), b + c, 0.5).pvalue)
    return b, c, p


# ----------------------------------------------------------------------------- formatting
def pc(x, nd=1):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.{nd}f}%"


def k3(x):
    return "n/a" if x is None or np.isnan(x) else f"{x:.3f}"


def kci(v, lo, hi):
    return "n/a" if np.isnan(v) else f"{v:.3f} [{lo:.3f}, {hi:.3f}]"


def md(headers, rows):
    L = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    L += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(L)


def section(title, definition, table_md, key, extra=""):
    parts = [f"## {title}", "", definition, "", table_md]
    if extra:
        parts += ["", extra]
    if INTERP.get(key):
        parts += ["", INTERP[key]]
    return "\n".join(parts) + "\n"


def save_csv(name, rows):
    CSV_OUT[name] = rows
    if rows:
        with open(OUT / f"extra_{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def read_csv(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ----------------------------------------------------------------------------- step 0
def step0(Y):
    rates = read_csv(OUT / "rates.csv")
    summ = read_csv(OUT / "summary.csv")
    fixed = read_csv(OUT / "fixed_set.csv")
    problems, n_checked = [], 0
    for r in rates:
        y = Y[r["unit"]][r["cell"]][int(r["run"]) - 1]
        h, den = int((y >= 1).sum()), int((y >= 0).sum())
        n_checked += 1
        if (h, den, int((y == -1).sum())) != (int(r["hallucinated"]), int(r["denominator"]), int(r["abstain"])):
            problems.append(("rate", r["unit"], r["cell"], r["run"], (h, den), (r["hallucinated"], r["denominator"])))
    for s in summ:
        Yc = Y[s["unit"]][s["cell"]]
        k4 = fleiss_multi(np.where(Yc.T == -1, 3, Yc.T), 4)      # codes: 0 F, 1 SEB, 2 PEN, 3 ABSTAIN
        cat3 = np.where(Yc.T == -1, 2, (Yc.T >= 1).astype(int))  # 0 not halluc, 1 halluc, 2 abstain
        k3_ = fleiss_multi(cat3, 3)
        same4 = int((Yc == Yc[0]).all(0).sum())
        n_checked += 3
        for nm, mine, off in (("kappa4", k4, s["kappa_4class"]), ("kappa3", k3_, s["kappa_3class"]),
                              ("same4", same4, s["items_same_label_4class"])):
            if abs(float(mine) - float(off)) > 1e-9:
                problems.append((nm, s["unit"], s["cell"], mine, off))
    S_sizes = {}
    for u in UNITS:
        S = fixed_set(Y, u, CELLS)
        S_sizes[u] = int(S.sum())
        for f in [x for x in fixed if x["unit"] == u]:
            n_checked += 1
            if int(f["n_S"]) != S.sum():
                problems.append(("|S|", u, f["cell"], int(S.sum()), f["n_S"]))
            for r in RUNS:
                if int((Y[u][f["cell"]][r - 1][S] >= 1).sum()) != int(f[f"run{r}_halluc"]):
                    problems.append(("S halluc", u, f["cell"], r))
    return problems, n_checked, S_sizes


# ----------------------------------------------------------------------------- T1
def t1(Y):
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for u in UNITS:
        for c in CELLS:
            Yc = Y[u][c]
            n1 = (Yc >= 1).sum(0).astype(float)
            m = (Yc >= 0).sum(0).astype(float)
            n = len(n1)
            idx = rng.integers(0, n, (B_CI, n))
            row = {"unit": u, "cell": c, "n_items_alpha": int((m >= 2).sum()), "n_items_complete": int((m == 3).sum())}
            for nm, fn in (("alpha", alpha_stat), ("ac1", ac1_stat), ("fleiss", fleiss_stat)):
                v = float(fn(n1, m))
                lo, hi = ci(fn(n1[idx], m[idx]))
                row.update({nm: v, f"{nm}_lo": lo, f"{nm}_hi": hi})
            rows.append(row)
    save_csv("T1_binary_reliability", rows)
    tab = md(["unit", "cell", "n (alpha / complete)", "Krippendorff alpha", "Gwet AC1", "Fleiss kappa"],
             [[r["unit"], r["cell"], f"{r['n_items_alpha']} / {r['n_items_complete']}",
               kci(r["alpha"], r["alpha_lo"], r["alpha_hi"]), kci(r["ac1"], r["ac1_lo"], r["ac1_hi"]),
               kci(r["fleiss"], r["fleiss_lo"], r["fleiss_hi"])] for r in rows])
    return section(
        "Binary inter-run reliability (T1)",
        "Raters = the 3 runs, label = hallucinated vs not, ABSTAIN = missing (dropped for that run only). Krippendorff alpha "
        "(nominal) uses every item with at least 2 non-ABSTAIN runs; Gwet AC1 and Fleiss kappa (pooled marginals) use the "
        f"complete cases (non-ABSTAIN in all 3 runs). 95% percentile CI, item bootstrap, B = {B_CI}, seed {SEED + 1}. The "
        "old tables' kappa is Fleiss' kappa with the 3 runs as raters over all 384 items, on the 4 labels (FAKTUAL / SEBAGIAN / "
        "PENUH / ABSTAIN); \"3-class\" collapses them to NOT_HALLUCINATED / HALLUCINATED / ABSTAIN (ABSTAIN stays a category, "
        "so it is a different quantity from the binary kappa here).",
        tab, "T1")


# ----------------------------------------------------------------------------- T2
def t2(Y):
    rows = []
    for c in CELLS:
        for r in range(3):
            J = {u: Y[u][c][r] for u in UNITS}
            ok = np.all([J[j] >= 0 for j in JUDGES], 0)
            H = {u: J[u] >= 1 for u in UNITS}
            n1 = np.sum([H[j][ok] for j in JUDGES], 0).astype(float)
            row = {"cell": c, "run": r + 1, "n_common": int(ok.sum()),
                   "kappa_llama_deepseek": cohen(H["llama"][ok], H["deepseek"][ok]),
                   "kappa_llama_qwen": cohen(H["llama"][ok], H["qwen3-235b"][ok]),
                   "kappa_deepseek_qwen": cohen(H["deepseek"][ok], H["qwen3-235b"][ok]),
                   "alpha_3judges": float(alpha_stat(n1, np.full_like(n1, 3.0)))}
            for j in JUDGES:
                both = (J["panel"] >= 0) & (J[j] >= 0)
                row[f"kappa_panel_{j}"] = cohen(H["panel"][both], H[j][both])
                row[f"n_panel_{j}"] = int(both.sum())
            rows.append(row)
    save_csv("T2_interjudge", rows)
    tab = md(["cell", "run", "n", "k llama-deepseek", "k llama-qwen", "k deepseek-qwen", "alpha (3 judges)",
              "k panel-llama", "k panel-deepseek", "k panel-qwen"],
             [[r["cell"], r["run"], r["n_common"], k3(r["kappa_llama_deepseek"]), k3(r["kappa_llama_qwen"]),
               k3(r["kappa_deepseek_qwen"]), k3(r["alpha_3judges"]), k3(r["kappa_panel_llama"]),
               k3(r["kappa_panel_deepseek"]), k3(r["kappa_panel_qwen3-235b"])]
              for r in rows])
    return section(
        "Inter-judge agreement (T2)",
        "Binary hallucinated vs not. Pairwise Cohen kappa and 3-judge Krippendorff alpha on items non-ABSTAIN for all three "
        "judges (n); panel vs judge on items non-ABSTAIN for both (n in CSV). The panel label is built by the repo's "
        "aggregate_labels (panel-v2): ABSTAIN if at least 2 judges abstain, otherwise the median of the ordinal scores "
        "(FAKTUAL 0, SEBAGIAN 1, PENUH 2) of the 3 judges, i.e. hallucinated when at least 2 judges say so. The panel is a "
        "function of the three judges, so panel-vs-judge agreement is partly built in.",
        tab, "T2")


# ----------------------------------------------------------------------------- T3
def majority_own(Yc):
    """3-run majority label per item on all 384 items. ABSTAIN if >= 2 runs abstain; with exactly 1 ABSTAIN and a
    1-1 split of the other two runs the item is a tie (NA, excluded)."""
    V = Yc >= 0
    Hh = Yc >= 1
    nv = V.sum(0)
    hv = (Hh & V).sum(0)
    lab = np.full(Yc.shape[1], "TIE", dtype=object)
    lab[nv <= 1] = "ABSTAIN"
    dec = nv >= 2
    lab[dec & (hv * 2 > nv)] = "H"
    lab[dec & (hv * 2 < nv)] = "F"
    return lab


def t3(Y):
    rows = []
    for u in UNITS:
        S = fixed_set(Y, u, CELLS)
        for c in CELLS:
            Hs = (Y[u][c][:, S] >= 1)
            s = Hs.sum(0)
            unan = (s == 0) | (s == 3)
            lab = majority_own(Y[u][c])
            nH, nF = int((lab == "H").sum()), int((lab == "F").sum())
            rows.append({"unit": u, "cell": c, "n_S": int(S.sum()), "rate_S_mean_of_runs": float(Hs.mean()),
                         "unanimous_n": int(unan.sum()), "unanimous_share": float(unan.mean()),
                         "split_2_1_n": int((~unan).sum()), "rate_in_unanimous": float((s == 3).sum() / unan.sum()),
                         "unanimous_hall_n": int((s == 3).sum()), "rate_majority_S": float((s >= 2).mean()),
                         "majority_hall_n_S": int((s >= 2).sum()), "rate_majority_own": nH / (nH + nF),
                         "own_n_abstain": int((lab == "ABSTAIN").sum()), "own_n_tie": int((lab == "TIE").sum())})
    save_csv("T3_unanimity", rows)
    tab = md(["unit", "cell", "|S|", "mean rate of runs (S)", "unanimous (share)", "2-1 split", "rate in unanimous subset",
              "rate, 3-run majority (S)", "rate, 3-run majority (own denominator; ABSTAIN / tie)"],
             [[r["unit"], r["cell"], r["n_S"], pc(r["rate_S_mean_of_runs"]),
               f"{r['unanimous_n']} ({pc(r['unanimous_share'])})", r["split_2_1_n"],
               f"{pc(r['rate_in_unanimous'])} ({r['unanimous_hall_n']}/{r['unanimous_n']})",
               f"{pc(r['rate_majority_S'])} ({r['majority_hall_n_S']}/{r['n_S']})",
               f"{pc(r['rate_majority_own'])} ({r['own_n_abstain']} / {r['own_n_tie']})"] for r in rows])
    return section(
        "Unanimity across runs and 3-run majority label (T3)",
        "On the fixed set S (per unit; see above) each item has a binary label per run; unanimous = same label in all 3 runs, "
        "2-1 = otherwise. The majority label is the label of at least 2 of 3 runs; on S there is no ABSTAIN, so the rule "
        "\"majority ABSTAIN -> ABSTAIN\" only matters in the last column, which uses all 384 items (own denominator): "
        "ABSTAIN if >= 2 runs abstain, and an item with 1 ABSTAIN and a 1-1 split of the other two runs is a tie and is "
        "left out of that rate.",
        tab, "T3")


# ----------------------------------------------------------------------------- T4
def vc(y):
    """balanced crossed/nested ANOVA (method of moments); y (J judges, R runs within judge, I items)."""
    J, R, I = y.shape
    g = y.mean()
    yi, yj, yjr, yij = y.mean((0, 1)), y.mean((1, 2)), y.mean(2), y.mean(1).T
    ss_i = J * R * ((yi - g) ** 2).sum()
    ss_j = I * R * ((yj - g) ** 2).sum()
    ss_r = I * ((yjr - yj[:, None]) ** 2).sum()
    ss_ij = R * ((yij - yi[:, None] - yj[None, :] + g) ** 2).sum()
    e = y - yij.T[:, None, :] - yjr[:, :, None] + yj[:, None, None]
    ss_e = (e ** 2).sum()
    ms_i, ms_j = ss_i / (I - 1), ss_j / (J - 1)
    ms_r, ms_ij = ss_r / (J * (R - 1)), ss_ij / ((I - 1) * (J - 1))
    ms_e = ss_e / (J * (I - 1) * (R - 1))
    comp = {"item (answer difficulty)": (ms_i - ms_ij) / (J * R),
            "judge": (ms_j - ms_r - ms_ij + ms_e) / (I * R),
            "item x judge": (ms_ij - ms_e) / R,
            "run within judge (shift of a whole run)": (ms_r - ms_e) / I,
            "residual (item x run within judge)": ms_e}
    return {k: max(0.0, float(v)) for k, v in comp.items()}


def t4(Y):
    SJ = np.ones(len(next(iter(Y["llama"].values()))[0]), bool)
    for u in JUDGES:
        SJ &= fixed_set(Y, u, CELLS)
    rng = np.random.default_rng(SEED + 4)
    rows, eff = [], []
    names = list(vc(np.zeros((3, 3, 4)) + np.random.default_rng(0).random((3, 3, 4))).keys())
    for c in CELLS:
        y = np.stack([(Y[j][c][:, SJ] >= 1).astype(float) for j in JUDGES])      # (J, R, I)
        comp = vc(y)
        tot = sum(comp.values())
        rows.append({"cell": c, "n_items": int(SJ.sum()), **{k: v for k, v in comp.items()}, "total": tot,
                     **{f"pct {k}": v / tot for k, v in comp.items()}})
        per_item = y.mean((0, 1))
        bs = per_item[rng.integers(0, len(per_item), (B_CI, len(per_item)))].mean(1)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        eff.append({"cell": c, "mean_rate": float(per_item.mean()), "lo": float(lo), "hi": float(hi)})
    pooled = {k: float(np.mean([r[k] for r in rows])) for k in names}
    ptot = sum(pooled.values())
    rows.append({"cell": "mean over cells", "n_items": int(SJ.sum()), **pooled, "total": ptot,
                 **{f"pct {k}": v / ptot for k, v in pooled.items()}})
    save_csv("T4_variance_components", rows)
    save_csv("T4_cell_effects", eff)
    tab1 = md(["cell"] + [f"% {k}" for k in names] + ["total variance"],
              [[r["cell"]] + [pc(r[f"pct {k}"]) for k in names] + [f"{r['total']:.3f}"] for r in rows])
    tab2 = md(["cell (fixed effect)", "mean P(hallucinated) over 3 judges x 3 runs", "95% CI (item bootstrap)"],
              [[e["cell"], pc(e["mean_rate"]), f"[{pc(e['lo'])}, {pc(e['hi'])}]"] for e in eff])
    return section(
        "Variance decomposition of the individual-judge labels (T4)",
        f"Outcome = hallucinated (0/1) of each individual judge, on the items non-ABSTAIN for all 3 judges in all cells and runs "
        f"(|S_J| = {int(SJ.sum())}); design per cell: item x judge x run nested in judge, balanced. Method of moments "
        "(ANOVA expected mean squares) for the random effects item, judge, item x judge, run within judge and residual "
        "(= item x run within judge, not separable from noise); negative estimates are set to 0; cell is a fixed factor "
        f"(each cell fitted separately, mean-over-cells row = plain average of the components). Fixed cell effect: mean over "
        f"judges and runs with a {B_CI}-draw item bootstrap CI (seed {SEED + 4}).",
        tab1, "T4",
        extra=tab2 + "\n\nLimits: a linear model on 0/1 outcomes (variances on the probability scale, not a logistic GLMM; R / "
        "lme4 and statsmodels are not installed here); components are point estimates without CI; the item effect combines "
        "question difficulty and the specific answer because answers differ by cell; S_J was chosen after seeing the data.")


# ----------------------------------------------------------------------------- T5
def tie_join(vals: dict, sep=" < "):
    """lowest to highest; equal values joined with ' = '."""
    groups = []
    for k, v in sorted(vals.items(), key=lambda kv: kv[1]):
        if groups and groups[-1][0] == v:
            groups[-1][1].append(k)
        else:
            groups.append([v, [k]])
    return sep.join(" = ".join(g[1]) for g in groups)


def aggregate_two_binary(x, y):
    """repo rule for a panel of 2 valid judges, binary view: resolved only if both abstain, or both non-abstain and
    equal hallucinated status. Returns (resolved mask, hallucinated bool)."""
    both_ab = (x == -1) & (y == -1)
    both_ok = (x >= 0) & (y >= 0) & ((x >= 1) == (y >= 1))
    return both_ok, (x >= 1)


def t5(Y):
    rows = []
    for u in UNITS:
        S = fixed_set(Y, u, CELLS)
        for X, Z in CONTRASTS:
            for r in range(3):
                hx, hz = Y[u][X][r][S] >= 1, Y[u][Z][r][S] >= 1
                b, c, p = mcnemar(hx, hz)
                d = 100 * (hx.mean() - hz.mean())
                rows.append({"contrast": f"{X} - {Z}", "unit": u, "run": r + 1, "n_S": int(S.sum()), "diff_pp": d,
                             "sign": int(np.sign(round(d, 9))), "b_X_only": b, "c_Z_only": c, "mcnemar_p": p})
    save_csv("T5_contrast_per_run", rows)
    # (a) panel per run
    tabA = md(["contrast (X - Y)", "run 1 (resmi)", "run 2", "run 3"],
              [[f"{X} - {Z}"] + [f"{r['diff_pp']:+.1f} pp (p={r['mcnemar_p']:.2f})" for r in rows
                                 if r["unit"] == "panel" and r["contrast"] == f"{X} - {Z}"] for X, Z in CONTRASTS])
    # (b) sign consistency over the 12 unit x run combos
    cons = []
    for X, Z in CONTRASTS:
        sg = [r["sign"] for r in rows if r["contrast"] == f"{X} - {Z}"]
        neg, pos, zer = sg.count(-1), sg.count(1), sg.count(0)
        cons.append({"contrast": f"{X} - {Z}", "n_negative": neg, "n_positive": pos, "n_zero": zer,
                     "share_majority_sign": max(neg, pos, zer) / len(sg)})
    save_csv("T5_sign_consistency", cons)
    tabB = md(["contrast (X - Y)", "negative (X lower)", "positive (X higher)", "zero", "share with the most common sign"],
              [[c["contrast"], c["n_negative"], c["n_positive"], c["n_zero"], pc(c["share_majority_sign"], 0)] for c in cons])
    # (c) leave-one-judge-out panel (2-judge repo rule: resolved only when the two judges agree on hallucinated status)
    S = fixed_set(Y, "panel", CELLS)
    loj = []
    for X, Z in CONTRASTS:
        full = [np.sign(round(100 * ((Y["panel"][X][r][S] >= 1).mean() - (Y["panel"][Z][r][S] >= 1).mean()), 9)) for r in range(3)]
        for drop in JUDGES:
            keep = [j for j in JUDGES if j != drop]
            ds = []
            for r in range(3):
                rate = {}
                for cell in (X, Z):
                    ok, h = aggregate_two_binary(Y[keep[0]][cell][r][S], Y[keep[1]][cell][r][S])
                    rate[cell] = h[ok].mean() if ok.sum() else np.nan
                ds.append(100 * (rate[X] - rate[Z]))
            same = sum(np.sign(round(d, 9)) == f for d, f in zip(ds, full))
            loj.append({"contrast": f"{X} - {Z}", "dropped_judge": drop, "diff_run1": ds[0], "diff_run2": ds[1],
                        "diff_run3": ds[2], "runs_same_sign_as_full_panel": int(same)})
    save_csv("T5_leave_one_judge_out", loj)
    tabC = md(["contrast (X - Y)", "judge left out", "run 1", "run 2", "run 3", "runs with the full panel's sign"],
              [[l["contrast"], l["dropped_judge"], f"{l['diff_run1']:+.1f}", f"{l['diff_run2']:+.1f}",
                f"{l['diff_run3']:+.1f}", f"{l['runs_same_sign_as_full_panel']}/3"] for l in loj])
    # (d) Kendall tau between runs for the order of cells
    tau = []
    for u in UNITS:
        for label, cells, S_ in (("own denominator, 5 cells", CELLS, None), ("S, 4 cells (common denominator)", CORE4,
                                                                          fixed_set(Y, u, CORE4))):
            vec = []
            for r in range(3):
                if S_ is None:
                    vec.append([Fraction(int((Y[u][c][r] >= 1).sum()), int((Y[u][c][r] >= 0).sum())) for c in cells])
                else:
                    vec.append([int((Y[u][c][r][S_] >= 1).sum()) for c in cells])
            ts = [stats.kendalltau([float(v) for v in vec[i]], [float(v) for v in vec[j]]).statistic
                  for i, j in combinations(range(3), 2)]
            tau.append({"unit": u, "ordering": label, "tau_1_2": ts[0], "tau_1_3": ts[1], "tau_2_3": ts[2],
                        "tau_mean": float(np.nanmean(ts))})
    save_csv("T5_kendall_tau", tau)
    tabD = md(["unit", "ordering", "tau runs 1-2", "tau runs 1-3", "tau runs 2-3", "mean"],
              [[t["unit"], t["ordering"], k3(t["tau_1_2"]), k3(t["tau_1_3"]), k3(t["tau_2_3"]), k3(t["tau_mean"])]
               for t in tau])
    body = ("**Panel, difference in rate on S (X minus Y, percentage points; McNemar exact p in brackets), per run**\n\n" + tabA
            + "\n\n**Sign of the difference over the 12 unit x run combinations (4 units x 3 runs, each on its own S)**\n\n" + tabB
            + "\n\n**Panel with one judge left out** (2-judge repo rule: an item counts only when the two remaining judges agree "
            "on hallucinated vs not; rate = hallucinated / resolved items; difference in pp)\n\n" + tabC
            + "\n\n**Kendall tau-b between runs for the order of the cells** (ties allowed)\n\n" + tabD)
    return section(
        "Stability of the decisions across runs (T5)",
        "Contrasts X - Y of the hallucination rate on the fixed set S of the unit (same items for both cells, so a negative "
        "value means X is lower). McNemar exact p (two-sided binomial on the discordant items) is shown per run without "
        "multiplicity correction.", body, "T5")


# ----------------------------------------------------------------------------- T6
def t6(Y):
    rng = np.random.default_rng(SEED + 6)
    rows = []
    for u in UNITS:
        S = fixed_set(Y, u, CELLS)
        n = int(S.sum())
        Hs = {c: (Y[u][c][:, S] >= 1).astype(np.float32) for c in CELLS}          # (3, n)
        score = {c: Hs[c].mean(0) for c in CELLS}
        idx = rng.integers(0, n, (B_CONTRAST, n)).astype(np.int16)
        boot = {}
        for c in CELLS:
            rr = rng.integers(0, 3, (B_CONTRAST, n, 3)).astype(np.int8)
            boot[c] = Hs[c][rr, idx[..., None]].mean(-1)                                # (B, n)
        maj = {c: (Hs[c].sum(0) >= 2) for c in CELLS}
        part = []
        for X, Z in CONTRASTS:
            d = score[X] - score[Z]
            bs = d[idx].mean(1)
            lo, hi = np.percentile(bs, [2.5, 97.5])
            two = (boot[X] - boot[Z]).mean(1)
            b, c_, p = mcnemar(maj[X], maj[Z])
            part.append({"unit": u, "contrast": f"{X} - {Z}", "n_S": n, "mean_diff_pp": 100 * float(d.mean()),
                         "ci_lo_pp": 100 * float(lo), "ci_hi_pp": 100 * float(hi), "p_diff_lt0": float((two < 0).mean()),
                         "p_diff_eq0": float((two == 0).mean()), "mcnemar_b": b, "mcnemar_c": c_, "mcnemar_p": p})
        adj = holm(np.array([q["mcnemar_p"] for q in part]))
        for q, ad in zip(part, adj):
            q["mcnemar_p_holm"] = float(ad)
        rows += part
    save_csv("T6_paired_contrasts", rows)
    tabs = []
    for u in UNITS:
        tabs.append(f"**{u}** (|S| = {next(r['n_S'] for r in rows if r['unit'] == u)})\n\n" + md(
            ["contrast (X - Y)", "mean diff (pp)", "95% CI (pp)", "P(diff < 0)", "McNemar, majority label: X only / Y only",
             "p", "p Holm (7)"],
            [[r["contrast"], f"{r['mean_diff_pp']:+.2f}", f"[{r['ci_lo_pp']:+.2f}, {r['ci_hi_pp']:+.2f}]",
              f"{r['p_diff_lt0']:.3f}", f"{r['mcnemar_b']} / {r['mcnemar_c']}", f"{r['mcnemar_p']:.3f}",
              f"{r['mcnemar_p_holm']:.3f}"] for r in rows if r["unit"] == u]))
    return section(
        "Paired inference on the contrasts (T6)",
        f"Per item the score is the mean over the 3 runs of the binary label (0, 1/3, 2/3, 1) on S of the unit; the mean "
        f"difference X - Y is given with a paired item-bootstrap 95% percentile CI (B = {B_CONTRAST}, seed {SEED + 6}). P(diff < 0) "
        "is the share of two-level bootstrap draws (items, then runs drawn with replacement within each item, independently "
        "per cell) with a negative difference. The McNemar exact test uses the 3-run majority label on S (no ABSTAIN there); "
        "Holm correction over the 7 contrasts, per unit.",
        "\n\n".join(tabs), "T6")


# ----------------------------------------------------------------------------- T7
def t7(Y):
    rows = []
    for u in UNITS:
        for c in CELLS:
            Yc = Y[u][c]
            ab = (Yc == -1)
            kap = fleiss_multi(ab.T.astype(int), 2) if 0 < ab.sum() < ab.size else np.nan
            rows.append({"unit": u, "cell": c,
                         **{f"abstain_n_run{r + 1}": int(ab[r].sum()) for r in range(3)},
                         "abstain_kappa_across_runs": float(kap), "abstain_in_all_3_runs": int(ab.all(0).sum()),
                         "abstain_in_1_or_2_runs": int((ab.any(0) & ~ab.all(0)).sum()),
                         **{f"alt_rate_run{r + 1}": float((Yc[r] >= 1).sum() / Yc.shape[1]) for r in range(3)}})
    save_csv("T7_coverage", rows)
    tab = md(["unit", "cell", "ABSTAIN run 1 / 2 / 3 (of 384)", "kappa ABSTAIN vs not (3 runs)", "ABSTAIN in 3 / in 1-2 runs",
              "halluc./384 run 1 / 2 / 3 (ABSTAIN counted as not hallucinated)"],
             [[r["unit"], r["cell"], " / ".join(f"{r[f'abstain_n_run{k}']} ({pc(r[f'abstain_n_run{k}'] / 384)})" for k in (1, 2, 3)),
               k3(r["abstain_kappa_across_runs"]), f"{r['abstain_in_all_3_runs']} / {r['abstain_in_1_or_2_runs']}",
               " / ".join(pc(r[f"alt_rate_run{k}"]) for k in (1, 2, 3))] for r in rows])
    return section(
        "Coverage: ABSTAIN (T7)",
        "N = 384 per cell. Kappa for ABSTAIN vs non-ABSTAIN is Fleiss' kappa with the 3 runs as raters. The last column is "
        "an alternative rate hallucinated / 384 that counts every ABSTAIN as not hallucinated: it is the upper bound of the "
        "benefit of abstaining and not the repo's definition.",
        tab, "T7")


# ----------------------------------------------------------------------------- T8
def t8(Y):
    rows = []
    for u in UNITS:
        S = fixed_set(Y, u, CELLS)
        for c in CELLS:
            Yc = Y[u][c]
            own = [(Yc[r] >= 1).sum() / (Yc[r] >= 0).sum() for r in range(3)]
            sr = [(Yc[r][S] >= 1).mean() for r in range(3)]
            rows.append({"unit": u, "cell": c, "own_run1": own[0], "own_mean": float(np.mean(own)),
                         "own_delta_pp": 100 * (own[0] - np.mean(own)), "S_run1": sr[0], "S_mean": float(np.mean(sr)),
                         "S_delta_pp": 100 * (sr[0] - np.mean(sr))})
    save_csv("T8_run1_vs_mean", rows)
    tab = md(["unit", "cell", "own den.: run 1", "mean of 3", "run 1 - mean (pp)", "S: run 1", "mean of 3", "run 1 - mean (pp)"],
             [[r["unit"], r["cell"], pc(r["own_run1"]), pc(r["own_mean"]), f"{r['own_delta_pp']:+.1f}", pc(r["S_run1"]),
               pc(r["S_mean"]), f"{r['S_delta_pp']:+.1f}"] for r in rows])
    cnt = {u: (sum(r["own_delta_pp"] < 0 for r in rows if r["unit"] == u),
               sum(r["S_delta_pp"] < 0 for r in rows if r["unit"] == u)) for u in UNITS}
    cnt_txt = "; ".join(f"{u}: {v[0]}/5 (own), {v[1]}/5 (S)" for u, v in cnt.items())
    key = []
    for X, Z in (("B-Vec", "C-Acc+Vote"), ("A", "C-Acc+Vote")):
        for u in UNITS:
            S = fixed_set(Y, u, CELLS)
            out = {"contrast": f"{X} - {Z}", "unit": u}
            for lab, fn in (("own", lambda c, r: (Y[u][c][r] >= 1).sum() / (Y[u][c][r] >= 0).sum()),
                            ("S", lambda c, r: (Y[u][c][r][S] >= 1).mean())):
                d = [100 * (fn(X, r) - fn(Z, r)) for r in range(3)]
                out[f"{lab}_run1"] = d[0]
                out[f"{lab}_mean3"] = float(np.mean(d))
                out[f"{lab}_delta"] = d[0] - float(np.mean(d))
            key.append(out)
    save_csv("T8_key_contrasts", key)
    tabk = md(["contrast (X - Y)", "unit", "own den.: run 1 (pp)", "mean 3 runs (pp)", "run 1 - mean", "S: run 1 (pp)",
               "mean 3 runs (pp)", "run 1 - mean"],
              [[k["contrast"], k["unit"], f"{k['own_run1']:+.1f}", f"{k['own_mean3']:+.1f}", f"{k['own_delta']:+.1f}",
                f"{k['S_run1']:+.1f}", f"{k['S_mean3']:+.1f}", f"{k['S_delta']:+.1f}"] for k in key])
    extra = ("**Key contrasts, run 1 vs mean of 3 runs** (difference of the rates X - Y in pp; a more negative run 1 means "
             "run 1 favours X more than the 3-run mean does)\n\n" + tabk
             + f"\n\nCells where run 1 is below its 3-run mean (own denominator / S): {cnt_txt}.")
    return section(
        "Run 1 vs the mean of 3 runs (T8)",
        "Per unit and cell, the rate of run 1 (official) minus the mean of the 3 runs, on the own denominator (the repo's "
        "definition) and on the fixed set S. Negative = run 1 lower (more favourable) than the 3-run mean.",
        tab, "T8", extra=extra)


# ----------------------------------------------------------------------------- T9
def t9(Y, qids):
    rows = []
    for c in CELLS:
        ans = {}
        with open(REPO / jc.CELLS[c][0], encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    ans[str(r["question_id"])] = r.get("llm_answer") or ""
        length = np.array([len(ans[str(q)].split()) for q in qids], float)
        for r in range(3):
            y = Y["panel"][c][r]
            ok = y >= 0
            h = (y[ok] >= 1).astype(float)
            res = stats.pointbiserialr(h, length[ok])
            rows.append({"cell": c, "run": r + 1, "n": int(ok.sum()), "r_pb": float(res.statistic), "p": float(res.pvalue),
                         "mean_words_halluc": float(length[ok][h == 1].mean()), "mean_words_not": float(length[ok][h == 0].mean())})
    save_csv("T9_length_bias", rows)
    tab = md(["cell", "run", "n", "r (point-biserial)", "p", "mean words: hallucinated", "mean words: not"],
             [[r["cell"], r["run"], r["n"], f"{r['r_pb']:+.3f}", f"{r['p']:.3f}", f"{r['mean_words_halluc']:.0f}",
               f"{r['mean_words_not']:.0f}"] for r in rows])
    return section(
        "Answer length vs the hallucination label (T9)",
        "Panel label (hallucinated vs not, ABSTAIN dropped) against the length of the frozen answer in words (the answer files "
        "do not store answer tokens; n_tokens there is the question length), per cell and run. Point-biserial r with its "
        "two-sided p.", tab, "T9")


# ----------------------------------------------------------------------------- tidy-up of the old part
def replace_table_rows(text, header_prefix, new_rows):
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith(header_prefix):
            j = i + 2
            k = j
            while k < len(lines) and lines[k].startswith("|"):
                k += 1
            lines[j:k] = new_rows
            break
    return "\n".join(lines)


def tidy(text, Y):
    rates = read_csv(OUT / "rates.csv")
    # own-denominator order with ties
    rows = []
    for u in UNITS:
        for r in RUNS:
            vals = {c: Fraction(int(x["hallucinated"]), int(x["denominator"])) for x in rates
                    if x["unit"] == u and int(x["run"]) == r for c in [x["cell"]]}
            rows.append(f"| {u} | {r} | {tie_join(vals)} |")
    text = replace_table_rows(text, "| unit | run | order |", rows)
    # common denominator order with ties (counts on the identical item set, so counts compare exactly)
    rows, same_set = [], True
    for u in UNITS:
        S4 = fixed_set(Y, u, CORE4)
        same_set &= bool((S4 == fixed_set(Y, u, CELLS)).all())
        for r in RUNS:
            cnt = {c: int((Y[u][c][r - 1][S4] >= 1).sum()) for c in CORE4}
            rows.append(f"| {u} | {r} | {int(S4.sum())} | {tie_join(cnt)} |")
    text = replace_table_rows(text, "| unit | run | n common |", rows)
    tie_note = ("Ties (equal rate on the same denominator) are written with \"=\".")
    for anchor in ("## Order of configurations (lowest to highest rate, each config on its own denominator)",):
        if tie_note not in text and anchor in text:
            text = text.replace(anchor + "\n", anchor + "\n\n" + tie_note + "\n", 1)
    sizes = " / ".join(f"{u} {int(fixed_set(Y, u, CELLS).sum())}" for u in UNITS)
    note_common = (f"Note: this set is {'identical item for item' if same_set else 'NOT identical'} to the fixed set S below "
                   f"(|S| = {sizes}); S only adds A as a fifth cell. Ties are written with \"=\".")
    note_S = (f"Note: S is {'identical item for item' if same_set else 'NOT identical'} to the common-denominator set above "
              f"(checked per unit); the two sections differ only in whether A is one of the compared cells.")
    for para_start, note in (("The repo reports each cell on its own non-ABSTAIN denominator;", note_common),
                             ("S is defined per unit after seeing the data", note_S)):
        lines = text.split("\n")
        for i, ln in enumerate(lines):
            if ln.startswith(para_start):
                if not lines[i + 1:i + 4] or not any(x.startswith("Note:") for x in lines[i + 1:i + 3]):
                    lines[i + 1:i + 1] = ["", note]
                else:
                    for k in range(i + 1, i + 3):
                        if lines[k].startswith("Note:"):
                            lines[k] = note
                break
        text = "\n".join(lines)
    # empty kappa notes
    summ = read_csv(OUT / "summary.csv")
    flagged = [s for s in summ if s["kappa_note"]]
    pat = re.compile(r"Kappa notes \(kappa is sensitive[^\n]*\):\n\s*(?=\Z|## )")
    if not flagged:
        text = pat.sub("Kappa notes: none flagged (no unit/cell has an undefined kappa, nor observed agreement > 0.8 "
                       "together with kappa < 0.6).\n", text)
    return text.rstrip() + "\n", same_set


# ----------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    Y, qids = load_arrays()
    problems, n_checked, S_sizes = step0(Y)
    if problems:
        print("STEP 0 FAILED - differences with the existing summary/CSV:")
        for p in problems[:20]:
            print("  ", p)
        return 1
    print(f"step 0 ok: {n_checked} values reproduced (rates, ABSTAIN, kappa 4/3-class, same-label counts, |S|, hallucinated "
          f"on S); |S| = {S_sizes}")
    sections = [section(
        "Reproduction check (step 0)",
        f"Before the new analysis, {n_checked} values of the old tables were recomputed with independent code from the run "
        "records (hallucinated / denominator / ABSTAIN per unit, cell and run; Fleiss kappa 4-class and 3-class; items with the "
        "same label; |S| and hallucinated counts on S). All agree with the old tables (tolerance 1e-9).",
        md(["unit", "|S| (non-ABSTAIN in every cell and run)"], [[u, S_sizes[u]] for u in UNITS]), "STEP0")]
    for name, fn, args in (("T1", t1, (Y,)), ("T2", t2, (Y,)), ("T3", t3, (Y,)), ("T4", t4, (Y,)), ("T5", t5, (Y,)),
                           ("T6", t6, (Y,)), ("T7", t7, (Y,)), ("T8", t8, (Y,)), ("T9", t9, (Y, qids))):
        t = time.time()
        sections.append(fn(*args))
        print(f"{name} done in {time.time() - t:.1f}s")
    p = OUT / "summary.md"
    text = p.read_text(encoding="utf-8")
    text = text.split(MARK)[0]
    text, same_set = tidy(text, Y)
    p.write_text(text.rstrip() + "\n\n" + MARK + "\n\n" + "\n".join(sections), encoding="utf-8")
    print(f"summary.md updated ({time.time() - t0:.0f}s); S identical to common-denominator set: {same_set}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
