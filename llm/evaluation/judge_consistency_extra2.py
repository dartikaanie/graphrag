"""
judge_consistency_extra2.py
---------------------------
Exploratory follow-up of judge_consistency_extra.py: T10 (selective answering), T11 (soft score + power),
T12 (answer-length control). Read-only on all judge records, on the old code and on the T1-T9 output.

Run order:  judge_consistency_analysis.py --runs 1 2 3  ->  judge_consistency_extra.py  ->  judge_consistency_extra2.py
(the second script rewrites everything below its first marker, this one everything below the EXTRA2 marker).

Definitions (as before): hallucinated = SEBAGIAN or PENUH; ABSTAIN = NA; panel label = official aggregate_labels (panel-v2).
S = per unit non-ABSTAIN in every cell and run; S_J = items non-ABSTAIN for all 3 judges in every cell and run.
S and S_J were chosen after seeing the data, so everything below is exploratory.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy import stats

EVAL_DIR = Path(__file__).resolve().parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import judge_consistency_extra as x  # noqa: E402  (loader, helpers; its output is not touched)

OUT, REPO, jc = x.OUT, x.REPO, x.jc
CELLS, UNITS, JUDGES, CONTRASTS = x.CELLS, x.UNITS, x.JUDGES, x.CONTRASTS
RETR = [c for c in CELLS if c != "A"]
SEED2 = 20261210
B_BIG, B_LOGIT = 10000, 2000
MARK1, MARK2 = x.MARK, "<!-- EXTRA2-START -->"
W = 1.96 + 0.84       # alpha 0.05 two-sided + power 80%, as specified

INTERP2: dict[str, str] = {
    "T10": "On the panel, A's hallucination rate is 36.5-41.0% on the items a retrieval cell abstains on in all 3 runs and "
           "23.3-24.8% on the items it answers in all 3 runs (difference +11.7 to +17.7 pp; the CI excludes 0 for B-Vec, B-Acc and "
           "C-Acc+Vote and is [-0.1, +23.8] for C-Acc; permutation p 0.001-0.022). On the items each cell answered, A minus X is -0.2 "
           "to +4.2 pp with all CIs including 0; by judge, the abstain gap is clear for DeepSeek (B-Acc) and Qwen (B-Vec, B-Acc) and "
           "smaller for Llama. With the proxy retrieval score the AURC is below the random-order mean in all 3 runs only for B-Acc "
           "(P(random <= observed) 0.07-0.16); in the other cells it is at or above it in at least 2 of 3 runs.",
    "T11": "All 7 CIs of the soft-score difference include 0 (largest: B-Vec - C-Acc +2.19 pp [-1.07, +5.58]); the Holm-adjusted "
           "sign-flip p is 1.000 for every contrast and |dz| <= 0.081. The minimum detectable difference is 4.3-5.8 pp for the soft "
           "score on 249 items and 7.5-9.4 pp for the binary panel majority label on S, against observed differences of 0.2-2.2 pp "
           "(soft score). Detecting 3 pp would take 517-926 items with the soft score and 1,677-2,607 with the binary panel label.",
    "T12": "The answers of the retrieval cells have 281-288 words on average against 436 for A, and the length distributions overlap "
           "little (5 of 265 A answers fall in the shortest tertile), so the length-adjusted coefficients against A depend largely on "
           "the assumed log-linear form. The panel hallucination score rises by +9.7 pp per doubling of the length [+4.0, +15.5] "
           "(DeepSeek +14.5, Qwen +12.3, Llama -0.3), and the coefficients of the retrieval cells against A move from -1.8 .. +2.1 pp "
           "to +4.4 .. +8.4 pp after adjustment (the CI excludes 0 only for B-Vec; the logistic version gives the same picture). "
           "Differences among the retrieval cells hardly change with length (B-Vec against the other three: -2.3 .. -3.9 pp before, "
           "-2.4 .. -4.0 pp after; all CIs include 0).",
}


def fmt_ci(v, lo, hi, nd=2, plus=True):
    f = f"{{:{'+' if plus else ''}.{nd}f}}"
    return "n/a" if np.isnan(v) else f"{f.format(v)} [{f.format(lo)}, {f.format(hi)}]"


def sec(title, definition, body, key, note=""):
    parts = [f"## {title}", "", definition, "", body]
    if note:
        parts += ["", note]
    if INTERP2.get(key):
        parts += ["", INTERP2[key]]
    return "\n".join(parts) + "\n"


# ----------------------------------------------------------------------------- shared data
def answer_info(qids):
    """words of the frozen answer and the mean per-context retrieval score (query-time) per cell."""
    words, evid = {}, {}
    for c in CELLS:
        w, e = {}, {}
        with open(REPO / jc.CELLS[c][0], encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                q = str(r["question_id"])
                w[q] = len((r.get("llm_answer") or "").split())
                vals = []
                for it in r.get("retrieved_context") or []:
                    v = it.get("final_score", it.get("score"))
                    if v not in (None, "None"):
                        vals.append(float(v))
                e[q] = float(np.mean(vals)) if vals else np.nan
        words[c] = np.array([w[str(q)] for q in qids], float)
        evid[c] = np.array([e.get(str(q), np.nan) for q in qids], float)
    return words, evid


def step0(Y, qids, words):
    sizes = {u: int(x.fixed_set(Y, u, CELLS).sum()) for u in UNITS}
    SJ = np.ones(len(qids), bool)
    for j in JUDGES:
        SJ &= x.fixed_set(Y, j, CELLS)
    y = Y["panel"]["A"][0]
    ok = y >= 0
    r = float(stats.pointbiserialr((y[ok] >= 1).astype(float), words["A"][ok]).statistic)
    probs = []
    if [sizes[u] for u in ("llama", "deepseek", "qwen3-235b", "panel")] != [280, 253, 261, 265]:
        probs.append(("|S|", sizes))
    if int(SJ.sum()) != 249:
        probs.append(("|S_J|", int(SJ.sum())))
    if round(r, 3) != -0.061:
        probs.append(("T9 A run 1 r", r))
    return probs, sizes, SJ, r


# ----------------------------------------------------------------------------- T10
def group_boot_diff(s, g, rng, B):
    m = len(s)
    idx = rng.integers(0, m, (B, m))
    v, gg = s[idx], g[idx]
    n1, n0 = gg.sum(1), (~gg).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        r1 = (v * gg).sum(1) / n1
        r0 = (v * ~gg).sum(1) / n0
    return r1 - r0


def t10(Y, evid):
    rng = np.random.default_rng(SEED2 + 10)
    rows = []
    for u in UNITS:
        sA = (Y[u]["A"] >= 1).mean(0)
        for X in RETR:
            Yx = Y[u][X]
            ab = Yx == -1
            st_ab, st_ans = ab.all(0), (~ab).all(0)
            n_un = int((~st_ab & ~st_ans).sum())
            keep = st_ab | st_ans
            s, g = sA[keep], st_ab[keep]
            r_ab, r_ans = float(s[g].mean()), float(s[~g].mean())
            lo, hi = x.ci(group_boot_diff(s, g, rng, B_BIG))
            n_ab = int(g.sum())
            keys = rng.random((B_BIG, len(s))).argsort(1)[:, :n_ab]
            tot = s.sum()
            rand_ans = (tot - s[keys].sum(1)) / (len(s) - n_ab)
            p_perm = float((rand_ans <= r_ans).mean())
            # paired contrast on the items X answered in all 3 runs
            sx = (Yx[:, st_ans] >= 1).mean(0)
            sa = sA[st_ans]
            d = sa - sx
            bs = d[rng.integers(0, len(d), (B_BIG, len(d)))].mean(1)
            plo, phi = np.percentile(bs, [2.5, 97.5])
            rows.append({"unit": u, "cell": X, "n_stable_abstain": n_ab, "n_stable_answered": int((~g).sum()),
                         "n_unstable": n_un, "rate_A_on_stable_abstain": r_ab, "rate_A_on_stable_answered": r_ans,
                         "diff_abstain_minus_answered_pp": 100 * (r_ab - r_ans), "diff_lo_pp": 100 * lo, "diff_hi_pp": 100 * hi,
                         "perm_p_random_abstention": p_perm, "rate_A_same_items": float(sa.mean()),
                         "rate_X_same_items": float(sx.mean()), "paired_A_minus_X_pp": 100 * float(d.mean()),
                         "paired_lo_pp": 100 * float(plo), "paired_hi_pp": 100 * float(phi)})
    x.save_csv("T10_selective_answering", rows)
    pan = [r for r in rows if r["unit"] == "panel"]
    tab1 = x.md(["cell X", "stable ABSTAIN / answered / unstable (items)", "A rate: stable ABSTAIN", "A rate: stable answered",
                 "diff (pp) [95% CI]", "permutation p", "A rate on X-answered items", "X rate on the same items",
                 "A - X (pp) [95% CI]"],
                [[r["cell"], f"{r['n_stable_abstain']} / {r['n_stable_answered']} / {r['n_unstable']}",
                  x.pc(r["rate_A_on_stable_abstain"]), x.pc(r["rate_A_on_stable_answered"]),
                  fmt_ci(r["diff_abstain_minus_answered_pp"], r["diff_lo_pp"], r["diff_hi_pp"], 1),
                  f"{r['perm_p_random_abstention']:.3f}", x.pc(r["rate_A_same_items"]), x.pc(r["rate_X_same_items"]),
                  fmt_ci(r["paired_A_minus_X_pp"], r["paired_lo_pp"], r["paired_hi_pp"], 1)] for r in pan])
    tab2 = x.md(["unit", "cell X", "stable ABSTAIN / answered", "diff (pp) [95% CI]", "permutation p",
                 "A - X on X-answered items (pp) [95% CI]"],
                [[r["unit"], r["cell"], f"{r['n_stable_abstain']} / {r['n_stable_answered']}",
                  fmt_ci(r["diff_abstain_minus_answered_pp"], r["diff_lo_pp"], r["diff_hi_pp"], 1),
                  f"{r['perm_p_random_abstention']:.3f}",
                  fmt_ci(r["paired_A_minus_X_pp"], r["paired_lo_pp"], r["paired_hi_pp"], 1)]
                 for r in rows if r["unit"] != "panel"])
    # risk-coverage
    rc = []
    for X in RETR:
        sc = evid[X]
        order = np.argsort(-sc, kind="stable")
        for r in range(3):
            y = Y["panel"][X][r][order]
            Hh = (y[y >= 0] >= 1).astype(float)
            k = len(Hh)
            cum = Hh.cumsum() / np.arange(1, k + 1)
            aurc = float(cum.mean())
            perm = rng.permuted(np.tile(Hh, (B_BIG, 1)), axis=1)
            aurc_r = (perm.cumsum(1) / np.arange(1, k + 1)).mean(1)
            rc.append({"cell": X, "run": r + 1, "n_answered": k, "coverage_actual": k / len(y), "risk_actual": float(cum[-1]),
                       "risk_top50pct_of_answered": float(cum[int(0.5 * k) - 1]),
                       "risk_top80pct_of_answered": float(cum[int(0.8 * k) - 1]), "aurc": aurc,
                       "aurc_random_order_mean": float(aurc_r.mean()), "p_random_le_observed": float((aurc_r <= aurc).mean())})
    x.save_csv("T10_risk_coverage", rc)
    tab3 = x.md(["cell", "run", "answered (coverage of 384)", "risk, top 50% by score", "risk, top 80% by score",
                 "risk at the actual operating point", "AURC", "AURC, random order (mean)", "P(random AURC <= observed)"],
                [[r["cell"], r["run"], f"{r['n_answered']} ({x.pc(r['coverage_actual'])})", x.pc(r["risk_top50pct_of_answered"]),
                  x.pc(r["risk_top80pct_of_answered"]), x.pc(r["risk_actual"]), f"{r['aurc']:.3f}",
                  f"{r['aurc_random_order_mean']:.3f}", f"{r['p_random_le_observed']:.3f}"] for r in rc])
    defin = ("Does the retrieval cell abstain on items that are hard for A? Per item and run, \"stable ABSTAIN\" = ABSTAIN in all 3 runs "
             "of cell X, \"stable answered\" = non-ABSTAIN in all 3; unstable items (mixed) are only counted and are left out of the "
             "comparisons. The score of A on an item is the mean of its 3 binary run labels (A has no ABSTAIN). Difference = A rate on "
             f"stable ABSTAIN minus A rate on stable answered items, 95% item-bootstrap CI (B = {B_BIG}, seed {SEED2 + 10}); the "
             "permutation p is the share of random draws (same number of items drawn as ABSTAIN among the stable items) whose A rate on "
             "the remaining \"answered\" items is <= the observed one. The last columns compare A and X on the items X answered in all "
             "3 runs, which is a different item set from S (S is the intersection over all cells).")
    note = ("**Sensitivity: individual judges**\n\n" + tab2
            + "\n\n**Risk-coverage with a proxy score** (the system has no confidence score that decides ABSTAIN, and the record field "
            "`cosine_similarity` is computed from the generated answer against the accepted answer, so it cannot be used. Proxy: the "
            "mean over the 5 retrieved items of the query-time retrieval score, `final_score` (similarity and trust) for B-Acc, C-Acc "
            "and C-Acc+Vote and the cosine `score` for B-Vec. Items answered by X in that run are sorted from high to low proxy score; "
            "risk = panel hallucination rate among the top-k items, coverage = k / 384; the curve ends at the actual operating point "
            f"(all items answered by X). AURC = mean risk over k; random order = {B_BIG} permutations.)\n\n" + tab3)
    return sec("Selective answering: which items does X abstain on? (T10, exploratory)", defin, tab1, "T10", note)


# ----------------------------------------------------------------------------- T11
def sign_flip_p(d, rng, B):
    obs = abs(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(B, len(d)))
    perm = np.abs((signs * d).mean(1))
    return float(((perm >= obs - 1e-15).sum() + 1) / (B + 1))


def t11(Y, SJ):
    rng = np.random.default_rng(SEED2)
    score = {c: np.mean([(Y[j][c][:, SJ] >= 1) for j in JUDGES], axis=(0, 1)) for c in CELLS}   # mean of 9 binary labels
    n = int(SJ.sum())
    rows = []
    idx = rng.integers(0, n, (B_BIG, n))
    for Xc, Zc in CONTRASTS:
        d = score[Xc] - score[Zc]
        bs = d[idx].mean(1)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        sd = float(d.std(ddof=1))
        rows.append({"contrast": f"{Xc} - {Zc}", "n_S_J": n, "mean_diff_pp": 100 * float(d.mean()), "ci_lo_pp": 100 * float(lo),
                     "ci_hi_pp": 100 * float(hi), "p_diff_lt0": float((bs < 0).mean()), "signflip_p": sign_flip_p(d, rng, B_BIG),
                     "cohen_dz": float(d.mean() / sd), "sd_paired_diff": sd, "mde_pp": 100 * W * sd / np.sqrt(n),
                     "n_needed_3pp": (W * sd / 0.03) ** 2, "n_needed_4pp": (W * sd / 0.04) ** 2})
    adj = x.holm(np.array([r["signflip_p"] for r in rows]))
    for r, a_ in zip(rows, adj):
        r["signflip_p_holm"] = float(a_)
    x.save_csv("T11_soft_score", rows)
    tab = x.md(["contrast (X - Y)", "mean diff (pp)", "95% CI (pp)", "P(diff < 0)", "sign-flip p", "p Holm (7)", "Cohen's dz"],
               [[r["contrast"], f"{r['mean_diff_pp']:+.2f}", f"[{r['ci_lo_pp']:+.2f}, {r['ci_hi_pp']:+.2f}]", f"{r['p_diff_lt0']:.3f}",
                 f"{r['signflip_p']:.3f}", f"{r['signflip_p_holm']:.3f}", f"{r['cohen_dz']:+.3f}"] for r in rows])
    tabp = x.md(["contrast (X - Y)", "SD of paired difference", "minimum detectable difference (pp)", "items needed for 3 pp",
                 "items needed for 4 pp", "items available (|S_J|)"],
                [[r["contrast"], f"{r['sd_paired_diff']:.3f}", f"{r['mde_pp']:.1f}", f"{r['n_needed_3pp']:.0f}",
                  f"{r['n_needed_4pp']:.0f}", r["n_S_J"]] for r in rows])
    # power for the binary panel label on S of the panel (SD of the paired difference of the 3-run majority label)
    pw = []
    for u in UNITS:
        S = x.fixed_set(Y, u, CELLS)
        maj = {c: ((Y[u][c][:, S] >= 1).sum(0) >= 2).astype(float) for c in CELLS}
        ns = int(S.sum())
        for Xc, Zc in CONTRASTS:
            sd = float((maj[Xc] - maj[Zc]).std(ddof=1))
            pw.append({"unit": u, "contrast": f"{Xc} - {Zc}", "n_S": ns, "sd_paired_diff": sd, "mde_pp": 100 * W * sd / np.sqrt(ns),
                       "n_needed_3pp": (W * sd / 0.03) ** 2, "n_needed_4pp": (W * sd / 0.04) ** 2})
    x.save_csv("T11_power_majority_label", pw)
    tabm = x.md(["unit", "contrast (X - Y)", "|S|", "SD of paired difference", "minimum detectable (pp)", "items for 3 pp",
                 "items for 4 pp"],
                [[r["unit"], r["contrast"], r["n_S"], f"{r['sd_paired_diff']:.3f}", f"{r['mde_pp']:.1f}", f"{r['n_needed_3pp']:.0f}",
                  f"{r['n_needed_4pp']:.0f}"] for r in pw if r["unit"] == "panel"])
    defin = (f"Per item the soft score is the mean of 9 binary labels (3 judges x 3 runs) on S_J (|S_J| = {n}, non-ABSTAIN for all "
             f"3 judges in every cell and run); difference X - Y with a paired item-bootstrap 95% CI (B = {B_BIG}, seed {SEED2}), "
             "P(diff < 0) from the same draws, a paired sign-flip permutation test (two-sided, B = 10000) with Holm correction over "
             "the 7 contrasts, and Cohen's dz (mean / SD of the paired difference). No primary contrast is defined in the repo: the "
             "thesis chapter text is not in the repository, and DECISION_C_SCORING.md states that C-Acc and C-Acc+Vote were defined "
             "after the C-v2 results were seen, so all 7 contrasts are treated alike.")
    note = ("**Power** (alpha 0.05 two-sided, power 80%: minimum detectable difference = 2.80 x SD / sqrt(n); items needed = "
            "(2.80 x SD / delta)^2). SD = SD of the paired per-item difference, on the soft score of S_J:\n\n" + tabp
            + "\n\n**Same calculation for the binary panel label** (3-run majority label on S of the panel; the other units are in "
            "`extra_T11_power_majority_label.csv`):\n\n" + tabm)
    return sec("Soft score and statistical power (T11, exploratory)", defin, tab, "T11", note)


# ----------------------------------------------------------------------------- T12
def ols_cluster(Xm, y, g):
    """OLS with cluster-robust (by item) SE, CR1 small-sample factor."""
    n, k = Xm.shape
    xtx_inv = np.linalg.inv(Xm.T @ Xm)
    beta = xtx_inv @ Xm.T @ y
    u = y - Xm @ beta
    meat = np.zeros((k, k))
    for gid in np.unique(g):
        m = g == gid
        s = Xm[m].T @ u[m]
        meat += np.outer(s, s)
    G = len(np.unique(g))
    V = xtx_inv @ meat @ xtx_inv * (G / (G - 1)) * ((n - 1) / (n - k))
    return beta, np.sqrt(np.diag(V))


def design(cells_order, ref, cell_idx, loglen, n_items):
    """cell dummies (reference omitted), centred log words; rows ordered cell-major, item within cell."""
    cols = [c for c in cells_order if c != ref]
    Dm = np.zeros((len(cell_idx), len(cols)))
    for j, c in enumerate(cols):
        Dm[:, j] = (cell_idx == cells_order.index(c))
    return cols, Dm


def t12(Y, qids, words, sizes):
    rows_desc, rows_ols, rows_tert, rows_logit = [], [], [], []
    ldict = {}
    for u in UNITS:
        S = x.fixed_set(Y, u, CELLS)
        ns = int(S.sum())
        pooled = np.concatenate([words[c][S] for c in CELLS])
        cuts = np.percentile(pooled, [100 / 3, 200 / 3])
        loglen = np.concatenate([np.log(np.maximum(words[c][S], 1)) for c in CELLS])
        loglen_c = loglen - loglen.mean()
        yv = np.concatenate([(Y[u][c][:, S] >= 1).mean(0) for c in CELLS])
        cell_idx = np.repeat(np.arange(len(CELLS)), ns)
        grp = np.tile(np.arange(ns), len(CELLS))
        for ci_, c in enumerate(CELLS):
            w = words[c][S]
            sc = (Y[u][c][:, S] >= 1).mean(0)
            rows_desc.append({"unit": u, "cell": c, "n_S": ns, "words_mean": float(w.mean()), "words_median": float(np.median(w)),
                              "rate": float(sc.mean())})
            bins = np.digitize(w, cuts)
            for t in range(3):
                rows_tert.append({"unit": u, "cell": c, "tertile": t + 1, "n": int((bins == t).sum()),
                                  "rate": float(sc[bins == t].mean()) if (bins == t).any() else np.nan,
                                  "words_lo": float(np.min(pooled[np.digitize(pooled, cuts) == t])),
                                  "words_hi": float(np.max(pooled[np.digitize(pooled, cuts) == t]))})
        for ref in ("A", "B-Vec"):
            cols, Dm = design(CELLS, ref, cell_idx, loglen_c, ns)
            ones = np.ones((len(yv), 1))
            b0, s0 = ols_cluster(np.hstack([ones, Dm]), yv, grp)
            b1, s1 = ols_cluster(np.hstack([ones, Dm, loglen_c[:, None]]), yv, grp)
            for j, c in enumerate(cols):
                rows_ols.append({"unit": u, "reference": ref, "cell": c, "coef_unadjusted_pp": 100 * b0[j + 1],
                                 "se_unadjusted_pp": 100 * s0[j + 1], "coef_adjusted_pp": 100 * b1[j + 1],
                                 "se_adjusted_pp": 100 * s1[j + 1],
                                 "length_coef_pp_per_doubling": 100 * b1[-1] * np.log(2), "length_se_pp_per_doubling": 100 * s1[-1] * np.log(2)})
    x.save_csv("T12_length_descriptives", rows_desc)
    x.save_csv("T12_length_tertiles", rows_tert)
    x.save_csv("T12_ols", rows_ols)
    # summary tables (panel)
    d = [r for r in rows_desc if r["unit"] == "panel"]
    tab_d = x.md(["cell", "|S|", "mean words", "median words", "rate (S, panel)"],
                 [[r["cell"], r["n_S"], f"{r['words_mean']:.0f}", f"{r['words_median']:.0f}", x.pc(r["rate"])] for r in d])
    t_ = [r for r in rows_tert if r["unit"] == "panel"]
    tcut = {t: (min(r["words_lo"] for r in t_ if r["tertile"] == t), max(r["words_hi"] for r in t_ if r["tertile"] == t))
            for t in (1, 2, 3)}
    tab_t = x.md(["cell"] + [f"tertile {t} ({tcut[t][0]:.0f}-{tcut[t][1]:.0f} words): rate (n)" for t in (1, 2, 3)],
                 [[c] + [f"{x.pc([r for r in t_ if r['cell'] == c and r['tertile'] == t][0]['rate'])} "
                         f"({[r for r in t_ if r['cell'] == c and r['tertile'] == t][0]['n']})" for t in (1, 2, 3)] for c in CELLS])
    o = [r for r in rows_ols if r["unit"] == "panel"]

    def ols_tab(ref):
        rr = [r for r in o if r["reference"] == ref]
        return x.md([f"cell (reference {ref})", "coefficient, no length control (pp) [95% CI]",
                     "coefficient, length-adjusted (pp) [95% CI]"],
                    [[r["cell"], fmt_ci(r["coef_unadjusted_pp"], r["coef_unadjusted_pp"] - 1.96 * r["se_unadjusted_pp"],
                                        r["coef_unadjusted_pp"] + 1.96 * r["se_unadjusted_pp"], 1),
                      fmt_ci(r["coef_adjusted_pp"], r["coef_adjusted_pp"] - 1.96 * r["se_adjusted_pp"],
                             r["coef_adjusted_pp"] + 1.96 * r["se_adjusted_pp"], 1)] for r in rr]), rr[0]
    tabA, rA = ols_tab("A")
    tabB, rB = ols_tab("B-Vec")
    lc = [r for r in o if r["reference"] == "A"][0]
    len_line = (f"Length coefficient (panel, reference A): {lc['length_coef_pp_per_doubling']:+.1f} pp per doubling of the answer length "
                f"[{lc['length_coef_pp_per_doubling'] - 1.96 * lc['length_se_pp_per_doubling']:+.1f}, "
                f"{lc['length_coef_pp_per_doubling'] + 1.96 * lc['length_se_pp_per_doubling']:+.1f}] (cluster-robust SE by item).")
    judge_len = x.md(["unit", "|S|", "length coefficient (pp per doubling) [95% CI]"],
                     [[u, sizes[u], fmt_ci(r["length_coef_pp_per_doubling"],
                                           r["length_coef_pp_per_doubling"] - 1.96 * r["length_se_pp_per_doubling"],
                                           r["length_coef_pp_per_doubling"] + 1.96 * r["length_se_pp_per_doubling"], 1)]
                      for u in UNITS for r in [[q for q in rows_ols if q["unit"] == u and q["reference"] == "A"][0]]])
    # logistic (item x run observations), cluster bootstrap over items, panel only
    logit_txt = ""
    try:
        from sklearn.linear_model import LogisticRegression
        warnings.filterwarnings("ignore")
        u = "panel"
        S = x.fixed_set(Y, u, CELLS)
        ns = int(S.sum())
        loglen = np.log(np.maximum(np.stack([words[c][S] for c in CELLS]), 1))                # (cells, ns)
        loglen_c = loglen - loglen.mean()
        yy = np.stack([(Y[u][c][:, S] >= 1) for c in CELLS]).astype(float)                      # (cells, 3, ns)
        cols = [c for c in CELLS if c != "A"]

        def fit(item_idx):
            ys, Xs = [], []
            for ci_, c in enumerate(CELLS):
                for r in range(3):
                    ys.append(yy[ci_, r][item_idx])
                    row = np.zeros((len(item_idx), len(cols) + 1))
                    if c != "A":
                        row[:, cols.index(c)] = 1
                    row[:, -1] = loglen_c[ci_][item_idx]
                    Xs.append(row)
            yv, Xm = np.concatenate(ys), np.vstack(Xs)
            out = []
            for use_len in (False, True):
                cc = Xm if use_len else Xm[:, :-1]
                m = LogisticRegression(penalty=None, max_iter=500).fit(cc, yv)
                out.append(m.coef_[0])
            return out

        full = fit(np.arange(ns))
        rng = np.random.default_rng(SEED2 + 12)
        boots = [fit(rng.integers(0, ns, ns)) for _ in range(B_LOGIT)]
        b_un = np.array([b[0] for b in boots])
        b_ad = np.array([b[1] for b in boots])
        for j, c in enumerate(cols):
            lo0, hi0 = np.percentile(b_un[:, j], [2.5, 97.5])
            lo1, hi1 = np.percentile(b_ad[:, j], [2.5, 97.5])
            rows_logit.append({"cell": c, "reference": "A", "logodds_unadjusted": full[0][j], "lo_unadj": lo0, "hi_unadj": hi0,
                               "logodds_adjusted": full[1][j], "lo_adj": lo1, "hi_adj": hi1})
        bj = cols.index("B-Vec")
        for j, c in enumerate(cols):
            if c == "B-Vec":
                continue
            d0, d1 = b_un[:, j] - b_un[:, bj], b_ad[:, j] - b_ad[:, bj]
            rows_logit.append({"cell": c, "reference": "B-Vec", "logodds_unadjusted": full[0][j] - full[0][bj],
                               "lo_unadj": np.percentile(d0, 2.5), "hi_unadj": np.percentile(d0, 97.5),
                               "logodds_adjusted": full[1][j] - full[1][bj], "lo_adj": np.percentile(d1, 2.5),
                               "hi_adj": np.percentile(d1, 97.5)})
        lo, hi = np.percentile(b_ad[:, -1], [2.5, 97.5])
        rows_logit.append({"cell": "log(words), centred (adjusted model only)", "reference": "-", "logodds_unadjusted": np.nan,
                           "lo_unadj": np.nan, "hi_unadj": np.nan, "logodds_adjusted": full[1][-1], "lo_adj": lo, "hi_adj": hi})
        x.save_csv("T12_logistic", rows_logit)
        logit_tab = x.md(["cell", "reference", "log-odds, no length control [95% CI]", "log-odds, length-adjusted [95% CI]"],
                         [[r["cell"], r["reference"], fmt_ci(r["logodds_unadjusted"], r["lo_unadj"], r["hi_unadj"], 2),
                           fmt_ci(r["logodds_adjusted"], r["lo_adj"], r["hi_adj"], 2)] for r in rows_logit])
        logit_txt = (f"\n\n**Logistic version** (panel; observations = item x run, unpenalised logistic regression, 5 cells x 3 runs x "
                     f"{ns} items; 95% percentile CI from a cluster bootstrap over items, B = {B_LOGIT}, seed {SEED2 + 12})\n\n"
                     + logit_tab)
    except ImportError:
        logit_txt = "\n\nThe logistic version was skipped (scikit-learn is not installed)."
    body = ("**Length of the frozen answers on S of the panel**\n\n" + tab_d
            + "\n\n**Rate per cell by tertile of answer length** (tertile cut-offs from the pooled lengths of all cells on S)\n\n" + tab_t
            + "\n\n**OLS, reference A** (outcome = 3-run mean panel label of an item, one row per item x cell; cluster-robust SE by item)\n\n"
            + tabA + "\n\n" + len_line
            + "\n\n**OLS, reference B-Vec** (contrasts between the retrieval cells)\n\n" + tabB
            + "\n\n**Length coefficient per unit** (same OLS, reference A, S of each unit)\n\n" + judge_len + logit_txt)
    defin = ("Does the difference between cells change when the length of the frozen answer (words) is controlled for? OLS of the "
             "hallucination score (3-run mean of the panel label) on cell dummies and the centred log of the number of words, on S of "
             "the unit, with cluster-robust SE per item (CR1); coefficients in percentage points.")
    return sec("Answer-length control (T12, exploratory)", defin, body, "T12")


# ----------------------------------------------------------------------------- main
def main():
    Y, qids = x.load_arrays()
    words, evid = answer_info(qids)
    probs, sizes, SJ, r = step0(Y, qids, words)
    if probs:
        print("STEP 0 FAILED:", probs)
        return 1
    print(f"step 0 ok: |S| = {sizes}, |S_J| = {int(SJ.sum())}, T9 A run 1 r = {r:+.3f}")
    secs = [sec("Reproduction check for T10-T12 (step 0)",
                "The fixed sets and one T9 value were recomputed from the loader before the new analysis.",
                x.md(["quantity", "recomputed", "expected"],
                     [["|S| llama / deepseek / qwen3-235b / panel", " / ".join(str(sizes[u]) for u in JUDGES + ["panel"]),
                       "280 / 253 / 261 / 265"], ["|S_J|", int(SJ.sum()), 249], ["T9: r(A, run 1)", f"{r:+.3f}", "-0.061"]]), "STEP0"),
            ]
    import time
    for name, fn, a in (("T10", t10, (Y, evid)), ("T11", t11, (Y, SJ)), ("T12", t12, (Y, qids, words, sizes))):
        t0 = time.time()
        secs.append(fn(*a))
        print(f"{name} done in {time.time() - t0:.1f}s")
    p = OUT / "summary.md"
    text = p.read_text(encoding="utf-8")
    assert MARK1 in text, "run judge_consistency_extra.py first"
    text = text.split(MARK2)[0].rstrip() + "\n\n" + MARK2 + "\n\n" + "\n".join(secs)
    p.write_text(text, encoding="utf-8")
    print("summary.md updated")
    return 0


if __name__ == "__main__":
    x.INTERP.clear()
    sys.exit(main())
