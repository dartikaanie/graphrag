#!/usr/bin/env python3
"""Evaluation numbers of the four final-design runs on the 384 test questions: A, B, C-Acc, C-Acc+Vote.

READ-ONLY on stored data: no API call, no generation, no judging. One read-only local Neo4j query (thread answers of the
384 questions) for the NF5 leakage check; everything else comes from the stored run files and judge records.

    ~/.pyenv/versions/3.10.9/bin/python results/eval_export_main_cells.py [--out-json PATH] [--out-md PATH]

Writes results/eval_export_main_cells.json (all numbers + provenance) and results/eval_export_main_cells.md (summary tables).
Runs are resolved from the registry exactly like llm/evaluation/main_cells_report.py (A, B = official; C-Acc, C-Acc+Vote = main).

Definitions
  * Panel label = llm/evaluation/judge_panel_aggregate.aggregate_labels (majority of the usable judge labels; for the binary
    outcome identical to a literal 2-of-3 vote); 3-category mapping = panel_category (HALLUCINATED / NOT_HALLUCINATED / ABSTAIN).
  * (a) rate excluding ABSTAIN = hallucinated / (hallucinated + not hallucinated); (b) ABSTAIN counted as failed =
    (hallucinated + ABSTAIN) / 384.
  * Judge agreement = on the 3-category label (HALLUCINATED / NOT_HALLUCINATED / ABSTAIN) per question; Cohen's kappa per judge
    pair, Fleiss' kappa for the three judges; per condition and pooled over the four conditions.
  * Paired tables: "only_1" = hallucinated only in the FIRST named condition, "only_2" = only in the second. Version (a) keeps
    pairs where neither answer is ABSTAIN; version (b) counts ABSTAIN as hallucinated (all 384 pairs). McNemar = exact two-sided,
    no correction. Wilcoxon signed-rank (scipy, zero_method='wilcox': zero differences are dropped), two-sided.
  * Faithfulness / citation support: micro = supported claims / rated claims pooled over the three judges; "median per answer" =
    median over (answer, judge) pairs of that answer's own ratio (pairs with >= 1 rated claim); ABSTAIN answers have no claims.
  * NF2 = has_valid_citation (a cited id that is a question_id of the delivered context). Citation precision = valid tokens /
    all [SO...] tokens (llm/citations.citation_token_breakdown). A "fabricated" answer = >= 1 invalid token.
  * Qualitative cases, deterministic: questions sorted by id ascending, first three kept.
      success: C-Acc category NOT_HALLUCINATED (so not ABSTAIN) AND (A or B category HALLUCINATED) AND the C-Acc context has
               >= 1 item with hop 2 or source_stage semantic_expansion.
      failure: C-Acc category HALLUCINATED AND B category NOT_HALLUCINATED (B ABSTAIN is counted separately, not as "B ok").
    The "main wrong claim" of a failure case = per judge that labelled the answer hallucinated, the first claim with verdict
    CONTRADICTED and severity CORE (else the first CONTRADICTED, else the first claim not SUPPORTED).
"""
from __future__ import annotations

import argparse
import json
import re
import statistics as st
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "results"))
sys.path.insert(0, str(ROOT / "llm" / "evaluation"))
sys.path.insert(0, str(ROOT))

import main_cells_report as mcr  # noqa: E402
import official_report as orp  # noqa: E402
import secondary_panel as sp  # noqa: E402
from judge_binary import (CATEGORY_ABSTAIN as ABS, CATEGORY_HALLUCINATED as HAL,  # noqa: E402
                          CATEGORY_NOT_HALLUCINATED as NOH, category_of)
from judge_panel_aggregate import aggregate_labels, panel_category  # noqa: E402
from llm import archive_paths  # noqa: E402
from llm.citations import CITATION_PATTERN, CITATION_TOKEN_PATTERN, citation_token_breakdown  # noqa: E402

LABELS = mcr.RUN_LABELS  # A, B, C-Acc, C-Acc+Vote
JUDGES = orp.JUDGES
PAIRS = [("C-Acc", "A"), ("C-Acc", "B"), ("C-Acc+Vote", "A"), ("C-Acc+Vote", "B"), ("C-Acc", "C-Acc+Vote")]


def pct(n, d):
    return None if not d else round(100.0 * n / d, 2)


