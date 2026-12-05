"""Retrieval profile of stored runs (final context = top-5 items per question) for B, C-Acc and C-Acc+Vote.

Read-only: reads the run JSONL files and runs read-only Neo4j lookups (Answer.score / isAccepted, thread answers,
2-hop candidate rows). Nothing is generated or judged, no run or registry file is changed.

    python results/retrieval_profile.py RUN [RUN ...] [--names N1 N2 ...] [--out-md PATH] [--out-json PATH]

RUN = path to a run .jsonl, a registry run_id, a config_hash (e.g. 7048606315), or a dashboard alias
(ALIASES below). A condition-B run is the baseline; each run of condition C is profiled and compared with B.
When two C runs are given, the first is "A-side" and the second "B-side" of the C-vs-C comparison
(C-Acc then C-Acc+Vote: pass them in that order). Re-run unchanged for any further run.

    python results/retrieval_profile.py 4313f6c578 7048606315 b71a886f71 --names B C-Acc C-Acc+Vote

Needs the neo4j + pandas environment (~/.pyenv/versions/3.10.9) and the NEO4J_* values of .env.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# dashboard run ids -> config hash of the run file (docs/c_acc_vote_setup.md, docs/analysis_noaccepted.md)
ALIASES = {"C-92b3dad87c": "7048606315"}
RUN_DIRS = ["llm/a_pure_llm/results", "llm/b_rag/results", "llm/c_graphrag/results", "llm/d_hybrid/results"]
VOTE_P99_A = 46.0


# ------------------------------------------------------------------ run loading
def resolve_run(token: str) -> Path:
    p = Path(token)
    if p.is_file():
        return p
    key = ALIASES.get(token, token)
    reg = json.loads((ROOT / "results/run_registry.json").read_text())["runs"]
    for r in reg:
        if r.get("kind") == "generation" and key in (r.get("run_id"), r.get("config_hash")):
            return ROOT / r["files"]["output"]
    for d in RUN_DIRS:  # unregistered runs: file name ends with _<config_hash>.jsonl
        hits = [h for h in (ROOT / d).rglob(f"*_{key}.jsonl")]
        if hits:
            return hits[0]
    raise SystemExit(f"cannot resolve run {token!r}")


def load_run(path: Path) -> dict:
    recs = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    cond = recs[0].get("condition")
    return {"path": path, "condition": cond, "records": {int(r["question_id"]): r for r in recs},
            "config": recs[0].get("config", {}), "config_hash": recs[0].get("config_hash")}


def items(rec: dict) -> list[dict]:
    return rec.get("retrieved_context") or []


def pool_ids(rec: dict) -> set[int]:
    """Final context plus every other candidate the fusion held (record-level not_selected, capped at 100 ids)."""
    ns = rec.get("not_selected") or {}
    return {int(i["answer_id"]) for i in items(rec)} | {int(a) for a in ns.get("answer_ids", [])}


# ------------------------------------------------------------------ Neo4j
def neo4j_driver():
    from neo4j import GraphDatabase
    env = {}
    for line in (ROOT / ".env").read_text().splitlines():
        m = re.match(r"\s*(NEO4J_\w+)\s*=\s*(.*)", line)
        if m:
            env[m.group(1)] = m.group(2).strip().strip("\"'")
    drv = GraphDatabase.driver(env.get("NEO4J_URI", "bolt://localhost:7687"),
                               auth=(env.get("NEO4J_USER", "neo4j"), env["NEO4J_PASSWORD"]))
    return drv, env.get("NEO4J_DATABASE", "graphrag")


def answer_meta(drv, db, ids: set[int]) -> dict[int, dict]:
    out, ids = {}, sorted(ids)
    with drv.session(database=db) as s:
        for i in range(0, len(ids), 5000):
            for r in s.run("MATCH (a:Answer) WHERE a.id IN $ids RETURN a.id AS id, a.isAccepted AS acc, a.score AS score",
                           ids=ids[i:i + 5000]):
                out[int(r["id"])] = {"acc": bool(r["acc"]), "score": r["score"]}
    return out


def thread_exclusion(drv, db, qids) -> dict[int, set[int]]:
    """Leakage mode 'thread': the question's own answers (+ its accepted answer). The question id itself is excluded too."""
    out = {}
    with drv.session(database=db) as s:
        for r in s.run("UNWIND $q AS qid OPTIONAL MATCH (:Question {id: qid})-[:HAS_ANSWER|HAS_ACCEPTED_ANSWER]->(a:Answer) "
                       "RETURN qid, collect(a.id) AS aids", q=list(qids)):
            out[int(r["qid"])] = {int(a) for a in r["aids"]}
    return out


