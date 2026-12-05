#!/usr/bin/env python3
"""
build_ch5.py -- every number of Chapter V, from STORED data only (no API call, no generation, no judging).

    python3 results/ch5/build_ch5.py

Reads : results/run_registry.json, the 4 official generation JSONL + manifests, the 4 official panel-v2 judge JSONL,
        llm/sample_ids/test_ids_v1.json, results/frozen_parameters.json.
Writes: results/ch5/*.csv, results/ch5/summary.json, results/ch5/latex_rows.tex, results/ch5/cases_*.{json,md}.

Definitions are NOT re-implemented where the pipeline already has them: the panel label, the 3-category mapping,
severity, claim statistics, Fleiss kappa / Krippendorff alpha and the paired 2x2 come from
llm/evaluation/official_report.py, judge_panel_aggregate.py and judge_binary.py (so Chapter V == official_report).
Whatever cannot be computed from stored data is written as null with a "not_computable" reason, never estimated.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ch5"
for p in (ROOT / "llm" / "evaluation", ROOT, ROOT / "llm" / "c_graphrag"):
    sys.path.insert(0, str(p))

import official_report as O  # noqa: E402
from judge_binary import (CATEGORY_ABSTAIN as ABS, CATEGORY_HALLUCINATED as HAL,  # noqa: E402
                          CATEGORY_NOT_HALLUCINATED as NOH, category_of, is_unusable, severity_of)
from judge_panel_aggregate import aggregate_labels, panel_category  # noqa: E402
from llm.citations import CITATION_TOKEN_PATTERN  # noqa: E402

CONDS = ("A", "B", "C", "D")
CELL = {"A": "R1", "B": "R3", "C": "R5", "D": "R9"}
JUDGES = O.JUDGES
RES = ROOT / "llm" / "evaluation" / "results"
NA = {"not_computable": True}


def jl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def pct(x, d=1):
    return None if x is None else round(100 * x, d)


def ratio(a, b):
    return None if not b else a / b


def exact(t):
    """official_report rounds rates to 4 decimals before we format them (double rounding: 52/293 -> 17.7 vs 17.8);
    recompute from counts."""
    h, nh, a = t["hallucinated"], t["not_hallucinated"], t["abstain"]
    t["rate_excl_abstain"] = ratio(h, h + nh)
    t["rate_abstain_as_failed"] = ratio(h + a, h + nh + a)
    t["abstain_rate"] = ratio(a, h + nh + a)
    return t


def exact_sev(sv):
    sv["full_share"], sv["partial_share"] = ratio(sv["full"], sv["n_hallucinated"]), ratio(sv["partial"], sv["n_hallucinated"])
    return sv


def p95_nr(xs):  # nearest rank, identical to official_report._pcts
    xs = sorted(xs)
    return xs[max(0, int(round(0.95 * len(xs))) - 1)] if xs else None


def p95_lin(xs):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * 0.95
    f, c = math.floor(k), math.ceil(k)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


# ----------------------------------------------------------------------------------------------- load
reg = json.load(open(ROOT / "results" / "run_registry.json"))
official = [r for r in reg["runs"] if r["status"] == "official"]
gen_runs = {r["condition"]: r for r in official if r["kind"] == "generation"}
panel_runs = {r["run_id"].split("_")[2]: r for r in official if r["kind"] == "judge"}  # R1/R5/R3/R9
frozen = json.load(open(ROOT / "results" / "frozen_parameters.json"))
sample = json.load(open(ROOT / "llm" / "sample_ids" / "test_ids_v1.json"))

D = {}
for c in CONDS:
    g = gen_runs[c]
    ans = jl(ROOT / g["files"]["output"])
    man = json.load(open(ROOT / g["files"]["manifest"]))
    jf = RES / f"panel_official_{CELL[c]}_judge-v2.3.jsonl"
    judge = jl(jf)
    fail_f = RES / f"panel_official_{CELL[c]}_judge-v2.3_failures.jsonl"
    fails = jl(fail_f) if fail_f.exists() else []
    stored_panel = {int(r["question_id"]): r for r in jl(RES / f"panel_official_{CELL[c]}_judge-v2.3_panel.jsonl")}
    by_q, dup = defaultdict(dict), 0
    for r in judge:
        q = int(r["question_id"])
        if r["judge_id"] in by_q[q]:
            dup += 1
        by_q[q][r["judge_id"]] = r
    qids = [int(a["question_id"]) for a in ans]
    cats, plabels, sev = {}, {}, {}
    jcat = {j: {} for j in JUDGES}
    for q in qids:
        recs = by_q.get(q, {})
        for j in JUDGES:
            jcat[j][q] = category_of(recs[j]) if j in recs else None
        lab = {j: (recs[j]["label"] if j in recs and category_of(recs[j]) is not None else None) for j in JUDGES}
        pl = aggregate_labels(lab, O.PANEL_ID)
        plabels[q] = pl
        cats[q] = panel_category(pl["panel_label"])
    mism = sum(1 for q in qids if stored_panel[q]["panel_label"] != plabels[q]["panel_label"])
    D[c] = dict(gen=g, ans=ans, ans_by_q={int(a["question_id"]): a for a in ans}, man=man, judge=judge, fails=fails,
                by_q=by_q, dup=dup, qids=qids, cats=cats, plabels=plabels, jcat=jcat, mism=mism,
                stored_panel=stored_panel, judge_file=jf)

S = {"generated_by": "results/ch5/build_ch5.py", "n_expected": 384}

# ----------------------------------------------------------------------------------------------- PART 0
p0 = {}
frozen_hash = frozen["table_hash"]
sample_ids_sha = sample["ids_sha256"]
for c in CONDS:
    d, m = D[c], D[c]["man"]
    reqs = Counter(json.dumps(a.get("request_params"), sort_keys=True) for a in d["ans"])
    temps = Counter(str((a.get("request_params") or {}).get("temperature")) for a in d["ans"])
    maxtok = Counter(str((a.get("request_params") or {}).get("max_tokens")) for a in d["ans"])
    resp_models = Counter(a.get("response_model") for a in d["ans"])
    sid = m["provenance"]["sample_ids"]
    inv_hash = {i.get("frozen_params_hash") for i in m.get("invocations", [])}
    p0[c] = {
        "registry_run_id": d["gen"]["run_id"], "manifest_run_id": m["run_id"], "output": d["gen"]["files"]["output"],
        "label": m["run_label"], "status": m["status"],
        "started_utc": m["started_at_utc"], "finished_utc": m["finished_at_utc"],
        "registry_status": d["gen"]["status"],
        "n_attempted/succeeded/failed": m["item_counts"],
        "n_records": len(d["ans"]), "n_unique_qids": len(set(d["qids"])),
        "qids_equal_frozen_sample": sorted(d["qids"]) == sorted(sample["ids"]),
        "manifest_sample_file_ids_sha256": sid["file_ids_sha256"], "manifest_sample_checked_ids_sha256": sid["checked_ids_sha256"],
        "sample_hash_matches_frozen": sid["file_ids_sha256"] == sample_ids_sha == sid["checked_ids_sha256"],
        "frozen_sample_ids_sha256": sample_ids_sha,
        "config_hash": m["config_hash"], "frozen_params_hash_in_manifest_invocations": sorted(x for x in inv_hash if x),
        "frozen_params_hash_matches_table": inv_hash == {frozen_hash},
        "frozen_table_hash": frozen_hash,
        "alpha": m["config"].get("alpha"), "generator": m["config"]["model"],
        "response_model_counts": dict(resp_models),
        "request_temperature_values": dict(temps), "request_max_tokens_values": dict(maxtok),
        "request_params_variants": {k: v for k, v in reqs.items()},
        "git_commit": m["git"]["commit_sha"], "git_dirty": m["git"]["dirty"],
        "empty_llm_answer": sum(1 for a in d["ans"] if not (a.get("llm_answer") or "").strip()),
        "finish_reason": dict(Counter(a.get("finish_reason") for a in d["ans"])),
    }
S["part0_generation_runs"] = p0

# judge-panel completeness
pj = {}
for c in CONDS:
    d = D[c]
    miss = {j: [q for q in d["qids"] if d["jcat"][j][q] is None] for j in JUDGES}
    fl = [{"question_id": f["question_id"], "judge_id": f["judge_id"], "error": f.get("error"),
           "n_attempts": len(f.get("attempts") or []),
           "resolved_in_main_file": d["by_q"].get(int(f["question_id"]), {}).get(f["judge_id"]) is not None
           and category_of(d["by_q"][int(f["question_id"])][f["judge_id"]]) is not None} for f in d["fails"]]
    unres = [q for q in d["qids"] if d["plabels"][q]["panel_label"] == "UNRESOLVED"]
    incompl = [q for q in d["qids"] if d["plabels"][q]["panel_incomplete"]]
    pj[c] = {"cell": CELL[c], "judge_file": str(d["judge_file"].relative_to(ROOT)),
             "n_judge_records": len(d["judge"]), "duplicate_judge_records_overwritten": d["dup"],
             "records_per_judge": {j: sum(1 for q in d["qids"] if j in d["by_q"].get(q, {})) for j in JUDGES},
             "unusable_or_missing_per_judge": {j: miss[j] for j in JUDGES},
             "failure_file_rows": fl,
             "n_unresolved_panel": len(unres), "unresolved_qids": unres,
             "n_incomplete_panel(2_of_3_valid)": len(incompl), "incomplete_qids": incompl,
             "recomputed_panel_label_mismatches_vs_stored_panel_file": d["mism"],
             "panel_complete_3_of_3": sum(1 for q in d["qids"] if d["plabels"][q]["vote_breakdown"]["n_valid"] == 3),
             "registry_cost_usd": panel_runs[CELL[c]].get("cost_usd"),
             "registry_created_at": panel_runs[CELL[c]]["created_at"]}
S["part0_panel_judging"] = pj

sec_dir = ROOT / "results" / "official_secondary"
S["part0_single_judge_relevance"] = {
    "results/official_secondary exists": sec_dir.exists(),
    "ctxrel_official.jsonl exists": (sec_dir / "ctxrel_official.jsonl").exists(),
    "ansrel_official.jsonl exists": (sec_dir / "ansrel_official.jsonl").exists(),
    "registry_judge_runs_for_secondary_metrics": [r["run_id"] for r in official if r["kind"] == "judge" and "secondary" in r["run_id"]],
    "conclusion": "NOT RUN. Context relevance, context sufficiency and answer relevance have no stored outputs; "
                  "Parts 1d, 1g (relevance/sufficiency) and 3b (sufficiency) are therefore not computable.",
}

# leakage per-question check (ID level, from stored records)
leak = {}
for c in ("B", "C", "D"):
    viol = []
    for a in D[c]["ans"]:
        q, acc = int(a["question_id"]), a.get("accepted_answer_id")
        for it in a.get("retrieved_context") or []:
            ids = {it.get("question_id"), it.get("owner_question_id"), it.get("via_question_id"), it.get("anchor_id")}
            nodes = {n["node_id"] for n in (it.get("path") or [])}
            hit_q = q in ids or q in nodes
            hit_a = acc is not None and (it.get("answer_id") == acc or acc in nodes)
            if hit_q or hit_a:
                viol.append({"question_id": q, "item_rank": it.get("rank"), "hit_question": hit_q, "hit_accepted_answer": hit_a})
    leak[c] = {"n_questions": len(D[c]["ans"]), "n_violations": len(viol), "violations": viol[:20],
               "n_context_items_checked": sum(len(a.get("retrieved_context") or []) for a in D[c]["ans"]),
               "leakage_mode_in_manifest": D[c]["man"]["config"].get("leakage"),
               "manifest_exclusion_sets_sha_matches_builder": (D[c]["man"]["provenance"].get("leakage") or {}).get("exclusion_sets_sha256_matches_builder"),
               "scope": "ID-level: eval question id and its ACCEPTED answer id vs every context item's question_id/answer_id/"
                        "owner/via/anchor and every path node. The other (non-accepted) answers of the eval thread are "
                        "not stored in the record, so they are checked by the filter at retrieval time only (not re-verified here)."}
S["part0_leakage_check"] = leak

# ----------------------------------------------------------------------------------------------- PART 1
tab = defaultdict(dict)  # tab[name][cond] = row dict

for c in CONDS:
    d = D[c]
    ans, qids, cats = d["ans"], d["qids"], d["cats"]
    # a. cosine ------------------------------------------------------------------------------------------
    cos = [a["cosine_similarity"] for a in ans if a.get("cosine_similarity") is not None]
    cos_na = [a["cosine_similarity"] for q, a in d["ans_by_q"].items() if cats[q] != ABS and a.get("cosine_similarity") is not None]
    tab["cosine"][c] = {"n": len(cos), "mean": st.mean(cos), "median": st.median(cos), "sd_sample": st.stdev(cos),
                        "min": min(cos), "max": max(cos), "share_gt_0.5": sum(x > 0.5 for x in cos) / len(cos),
                        "n_missing_cosine": len(ans) - len(cos),
                        "mean_excl_panel_abstain": st.mean(cos_na), "median_excl_panel_abstain": st.median(cos_na),
                        "n_excl_panel_abstain": len(cos_na)}
    # b. hallucination (panel) -------------------------------------------------------------------------
    tn = exact(O.three_numbers([cats[q] for q in qids]))
    n_unjudge = tn["n_missing"]
    sevs = []
    for q in qids:
        pl = d["plabels"][q]["panel_label"]
        if pl in ("HALUSINASI_PENUH", "HALUSINASI_SEBAGIAN", "HALUSINASI_SEVERITY_UNSPECIFIED"):
            sevs.append({"HALUSINASI_PENUH": "PENUH", "HALUSINASI_SEBAGIAN": "SEBAGIAN"}.get(pl, "UNSPECIFIED"))
    sv = exact_sev(O.severity_split(sevs))
    jr = {j: [d["by_q"][q][j] for q in qids if j in d["by_q"].get(q, {})] for j in JUDGES}
    jcs = {j: O.claim_stats(jr[j]) for j in JUDGES}
    pooled = O.pool_claim_stats(jcs)
    tab["halluc"][c] = {**tn, "n_unjudgeable": n_unjudge, "panel_label_counts": dict(Counter(d["plabels"][q]["panel_label"] for q in qids)),
                        "severity": sv,
                        "unverifiable_share_pooled_claims": pooled["unverifiable_share"],
                        "unverifiable_claims": pooled["n_unverifiable"], "claims_total": pooled["n_claims"],
                        "unverifiable_share_per_judge": {j: jcs[j]["unverifiable_share"] for j in JUDGES},
                        "unverifiable_share_note": "UNVERIFIABLE claims / all claims, over attempted (non-ABSTAIN) answers; "
                                                  "pooled over the 3 judges' own claim lists (judges extract different claim sets)"}
    # c. per judge ------------------------------------------------------------------------------------
    pj_rates = {}
    for j in JUDGES:
        t = exact(O.three_numbers([d["jcat"][j][q] for q in qids]))
        jsev = exact_sev(O.severity_split([severity_of(d["by_q"][q][j]) for q in qids if j in d["by_q"].get(q, {}) and d["jcat"][j][q] == HAL]))
        pj_rates[j] = {**t, "severity": jsev}
    tab["judge_rates"][c] = pj_rates
    # agreement
    rows = [[d["jcat"][j][q] for j in JUDGES] for q in qids]
    srows = [[(d["by_q"][q][j]["label"] if d["jcat"][j][q] is not None else None) for j in JUDGES] for q in qids]
    comp = [(r, s) for r, s in zip(rows, srows) if None not in r]
    tab["agreement"][c] = {"n_complete": len(comp),
                           "same_3cat": ratio(sum(len(set(r)) == 1 for r, _ in comp), len(comp)),
                           "same_3cat_n": sum(len(set(r)) == 1 for r, _ in comp),
                           "same_4label": ratio(sum(len(set(s)) == 1 for _, s in comp), len(comp)),
                           "same_4label_n": sum(len(set(s)) == 1 for _, s in comp),
                           "fleiss_kappa_3cat": O.fleiss_kappa([r for r, _ in comp]),
                           "krippendorff_alpha_nominal": O.krippendorff_alpha_nominal(rows),
                           "pairwise_3cat_agreement": {f"{JUDGES[i]}~{JUDGES[k]}": ratio(sum(r[i] == r[k] for r, _ in comp), len(comp))
                                                       for i in range(3) for k in range(i + 1, 3)}}
    # e. grounding (B, C, D) --------------------------------------------------------------------------
    if c != "A":
        ctx_n = [len(a.get("retrieved_context") or []) for a in ans]
        n_empty = sum(1 for n in ctx_n if n == 0)
        fab = {"answers_with_any_citation_token": 0, "answers_with_fabricated_id": 0, "answers_invalid_only": 0,
               "answers_with_valid_citation": 0, "answers_no_citation": 0, "fabricated_ids_total": 0}
        for a in ans:
            cited, valid = a.get("cited_source_ids") or [], a.get("valid_cited_source_ids") or []
            bad = set(cited) - set(valid)
            fab["answers_with_any_citation_token"] += bool(a.get("has_citation"))
            fab["answers_with_fabricated_id"] += bool(bad)
            fab["fabricated_ids_total"] += len(bad)
            fab["answers_with_valid_citation"] += bool(a.get("has_valid_citation"))
            fab["answers_invalid_only"] += bool(a.get("has_citation") and not a.get("has_valid_citation"))
            fab["answers_no_citation"] += not a.get("has_citation")
        non_empty = [a for a, n in zip(ans, ctx_n) if n > 0]
        nf2_all = ratio(sum(bool(a["has_valid_citation"]) for a in ans), len(ans))
        nf2_ne = ratio(sum(bool(a["has_valid_citation"]) for a in non_empty), len(non_empty))
        # panel-ABSTAIN proxy: NF2 among answers that were not panel-ABSTAIN
        nf2_na = [a for q, a in d["ans_by_q"].items() if cats[q] != ABS]
        rec_hc = [r for q in qids for r in d["by_q"].get(q, {}).values() if r.get("has_context") is False]
        tab["grounding"][c] = {
            "judges": {j: {"faithfulness_micro": jcs[j]["faithfulness"]["micro"], "faithfulness_macro": jcs[j]["faithfulness"]["macro"],
                           "claims_rated_f": jcs[j]["faithfulness"]["n_claims_rated"], "answers_f": jcs[j]["faithfulness"]["n_answers"],
                           "citsup_micro": jcs[j]["citation_support"]["micro"], "citsup_macro": jcs[j]["citation_support"]["macro"],
                           "claims_rated_c": jcs[j]["citation_support"]["n_claims_cited"], "answers_c": jcs[j]["citation_support"]["n_answers"]}
                       for j in JUDGES},
            "pooled_micro_faithfulness": pooled["faithfulness"]["micro"], "pooled_micro_claims_f": pooled["faithfulness"]["n_claims_rated"],
            "pooled_micro_citation_support": pooled["citation_support"]["micro"], "pooled_micro_claims_c": pooled["citation_support"]["n_claims_cited"],
            "mean_of_judges_macro_faithfulness": st.mean(jcs[j]["faithfulness"]["macro"] for j in JUDGES),
            "mean_of_judges_macro_citation_support": st.mean(jcs[j]["citation_support"]["macro"] for j in JUDGES),
            "nf2_all_384": nf2_all, "nf2_all_n": sum(bool(a["has_valid_citation"]) for a in ans),
            "nf2_non_empty_context": nf2_ne, "nf2_non_empty_n": len(non_empty),
            "nf2_excl_panel_abstain": ratio(sum(bool(a["has_valid_citation"]) for a in nf2_na), len(nf2_na)),
            "nf2_excl_panel_abstain_n": len(nf2_na),
            "citation": fab, "n_context_empty": n_empty, "judge_records_with_has_context_false": len(rec_hc)}
    # g/h. context stats ------------------------------------------------------------------------------
    if c != "A":
        ctx_n = [len(a.get("retrieved_context") or []) for a in ans]
        stage = Counter(it.get("source_stage") for a in ans for it in a.get("retrieved_context") or [])
        hop = Counter(str(it.get("hop")) for a in ans for it in a.get("retrieved_context") or [])
        tab["context"][c] = {"n_empty": sum(n == 0 for n in ctx_n), "n_lt5": sum(n < 5 for n in ctx_n),
                             "n_eq5": sum(n == 5 for n in ctx_n), "mean_items": st.mean(ctx_n), "median_items": st.median(ctx_n),
                             "min_items": min(ctx_n), "max_items": max(ctx_n),
                             "items_total": sum(ctx_n), "by_source_stage": dict(stage), "by_hop": dict(hop),
                             "n_questions_with_hop2_item": sum(any(it.get("hop") == 2 for it in a.get("retrieved_context") or []) for a in ans),
                             "n_questions_with_semantic_item": sum(any(it.get("hop") == "semantic" for it in a.get("retrieved_context") or []) for a in ans)}
    # f. fabricated citations in A ----------------------------------------------------------------------
    if c == "A":
        tab["a_citation"]["A"] = {"answers_with_SO_pattern": sum(bool(CITATION_TOKEN_PATTERN.search(a.get("llm_answer") or "")) for a in ans),
                                  "answers_with_SO_digit_id": sum(bool(re.search(r"\[SO[-: ]?\s*\d+", a.get("llm_answer") or "", re.I)) for a in ans),
                                  "pattern": CITATION_TOKEN_PATTERN.pattern, "n": len(ans)}
    # i. latency ---------------------------------------------------------------------------------------
    def lat(field):
        xs = [a[field] for a in ans if a.get(field) is not None]
        return {"n": len(xs), "mean": st.mean(xs), "median": st.median(xs), "p95_nearest_rank": p95_nr(xs), "p95_linear": p95_lin(xs),
                "max": max(xs), "min": min(xs)}
    tab["latency"][c] = {"retrieval": lat("retrieval_latency_sec") if c != "A" else NA,
                         "total_latency_sec": lat("total_latency_sec"), "end_to_end_latency_sec": lat("end_to_end_latency_sec"),
                         "generation": lat("generation_latency_sec")}

S["tables"] = {k: v for k, v in tab.items()}

# overall agreement (pooled over all 4 runs)
allrows = [[D[c]["jcat"][j][q] for j in JUDGES] for c in CONDS for q in D[c]["qids"]]
allsrows = [[(D[c]["by_q"][q][j]["label"] if D[c]["jcat"][j][q] is not None else None) for j in JUDGES] for c in CONDS for q in D[c]["qids"]]
comp_all = [(r, s) for r, s in zip(allrows, allsrows) if None not in r]
S["agreement_overall"] = {"n_complete": len(comp_all), "n_total": len(allrows),
                          "same_3cat": ratio(sum(len(set(r)) == 1 for r, _ in comp_all), len(comp_all)),
                          "same_4label": ratio(sum(len(set(s)) == 1 for _, s in comp_all), len(comp_all)),
                          "fleiss_kappa_3cat": O.fleiss_kappa([r for r, _ in comp_all]),
                          "krippendorff_alpha_nominal": O.krippendorff_alpha_nominal(allrows)}

S["not_computable"] = {
    "answer_relevance_distribution_and_abstain_crosstab": "single-judge answer relevance was never run (no ansrel_official.jsonl)",
    "context_relevance_per_item": "single-judge context relevance was never run (no ctxrel_official.jsonl)",
    "context_sufficiency": "same: no stored output",
    "environment_machine": "manifests record python/package versions, git state and an index fingerprint; they do NOT record the "
                           "machine, RAM, index location or network. The only record of those is prose in IMPLEMENTATION_STATUS.md "
                           "(Apple M2, 8 GB, local Neo4j, question embeddings on external SSD T7 Shield, FAISS in RAM).",
}

# ----------------------------------------------------------------------------------------------- PART 2
def rate_on_pairs(cx, cy, abstain_failed):
    def lab(v):
        if v is None:
            return None
        if v == ABS:
            return True if abstain_failed else None
        return v == HAL
    h = [(lab(cx[q]), lab(cy[q])) for q in set(cx) & set(cy)]
    h = [(a, b) for a, b in h if a is not None and b is not None]
    n = len(h)
    return n, sum(a for a, _ in h), sum(b for _, b in h)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


paired = {}
for other in ("A", "B", "D"):
    for mode, af in (("primary_excl_abstain", False), ("complementary_abstain_as_failure", True)):
        pc = O.paired_counts(D["C"]["cats"], D[other]["cats"], abstain_as_failed=af)
        n, hc, hx = rate_on_pairs(D["C"]["cats"], D[other]["cats"], af)
        cells = pc["cells"]
        paired[f"C_vs_{other}|{mode}"] = {
            **cells, "n_pairs": pc["n_pairs"], "n_excluded": pc["n_excluded"],
            "rate_C_on_pairs": hc / n, "rate_other_on_pairs": hx / n,
            "diff_pp_C_minus_other": round(100 * (hc - hx) / n, 2),
            "mcnemar_exact_p_two_sided": mcnemar_exact(cells["only_c"], cells["only_other"]),
            "check_pairs_consistent": n == pc["n_pairs"]}
S["part2_paired"] = paired

# ----------------------------------------------------------------------------------------------- PART 3
def prov_line(it):
    p = it.get("path") or []
    s = " -[%s]-> ".join(["%s %s"] * 1)  # unused
    parts = []
    for i, n in enumerate(p):
        parts.append(f"{n['node_type'][0]}{n['node_id']}")
        if n.get("edge_type_to_next"):
            parts.append(f"-{n['edge_type_to_next']}->")
    return " ".join(parts)


def item_rows(a):
    out = []
    for it in a.get("retrieved_context") or []:
        out.append({"rank": it.get("rank"), "question_id": it.get("question_id"), "answer_id": it.get("answer_id"),
                    "path": prov_line(it), "hop": it.get("hop"), "source_stage": it.get("source_stage"),
                    "rel_type": it.get("rel_type"), "trust_weight": it.get("trust_weight"), "final_score": it.get("final_score"),
                    "sim": it.get("sim"), "trust": it.get("trust"), "anchor_id": it.get("anchor_id"),
                    "n_alt_paths": len(it.get("alt_paths") or [])})
    return out


Cans = D["C"]["ans_by_q"]
succ = []
for q in sorted(D["C"]["qids"]):
    cC = D["C"]["cats"][q]
    a_h, b_h = D["A"]["cats"].get(q) == HAL, D["B"]["cats"].get(q) == HAL
    two = any(it.get("hop") == 2 for it in Cans[q].get("retrieved_context") or [])
    if cC == NOH and (a_h or b_h) and two:
        succ.append(q)
S["part3a_success_rule"] = ("C panel category == NOT_HALLUCINATED AND (A == HALLUCINATED OR B == HALLUCINATED) AND C context has >=1 item with "
                            "hop == 2; candidates sorted by question_id ascending, first 3 taken (no other filter)")
S["part3a_n_eligible"] = len(succ)
S["part3a_eligible_qids_first_20"] = succ[:20]
cases = []
for q in succ[:3]:
    a = Cans[q]
    cases.append({"question_id": q, "title": a["title"], "tags": a["tags"],
                  "seed_nodes_anchor_question_ids": a.get("anchor_question_ids"),
                  "panel_labels": {c: D[c]["plabels"][q]["panel_label"] for c in CONDS},
                  "context_items": item_rows(a), "cited_source_ids": a.get("cited_source_ids"),
                  "valid_cited_source_ids": a.get("valid_cited_source_ids"),
                  "citation_validation": {"has_citation": a.get("has_citation"), "has_valid_citation": a.get("has_valid_citation"),
                                          "fabricated_ids": sorted(set(a.get("cited_source_ids") or []) - set(a.get("valid_cited_source_ids") or []))},
                  "answers": {c: D[c]["ans_by_q"][q]["llm_answer"] for c in CONDS},
                  "accepted_answer": Cans[q]["ground_truth_answer"]})
json.dump(cases, open(OUT / "cases_success.json", "w"), indent=1, ensure_ascii=False)

# failure cases
hall = sorted(q for q in D["C"]["qids"] if D["C"]["cats"][q] == HAL)
sel = hall if len(hall) <= 30 else sorted(random.Random(42).sample(hall, 30))
S["part3b_rule"] = (f"all C-hallucinated answers ({len(hall)}); {'<= 30 so all taken' if len(hall) <= 30 else 'more than 30: random.Random(42).sample(sorted ids, 30), then sorted'}")
fail_rows = []
for q in hall:
    a = Cans[q]
    its = a.get("retrieved_context") or []
    fail_rows.append({"question_id": q, "selected_for_qualitative": q in sel, "panel_label": D["C"]["plabels"][q]["panel_label"],
                      "context_sufficiency_label": "NOT_AVAILABLE (single-judge run not executed)",
                      "n_context_items": len(its), "n_hop1": sum(it.get("hop") == 1 for it in its), "n_hop2": sum(it.get("hop") == 2 for it in its),
                      "n_semantic": sum(it.get("hop") == "semantic" for it in its),
                      "anchors_found": a.get("anchors_found"), "anchors_skipped_unanswered": a.get("anchors_skipped_unanswered"),
                      "anchor_zero_out_edges": "NOT_STORED (needs Neo4j; proxy n_hop2==0 -> see part3c)",
                      "has_valid_citation": a.get("has_valid_citation"), "n_judges_hallucinated": D["C"]["plabels"][q]["vote_breakdown"]["n_hallucinated"],
                      "A_label": D["A"]["cats"][q], "B_label": D["B"]["cats"][q], "D_label": D["D"]["cats"][q],
                      "title": a["title"], "cause_manual": ""})
with open(OUT / "cases_failure_C.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(fail_rows[0]))
    w.writeheader(); w.writerows(fail_rows)

# 3c: 2x2 proxy
ctab = Counter()
for q in D["C"]["qids"]:
    its = Cans[q].get("retrieved_context") or []
    no2 = not any(it.get("hop") == 2 for it in its)
    short = len(its) < 5
    ctab[(("no_hop2" if no2 else "has_hop2"), ("lt5_items" if short else "full5"))] += 1
S["part3c"] = {"true_question": "zero-out-degree anchors vs empty/insufficient context",
               "computable_from_stored_data": False,
               "reason": "per-question out-degree is not stored in any record or manifest (23.10% is a corpus-wide statistic from the "
                         "densification log: 620,542 of 2,685,814 Questions); context sufficiency was never judged.",
               "PROXY_not_the_requested_quantity": {"rows": "C context has no hop-2 item vs >=1", "cols": "<5 context items vs 5",
                                                    "counts": {f"{k[0]}|{k[1]}": v for k, v in sorted(ctab.items())},
                                                    "caveat": "no hop-2 item can also mean the 2-hop candidates lost the ranking; and "
                                                              "the semantic-expansion path fills slots independently of out-edges."}}
S["part3_hallucinated_C_n"] = len(hall)

# ----------------------------------------------------------------------------------------------- write CSVs
def wcsv(name, rows):
    rows = list(rows)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader(); w.writerows(rows)


wcsv("run_completeness.csv", [{"condition": c, "registry_run_id": p0[c]["registry_run_id"], "started_utc": p0[c]["started_utc"],
                               "finished_utc": p0[c]["finished_utc"], "n": p0[c]["n_records"], "failed_generation": p0[c]["n_attempted/succeeded/failed"]["failed"],
                               "sample_hash_ok": p0[c]["sample_hash_matches_frozen"], "config_hash": p0[c]["config_hash"],
                               "frozen_params_hash_ok": p0[c]["frozen_params_hash_matches_table"],
                               "panel_complete_3of3": pj[c]["panel_complete_3_of_3"], "panel_incomplete": pj[c]["n_incomplete_panel(2_of_3_valid)"],
                               "panel_unresolved": pj[c]["n_unresolved_panel"]} for c in CONDS])
wcsv("cosine.csv", [{"condition": c, **{k: v for k, v in tab["cosine"][c].items()}} for c in CONDS])
wcsv("hallucination_panel.csv", [{"condition": c, "hallucinated": tab["halluc"][c]["hallucinated"], "not_hallucinated": tab["halluc"][c]["not_hallucinated"],
                                  "abstain": tab["halluc"][c]["abstain"], "unjudgeable": tab["halluc"][c]["n_unjudgeable"],
                                  "rate_excl_abstain": tab["halluc"][c]["rate_excl_abstain"],
                                  "rate_abstain_as_failed": tab["halluc"][c]["rate_abstain_as_failed"],
                                  "abstain_rate": tab["halluc"][c]["abstain_rate"], "severity_full": tab["halluc"][c]["severity"]["full"],
                                  "severity_partial": tab["halluc"][c]["severity"]["partial"], "severity_unspecified": tab["halluc"][c]["severity"]["unspecified"],
                                  "full_share": tab["halluc"][c]["severity"]["full_share"], "partial_share": tab["halluc"][c]["severity"]["partial_share"],
                                  "unverifiable_share": tab["halluc"][c]["unverifiable_share_pooled_claims"]} for c in CONDS])
wcsv("hallucination_per_judge.csv", [{"condition": c, "judge": j, "hallucinated": t["hallucinated"], "not_hallucinated": t["not_hallucinated"], "abstain": t["abstain"],
                                      "missing": t["n_missing"], "rate_excl_abstain": t["rate_excl_abstain"],
                                      "rate_abstain_as_failed": t["rate_abstain_as_failed"], "severity_full": t["severity"]["full"],
                                      "severity_partial": t["severity"]["partial"]}
                                     for c in CONDS for j, t in tab["judge_rates"][c].items()])
wcsv("judge_agreement.csv", [{"condition": c, **{k: v for k, v in tab["agreement"][c].items() if not isinstance(v, dict)}} for c in CONDS]
     + [{"condition": "ALL", **{k: v for k, v in S["agreement_overall"].items()}}])
wcsv("grounding.csv", [{"condition": c, **{k: v for k, v in tab["grounding"][c].items() if not isinstance(v, dict)}, **tab["grounding"][c]["citation"]}
                       for c in ("B", "C", "D")])
wcsv("grounding_per_judge.csv", [{"condition": c, "judge": j, **v} for c in ("B", "C", "D") for j, v in tab["grounding"][c]["judges"].items()])
wcsv("context_stats.csv", [{"condition": c, **{k: v for k, v in tab["context"][c].items() if not isinstance(v, dict)}} for c in ("B", "C", "D")])
wcsv("latency.csv", [{"condition": c, "metric": m, **v} for c in CONDS for m, v in tab["latency"][c].items() if "mean" in v])
wcsv("paired_hallucination.csv", [{"comparison_mode": k, **v} for k, v in paired.items()])

# ----------------------------------------------------------------------------------------------- LaTeX rows (decimal comma)
def n(x, d=1):
    if x is None:
        return "--"
    return f"{x:.{d}f}".replace(".", ",")


def P(x, d=1):
    return "--" if x is None else n(100 * x, d) + "\\%"


L = []
def block(title, header, rows):
    L.append(f"% ===== {title} =====")
    L.append(f"% kolom: {header}")
    for r in rows:
        L.append(" & ".join(str(x) for x in r) + r" \\ \hline")
    L.append("")

short = {"A": "A", "B": "B", "C": "C", "D": "D"}
block("tab:kelengkapan-run", "Kondisi & Tanggal (UTC) & n & Gagal generasi & Panel 3/3 & Panel 2/3 & Tak terselesaikan",
      [(c, p0[c]["started_utc"][:10], p0[c]["n_records"], p0[c]["n_attempted/succeeded/failed"]["failed"], pj[c]["panel_complete_3_of_3"],
        pj[c]["n_incomplete_panel(2_of_3_valid)"], pj[c]["n_unresolved_panel"]) for c in CONDS])
block("tab:keandalan-judge", "Kondisi & Fleiss kappa (3 kategori) & Krippendorff alpha & Ketiga judge sepakat (3 kategori) & Ketiga judge label sama (4 label)",
      [(c, n(tab["agreement"][c]["fleiss_kappa_3cat"], 3), n(tab["agreement"][c]["krippendorff_alpha_nominal"], 3),
        f'{tab["agreement"][c]["same_3cat_n"]}/{tab["agreement"][c]["n_complete"]} ({P(tab["agreement"][c]["same_3cat"])})',
        f'{tab["agreement"][c]["same_4label_n"]}/{tab["agreement"][c]["n_complete"]} ({P(tab["agreement"][c]["same_4label"])})') for c in CONDS]
      + [("Semua", n(S["agreement_overall"]["fleiss_kappa_3cat"], 3), n(S["agreement_overall"]["krippendorff_alpha_nominal"], 3),
          P(S["agreement_overall"]["same_3cat"]), P(S["agreement_overall"]["same_4label"]))])
block("tab:keandalan-judge (per judge, ABSTAIN dikeluarkan | ABSTAIN sebagai gagal)", "Kondisi & Judge & Halusinasi/NF & Rate utama & Rate komplementer",
      [(c, j, f'{t["hallucinated"]}/{t["hallucinated"] + t["not_hallucinated"]}', P(t["rate_excl_abstain"]), P(t["rate_abstain_as_failed"]))
       for c in CONDS for j, t in tab["judge_rates"][c].items()])
block("tab:hasil-cosine", "Kondisi & Rerata & Median & SD & (A) share > 0,5",
      [(c, n(tab["cosine"][c]["mean"], 3), n(tab["cosine"][c]["median"], 3), n(tab["cosine"][c]["sd_sample"], 3),
        P(tab["cosine"][c]["share_gt_0.5"]) if c == "A" else "--") for c in CONDS])
block("tab:hasil-halusinasi", "Kondisi & Halusinasi & Tidak & ABSTAIN & Tak ternilai & Rate utama (ABSTAIN keluar) & Rate komplementer (n=384)",
      [(c, h["hallucinated"], h["not_hallucinated"], h["abstain"], h["n_unjudgeable"], P(h["rate_excl_abstain"]), P(h["rate_abstain_as_failed"]))
       for c in CONDS for h in [tab["halluc"][c]]])
block("tab:hasil-halusinasi-keparahan", "Kondisi & Penuh & Sebagian & Tak terspesifikasi & Porsi penuh & Porsi sebagian & Klaim tak terverifikasi",
      [(c, h["severity"]["full"], h["severity"]["partial"], h["severity"]["unspecified"], P(h["severity"]["full_share"]),
        P(h["severity"]["partial_share"]), P(h["unverifiable_share_pooled_claims"])) for c in CONDS for h in [tab["halluc"][c]]])
block("tab:hasil-answer-relevance", "TIDAK TERSEDIA -- judge tunggal answer relevance belum dijalankan",
      [(c, "--", "--", "--") for c in CONDS])
g = tab["grounding"]
block("tab:hasil-grounding", "Kondisi & Faithfulness mikro & Faithfulness makro & Citation support mikro & Citation support makro & NF2 (n=384) & NF2 (konteks tidak kosong) & Jawaban dg sitasi fiktif & Konteks kosong",
      [(c, P(g[c]["pooled_micro_faithfulness"]), P(g[c]["mean_of_judges_macro_faithfulness"]), P(g[c]["pooled_micro_citation_support"]),
        P(g[c]["mean_of_judges_macro_citation_support"]), P(g[c]["nf2_all_384"]), P(g[c]["nf2_non_empty_context"]),
        g[c]["citation"]["answers_with_fabricated_id"], g[c]["n_context_empty"]) for c in ("B", "C", "D")])
block("tab:hasil-context-relevance", "TIDAK TERSEDIA -- judge tunggal context relevance belum dijalankan", [(c, "--", "--", "--", "--") for c in ("B", "C", "D")])
cx = tab["context"]
block("tab:hasil-kecukupan-konteks (hanya statistik konteks; label CUKUP/SEBAGIAN/TIDAK_CUKUP tidak tersedia)",
      "Kondisi & Konteks kosong & <5 item & Rerata item & Kecukupan (CUKUP/SEBAGIAN/TIDAK_CUKUP)",
      [(c, cx[c]["n_empty"], cx[c]["n_lt5"], n(cx[c]["mean_items"], 2), "--") for c in ("B", "C", "D")])
lt = tab["latency"]
block("tab:hasil-latensi", "Kondisi & Retrieval rerata & median & p95 & Total (end-to-end) rerata & median & p95",
      [(c, *( (n(lt[c]["retrieval"]["mean"], 2), n(lt[c]["retrieval"]["median"], 2), n(lt[c]["retrieval"]["p95_nearest_rank"], 2)) if c != "A" else ("--", "--", "--")),
        n(lt[c]["end_to_end_latency_sec"]["mean"], 2), n(lt[c]["end_to_end_latency_sec"]["median"], 2), n(lt[c]["end_to_end_latency_sec"]["p95_nearest_rank"], 2)) for c in CONDS])
rows = []
for other in ("A", "B", "D"):
    for mode, lab in (("primary_excl_abstain", "utama"), ("complementary_abstain_as_failure", "komplementer")):
        v = paired[f"C_vs_{other}|{mode}"]
        rows.append((f"C vs {other}", lab, v["n_pairs"], v["only_c"], v["only_other"], v["both"], v["neither"],
                     n(v["diff_pp_C_minus_other"], 1) + " pp", n(v["mcnemar_exact_p_two_sided"], 3)))
block("tab:berpasangan-halusinasi", "Pasangan & Versi & n pasangan & Hanya C & Hanya pembanding & Keduanya & Tidak keduanya & Selisih C-pembanding & p McNemar eksak", rows)
(OUT / "latex_rows.tex").write_text("\n".join(L), encoding="utf-8")

json.dump(S, open(OUT / "summary.json", "w", indent=None) if False else open(OUT / "summary.json", "w"), indent=1, ensure_ascii=False, default=str)
print("ok", OUT)
