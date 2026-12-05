"""P3: indirect leakage check on the 384 test questions for B, C-Acc and C-Acc+Vote. Read-only.

1. test questions with an IS_RELATED_TO edge (either direction) to another question; how many have a Duplicate edge.
2. context items whose source question (item.question_id) is linked by IS_RELATED_TO (any type / Duplicate only,
   either direction) to the test question; also the number of questions with >= 1 such item.
3. per question: max cosine between a context item's chunk_text and the accepted answer (ground_truth_answer of the
   record), all-MiniLM-L6-v2 on CPU, normalised, same convention as llm/leakage/audit.py. Mean, median, n(max >= 0.9).

    ~/.pyenv/versions/3.10.9/bin/python results/p3_indirect_leakage.py [--out-json results/p3_indirect_leakage.json]
Neo4j access is read-only (MATCH only). Nothing is generated or judged; no run or registry file is changed.
"""
import argparse
import glob
import json
import os
import statistics as st
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "B": "llm/b_rag/results/condition_b_*4313f6c578.jsonl",
    "C-Acc": "llm/c_graphrag/results/ablation_cv2_binarytrust_test/*7048606315.jsonl",
    "C-Acc+Vote": "llm/c_graphrag/results/main_cells/cacc_vote/*b71a886f71.jsonl",
}


def load(pattern):
    f = [x for x in glob.glob(str(ROOT / pattern)) if not x.endswith("invocations.jsonl")]
    assert len(f) == 1, (pattern, f)
    return [json.loads(l) for l in open(f[0])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-json", default=str(ROOT / "results" / "p3_indirect_leakage.json"))
    a = ap.parse_args()
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from neo4j import GraphDatabase
    from sentence_transformers import SentenceTransformer

    runs = {k: load(p) for k, p in RUNS.items()}
    qids = sorted(int(r["question_id"]) for r in runs["B"])
    assert len(qids) == 384 and all(sorted(int(r["question_id"]) for r in v) == qids for v in runs.values())

    drv = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
    links = {q: {} for q in qids}  # q -> {other_id: set(link_type)}
    with drv.session(database=os.environ["NEO4J_DATABASE"]) as s:
        for r in s.run("MATCH (q:Question)-[r:IS_RELATED_TO]-(o:Question) WHERE q.id IN $ids "
                       "RETURN q.id AS q, o.id AS o, r.link_type AS t", ids=qids):
            links[r["q"]].setdefault(r["o"], set()).add(r["t"])
    drv.close()
    n_rel = sum(1 for q in qids if links[q])
    n_dup = sum(1 for q in qids if any("Duplicate" in t for t in links[q].values()))
    out = {"n": len(qids), "questions_with_IS_RELATED_TO": n_rel, "questions_with_Duplicate": n_dup,
           "link_types_seen": sorted({t for q in qids for ts in links[q].values() for t in ts if t}), "conditions": {}}

    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    cache = {}

    def vec(t):
        if t not in cache:
            cache[t] = model.encode([t], convert_to_numpy=True, normalize_embeddings=True)[0]
        return cache[t]

    for name, recs in runs.items():
        any_items = dup_items = 0
        any_q = dup_q = 0
        maxes = []
        for r in recs:
            q = int(r["question_id"])
            items = r["retrieved_context"]
            ia = [i for i in items if int(i["question_id"]) in links[q]]
            idp = [i for i in ia if "Duplicate" in links[q][int(i["question_id"])]]
            any_items += len(ia); dup_items += len(idp)
            any_q += bool(ia); dup_q += bool(idp)
            gt = vec(str(r["ground_truth_answer"]))
            maxes.append(max(float(np.dot(gt, vec(i["chunk_text"]))) for i in items))
        out["conditions"][name] = {
            "context_items_total": sum(len(r["retrieved_context"]) for r in recs),
            "items_from_linked_question_any": any_items, "questions_with_such_item_any": any_q,
            "items_from_linked_question_duplicate": dup_items, "questions_with_such_item_duplicate": dup_q,
            "max_cosine_mean": round(float(np.mean(maxes)), 4), "max_cosine_median": round(float(np.median(maxes)), 4),
            "n_max_cosine_ge_0.9": int(sum(m >= 0.9 for m in maxes)), "n_max_cosine_ge_0.95": int(sum(m >= 0.95 for m in maxes)),
            "max_cosine_max": round(max(maxes), 4)}
    Path(a.out_json).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