def norm_log(score) -> float:
    if score is None or score <= 0:
        return 0.0
    return min(1.0, math.log1p(score) / math.log1p(VOTE_P99_A))


# ------------------------------------------------------------------ helpers
def mean(x):
    x = list(x)
    return sum(x) / len(x) if x else float("nan")


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a | b) else 1.0


def stage_key(it: dict) -> str:
    s = it.get("source_stage")
    return f"{s} hop{it['hop']}" if s == "graph_traversal" else str(s)


# ------------------------------------------------------------------ per-run profile
def profile(run: dict, meta: dict, excl: dict) -> dict:
    recs, P = run["records"], {}
    all_items = [(q, it) for q, r in recs.items() for it in items(r)]
    n_items = len(all_items)
    P["n_questions"] = len(recs)
    P["a_total_items"] = n_items
    P["a_questions_lt5"] = sum(len(items(r)) < 5 for r in recs.values())
    P["a_questions_empty"] = sum(len(items(r)) == 0 for r in recs.values())
    acc = [bool(it.get("is_accepted")) for _, it in all_items]
    P["b_pct_accepted"] = pct(sum(acc), n_items)
    P["b_pct_non_accepted"] = pct(n_items - sum(acc), n_items)
    stages = {}
    for _, it in all_items:
        stages[stage_key(it)] = stages.get(stage_key(it), 0) + 1
    P["c_pct_by_stage"] = {k: pct(v, n_items) for k, v in sorted(stages.items())}
    P["c_n_by_stage"] = dict(sorted(stages.items()))
    na = [meta[int(it["answer_id"])]["score"] for _, it in all_items if not it.get("is_accepted")]
    na = [s for s in na if s is not None]
    P["d_n_non_accepted"] = len(na)
    P["d_nonacc_score_mean"] = mean(na)
    P["d_nonacc_score_median"] = st.median(na) if na else float("nan")
    P["d_nonacc_pct_score_le0"] = pct(sum(s <= 0 for s in na), len(na))
    a_sc = [meta[int(it["answer_id"])]["score"] for _, it in all_items if it.get("is_accepted")]
    P["d_acc_score_mean"] = mean([s for s in a_sc if s is not None])
    # e. similarity: B stores `score` (cosine of the answer chunk); C stores `sim` (cosine of "Q: ..\nA: .." text) + sim_norm
    if run["condition"] == "B":
        P["e_mean_raw_cosine"] = mean(float(it["score"]) for _, it in all_items if it.get("score") is not None)
        P["e_mean_sim_norm"] = None  # not recorded for B (no pool-wide min-max)
        P["e_mean_w_path"] = None
        P["e_pct_refilled"] = None
    else:
        P["e_mean_raw_cosine"] = mean(float(it["sim"]) for _, it in all_items if it.get("sim") is not None)
        P["e_mean_sim_norm"] = mean(float(it["sim_norm"]) for _, it in all_items if it.get("sim_norm") is not None)
        P["e_mean_w_path"] = mean(float(it["trust"]) for _, it in all_items if it.get("trust") is not None)
        nref = sum(int(r.get("v5_n_refilled") or 0) for r in recs.values())
        P["e_pct_refilled"] = pct(nref, n_items)  # v5_n_refilled is 0 whenever the net-score filter is off
        P["e_mean_candidate_pool_size"] = mean(r["candidate_pool_size"] for r in recs.values() if r.get("candidate_pool_size") is not None)
        if run["config"].get("vote_trust"):
            P["e_mean_trust_A_derived"] = mean(norm_log(meta[int(it["answer_id"])]["score"]) for _, it in all_items)
    # g. accepted answer reachable in the pool (C only: B has no pool beyond its final 5)
    if run["condition"] != "B":
        reach, acc_items_reach, items_reach = 0, 0, 0
        for q, r in recs.items():
            pool = pool_ids(r) - excl[q]
            has = any(meta.get(a, {}).get("acc") for a in pool)
            reach += has
            if has:
                items_reach += len(items(r))
                acc_items_reach += sum(bool(it.get("is_accepted")) for it in items(r))
        P["g_pool_complete"] = all((r.get("not_selected") or {}).get("n_answer_ids", 0) <= 100 for r in recs.values())
        P["g_questions_no_accepted_in_pool"] = len(recs) - reach
        P["g_pct_accepted_items_where_available"] = pct(acc_items_reach, items_reach)
        P["g_questions_available"] = reach
    # h. leakage: final context and cited ids against the thread exclusion (+ the question itself)
    leak_ctx = sum(1 for q, r in recs.items() for it in items(r)
                   if int(it["answer_id"]) in excl[q] or int(it["question_id"]) == q or int(it.get("via_question_id") or -1) == q)
    cited = lambda r: [int(x) for x in (r.get("cited_source_ids") or [])]
    leak_cit = sum(1 for q, r in recs.items() for c in cited(r) if c in excl[q])
    P["h_leak_context_items"] = leak_ctx
    P["h_leak_cited_ids"] = leak_cit
    return P


