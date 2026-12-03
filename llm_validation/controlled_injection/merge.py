"""Coordinator: commit subagent results to the append-only ledger STRICTLY in rank order, build dataset files, write
the checkpoint and batch progress report. Subagents never touch the ledger. Zero API calls.
  python -m llm_validation.controlled_injection.merge          # commit as many consecutive ranks as have results
"""
from __future__ import annotations
import hashlib, json, sys
from collections import Counter
from pathlib import Path
from llm_validation.controlled_injection import dataset_builder as db, dataset_integrity as di, packet, duplicates as dup
from llm_validation.controlled_injection.candidate_selector import REPO

WORK = REPO / "llm_validation" / "work"
DS = db.DS
import os
TARGET = int(os.environ.get('LLMVAL_TARGET', 30))
SUF = '' if os.environ.get('LLMVAL_DATASET', 'controlled_injection') == 'controlled_injection' else '_ext'
LAB = di.LABELS
CATS = {"nonexistent_api", "incorrect_function_behavior", "incorrect_parameter", "incorrect_return_value", "incorrect_execution_output", "incorrect_version_compatibility", "incorrect_technical_explanation"}
NEED = ("claims", "expected", "observed", "method", "version", "temporal_scope", "severity_explanation", "result", "limitations", "sources")


def packet_titles(ids):
    import duckdb
    from llm_validation.controlled_injection.candidate_selector import env
    e = env(); ids = sorted(ids)
    return [t for (t,) in duckdb.connect().execute(f"select Title from read_parquet('{e['QUESTIONS_PARQUET']}') where Id in ({','.join(map(str, ids))})").fetchall()]


def agent_file(rank):
    for d in sorted(WORK.glob("agent_*"), key=lambda x: int(x.name.split("_")[1]), reverse=True):   # later revisions override earlier ones
        p = d / f"rank_{rank:05d}.json"
        if p.exists(): return p
    return None


def validate(rec, rank, qid):
    E = []
    if rec.get("rank") != rank or str(rec.get("question_id")) != str(qid): E.append("rank/question_id mismatch")
    if rec.get("decision") == "rejected":
        if rec.get("reason") not in db.REASONS: E.append(f"bad reason {rec.get('reason')}")
        if not rec.get("note"): E.append("rejection needs a note")
        return E
    if rec.get("decision") != "accepted": return ["decision must be accepted|rejected"]
    rv = rec.get("reference_verification") or {}
    E += [f"reference_verification missing {k}" for k in NEED if not rv.get(k)]
    vs = {v.get("variant"): v for v in rec.get("variants", [])}
    if sorted(vs) != ["V1", "V2", "V3", "V4"] or len(rec["variants"]) != 4: return E + ["need exactly V1..V4"]
    for k, v in vs.items():
        E += [f"{k} missing {m}" for m in NEED + ("candidate",) if not v.get(m)]
        if v.get("result") != "verified": E.append(f"{k} result must be 'verified'")
        if len(v.get("candidate", "")) > 6000: E.append(f"{k} candidate longer than the judge's 6000-char cut")
        if k == "V2" and v.get("v2_subtype") not in di.V2_SUB: E.append("V2 subtype")
        if k in ("V3", "V4") and v.get("error_category") not in CATS: E.append(f"{k} error_category must be one of {sorted(CATS)}")
        if k in ("V1", "V2") and v.get("error_category"): E.append(f"{k} must not have an error category")
    if not E:
        L = [len(vs[k]["candidate"]) for k in vs]
        if max(L) > 2.0 * min(L): E.append(f"variant lengths differ by more than 2x: {L}")
        if len({vs[k]["candidate"].strip() for k in vs}) != 4: E.append("duplicate variant texts")
    return E


