# sumber: llm/evaluation/official_report.py, baris 81-92, commit bd64767; llm/evaluation/official_report.py, baris 493-527, commit bd64767; llm/evaluation/official_report.py, baris 530-546, commit bd64767; llm/evaluation/official_report.py, baris 549-560, commit bd64767; llm/evaluation/main_cells_report.py, baris 74-110, commit 1c8372a; llm/evaluation/six_cell_table.py, baris 70-99, commit working tree; llm/evaluation/six_cell_table.py, baris 159-162, commit working tree; llm/evaluation/six_cell_table.py, baris 165-183, commit working tree; llm/evaluation/six_cell_table.py, baris 186-202, commit working tree
def three_numbers(categories: list) -> dict:
    """categories: one 3-category label (or None = no usable label) per answer."""
    c = Counter(categories)
    h, n_ok, a = c[CATEGORY_HALLUCINATED], c[CATEGORY_NOT_HALLUCINATED], c[CATEGORY_ABSTAIN]
    usable = h + n_ok + a
    return {"n": len(categories), "n_usable": usable, "n_missing": c[None], "hallucinated": h, "not_hallucinated": n_ok,
            "abstain": a,
            # (a) primary: ABSTAIN leaves the denominator
            "rate_excl_abstain": _ratio(h, h + n_ok),
            # (b) ABSTAIN counted as failed: (hallucinated + ABSTAIN) / all usable answers (Amendment 14 (i))
            "rate_abstain_as_failed": _ratio(h + a, usable),
            "abstain_rate": _ratio(a, usable)}

def paired_counts(cats_c: dict, cats_x: dict, abstain_as_failed: bool = False) -> dict:
    """Per-question comparison of C (first) with another condition on the binary hallucination label.
    better = C not hallucinated and the other hallucinated; worse = the reverse; equal = same label.
    Primary (abstain_as_failed=False): only pairs where both answers are usable and neither is ABSTAIN count;
    the rest are reported as n_excluded, not imputed. With abstain_as_failed=True an ABSTAIN counts as failed
    (= hallucinated), so only unusable pairs are left out. `cells` is the 2x2 table: only C hallucinated,
    only the other, both, neither."""
    def label(c):
        if c is None:
            return None
        if c == CATEGORY_ABSTAIN:
            return True if abstain_as_failed else None
        return c == CATEGORY_HALLUCINATED

    better = worse = equal = excluded = 0
    cells = {"only_c": 0, "only_other": 0, "both": 0, "neither": 0}
    for q in sorted(set(cats_c) & set(cats_x)):
        hc, hx = label(cats_c[q]), label(cats_x[q])
        if hc is None or hx is None:
            excluded += 1
            continue
        if hc and hx:
            cells["both"] += 1
            equal += 1
        elif not hc and not hx:
            cells["neither"] += 1
            equal += 1
        elif hc:
            cells["only_c"] += 1
            worse += 1
        else:
            cells["only_other"] += 1
            better += 1
    return {"c_better": better, "equal": equal, "c_worse": worse, "n_pairs": better + worse + equal,
            "n_excluded": excluded, "cells": cells}

def paired_rate_difference(cats_a: dict, cats_b: dict) -> dict:
    """Hallucination-rate difference (a - b, ABSTAIN excluded) on the questions BOTH runs answered with a usable,
    non-ABSTAIN panel label. Same pairs as the primary paired_counts. rate_* = hallucinated / n_pairs on those pairs.
    difference_panel (each run's own non-ABSTAIN answers) is a separate figure and is not changed."""
    ha = hb = n = 0
    for q in sorted(set(cats_a) & set(cats_b)):
        ca, cb = cats_a[q], cats_b[q]
        if ca not in (CATEGORY_HALLUCINATED, CATEGORY_NOT_HALLUCINATED) or cb not in (CATEGORY_HALLUCINATED,
                                                                                       CATEGORY_NOT_HALLUCINATED):
            continue
        n += 1
        ha += ca == CATEGORY_HALLUCINATED
        hb += cb == CATEGORY_HALLUCINATED
    if n == 0:
        return {"difference": None, "rate_a": None, "rate_b": None, "n_pairs": 0}
    return {"difference": round(ha / n - hb / n, 4), "rate_a": round(ha / n, 4), "rate_b": round(hb / n, 4),
            "n_pairs": n}

def mcnemar_exact(b: int, c: int) -> dict:
    """POST-HOC (not in the frozen plan). Exact two-sided McNemar test on the discordant pairs of a paired 2x2 table:
    b = only the first run hallucinated, c = only the other. p = min(1, 2 * P(Binomial(b + c, 1/2) <= min(b, c))).
    No multiplicity adjustment is made or claimed."""
    from math import comb

    n = b + c
    if n == 0:
        return {"b_only_first": b, "c_only_other": c, "n_discordant": 0, "p_exact": 1.0}
    k = min(b, c)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"b_only_first": b, "c_only_other": c, "n_discordant": n, "p_exact": round(p, 6)}

