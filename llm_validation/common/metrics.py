"""Agreement / consistency metrics. Binary chance-corrected statistics are the ORIGINAL functions
(judge_consistency_extra.alpha_stat / ac1_stat / fleiss_stat / cohen); only the ordinal variants are new definitions
(reported as such): Krippendorff's alpha with the ordinal metric, and Gwet's AC2 with linear weights.
Label arrays use the codes of label_mapper (-1 = ABSTAIN = missing)."""
from __future__ import annotations
from itertools import combinations
import numpy as np
from llm_validation.common import existing_analysis_adapter as ad

ex = ad.ex


def binary_reliability(M):
    """M: (raters, items) int codes. Returns dict with alpha (>=2 non-ABSTAIN ratings), AC1 and Fleiss (complete cases),
    and the denominators. Uses the original statistics (written for 3 raters; asserted)."""
    r, n = M.shape
    assert r == 3, "original AC1/Fleiss implementations are for exactly 3 raters"
    n1 = (M >= 1).sum(0).astype(float)
    m = (M >= 0).sum(0).astype(float)
    return {"n_alpha": int((m >= 2).sum()), "n_complete": int((m == 3).sum()),
            "alpha": float(ex.alpha_stat(n1, m)), "ac1": float(ex.ac1_stat(n1, m)), "fleiss": float(ex.fleiss_stat(n1, m))}


def pairwise(x, y):
    """Percent agreement and Cohen kappa (binary hallucinated) on items non-ABSTAIN in both."""
    ok = (x >= 0) & (y >= 0)
    hx, hy = x[ok] >= 1, y[ok] >= 1
    return {"n": int(ok.sum()), "pct_agree": float((hx == hy).mean()) if ok.sum() else float("nan"),
            "kappa": float(ex.cohen(hx, hy)) if ok.sum() else float("nan")}


def full_agreement(M):
    ok = (M >= 0).all(0)
    h = M[:, ok] >= 1
    return {"n": int(ok.sum()), "pct_all_agree": float((h == h[0]).all(0).mean()) if ok.sum() else float("nan")}


def abstain_reliability(M):
    """ABSTAIN vs not, all items (nothing is missing here). Alpha/AC1/Fleiss via the original functions on the 0/1 view."""
    A = np.where(M == -1, 1, 0)
    n1 = A.sum(0).astype(float)
    m = np.full_like(n1, A.shape[0])
    return {"n": int(A.shape[1]), "alpha": float(ex.alpha_stat(n1, m)), "ac1": float(ex.ac1_stat(n1, m)),
            "fleiss": float(ex.fleiss_stat(n1, m)), "pct_all_agree": float((A == A[0]).all(0).mean())}


def ordinal_alpha(M, ncat=3):
    """NEW definition. Krippendorff alpha, ordinal metric, categories 0..ncat-1 (severity), ABSTAIN = missing,
    items with >= 2 valid ratings."""
    R = M.T
    cats = range(ncat)
    o = np.zeros((ncat, ncat))
    for row in R:
        v = [c for c in row if c >= 0]
        if len(v) < 2:
            continue
        for i, j in combinations(range(len(v)), 2):
            o[v[i], v[j]] += 1 / (len(v) - 1)
            o[v[j], v[i]] += 1 / (len(v) - 1)
    nc = o.sum(1)
    n = nc.sum()
    if n <= 1:
        return float("nan")
    delta = np.zeros((ncat, ncat))
    for c in cats:
        for k in cats:
            if c != k:
                lo, hi = min(c, k), max(c, k)
                delta[c, k] = (nc[lo:hi + 1].sum() - (nc[c] + nc[k]) / 2) ** 2
    do = (o * delta).sum() / n
    de = sum(nc[c] * nc[k] * delta[c, k] for c in cats for k in cats) / (n * (n - 1))
    return float(1 - do / de) if de > 0 else float("nan")


def gwet_ac2(M, ncat=3):
    """NEW definition. Gwet's AC2, linear weights w=1-|k-l|/(q-1), complete cases (every rater non-ABSTAIN)."""
    ok = (M >= 0).all(0)
    X = M[:, ok]
    r, n = X.shape
    if n == 0 or r < 2:
        return float("nan")
    w = np.array([[1 - abs(k - l) / (ncat - 1) for l in range(ncat)] for k in range(ncat)])
    cnt = np.stack([(X == k).sum(0) for k in range(ncat)], 1).astype(float)      # (n, q)
    star = cnt @ w
    pa = float((cnt * (star - 1)).sum(1).mean() / (r * (r - 1)))
    pi = cnt.mean(0) / r
    pe = w.sum() / (ncat * (ncat - 1)) * float((pi * (1 - pi)).sum())
    return float((pa - pe) / (1 - pe)) if pe < 1 - 1e-12 else float("nan")


def rate(y):
    """hallucinated / (N - ABSTAIN), as in the repo."""
    den = int((y >= 0).sum())
    return {"n": int(len(y)), "abstain": int((y == -1).sum()), "denominator": den, "hallucinated": int((y >= 1).sum()),
            "rate": float((y >= 1).sum() / den) if den else float("nan")}


def distribution(y):
    return {"FAKTUAL": int((y == 0).sum()), "SEBAGIAN": int((y == 1).sum()), "PENUH": int((y == 2).sum()),
            "ABSTAIN": int((y == -1).sum())}