def sets_of(rec):
    return {int(i["answer_id"]) for i in items(rec)}


def compare(r1: dict, r2: dict, meta: dict, name1: str, name2: str, pools: bool) -> dict:
    qs = sorted(set(r1["records"]) & set(r2["records"]))
    C = {"pair": f"{name1} vs {name2}", "n_common": len(qs)}
    ident = ident_ord = 0
    jac, ndiff, only1, only2 = [], [], [], []
    for q in qs:
        a, b = r1["records"][q], r2["records"][q]
        sa, sb = sets_of(a), sets_of(b)
        ident += sa == sb
        ident_ord += [int(i["answer_id"]) for i in items(a)] == [int(i["answer_id"]) for i in items(b)]
        jac.append(jaccard(sa, sb))
        ndiff.append(len(sa - sb))
        only1 += sorted(sa - sb)
        only2 += sorted(sb - sa)
    C["f_identical_context_sets"] = ident
    C["f_identical_ordered"] = ident_ord
    C["f_mean_jaccard"] = mean(jac)
    C["f_mean_n_differing_items"] = mean(ndiff)
    for tag, ids in ((name1, only1), (name2, only2)):
        sc = [meta[a]["score"] for a in ids if meta[a]["score"] is not None]
        accn = sum(meta[a]["acc"] for a in ids)
        C[f"only_in_{tag}"] = {"n_items": len(ids), "n_accepted": accn, "n_non_accepted": len(ids) - accn,
                               "pct_accepted": pct(accn, len(ids)), "mean_upvote_score": mean(sc),
                               "median_upvote_score": st.median(sc) if sc else float("nan")}
    if pools:  # both C runs: is the candidate pool itself the same?
        same = sum(pool_ids(r1["records"][q]) == pool_ids(r2["records"][q]) for q in qs)
        samesz = sum(r1["records"][q].get("candidate_pool_size") == r2["records"][q].get("candidate_pool_size") for q in qs)
        C["pool_identical_sets"] = same
        C["pool_identical_size"] = samesz
    return C


