"""Export screening packets for ranks of the frozen order (read-only on SORD). Also source_lookup for integrity checks."""
from __future__ import annotations
import json, sys
from pathlib import Path
import duckdb
from llm_validation.controlled_injection.candidate_selector import env, REPO
sys.path.insert(0, str(REPO / "llm/evaluation"))
from _judge_common import html_to_text  # noqa: E402

DS = REPO / "llm_validation" / "datasets" / "controlled_injection"
PK = REPO / "llm_validation" / "work" / "packets"


def order():
    return [json.loads(l)["question_id"] for l in open(DS / "candidate_order.jsonl")]


def fetch(qids):
    e = env(); con = duckdb.connect()
    ids = ",".join(str(int(i)) for i in qids)
    rows = con.execute(f"select q.Id,q.Title,q.Tags,q.Body,a.Body,q.CreationDate,a.CreationDate from read_parquet('{e['QUESTIONS_PARQUET']}') q join read_parquet('{e['ANSWERS_PARQUET']}') a on a.Id=q.AcceptedAnswerId where q.Id in ({ids})").fetchall()
    return {r[0]: {"question_id": str(r[0]), "title": r[1], "tags": r[2], "body": html_to_text(r[3], max_chars=100000), "reference": html_to_text(r[4], max_chars=100000), "q_date": str(r[5]), "a_date": str(r[6])} for r in rows}


def source_lookup(qid):
    d = fetch([int(qid)]); r = d.get(int(qid))
    return None if r is None else {k: r[k] for k in ("title", "tags", "body", "reference")}


def export(lo, hi):
    o = order(); data = fetch(o[lo:hi + 1])
    for k in range(lo, hi + 1):
        r = data[o[k]]
        (PK / f"rank_{k:05d}.md").write_text(f"# rank {k} | question_id {r['question_id']}\nTitle: {r['title']}\nTags: {r['tags']}\nQuestion date: {r['q_date']}  Accepted answer date: {r['a_date']}\n\n## QUESTION BODY\n{r['body']}\n\n## ACCEPTED ANSWER (reference, NOT ground truth)\n{r['reference']}\n")


if __name__ == "__main__":
    export(int(sys.argv[1]), int(sys.argv[2]))