def f(x, k=4):
    return None if x is None else round(float(x), k)


# ------------------------------------------------------------------------------------------------ loading
def load_all():
    specs = mcr.specs_from_registry()
    miss = [l for l in LABELS if l not in specs]
    if miss:
        raise SystemExit(f"runs missing in the registry: {miss}")
    D = {}
    for lab in LABELS:
        s = specs[lab]
        answers = mcr._read(s["run_file"])
        target = mcr._canon(s["run_file"])
        recs = [r for fl in s["hall_files"] for r in mcr._read(fl)
                if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
                and mcr._canon(r.get("source_file", "")) == target]
        by_q = {}
        for r in recs:
            by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
        qids = sorted(int(a["question_id"]) for a in answers)
        jcat = {j: {} for j in JUDGES}
        jlab = {j: {} for j in JUDGES}
        plabel, pcat = {}, {}
        for q in qids:
            rs = by_q.get(q, {})
            labs = {}
            for j in JUDGES:
                c = category_of(rs[j]) if j in rs else None
                jcat[j][q] = c
                labs[j] = rs[j]["label"] if j in rs and c is not None else None
                jlab[j][q] = labs[j]
            agg = aggregate_labels(labs, orp.PANEL_ID)
            plabel[q] = agg["panel_label"]
            pcat[q] = panel_category(agg["panel_label"])
        D[lab] = dict(spec=s, answers=answers, ans={int(a["question_id"]): a for a in answers}, qids=qids, by_q=by_q,
                      jcat=jcat, jlab=jlab, plabel=plabel, pcat=pcat, run_file=str(archive_paths.resolve(s["run_file"])))
    return D


# ------------------------------------------------------------------------------------------------ 1, 2
def three(cats):
    t = orp.three_numbers(list(cats))
    return {"n": t["n"], "hallucinated": t["hallucinated"], "not_hallucinated": t["not_hallucinated"], "abstain": t["abstain"],
            "a_den": t["hallucinated"] + t["not_hallucinated"],
            "a_rate_pct": pct(t["hallucinated"], t["hallucinated"] + t["not_hallucinated"]),
            "b_num": t["hallucinated"] + t["abstain"], "b_den": t["n_usable"],
            "b_rate_pct": pct(t["hallucinated"] + t["abstain"], t["n_usable"]),
            "abstain_pct": pct(t["abstain"], t["n_usable"]), "n_missing": t["n_missing"]}


def cohen(x, y):
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    cats = set(a for a, _ in pairs) | set(b for _, b in pairs)
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return None if pe == 1 else round((po - pe) / (1 - pe), 4)


def part1_2(D):
    out1, out2 = {}, {}
    allrows = []
    for lab in LABELS:
        d = D[lab]
        cats = [d["pcat"][q] for q in d["qids"]]
        t = three(cats)
        dist = Counter(d["plabel"].values())
        hs = mcr.hallucination_section(d["answers"], [r for q in d["by_q"] for r in d["by_q"][q].values()])
        unv = hs["unverifiable_claims"]
        out1[lab] = {**t, "composition": {k: dist.get(k, 0) for k in mcr.HALL_LABELS},
                     "composition_other": sum(v for k, v in dist.items() if k not in mcr.HALL_LABELS),
                     "unverifiable": {"n": unv["n_unverifiable"], "of": unv["n_claims"],
                                      "pct": pct(unv["n_unverifiable"], unv["n_claims"])}}
        rows = [[d["jcat"][j][q] for j in JUDGES] for q in d["qids"]]
        allrows += rows
        full = [r for r in rows if None not in r]
        same = sum(len(set(r)) == 1 for r in full)
        out2[lab] = {"per_judge": {j: three(d["jcat"][j][q] for q in d["qids"]) for j in JUDGES},
                     "all_three_same_category": {"n": same, "of": len(full), "pct": pct(same, len(full))},
                     "cohen_kappa": {f"{a}-{b}": cohen([d["jcat"][a][q] for q in d["qids"]], [d["jcat"][b][q] for q in d["qids"]])
                                     for a, b in combinations(JUDGES, 2)},
                     "fleiss_kappa": orp.fleiss_kappa(full, cats=(HAL, NOH, ABS))}
    full = [r for r in allrows if None not in r]
    out2["pooled_4_conditions"] = {
        "all_three_same_category": {"n": sum(len(set(r)) == 1 for r in full), "of": len(full),
                                    "pct": pct(sum(len(set(r)) == 1 for r in full), len(full))},
        "cohen_kappa": {f"{a}-{b}": cohen([r[i] for r in allrows], [r[k] for r in allrows])
                        for (i, a), (k, b) in combinations(list(enumerate(JUDGES)), 2)},
        "fleiss_kappa": orp.fleiss_kappa(full, cats=(HAL, NOH, ABS))}
    return out1, out2