# ------------------------------------------------------------------ output
ROWS = [
    ("a. total context items", "a_total_items", "{:d}"),
    ("a. questions with < 5 items", "a_questions_lt5", "{:d}"),
    ("a. questions with empty context", "a_questions_empty", "{:d}"),
    ("b. % accepted items", "b_pct_accepted", "{:.1f}"),
    ("b. % non-accepted items", "b_pct_non_accepted", "{:.1f}"),
    ("d. non-accepted items (n)", "d_n_non_accepted", "{:d}"),
    ("d. non-accepted: mean upvote score", "d_nonacc_score_mean", "{:.2f}"),
    ("d. non-accepted: median upvote score", "d_nonacc_score_median", "{:.1f}"),
    ("d. non-accepted: % score <= 0", "d_nonacc_pct_score_le0", "{:.1f}"),
    ("d. accepted: mean upvote score", "d_acc_score_mean", "{:.2f}"),
    ("e. mean raw cosine (B: answer chunk; C: Q+A text)", "e_mean_raw_cosine", "{:.4f}"),
    ("e. mean sim_norm", "e_mean_sim_norm", "{:.4f}"),
    ("e. mean w_path", "e_mean_w_path", "{:.4f}"),
    ("e. % refilled items", "e_pct_refilled", "{:.1f}"),
    ("e. mean candidate_pool_size", "e_mean_candidate_pool_size", "{:.2f}"),
    ("e. mean trust_A of items (derived from score)", "e_mean_trust_A_derived", "{:.4f}"),
    ("g. questions with no accepted answer in pool", "g_questions_no_accepted_in_pool", "{:d}"),
    ("g. % accepted items where one was available", "g_pct_accepted_items_where_available", "{:.1f}"),
    ("h. context items in exclusion set", "h_leak_context_items", "{:d}"),
    ("h. cited ids in exclusion set", "h_leak_cited_ids", "{:d}"),
]


def fmt(v, f):
    if v is None:
        return "not recorded"
    if isinstance(v, float) and math.isnan(v):
        return "n/a"
    return f.format(v)


def render(names, profs, comps) -> str:
    L = ["# Retrieval profile", "", "| item | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for label, key, f in ROWS:
        if all(key not in p for p in profs):
            continue
        L.append(f"| {label} | " + " | ".join(fmt(p.get(key), f) if key in p else "n/a" for p in profs) + " |")
    stages = sorted({s for p in profs for s in p["c_pct_by_stage"]})
    L += ["", "## c. % of items by source_stage (n in brackets)", "", "| stage | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for s in stages:
        L.append(f"| {s} | " + " | ".join(f"{p['c_pct_by_stage'][s]:.1f} ({p['c_n_by_stage'][s]})" if s in p["c_pct_by_stage"] else "0.0 (0)"
                                          for p in profs) + " |")
    for c in comps:
        L += ["", f"## f. {c['pair']} ({c['n_common']} common questions)", ""]
        for k, v in c.items():
            if k in ("pair", "n_common"):
                continue
            L.append(f"- {k}: " + (json.dumps({a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()}) if isinstance(v, dict)
                                    else (f"{v:.4f}" if isinstance(v, float) else str(v))))
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--names", nargs="+")
    ap.add_argument("--out-md")
    ap.add_argument("--out-json")
    a = ap.parse_args()
    paths = [resolve_run(t) for t in a.runs]
    runs = [load_run(p) for p in paths]
    names = a.names or [f"{r['condition']}-{r['config_hash']}" for r in runs]
    assert len(names) == len(runs)
    drv, db = neo4j_driver()
    qids = set().union(*[set(r["records"]) for r in runs])
    ids = set()
    for r in runs:
        for rec in r["records"].values():
            ids |= pool_ids(rec)
    meta = answer_meta(drv, db, ids)
    excl = thread_exclusion(drv, db, qids)
    profs = [profile(r, meta, excl) for r in runs]
    base = next((i for i, r in enumerate(runs) if r["condition"] == "B"), None)
    cs = [i for i, r in enumerate(runs) if r["condition"] == "C"]
    comps = []
    if base is not None:
        comps += [compare(runs[base], runs[i], meta, names[base], names[i], False) for i in cs]
    if len(cs) >= 2:
        comps.append(compare(runs[cs[0]], runs[cs[1]], meta, names[cs[0]], names[cs[1]], True))
    md = render(names, profs, comps)
    print(md)
    for n, r in zip(names, runs):
        print(f"<!-- {n}: {r['path'].relative_to(ROOT)} -->")
    if a.out_md:
        Path(a.out_md).write_text(md)
    if a.out_json:
        Path(a.out_json).write_text(json.dumps({"names": names, "profiles": profs, "comparisons": comps}, indent=1, default=str))


if __name__ == "__main__":
    main()
