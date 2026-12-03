"""Dataset integrity checks (batch-level and final). Returns a list of error strings; empty = pass.
Files (dir): base_questions.jsonl, judge_inputs.jsonl, ground_truth.jsonl, verification_evidence.jsonl,
candidate_ledger.jsonl, excluded_questions.jsonl."""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path
from llm_validation.common import judge_adapter as ja

LABELS = {"V1": "non_hallucination", "V2": "non_hallucination", "V3": "partial_hallucination", "V4": "full_hallucination"}
V2_SUB = {"paraphrase", "alternative_explanation", "alternative_solution"}
EVID = ("question_id", "sample_id", "claims", "expected", "observed", "method", "version", "temporal_scope", "label", "severity_explanation", "result", "limitations")


def rj(p):
    p = Path(p)
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if p.exists() else []


def check(d: Path, final: bool, source_lookup=None, n_base=30, expected=(60, 30, 30)) -> list[str]:
    d = Path(d); E = []
    base, inp, gt, ev = (rj(d / f) for f in ("base_questions.jsonl", "judge_inputs.jsonl", "ground_truth.jsonl", "verification_evidence.jsonl"))
    led, exc = rj(d / "candidate_ledger.jsonl"), rj(d / "excluded_questions.jsonl")
    bq = [str(b["question_id"]) for b in base]
    if len(set(bq)) != len(bq): E.append("duplicate base question ids")
    excl = {str(r["question_id"]) for r in exc}
    if not exc: E.append("exclusion list missing/empty")
    if set(bq) & excl: E.append(f"overlap with excluded splits: {sorted(set(bq) & excl)[:5]}")
    accepted = [str(r["question_id"]) for r in led if r["status"] == "accepted"]
    if sorted(accepted) != sorted(bq): E.append("base questions differ from accepted ids in the sampling ledger")
    if [r["rank"] for r in led] != list(range(len(led))): E.append("ledger is not a gap-free sequence in the frozen order")
    sid = [r["sample_id"] for r in inp]
    if len(set(sid)) != len(sid): E.append("duplicate sample_id in judge inputs")
    for r in inp:
        try: ja.check_input(r)
        except ValueError as e: E.append(f"judge input contract: {e}"); break
    if set(sid) != {g["sample_id"] for g in gt}: E.append("ground_truth and judge_inputs sample ids differ")
    if len({r["candidate"].strip() for r in inp}) != len(inp): E.append("duplicate candidate answers")
    by_q = {}
    for g in gt: by_q.setdefault(str(g["question_id"]), []).append(g)
    for q in bq:
        vs = sorted(g["variant"] for g in by_q.get(q, []))
        if vs != ["V1", "V2", "V3", "V4"]: E.append(f"question {q}: variants {vs}, need exactly V1-V4")
    for g in gt:
        if g["label"] != LABELS.get(g["variant"]): E.append(f"{g['sample_id']}: label {g['label']} != intended for {g['variant']} (severity must be checked against the rubric, see evidence)")
        if g["variant"] == "V2" and g.get("v2_subtype") not in V2_SUB: E.append(f"{g['sample_id']}: V2 needs v2_subtype in {sorted(V2_SUB)}")
    evid_by = {e["sample_id"]: e for e in ev}
    for g in gt:
        e = evid_by.get(g["sample_id"])
        if not e: E.append(f"{g['sample_id']}: no verification evidence"); continue
        miss = [k for k in EVID if not e.get(k)]
        if miss: E.append(f"{g['sample_id']}: empty evidence fields {miss}")
        if e.get("result") != "verified": E.append(f"{g['sample_id']}: evidence result is not 'verified'")
        if e.get("method") in ("llm_judge", "judge") or "judge" in str(e.get("method", "")).lower(): E.append(f"{g['sample_id']}: judges are not allowed as verification")
    for q in bq:                                                    # the accepted reference needs its own evidence
        if not any(e.get("question_id") == q and e.get("sample_id") == f"{q}:reference" for e in ev) and not any(str(e["question_id"]) == q and e["sample_id"].endswith(":reference") for e in ev):
            E.append(f"question {q}: no evidence record verifying the accepted reference (sample_id '<qid>:reference')")
    dist = Counter(g["label"] for g in gt)
    if final:
        if len(bq) != n_base: E.append(f"final: {len(bq)} base questions, need {n_base}")
        if len(inp) != 4 * n_base: E.append(f"final: {len(inp)} answers, need {4 * n_base}")
        if (dist["non_hallucination"], dist["partial_hallucination"], dist["full_hallucination"]) != expected: E.append(f"final: class distribution {dict(dist)} != {expected}")
    elif gt and (dist["non_hallucination"], dist["partial_hallucination"], dist["full_hallucination"]) != (2 * len(bq), len(bq), len(bq)): E.append(f"batch class distribution {dict(dist)} is not 2:1:1")
    if source_lookup:                                               # title/tags/body/reference must equal the SORD thread
        for r in inp:
            src = source_lookup(r["question_id"])
            if src is None: E.append(f"{r['sample_id']}: question not found in SORD")
            elif any(src[k] != r[k] for k in ("title", "tags", "body", "reference")): E.append(f"{r['sample_id']}: question/reference differ from the SORD thread")
    return E
