"""Cheap gate of the C-noTrust ablation (docs/ABLATION_CV2_BINARYTRUST.md): compares the retrieval-only contexts of
C-noTrust (binary weight, filter off), the filter-on diagnostic, C-v2 and B on the test sample. Read-only: local run files
plus ONE batched read-only Neo4j query for the stored trustScore / score / isAccepted of the selected answers. No LLM call.

    python ablation_binarytrust_compare.py --binary <jsonl> --filter-diag <jsonl> [--out-dir DIR]

Also fixes the judging scope of the pre-registration: the differing questions, the identical ones and the noise stratum
(random.Random(20261103).sample of the sorted identical-(ordered) ids, up to 60).
"""

import argparse
import json
import random
import statistics as st
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
for p in (REPO_ROOT, Path(__file__).resolve().parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

CV2 = REPO_ROOT / "results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl"
B = REPO_ROOT / "llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl"
STRATUM_SEED, STRATUM_SIZE, STOP_ABOVE = 20261103, 60, 180


def read(path):
    return {r["question_id"]: r for r in (json.loads(l) for l in open(path) if l.strip())}


def ids(rec):
    return [int(i["answer_id"]) for i in rec["retrieved_context"]]


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 1.0


def pct(x, n):
    return round(100 * x / n, 1) if n else None


def neo4j_props(answer_ids):
    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    import c_graphrag as cg
    driver, db = cg.connect_neo4j(lambda *a, **k: None)
    try:
        with driver.session(database=db) as s:  # read-only
            rows = s.run("UNWIND $ids AS id MATCH (a:Answer {id: id}) "
                         "RETURN a.id AS id, a.trustScore AS trust, a.score AS score, a.isAccepted AS acc",
                         ids=sorted(answer_ids))
            return {r["id"]: (r["trust"], r["score"], r["acc"]) for r in rows}
    finally:
        driver.close()


def summarize(name, runs, props, qids):
    items = [it for q in qids for it in runs[q]["retrieved_context"]]
    ps = [props.get(int(it["answer_id"])) for it in items]
    trust = [p[0] for p in ps if p and p[0] is not None]
    score = [p[1] for p in ps if p and p[1] is not None]
    lat = [runs[q]["retrieval_latency_sec"] for q in qids]
    rel_acc = [("HAS_ACCEPTED_ANSWER" in (it.get("rel_type") or "")) for it in items]
    return {
        "run": name, "n_questions": len(qids), "n_items": len(items),
        "pct_accepted_items": pct(sum(1 for it in items if it.get("is_accepted")), len(items)),
        "n_questions_all_accepted": sum(all(it.get("is_accepted") for it in runs[q]["retrieved_context"]) for q in qids),
        "mean_trustScore": round(st.mean(trust), 4) if trust else None,
        "mean_net_score": round(st.mean(score), 3) if score else None,
        "n_negative_score_items": sum(1 for s in score if s < 0),
        "n_negative_unaccepted_items": sum(1 for it, p in zip(items, ps) if p and p[1] is not None and p[1] < 0
                                           and not it.get("is_accepted")),
        "n_isAccepted_vs_relation_mismatch": sum(1 for it, a in zip(items, rel_acc) if bool(it.get("is_accepted")) != a),
        "mean_retrieval_latency_sec": round(st.mean(lat), 3), "p95_retrieval_latency_sec": round(sorted(lat)[int(.95 * len(lat))], 3),
        "mean_candidate_pool_size": (round(st.mean(runs[q]["candidate_pool_size"] for q in qids), 2)
                                     if "candidate_pool_size" in runs[qids[0]] else None),
        "n_filtered": sum(runs[q].get("v5_n_filtered", 0) for q in qids), "n_refilled": sum(runs[q].get("v5_n_refilled", 0) for q in qids),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--binary", required=True)
    ap.add_argument("--filter-diag", required=True)
    ap.add_argument("--cv2", default=str(CV2))
    ap.add_argument("--b", default=str(B))
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "results" / "ablation_cv2_binarytrust_report"))
    a = ap.parse_args()
    cv2, bn, fd, b = read(a.cv2), read(a.binary), read(a.filter_diag), read(a.b)
    qids = sorted(cv2)
    assert sorted(bn) == qids == sorted(fd) == sorted(b), "question id sets differ"

    union = {int(i) for r in (cv2, bn, fd, b) for q in qids for i in ids(r[q])}
    props = neo4j_props(union)

    per_q = []
    for q in qids:
        c, n, f, bb = ids(cv2[q]), ids(bn[q]), ids(fd[q]), ids(b[q])
        per_q.append({"question_id": q, "identical_ordered": n == c, "identical_set": set(n) == set(c),
                      "jaccard_vs_cv2": jaccard(n, c), "jaccard_vs_b": jaccard(n, bb), "cv2_jaccard_vs_b": jaccard(c, bb),
                      "filter_diag_identical_to_binary": f == n, "filter_diag_jaccard_vs_cv2": jaccard(f, c),
                      "pool_size_cv2": cv2[q]["candidate_pool_size"], "pool_size_binary": bn[q]["candidate_pool_size"],
                      "cv2_all_accepted": all(it.get("is_accepted") for it in cv2[q]["retrieved_context"])})
    differing = [r["question_id"] for r in per_q if not r["identical_ordered"]]
    identical = sorted(r["question_id"] for r in per_q if r["identical_ordered"])
    stratum = sorted(random.Random(STRATUM_SEED).sample(identical, min(STRATUM_SIZE, len(identical))))
    mean = lambda k: round(st.mean(r[k] for r in per_q), 4)  # noqa: E731
    all_acc = [r for r in per_q if r["cv2_all_accepted"]]
    res = {
        "n_questions": len(qids), "n_identical_ordered": len(identical), "n_identical_set": sum(r["identical_set"] for r in per_q),
        "n_differing": len(differing), "n_order_only_difference": sum(1 for r in per_q if r["identical_set"] and not r["identical_ordered"]),
        "stop_rule": {"stop_above": STOP_ABOVE, "triggered": len(differing) > STOP_ABOVE},
        "mean_jaccard_vs_cv2": mean("jaccard_vs_cv2"), "mean_jaccard_vs_b": mean("jaccard_vs_b"), "cv2_mean_jaccard_vs_b": mean("cv2_jaccard_vs_b"),
        "cv2_all_accepted_questions": {"n": len(all_acc), "n_identical_ordered": sum(r["identical_ordered"] for r in all_acc),
                                       "ids_not_identical": [r["question_id"] for r in all_acc if not r["identical_ordered"]]},
        "n_questions_pool_size_changed": sum(r["pool_size_cv2"] != r["pool_size_binary"] for r in per_q),
        "runs": [summarize("C-v2", cv2, props, qids), summarize("C-noTrust (binary, filter off)", bn, props, qids),
                 summarize("diagnostic: binary, filter on", fd, props, qids), summarize("B", b, props, qids)],
        "filter_diagnostic": {"n_identical_to_binary": sum(r["filter_diag_identical_to_binary"] for r in per_q),
                              "mean_jaccard_vs_cv2": mean("filter_diag_jaccard_vs_cv2")},
        "judging_scope": {"differing_question_ids": differing, "noise_stratum_seed": STRATUM_SEED, "noise_stratum_ids": stratum,
                          "n_to_judge": len(differing) + len(stratum)},
        "inputs": {"binary": a.binary, "filter_diag": a.filter_diag, "cv2": a.cv2, "b": a.b},
    }
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "retrieval_comparison.json").write_text(json.dumps({"summary": res, "per_question": per_q}, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
