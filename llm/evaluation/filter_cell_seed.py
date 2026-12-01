"""Filter-on cells (docs/filter_cell_setup.md): reuse the C-Acc / C-Acc+Vote generation where the filter does not change the context.

Order of work:
  1. retrieval-only run of the filter-on cell (free):   c_graphrag.py ... --allow-filter-cell --keep-net-score-filter --retrieval-only
  2. this script:  filter_cell_seed.py --base <C-Acc or C-Acc+Vote run> --retrieval <retrieval file> [--out <output path>] [--dry-run]
     --dry-run (or no --out) only prints the counts and the changed question ids; nothing is written.
  3. the real run with the SAME flags and --output <output path> (without --retrieval-only): the resume logic skips the
     seeded questions and generates only the changed ones.

"Unchanged" = the same answer ids in the same order AND the same chunk text for each item: the prompt is then the same, so the
base run's answer is what the filter-on cell would be asked to produce. A seeded record is the filter-on retrieval record
(config, config_hash, provenance) plus the generation fields of the base record and a `copied_from_base` field. The
base run files are only read.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
for p in (str(REPO_ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from c0_seed_from_b import identical_context, read_jsonl, seed_record  # noqa: E402


def classify(base: dict[int, dict], retr: dict[int, dict]) -> tuple[list[int], list[int]]:
    """(unchanged, changed) question ids of the retrieval file; a question the base run lacks counts as changed."""
    same, changed = [], []
    for q in sorted(retr):
        (same if q in base and identical_context(base[q], retr[q]) else changed).append(q)
    return same, changed


def seed_filter_record(base_rec: dict, retr_rec: dict, base_file: str) -> dict:
    out = seed_record(base_rec, retr_rec, base_file)
    out["copied_from_base"] = {"base_run_id": base_rec.get("run_id"), "base_config_hash": base_rec.get("config_hash"),
                               "base_file": base_file}
    out.pop("copied_from_b", None)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="the main-cell run to copy from (C-Acc or C-Acc+Vote, with generation)")
    ap.add_argument("--retrieval", required=True, help="retrieval-only run of the filter-on cell")
    ap.add_argument("--out", help="the filter-on run's output path (the later full run's --output); must not exist yet")
    ap.add_argument("--changed-json", help="also write {unchanged, changed} question ids to this file")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    base, retr = read_jsonl(a.base), read_jsonl(a.retrieval)
    if len(retr) != 384:
        print(f"[WARN] the retrieval file has {len(retr)} questions, expected 384")
    same, changed = classify(base, retr)
    print(f"questions: {len(retr)}; context unchanged (copy): {len(same)}; changed (generate + judge): {len(changed)}")
    print("changed question ids:", changed)
    if a.changed_json:
        Path(a.changed_json).write_text(json.dumps({"unchanged": same, "changed": changed}))
    if a.dry_run or not a.out:
        return 0
    hashes = {r.get("config_hash") for r in retr.values()}
    if len(hashes) != 1:
        print(f"[ERROR] the retrieval file has {len(hashes)} config hashes: {hashes}")
        return 2
    out = Path(a.out)
    if out.exists() and out.stat().st_size > 0:
        print(f"[ERROR] {out} already has records; refusing to seed it")
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    from llm.common.resume import start_invocation
    start_invocation(out, sample_split="test", config_hash=next(iter(hashes)), log=print)
    with open(out, "a", encoding="utf-8") as f:
        for q in same:
            f.write(json.dumps(seed_filter_record(base[q], retr[q], str(a.base)), default=str) + "\n")
    print(f"seeded {len(same)} records -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