def append(name, rows):
    with open(DS / name, "a", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")


def commit():
    order = packet.order(); led = db._ledger(); k = len(led)
    adj = dup.load(); excl = {int(json.loads(l)["question_id"]) for l in open(DS / "excluded_questions.jsonl")}
    accepted_ids = {int(r["question_id"]) for r in led if r["status"] == "accepted"}
    titles = [t for t in packet_titles(excl | accepted_ids)]
    acc = sum(r["status"] == "accepted" for r in led); n_new = 0; problems = []
    lim = WORK / "COMMIT_LIMIT.txt"            # coordinator gate: never commit ranks >= this value
    limit = int(lim.read_text().strip()) if lim.exists() else 0
    while k < min(len(order), limit) and acc < TARGET:
        p = agent_file(k)
        if p is None: break
        rec = json.loads(p.read_text()); qid = order[k]
        errs = validate(rec, k, qid)
        why = None if errs else dup.is_duplicate(qid, packet.fetch([qid])[qid]["title"], adj, excl | accepted_ids, titles)
        if why:
            rec = {"rank": k, "question_id": str(qid), "decision": "rejected", "reason": "duplicate", "note": "coordinator duplicate screen: " + why}
        if errs: problems.append((k, p.name, errs)); break              # never skip: it must be fixed or re-decided
        if rec["decision"] == "rejected":
            db.decide(qid, "rejected", reason=rec["reason"], note=rec["note"])
        else:
            src = packet.source_lookup(qid)
            db.decide(qid, "accepted", method=rec["reference_verification"]["method"], note=rec.get("topic", "")); accepted_ids.add(int(qid)); titles.append(packet.fetch([qid])[qid]["title"])
            q = str(qid); append("base_questions.jsonl", [{"question_id": q, "rank": k, "language": rec.get("language"), "topic": rec.get("topic"), "tags": src["tags"]}])
            ev = [{"question_id": q, "sample_id": f"{q}:reference", **{x: rec["reference_verification"].get(x, "n/a") for x in di.EVID if x not in ("question_id", "sample_id", "label")}, "label": "reference_correct"}]
            inp, gt = [], []
            for v in rec["variants"]:
                sid = f"{q}-" + hashlib.sha1((q + v["variant"] + v["candidate"]).encode()).hexdigest()[:8]
                inp.append({"sample_id": sid, "question_id": q, "title": src["title"], "body": src["body"], "tags": src["tags"], "reference": src["reference"], "candidate": v["candidate"]})
                gt.append({"sample_id": sid, "question_id": q, "variant": v["variant"], "label": LAB[v["variant"]], "v2_subtype": v.get("v2_subtype"), "error_category": v.get("error_category")})
                ev.append({"question_id": q, "sample_id": sid, **{x: v.get(x) for x in di.EVID if x not in ("question_id", "sample_id", "label")}, "label": LAB[v["variant"]], "sources": v["sources"], "script_path": v.get("script_path")})
            append("judge_inputs.jsonl", inp); append("ground_truth.jsonl", gt); append("verification_evidence.jsonl", ev); acc += 1
        k += 1; n_new += 1
    report(problems, n_new)
    return n_new, problems


def report(problems, n_new):
    led = db._ledger(); acc = [r for r in led if r["status"] == "accepted"]; rej = [r for r in led if r["status"] == "rejected"]
    base = [json.loads(l) for l in open(DS / "base_questions.jsonl")] if (DS / "base_questions.jsonl").exists() else []
    errs = di.check(DS, final=False) if base else []
    cp = {"next_uncommitted_rank": len(led), "inspected": len(led), "accepted": len(acc), "rejected": len(rej), "acceptance_rate": (len(acc) / len(led)) if led else None,
          "rejection_reasons": dict(Counter(r["reason"] for r in rej)), "accepted_question_ids": [r["question_id"] for r in acc], "target": TARGET,
          "language_distribution": dict(Counter(b.get("language") for b in base)), "integrity_errors_batch": errs, "pending_problems": [list(map(str, p)) for p in problems]}
    (REPO / "llm_validation" / f"checkpoint{SUF}.json").write_text(json.dumps(cp, indent=2))
    (REPO / "llm_validation" / "reports" / f"dataset_progress{SUF}.md").write_text(
        f"# Dataset construction progress\n\n- Next uncommitted rank: **{len(led)}**\n- Inspected {len(led)}; accepted {len(acc)}/{TARGET}; rejected {len(rej)}; acceptance rate {cp['acceptance_rate']}\n- Rejection reasons: {cp['rejection_reasons']}\n- Observed language distribution (descriptive): {cp['language_distribution']}\n- Batch integrity errors: {errs or 'none'}\n- Pending problems: {cp['pending_problems'] or 'none'}\n")
    print(json.dumps({k: cp[k] for k in ("next_uncommitted_rank", "accepted", "rejected", "acceptance_rate", "pending_problems")}, indent=1))


if __name__ == "__main__":
    commit()
