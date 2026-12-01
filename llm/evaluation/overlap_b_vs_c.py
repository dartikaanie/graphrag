"""Overlap of the top-k context of Condition B and a Condition C run (C-0 in the new comparison; works for any C run).

    python3 llm/evaluation/overlap_b_vs_c.py --b <B run.jsonl> --c <C run.jsonl> [--k 5] [--out-dir results/overlap_b_vs_c0]

Per question (matched on question_id; both runs must contain it):
  * jaccard_at_k      |B ∩ C| / |B ∪ C| on the answer ids of the first k retrieved items
  * new_pct           share of C's k items that B did not retrieve ("new candidates from the graph")
  * new_accepted_pct  share of those new items that are accepted answers (empty when a question has no new item)
Writes overlap_per_question.csv and overlap_summary.csv / .json (mean over questions, plus pooled item counts).
Read-only on the runs; no API call, no Neo4j. A retrieval-only C run is enough (it carries retrieved_context).
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def read_run(path) -> dict[int, dict]:
    out: dict[int, dict] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue  # torn last line of a run that is still being written
                out[int(r["question_id"])] = r
    return out


def topk_items(record: dict, k: int) -> list[dict]:
    return list(record.get("retrieved_context") or [])[:k]


def overlap_row(b_items: list[dict], c_items: list[dict]) -> dict:
    b_ids = [int(i["answer_id"]) for i in b_items]
    c_ids = [int(i["answer_id"]) for i in c_items]
    sb, sc = set(b_ids), set(c_ids)
    union = sb | sc
    new = [i for i in c_items if int(i["answer_id"]) not in sb]
    n_new_acc = sum(1 for i in new if i.get("is_accepted"))
    return {
        "n_b": len(b_ids), "n_c": len(c_ids), "n_shared": len(sb & sc), "n_new": len(new), "n_new_accepted": n_new_acc,
        "jaccard_at_k": round(len(sb & sc) / len(union), 6) if union else None,
        "new_pct": round(100 * len(new) / len(c_ids), 4) if c_ids else None,
        "new_accepted_pct": round(100 * n_new_acc / len(new), 4) if new else None,
        "identical_set": sb == sc,
        "identical_ordered": b_ids == c_ids,
        "new_stages": ";".join(sorted({str(i.get("source_stage")) for i in new})),
    }


def build_rows(b_runs: dict, c_runs: dict, k: int) -> list[dict]:
    rows = []
    for qid in sorted(set(b_runs) & set(c_runs)):
        rows.append({"question_id": qid, **overlap_row(topk_items(b_runs[qid], k), topk_items(c_runs[qid], k))})
    return rows


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def summarize(rows: list[dict], k: int) -> dict:
    n_new = sum(r["n_new"] for r in rows)
    n_c = sum(r["n_c"] for r in rows)
    return {
        "k": k, "n_questions": len(rows),
        "mean_jaccard_at_k": _mean([r["jaccard_at_k"] for r in rows]),
        "mean_new_pct": _mean([r["new_pct"] for r in rows]),
        "mean_new_accepted_pct": _mean([r["new_accepted_pct"] for r in rows]),
        "n_questions_with_new_items": sum(1 for r in rows if r["n_new"]),
        "n_questions_new_accepted_defined": sum(1 for r in rows if r["new_accepted_pct"] is not None),
        "n_questions_identical_set": sum(1 for r in rows if r["identical_set"]),
        "n_questions_identical_ordered": sum(1 for r in rows if r["identical_ordered"]),
        # pooled over all items (micro), next to the per-question means above (macro)
        "pooled_new_pct": round(100 * n_new / n_c, 4) if n_c else None,
        "pooled_new_accepted_pct": round(100 * sum(r["n_new_accepted"] for r in rows) / n_new, 4) if n_new else None,
        "note": "means are over questions; new_accepted_pct is averaged over the questions that have at least one new item",
    }


def write_outputs(rows: list[dict], summary: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "overlap_per_question.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["question_id"])
        w.writeheader()
        w.writerows(rows)
    with open(out_dir / "overlap_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metric", "value"])
        for k_, v in summary.items():
            w.writerow([k_, v])
    (out_dir / "overlap_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--b", required=True, help="Condition B run (.jsonl)")
    ap.add_argument("--c", required=True, help="Condition C run (.jsonl; retrieval-only is enough)")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--out-dir", default="results/overlap_b_vs_c0")
    args = ap.parse_args(argv)
    b_runs, c_runs = read_run(args.b), read_run(args.c)
    rows = build_rows(b_runs, c_runs, args.k)
    if not rows:
        print("no question in common")
        return 2
    summary = summarize(rows, args.k)
    summary.update(b_run=str(args.b), c_run=str(args.c), n_b=len(b_runs), n_c=len(c_runs))
    write_outputs(rows, summary, Path(args.out_dir))
    print(json.dumps(summary, indent=2))
    print(f"-> {args.out_dir}/overlap_per_question.csv, overlap_summary.csv, overlap_summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