# ------------------------------------------------------------------------------------------------ 3, 4
def part3(D):
    out = {}
    for x, y in PAIRS:
        ra = orp.paired_counts(D[x]["pcat"], D[y]["pcat"], abstain_as_failed=False)
        rb = orp.paired_counts(D[x]["pcat"], D[y]["pcat"], abstain_as_failed=True)
        out[f"{x} vs {y}"] = {
            "a_abstain_excluded": {"n_pairs": ra["n_pairs"], "n_excluded": ra["n_excluded"], **{
                "only_1": ra["cells"]["only_c"], "only_2": ra["cells"]["only_other"], "both": ra["cells"]["both"],
                "neither": ra["cells"]["neither"]}, "mcnemar_p_exact": orp.mcnemar_exact(ra["cells"]["only_c"], ra["cells"]["only_other"])["p_exact"]},
            "b_abstain_failed": {"n_pairs": rb["n_pairs"], "n_excluded": rb["n_excluded"], **{
                "only_1": rb["cells"]["only_c"], "only_2": rb["cells"]["only_other"], "both": rb["cells"]["both"],
                "neither": rb["cells"]["neither"]}, "mcnemar_p_exact": orp.mcnemar_exact(rb["cells"]["only_c"], rb["cells"]["only_other"])["p_exact"]}}
    return out


def part4(D):
    from scipy import stats
    cos = {lab: {q: float(D[lab]["ans"][q]["cosine_similarity"]) for q in D[lab]["qids"]
                 if D[lab]["ans"][q].get("cosine_similarity") is not None} for lab in LABELS}
    out = {"per_condition": {}, "wilcoxon": {}}
    for lab in LABELS:
        v = list(cos[lab].values())
        out["per_condition"][lab] = {"n": len(v), "mean": f(st.mean(v)), "median": f(st.median(v)),
                                     "gt_0.5": sum(x > 0.5 for x in v), "gt_0.5_pct": pct(sum(x > 0.5 for x in v), len(v))}
    for x, y in PAIRS:
        qs = sorted(set(cos[x]) & set(cos[y]))
        diff = [cos[x][q] - cos[y][q] for q in qs]
        w = stats.wilcoxon(diff, alternative="two-sided")
        out["wilcoxon"][f"{x} vs {y}"] = {"n_pairs": len(qs), "n_zero_diff": sum(d == 0 for d in diff),
                                          "median_diff_first_minus_second": f(st.median(diff), 5), "p": float(w.pvalue)}
    return out


# ------------------------------------------------------------------------------------------------ 5, 6
def claim_counts(recs):
    """(faith_yes, faith_n, cite_yes, cite_n, per-answer faith ratio or None, per-answer cite ratio or None)."""
    fy = fn = cy = cn = 0
    for c in recs.get("claims") or []:
        sup = str(c.get("supported_by_context") or "").upper()
        if sup in ("YES", "NO"):
            fn += 1
            fy += sup == "YES"
        cs = str(c.get("cited_item_supports") or "").upper()
        if cs in ("YES", "NO"):
            cn += 1
            cy += cs == "YES"
    return fy, fn, cy, cn


def part5(D):
    out = {}
    for lab in ("B", "C-Acc", "C-Acc+Vote"):
        d = D[lab]
        res = {}
        pooled = {"fy": 0, "fn": 0, "cy": 0, "cn": 0}
        fr_all, cr_all = [], []
        for j in ("pooled",) + tuple(JUDGES):
            fy = fn = cy = cn = 0
            fr, cr = [], []
            for q in d["qids"]:
                for jj, r in d["by_q"].get(q, {}).items():
                    if j != "pooled" and jj != j:
                        continue
                    if orp.is_unusable(r) or not r.get("answer_attempted"):
                        continue
                    a, b, c, e = claim_counts(r)
                    fy, fn, cy, cn = fy + a, fn + b, cy + c, cn + e
                    if b:
                        fr.append(a / b)
                    if e:
                        cr.append(c / e)
            res[j] = {"faithfulness": {"num": fy, "den": fn, "pct": pct(fy, fn), "median_per_answer_judge": f(st.median(fr)) if fr else None,
                                       "n_answer_judge": len(fr)},
                      "citation_support": {"num": cy, "den": cn, "pct": pct(cy, cn), "median_per_answer_judge": f(st.median(cr)) if cr else None,
                                           "n_answer_judge": len(cr)}}
        out[lab] = res
    return out


