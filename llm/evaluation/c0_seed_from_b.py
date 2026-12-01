"""C-0: reuse B's generation where C-0's final context is identical to B's (no new generation for those questions).

Order of work (docs/c_0_b_acc_setup.md, step 3):
  1. C-0 retrieval-only run (free):  c_graphrag.py --uniform-trust ... --retrieval-only --output <retrieval file>
  2. this script:                    c0_seed_from_b.py --b <B run> --c0-retrieval <retrieval file> --out <the C-0 output path>
     (--dry-run only reports the counts; nothing is written)
  3. the real C-0 run with the SAME flags and --output <the C-0 output path>: the resume logic skips the seeded questions
     and generates only the others.

"Identical" = the same answer ids in the same order AND the same chunk text for each item. B and C build the very same prompt
from such a context (prompt parity v3, tests in llm/b_rag/tests/test_b_c_parity.py), so B's answer is what C-0 would be asked
to produce. The seeded record is C-0's own retrieval record (config, config_hash, provenance, trace) plus the generation fields
of B's record, and a `copied_from_b` field. The script writes the invocation line (commit + frozen hash) first, as a first
invocation of the cell; the later C-0 run must therefore start at the same commit.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

LATENCY_FROM_B = ("generation_latency_sec", "total_latency_sec")


def read_jsonl(path) -> dict[int, dict]:
    out: dict[int, dict] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                out[int(r["question_id"])] = r
    return out


def context_signature(record: dict) -> list:
    return [(int(i["answer_id"]), i.get("chunk_text")) for i in record.get("retrieved_context") or []]


def identical_context(b_rec: dict, c_rec: dict) -> bool:
    sig = context_signature(b_rec)
    return bool(sig) and sig == context_signature(c_rec)


def seed_record(b_rec: dict, c0_rec: dict, b_file: str) -> dict:
    """C-0's retrieval record + B's generation fields (only keys C-0's record does not have, plus B's generation latencies)."""
    out = dict(c0_rec)
    for k, v in b_rec.items():
        if k not in out:
            out[k] = v
    for k in LATENCY_FROM_B:
        if out.get(k) is None and b_rec.get(k) is not None:
            out[k] = b_rec[k]
    out["copied_from_b"] = {"b_run_id": b_rec.get("run_id"), "b_config_hash": b_rec.get("config_hash"), "b_file": b_file}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--b", required=True, help="B run to copy from (grounded, same questions)")
    ap.add_argument("--c0-retrieval", required=True, help="C-0 retrieval-only run")
    ap.add_argument("--out", help="the C-0 output path (the later full run's --output); must not exist yet")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    b_runs, c_runs = read_jsonl(args.b), read_jsonl(args.c0_retrieval)
    missing = sorted(set(c_runs) - set(b_runs))
    if missing:
        print(f"[ERROR] {len(missing)} C-0 questions are not in the B run (first: {missing[:5]})")
        return 2
    same = [q for q in sorted(c_runs) if identical_context(b_runs[q], c_runs[q])]
    hashes = {r.get("config_hash") for r in c_runs.values()}
    print(f"C-0 questions: {len(c_runs)}; identical to B (ordered ids + text): {len(same)}; to generate: {len(c_runs) - len(same)}")
    if args.dry_run or not args.out:
        return 0
    if len(hashes) != 1:
        print(f"[ERROR] the retrieval file has {len(hashes)} config hashes: {hashes}")
        return 2
    out = Path(args.out)
    if out.exists() and out.stat().st_size > 0:
        print(f"[ERROR] {out} already has records; refusing to seed it")
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    from llm.common.resume import start_invocation
    start_invocation(out, sample_split="test", config_hash=next(iter(hashes)), log=print)
    with open(out, "a", encoding="utf-8") as f:
        for q in same:
            f.write(json.dumps(seed_record(b_runs[q], c_runs[q], str(args.b)), default=str) + "\n")
    print(f"seeded {len(same)} records -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