def hallucination_section(answers: list[dict], judge_records: list[dict]) -> dict:
    """Panel (2-of-3) labels per question, counts and rates, per-judge counts, faithfulness / citation support (micro, claims
    pooled over the judges). `judge_records` must already be limited to this run. Same rules as official_report.run_section."""
    by_q: dict = {}
    for r in judge_records:
        by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    qids = [int(a["question_id"]) for a in answers]
    per_q, judge_cats = {}, {j: [] for j in JUDGES}
    for q in qids:
        recs = by_q.get(q, {})
        cats = {j: (category_of(recs[j]) if j in recs else None) for j in JUDGES}
        labels = {j: (recs[j]["label"] if j in recs and cats[j] is not None else None) for j in JUDGES}
        agg = aggregate_labels(labels, orp.PANEL_ID)
        per_q[q] = {"label": agg["panel_label"], "category": panel_category(agg["panel_label"])}
        for j in JUDGES:
            judge_cats[j].append(cats[j])
    dist = Counter(v["label"] for v in per_q.values())
    cats = [v["category"] for v in per_q.values()]
    claims = {j: orp.claim_stats([by_q[q][j] for q in qids if j in by_q.get(q, {})]) for j in JUDGES}
    pooled = orp.pool_claim_stats(claims)
    return {
        "n": len(qids),
        "panel": {"label_counts": {**{lab: dist.get(lab, 0) for lab in HALL_LABELS},
                                   "other": sum(v for k, v in dist.items() if k not in HALL_LABELS)},
                  **orp.three_numbers(cats)},
        "per_judge": {j: {"label_counts": dict(Counter((by_q.get(q, {}).get(j) or {}).get("label", "missing") for q in qids)),
                          **orp.three_numbers(judge_cats[j])} for j in JUDGES},
        "faithfulness": {"micro_pooled": pooled["faithfulness"]["micro"], "n_claims_rated": pooled["faithfulness"]["n_claims_rated"],
                         "per_judge": {j: {"micro": claims[j]["faithfulness"]["micro"],
                                           "n_claims_rated": claims[j]["faithfulness"]["n_claims_rated"]} for j in JUDGES}},
        "citation_support": {"micro_pooled": pooled["citation_support"]["micro"],
                             "n_claims_cited": pooled["citation_support"]["n_claims_cited"],
                             "per_judge": {j: {"micro": claims[j]["citation_support"]["micro"],
                                               "n_claims_cited": claims[j]["citation_support"]["n_claims_cited"]} for j in JUDGES}},
        "unverifiable_claims": {"n_claims": pooled["n_claims"], "n_unverifiable": pooled["n_unverifiable"]},
        "per_question": per_q,
    }

def _hall_units(answers, hall_recs) -> dict:
    by_q: dict = {}
    for r in hall_recs:
        by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    out = {k: {} for k in ("halluc_excl_abstain", "halluc_abstain_failed", "abstain_rate", "faithfulness", "citation_support")}
    for a in answers:
        q = int(a["question_id"])
        recs = by_q.get(q, {})
        labels = {j: (recs[j]["label"] if j in recs and category_of(recs[j]) is not None else None) for j in orp.JUDGES}
        cat = panel_category(aggregate_labels(labels, orp.PANEL_ID)["panel_label"])
        h, ok, ab = cat == CATEGORY_HALLUCINATED, cat == CATEGORY_NOT_HALLUCINATED, cat == CATEGORY_ABSTAIN
        out["halluc_excl_abstain"][q] = (int(h), int(h or ok))
        out["halluc_abstain_failed"][q] = (int(h or ab), int(h or ok or ab))
        out["abstain_rate"][q] = (int(ab), int(h or ok or ab))
        fy = fn = cy = cn = 0  # same denominators as official_report.claim_stats, claims pooled over the judges
        for r in recs.values():
            if orp.is_unusable(r) or not r.get("answer_attempted"):
                continue
            for cl in r.get("claims") or []:
                sup = str(cl.get("supported_by_context") or "").upper()
                if sup in ("YES", "NO"):
                    fn += 1
                    fy += sup == "YES"
                cs = str(cl.get("cited_item_supports") or "").upper()
                if cs in ("YES", "NO"):
                    cn += 1
                    cy += cs == "YES"
        out["faithfulness"][q] = (fy, fn)
        out["citation_support"][q] = (cy, cn)
    return out

def _ratio(units: dict, qs: list) -> float | None:
    num = sum(units[q][0] for q in qs)
    den = sum(units[q][1] for q in qs)
    return num / den if den else None

def paired_bootstrap(cell: dict, base: dict, n_boot: int = 10000, seed: int = 42, level: float = 0.95) -> dict | None:
    """cell, base: {question_id: (num, den)}. Estimates on the questions both have; diff = cell - base."""
    qs = sorted(set(cell) & set(base))
    if not qs:
        return None
    v, b = _ratio(cell, qs), _ratio(base, qs)
    if v is None or b is None:
        return None
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        s = [qs[rng.randrange(len(qs))] for _ in qs]
        x, y = _ratio(cell, s), _ratio(base, s)
        if x is not None and y is not None:
            diffs.append(x - y)
    diffs.sort()
    lo = diffs[int((1 - level) / 2 * len(diffs))]
    hi = diffs[min(len(diffs) - 1, int((1 + level) / 2 * len(diffs)))]
    return {"n": len(qs), "value": v, "base": b, "diff": v - b, "ci_low": lo, "ci_high": hi, "n_boot": len(diffs)}

def build_table(units: dict, n_boot: int = 10000, seed: int = 42) -> dict:
    """units: cell -> metric -> {q: (num, den)}. Returns {metric: {cell: result or None}}."""
    out: dict = {}
    for key, _label, _hi in METRICS:
        out[key] = {}
        base = units.get("B", {}).get(key)
        for cell, u in units.items():
            if key not in u:
                out[key][cell] = None
                continue
            if cell == "B" or base is None:
                qs = sorted(u[key])
                val = _ratio(u[key], qs)
                out[key][cell] = {"n": len(qs), "value": val, "base": val if cell == "B" else None, "diff": None}
            else:
                out[key][cell] = paired_bootstrap(u[key], base, n_boot, seed)
    return out
