"""Read-only: how the 2-hop `LIMIT 50` truncation behaves for C-Acc (binary weight) and C-Acc+Vote on the stored anchors.

Replays the 2-hop query of llm/c_graphrag/c_graphrag.py::traverse_graph WITHOUT the LIMIT (same MATCH/WHERE, same weight
Cypher via _qa_weight_cypher), then applies each mode's `ORDER BY edge_weight DESC, a.id ASC LIMIT 50` in Python.
Anchors and exclusions are the ones of the stored run (anchor_question_ids; leakage 'thread').

    python results/two_hop_truncation_check.py RUN [--out-json PATH]      # RUN as in retrieval_profile.py
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "results"))
from retrieval_profile import resolve_run, load_run, neo4j_driver, thread_exclusion  # noqa: E402
from llm.c_graphrag.c_graphrag import _qa_weight_cypher, DEFAULT_EDGE_TYPES  # noqa: E402

REL = "IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM"
Q = """UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {{id: anchor_id}})-[r2:{rel}]->(q2:Question)
WHERE NOT q2.id IN $exclude_q
MATCH (q2)-[r3:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
WHERE NOT a.id IN $exclude_a
RETURN a.id AS aid, r2.weight AS w2, {wb} AS wb, {wv} AS wv"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--out-json")
    args = ap.parse_args()
    run = load_run(resolve_run(args.run)); recs = run["records"]
    drv, db = neo4j_driver()
    excl = thread_exclusion(drv, db, recs)
    q = Q.format(rel=REL, wb=_qa_weight_cypher("r3", True, False), wv=_qa_weight_cypher("r3", False, True))
    out = []
    with drv.session(database=db) as s:
        for qid, r in sorted(recs.items()):
            anchors = [int(a["question_id"]) for a in r["anchor_question_ids"]]
            rows = [(x["aid"], (x["w2"] or 0.0) * x["wb"], (x["w2"] or 0.0) * x["wv"]) for x in
                    s.run(q, anchor_ids=anchors, exclude_q=[qid], exclude_a=sorted(excl[qid]) or [-1])]
            top = lambda k: {a for a, *_ in sorted(rows, key=lambda t: (-t[k], t[0]))[:50]}
            out.append({"qid": qid, "n_rows": len(rows), "n_unique_answers": len({a for a, *_ in rows}),
                        "n_pos_binary": sum(t[1] > 0 for t in rows), "truncated": len(rows) > 50,
                        "all_zero_binary": bool(rows) and all(t[1] == 0 for t in rows),
                        "all_zero_binary_and_truncated": len(rows) > 50 and all(t[1] == 0 for t in rows),
                        "top50_differs_acc_vs_vote": len(rows) > 50 and top(1) != top(2)})
    n = len(out)
    summ = {"n_questions": n, "run": str(run["path"].relative_to(ROOT)),
            "no_2hop_rows": sum(o["n_rows"] == 0 for o in out),
            "truncation_binds_(rows>50)": sum(o["truncated"] for o in out),
            "all_2hop_rows_weight0_binary": sum(o["all_zero_binary"] for o in out),
            "all_weight0_AND_rows>50 (arbitrary cut by answer id)": sum(o["all_zero_binary_and_truncated"] for o in out),
            "top50_set_differs_Acc_vs_Vote": sum(o["top50_differs_acc_vs_vote"] for o in out),
            "qids_all_zero_binary": [o["qid"] for o in out if o["all_zero_binary"]],
            "qids_all_zero_and_truncated": [o["qid"] for o in out if o["all_zero_binary_and_truncated"]],
            "qids_top50_differs": [o["qid"] for o in out if o["top50_differs_acc_vs_vote"]]}
    print(json.dumps(summ, indent=1))
    if args.out_json:
        Path(args.out_json).write_text(json.dumps({"summary": summ, "rows": out}, indent=1))


if __name__ == "__main__":
    main()
