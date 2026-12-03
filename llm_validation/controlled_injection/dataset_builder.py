"""Prepare stage: random sampling with eligibility screening. Zero API calls.
  prepare-pool : build the eligible pool, shuffle with seed 42, freeze the order (hash), write the ledger skeleton.
  decide       : append an accept/reject decision for the NEXT candidate in the frozen order (strictly sequential).
The order is never reshuffled; a decision for candidate k is refused until candidates 0..k-1 are decided, so candidates
cannot be cherry-picked or skipped. No judge output is read anywhere in this module."""
from __future__ import annotations
import hashlib, json, random, sys
from pathlib import Path
import duckdb
from llm_validation.controlled_injection.candidate_selector import env, norm_title, SPLITS, SEED, REPO

import os
DS = REPO / "llm_validation" / "datasets" / os.environ.get("LLMVAL_DATASET", "controlled_injection")
ORDER_KEEP = 3000          # leading part of the frozen order stored explicitly (full order is reproducible from the seed + hash)
REASONS = {"unverifiable", "reference_error", "version_unknown", "subjective", "ambiguous", "severity_not_constructible",
           "unsafe_execution", "resources_unavailable", "duplicate", "other_documented"}


def prepare_pool():
    e = env(); q, a = e["QUESTIONS_PARQUET"], e["ANSWERS_PARQUET"]
    links = str(Path(q).with_name("question_links.parquet"))
    ids = {s: [int(i) for i in json.load(open(REPO / f"llm/sample_ids/{s}_ids_v1.json"))["ids"]] for s in SPLITS}
    excl = set().union(*map(set, ids.values()))
    con = duckdb.connect()
    n_corpus = con.execute(f"select count(*) from read_parquet('{q}')").fetchone()[0]
    con.execute("create table ex(id bigint)"); con.executemany("insert into ex values (?)", [(i,) for i in sorted(excl)])
    pool = con.execute(f"""select Id, Title, Body from read_parquet('{q}') where AcceptedAnswerId is not null and AcceptedAnswerId!=0
        and AcceptedAnswerId in (select Id from read_parquet('{a}')) and Id not in (select id from ex)""").fetchall()
    n_accepted = con.execute(f"select count(*) from read_parquet('{q}') where AcceptedAnswerId is not null and AcceptedAnswerId!=0 and AcceptedAnswerId in (select Id from read_parquet('{a}'))").fetchone()[0]
    dup = set()
    for p, r in con.execute(f"select post_id, related_post_id from read_parquet('{links}') where link_type=3").fetchall():
        if p in excl: dup.add(r)
        if r in excl: dup.add(p)
    ex_titles = {norm_title(t) for (t,) in con.execute(f"select Title from read_parquet('{q}') where Id in (select id from ex)").fetchall()}
    seen, kept, n_title, n_exact, n_link = set(), [], 0, 0, 0
    for i, t, b in sorted(pool):
        if i in dup: n_link += 1; continue
        nt = norm_title(t)
        if nt in ex_titles: n_title += 1; continue
        h = hashlib.sha256((nt + "\n" + (b or "")).encode()).hexdigest()
        if h in seen: n_exact += 1; continue
        seen.add(h); kept.append(i)
    random.Random(SEED).shuffle(kept)                       # frozen, reproducible: sorted ids + seed 42
    order_hash = hashlib.sha256(",".join(map(str, kept)).encode()).hexdigest()
    DS.mkdir(parents=True, exist_ok=True)
    with open(DS / "candidate_order.jsonl", "w") as f:
        for k, i in enumerate(kept[:ORDER_KEEP]): f.write(json.dumps({"rank": k, "question_id": i}) + "\n")
    rep = {"sord_corpus_questions": n_corpus, "with_accepted_answer": n_accepted,
           "excluded_per_split": {s: len(set(v)) for s, v in ids.items()}, "total_unique_excluded": len(excl),
           "outside_excluded": len(pool), "dropped_duplicate_link_to_excluded": n_link, "dropped_title_match_excluded": n_title,
           "dropped_exact_duplicate_within_pool": n_exact, "eligible_pool": len(kept), "seed": SEED,
           "randomization": "ids sorted ascending, random.Random(42).shuffle", "order_sha256": order_hash, "order_stored_rank_range": [0, min(ORDER_KEEP, len(kept)) - 1],
           "near_duplicate_limits": ["Duplicate-type links (PostLinks) used; Linked-type NOT used", "exact/normalized-title match against excluded questions; exact (title+body) duplicates within pool",
                                     "embedding-based and Neo4j IS_RELATED_TO checks not applied yet (see PLAN section 18)"]}
    (DS / "sampling_report.json").write_text(json.dumps(rep, indent=2))
    (DS / "candidate_ledger.jsonl").write_text("")
    return rep


def _ledger():
    p = DS / "candidate_ledger.jsonl"
    return [json.loads(l) for l in open(p) if l.strip()] if p.exists() else []


def decide(question_id: int, status: str, reason: str | None = None, method: str | None = None, note: str = ""):
    order = [json.loads(l) for l in open(DS / "candidate_order.jsonl")]
    led = _ledger(); k = len(led)
    if order[k]["question_id"] != int(question_id):
        raise ValueError(f"next candidate in the frozen order is rank {k} = {order[k]['question_id']}, not {question_id}")
    if status not in ("accepted", "rejected"): raise ValueError(status)
    if status == "rejected" and reason not in REASONS: raise ValueError(f"reason must be one of {sorted(REASONS)}")
    if status == "accepted" and not method: raise ValueError("accepted needs a verification method")
    rec = {"rank": k, "question_id": int(question_id), "status": status, "reason": reason, "verification_method": method, "note": note}
    with open(DS / "candidate_ledger.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
    return rec


if __name__ == "__main__":
    print(json.dumps(prepare_pool(), indent=1))