def citation_tokens(a):
    toks = CITATION_TOKEN_PATTERN.findall(a.get("llm_answer", "") or "")
    ctx = {r.get("question_id") for r in a.get("retrieved_context") or [] if r.get("question_id") is not None}
    digit_outside = 0
    for t in toks:
        m = CITATION_PATTERN.fullmatch(t)
        if m and int(m.group(1)) not in ctx:
            digit_outside += 1
    return len(toks), digit_outside


def part6(D):
    out = {}
    for lab in LABELS:
        d = D[lab]
        if lab == "A":
            out[lab] = {"not_applicable": "condition A has no retrieved context and no valid-citation flag in its records"}
            continue
        qs = d["qids"]
        non_abs = [q for q in qs if d["pcat"][q] != ABS]
        val = lambda q: bool(d["ans"][q].get("has_valid_citation"))
        n_tok = n_val = n_inv = fab = fab_digit = only_inv = any_tok = 0
        for q in qs:
            a = d["ans"][q]
            tk = citation_token_breakdown(a.get("llm_answer", "") or "", a.get("retrieved_context"))
            n_tok += tk["n_tokens"]
            n_val += tk["n_valid_tokens"]
            n_inv += tk["n_invalid_tokens"]
            fab += tk["has_any_invalid_token"]
            _, dig = citation_tokens(a)
            fab_digit += dig > 0
            any_tok += tk["n_tokens"] > 0
            only_inv += tk["n_tokens"] > 0 and tk["n_valid_tokens"] == 0
        out[lab] = {"nf2_all": {"num": sum(val(q) for q in qs), "den": len(qs), "pct": pct(sum(val(q) for q in qs), len(qs))},
                    "nf2_non_abstain": {"num": sum(val(q) for q in non_abs), "den": len(non_abs), "pct": pct(sum(val(q) for q in non_abs), len(non_abs))},
                    "answers_with_invalid_token": fab, "answers_with_digit_id_outside_context": fab_digit,
                    "answers_with_only_invalid_tokens": only_inv, "answers_with_any_token": any_tok,
                    "citation_precision": {"valid_tokens": n_val, "all_tokens": n_tok, "pct": pct(n_val, n_tok)}}
    return out


# ------------------------------------------------------------------------------------------------ 7
def part7(D):
    out = {}
    for lab in LABELS:
        d, s = D[lab], D[lab]["spec"]
        res = {}
        ans_files = [fl for fl in s.get("ansrel_files", []) if archive_paths.resolve(fl).exists()]
        runs = {s["cond"]: (s["cond"], str(s["run_file"]))}
        expected = sp.expected_keys("ansrel", runs)
        recs = [r for fl in ans_files for r in sp.sm._read_tolerant(Path(fl)) if sp.key_of(r, "ansrel") in expected]
        seen, uniq = set(), []
        for r in recs:
            k = (sp.key_of(r, "ansrel"), r.get("judge_id"))
            if k not in seen and r.get("parse_ok") and r.get("label") is not None:
                seen.add(k)
                uniq.append(r)
        panel = sp.build_panel_records("ansrel", uniq, expected)
        dec = [p for p in panel if p["panel_label"] not in (sp.INCOMPLETE, sp.UNRESOLVED)]
        cnt = Counter(p["panel_label"] for p in dec)
        score = lambda ps: round(st.mean(p["panel_score"] for p in ps), 4) if ps else None
        nonabs = [p for p in dec if d["pcat"][int(p["key"][1])] != ABS]
        res["answer_relevance"] = {"n_decided": len(dec), "mean_score": score(dec),
                                   "counts": {k: cnt.get(k, 0) for k in ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB")},
                                   "mean_score_excluding_abstain": score(nonabs), "n_excluding_abstain": len(nonabs)}
        if lab == "A":
            res["context_relevance"] = "not applicable (no retrieved context)"
        else:
            cf = [fl for fl in s.get("ctxrel_files", []) if archive_paths.resolve(fl).exists()]
            cr = mcr.secondary_section("ctxrel", s["run_file"], s["cond"], cf, mcr.ctx_items_by_question(s["run_file"]))
            pl = cr["panel_label_counts"]
            n_it = sum(pl.get(k, 0) for k in ("RELEVANT", "PARTIAL", "IRRELEVANT"))
            res["context_relevance"] = {"mean_score": cr["panel_mean_score"], "n_items_decided": cr["n_decided"],
                                        "n_without_panel_label": cr["n_without_panel_label"],
                                        "items": {k: pl.get(k, 0) for k in ("RELEVANT", "PARTIAL", "IRRELEVANT")},
                                        "items_pct": {k: pct(pl.get(k, 0), n_it) for k in ("RELEVANT", "PARTIAL", "IRRELEVANT")},
                                        "questions_with_relevant_item": cr["questions_with_a_relevant_item"],
                                        "questions": cr["questions"], "questions_with_relevant_item_pct": pct(cr["questions_with_a_relevant_item"], cr["questions"])}
        out[lab] = res
    return out


# ------------------------------------------------------------------------------------------------ 8
def part8(D):
    out = {}
    for lab in LABELS:
        d = D[lab]
        res = {}
        for name, key in (("retrieval", "retrieval_latency_sec"), ("end_to_end", "end_to_end_latency_sec"), ("total", "total_latency_sec")):
            v = [float(d["ans"][q][key]) for q in d["qids"] if d["ans"][q].get(key) is not None]
            res[name] = ({"n": len(v), "mean": f(st.mean(v), 3), "median": f(st.median(v), 3), "max": f(max(v), 3),
                          "n_gt_10s": sum(x > 10 for x in v)} if v else "not recorded")
        out[lab] = res
    return out


# ------------------------------------------------------------------------------------------------ 9
def part9(D):
    from retrieval_profile import neo4j_driver, thread_exclusion
    drv, db = neo4j_driver()
    qids = sorted(D["A"]["qids"])
    excl = thread_exclusion(drv, db, qids)  # thread mode: the question's own answers (read-only query)
    drv.close()
    out = {"exclusion_definition": "leakage mode 'thread': evaluation question id + all answer ids of its thread (+ accepted answer)"}
    for lab in LABELS:
        d = D[lab]
        if lab == "A":
            out[lab] = {"not_applicable": "no retrieved context; A's answers carry no [SO..] citation flag"}
            continue
        ctx_q = cit_q = 0
        for q in d["qids"]:
            a = d["ans"][q]
            hit = any(int(i["answer_id"]) in excl[q] or int(i["question_id"]) == q or int(i.get("via_question_id") or -1) == q
                      for i in a.get("retrieved_context") or [])
            ctx_q += hit
            cited = {int(x) for x in (a.get("cited_source_ids") or [])}
            cit_q += q in cited
        out[lab] = {"questions_with_context_in_exclusion_set": ctx_q, "questions_with_citation_in_exclusion_set": cit_q,
                    "citation_check_scope": "cited ids are question ids; checked against the evaluation question id (answer ids are never cited)"}
    return out


# ------------------------------------------------------------------------------------------------ 10
def part10(D):
    x, y = D["C-Acc"], D["C-Acc+Vote"]
    ids = lambda a: [int(i["answer_id"]) for i in a.get("retrieved_context") or []]
    rows = []
    for q in sorted(set(x["qids"]) & set(y["qids"])):
        if x["plabel"][q] != y["plabel"][q]:
            ix, iy = ids(x["ans"][q]), ids(y["ans"][q])
            rows.append({"question_id": q, "C-Acc": x["plabel"][q], "C-Acc+Vote": y["plabel"][q],
                         "context_identical_ordered": ix == iy, "context_identical_as_set": set(ix) == set(iy)})
    return {"n_different_label": len(rows), "identical_context_ordered_but_different_label": sum(r["context_identical_ordered"] for r in rows),
            "identical_context_as_set_but_different_label": sum(r["context_identical_as_set"] for r in rows), "questions": rows}


# ------------------------------------------------------------------------------------------------ 11
def item_view(a, it):
    cited = {int(v) for v in (a.get("valid_cited_source_ids") or [])}
    path = " -> ".join(f"{s['node_type']}:{s['node_id']}" + (f"[{s['edge_type_to_next']}]" if s.get("edge_type_to_next") else "")
                       for s in it.get("path") or [])
    return {"answer_id": int(it["answer_id"]), "question_id": int(it["question_id"]), "source_stage": it.get("source_stage"),
            "hop": it.get("hop"), "path": path, "is_accepted": it.get("is_accepted"), "w_path": it.get("trust"),
            "sim": it.get("sim"), "final_score": it.get("final_score"), "cited_in_answer": int(it["question_id"]) in cited}


def main_claim(rec):
    cl = rec.get("claims") or []
    for pred in (lambda c: c.get("verdict") == "CONTRADICTED" and c.get("severity") == "CORE",
                 lambda c: c.get("verdict") == "CONTRADICTED",
                 lambda c: c.get("verdict") != "SUPPORTED"):
        for c in cl:
            if pred(c):
                return {"claim": c.get("claim"), "verdict": c.get("verdict"), "severity": c.get("severity"),
                        "evidence": (c.get("evidence") or "")[:300]}
    return None


def part11(D):
    C, A, B = D["C-Acc"], D["A"], D["B"]
    succ = []
    for q in sorted(C["qids"]):
        if C["pcat"][q] != NOH or not (A["pcat"][q] == HAL or B["pcat"][q] == HAL):
            continue
        its = [i for i in C["ans"][q].get("retrieved_context") or [] if i.get("hop") == 2 or i.get("source_stage") == "semantic_expansion"]
        if its:
            succ.append(q)
    fail = [q for q in sorted(C["qids"]) if C["pcat"][q] == HAL and B["pcat"][q] == NOH]
    fail_incl_abs = [q for q in sorted(C["qids"]) if C["pcat"][q] == HAL and B["pcat"][q] != HAL]
    out = {"success": {"criteria": "C-Acc NOT_HALLUCINATED, A or B HALLUCINATED, C-Acc context has >=1 hop-2 or semantic_expansion item",
                       "n": len(succ), "first3": []},
           "failure": {"criteria": "C-Acc HALLUCINATED and B NOT_HALLUCINATED", "n": len(fail),
                       "n_if_B_abstain_counted_as_not_hallucinated": len(fail_incl_abs), "first3": []}}
    for q in succ[:3]:
        a = C["ans"][q]
        out["success"]["first3"].append({
            "question_id": q, "A": A["plabel"][q], "B": B["plabel"][q], "C-Acc": C["plabel"][q],
            "items_2hop_or_expansion": [item_view(a, i) for i in a["retrieved_context"] if i.get("hop") == 2 or i.get("source_stage") == "semantic_expansion"]})
    for q in fail[:3]:
        a = C["ans"][q]
        out["failure"]["first3"].append({
            "question_id": q, "B": B["plabel"][q], "C-Acc": C["plabel"][q],
            "judge_labels_C-Acc": {j: C["jlab"][j][q] for j in JUDGES},
            "judge_labels_B": {j: B["jlab"][j][q] for j in JUDGES},
            "context": [item_view(a, i) for i in a["retrieved_context"]],
            "main_wrong_claim_per_judge": {j: main_claim(C["by_q"][q][j]) for j in JUDGES
                                           if j in C["by_q"].get(q, {}) and C["jcat"][j][q] == HAL}})
    return out


# ------------------------------------------------------------------------------------------------ markdown
def md(R):
    L = ["# Evaluation export: A, B, C-Acc, C-Acc+Vote (384 test questions)", "",
         "Read-only, no API call. Numbers: `results/eval_export_main_cells.json`. Script: `results/eval_export_main_cells.py`.", ""]

    def table(h, rows):
        return ["| " + " | ".join(h) + " |", "|" + "---|" * len(h)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]
    p1 = R["part1"]
    L += ["## 1. Hallucination (panel label)"] + table(
        ["", *LABELS],
        [["(a) halluc / den (ABSTAIN excluded)"] + [f"{p1[l]['hallucinated']}/{p1[l]['a_den']} = {p1[l]['a_rate_pct']}%" for l in LABELS],
         ["(b) (halluc+ABSTAIN) / 384"] + [f"{p1[l]['b_num']}/{p1[l]['b_den']} = {p1[l]['b_rate_pct']}%" for l in LABELS],
         ["ABSTAIN"] + [f"{p1[l]['abstain']} ({p1[l]['abstain_pct']}%)" for l in LABELS],
         ["factual / partial / full / ABSTAIN"] + ["{} / {} / {} / {}".format(*[p1[l]["composition"][k] for k in mcr.HALL_LABELS]) for l in LABELS],
         ["unverifiable claims"] + [f"{p1[l]['unverifiable']['n']}/{p1[l]['unverifiable']['of']} = {p1[l]['unverifiable']['pct']}%" for l in LABELS]])
    p2 = R["part2"]
    L += ["## 2. Per judge ((a) / (b) rate %)"] + table(
        ["judge", *LABELS],
        [[j] + [f"{p2[l]['per_judge'][j]['a_rate_pct']} / {p2[l]['per_judge'][j]['b_rate_pct']}" for l in LABELS] for j in JUDGES] +
        [["all 3 same category"] + [f"{p2[l]['all_three_same_category']['pct']}%" for l in LABELS],
         ["Fleiss kappa"] + [p2[l]["fleiss_kappa"] for l in LABELS]] +
        [[f"Cohen {k}"] + [p2[l]["cohen_kappa"][k] for l in LABELS] for k in p2["C-Acc"]["cohen_kappa"]])
    pooled = p2["pooled_4_conditions"]
    L += [f"Pooled over the 4 conditions: all 3 same {pooled['all_three_same_category']['pct']}%, Fleiss {pooled['fleiss_kappa']}, Cohen {pooled['cohen_kappa']}", ""]
    L += ["## 3. Paired (only_1 / only_2 / both / neither; McNemar exact p)"] + table(
        ["pair", "(a) n", "(a) cells", "(a) p", "(b) n", "(b) cells", "(b) p"],
        [[k, v["a_abstain_excluded"]["n_pairs"], "{}/{}/{}/{}".format(*[v["a_abstain_excluded"][c] for c in ("only_1", "only_2", "both", "neither")]),
          f"{v['a_abstain_excluded']['mcnemar_p_exact']:.4g}", v["b_abstain_failed"]["n_pairs"],
          "{}/{}/{}/{}".format(*[v["b_abstain_failed"][c] for c in ("only_1", "only_2", "both", "neither")]), f"{v['b_abstain_failed']['mcnemar_p_exact']:.4g}"]
         for k, v in R["part3"].items()])
    p4 = R["part4"]
    L += ["## 4. Cosine to the accepted answer"] + table(
        ["", "mean", "median", "% > 0.5"], [[l, p4["per_condition"][l]["mean"], p4["per_condition"][l]["median"], p4["per_condition"][l]["gt_0.5_pct"]] for l in LABELS])
    L += table(["pair", "n", "median diff", "Wilcoxon p"], [[k, v["n_pairs"], v["median_diff_first_minus_second"], f"{v['p']:.4g}"] for k, v in p4["wilcoxon"].items()])
    p5 = R["part5"]
    L += ["## 5. Faithfulness / citation support (pooled; judges: llama / deepseek / qwen3)"] + table(
        ["", "faith num/den (%) , median", "cite num/den (%), median"],
        [[l] + [f"{p5[l]['pooled'][k]['num']}/{p5[l]['pooled'][k]['den']} ({p5[l]['pooled'][k]['pct']}%), {p5[l]['pooled'][k]['median_per_answer_judge']}" for k in ("faithfulness", "citation_support")] for l in p5] +
        [[f"{l} {j}"] + [f"{p5[l][j][k]['pct']}%" for k in ("faithfulness", "citation_support")] for l in p5 for j in JUDGES])
    p6 = R["part6"]
    L += ["## 6. Citations (NF2)"] + table(
        ["", "NF2 all", "NF2 non-ABSTAIN", "answers w/ invalid token", "digit id outside ctx", "precision valid/all tokens"],
        [[l, f"{p6[l]['nf2_all']['num']}/{p6[l]['nf2_all']['den']} ({p6[l]['nf2_all']['pct']}%)", f"{p6[l]['nf2_non_abstain']['num']}/{p6[l]['nf2_non_abstain']['den']} ({p6[l]['nf2_non_abstain']['pct']}%)",
          p6[l]["answers_with_invalid_token"], p6[l]["answers_with_digit_id_outside_context"],
          f"{p6[l]['citation_precision']['valid_tokens']}/{p6[l]['citation_precision']['all_tokens']} ({p6[l]['citation_precision']['pct']}%)"] for l in LABELS if l != "A"] +
        [["A", "n/a (no context, no flag)", "n/a", "n/a", "n/a", "n/a"]])
    p7 = R["part7"]
    L += ["## 7. Relevance"] + table(
        ["", "ctx mean", "ctx items R/P/I", "questions >=1 RELEVANT", "ans mean", "ans MENJ/SEBAGIAN/TIDAK", "ans mean w/o ABSTAIN"],
        [[l, (p7[l]["context_relevance"]["mean_score"] if l != "A" else "n/a"),
          ("{}/{}/{}".format(*[p7[l]["context_relevance"]["items"][k] for k in ("RELEVANT", "PARTIAL", "IRRELEVANT")]) if l != "A" else "n/a"),
          (f"{p7[l]['context_relevance']['questions_with_relevant_item']}/384 ({p7[l]['context_relevance']['questions_with_relevant_item_pct']}%)" if l != "A" else "n/a"),
          p7[l]["answer_relevance"]["mean_score"], "{}/{}/{}".format(*[p7[l]["answer_relevance"]["counts"][k] for k in ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB")]),
          p7[l]["answer_relevance"]["mean_score_excluding_abstain"]] for l in LABELS])
    p8 = R["part8"]
    cell = lambda v: v if isinstance(v, str) else f"{v['mean']}/{v['median']}/{v['max']}"
    L += ["## 8. Latency (s, mean/median/max)"] + table(
        ["", "retrieval", "end-to-end", ">10 s retrieval"],
        [[l, cell(p8[l]["retrieval"]), cell(p8[l]["end_to_end"]), (p8[l]["retrieval"]["n_gt_10s"] if not isinstance(p8[l]["retrieval"], str) else "n/a")] for l in LABELS])
    p9 = R["part9"]
    L += ["## 9. NF5 (questions with an intersection)"] + table(
        ["", "context", "citation"], [[l, p9[l].get("questions_with_context_in_exclusion_set", "n/a"), p9[l].get("questions_with_citation_in_exclusion_set", "n/a")] for l in LABELS])
    p10 = R["part10"]
    L += [f"## 10. C-Acc vs C-Acc+Vote label differences: {p10['n_different_label']} questions; identical ordered context but different label: "
          f"{p10['identical_context_ordered_but_different_label']} (as set: {p10['identical_context_as_set_but_different_label']})", ""]
    L += table(["question", "C-Acc", "C-Acc+Vote", "ctx identical (ordered)"], [[r["question_id"], r["C-Acc"], r["C-Acc+Vote"], r["context_identical_ordered"]] for r in p10["questions"]])
    p11 = R["part11"]
    L += ["## 11. Cases", f"- success: n = {p11['success']['n']}; first 3: {[c['question_id'] for c in p11['success']['first3']]}",
          f"- failure: n = {p11['failure']['n']} (B ABSTAIN counted as ok: {p11['failure']['n_if_B_abstain_counted_as_not_hallucinated']}); first 3: {[c['question_id'] for c in p11['failure']['first3']]}",
          "- details in the JSON (path, hop, w_path, sim, final_score, cited; judge labels; main wrong claim).", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-json", default=str(ROOT / "results" / "eval_export_main_cells.json"))
    ap.add_argument("--out-md", default=str(ROOT / "results" / "eval_export_main_cells.md"))
    a = ap.parse_args()
    D = load_all()
    p1, p2 = part1_2(D)
    R = {"runs": {l: D[l]["run_file"] for l in LABELS}, "part1": p1, "part2": p2, "part3": part3(D), "part4": part4(D),
         "part5": part5(D), "part6": part6(D), "part7": part7(D), "part8": part8(D), "part9": part9(D), "part10": part10(D),
         "part11": part11(D)}
    Path(a.out_json).write_text(json.dumps(R, indent=1, default=str))
    text = md(R)
    Path(a.out_md).write_text(text)
    print(text)


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    main()
