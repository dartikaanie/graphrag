"""Equivalence check of the demo runner against the official runs (PAID: one gpt-4o-mini call per condition).

For each condition, runs ONE test question through app.demo.runner and compares with the official record:
  identical: config_hash, prompt_messages (every message), retrieved_context (rank, answer_id, chunk_text, final_score)
  may differ: llm_answer and everything derived from it (the generator is sampled).

    cd backend && python -m app.demo.check_equivalence --question-id 38118194 [--conditions A B-vec ...]
"""

from __future__ import annotations

import argparse
import json
import sys

from app.demo import records, runner
from app.demo.presets import PRESETS, get_preset
from app.services import run_registry

CTX_FIELDS = ("rank", "answer_id", "question_id", "chunk_text", "final_score", "trust", "sim_norm", "source_stage", "hop")


def compare(official: dict, demo: dict) -> list[str]:
    diffs = []
    if official.get("config_hash") != demo.get("config_hash"):
        diffs.append(f"config_hash {official.get('config_hash')} != {demo.get('config_hash')}")
    om, dm = official.get("prompt_messages") or [], demo.get("prompt_messages") or []
    if len(om) != len(dm):
        diffs.append(f"prompt_messages: {len(om)} vs {len(dm)} messages")
    for i, (a, b) in enumerate(zip(om, dm)):
        if a != b:
            diffs.append(f"prompt_messages[{i}] ({a.get('role')}) differs")
    oc, dc = official.get("retrieved_context") or [], demo.get("retrieved_context") or []
    if len(oc) != len(dc):
        diffs.append(f"retrieved_context: {len(oc)} vs {len(dc)} items")
    for i, (a, b) in enumerate(zip(oc, dc)):
        for f in CTX_FIELDS:
            if a.get(f) != b.get(f):
                diffs.append(f"retrieved_context[{i}].{f}: {str(a.get(f))[:60]!r} != {str(b.get(f))[:60]!r}")
    return diffs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--question-id", type=int, default=38118194)
    ap.add_argument("--conditions", nargs="+", default=[p.key for p in PRESETS])
    args = ap.parse_args(argv)
    ok = True
    for key in args.conditions:
        preset = get_preset(key)
        job = runner.start(key, args.question_id)
        runner.execute(job, key, args.question_id)
        state = run_registry.get_run(job)
        if state["status"] != "completed":
            print(f"[{key}] FAILED: {state.get('error')}")
            ok = False
            continue
        demo, _ = records.get_raw_record(key, args.question_id, "demo", job)
        official, _ = records.get_raw_record(key, args.question_id, "official")
        diffs = compare(official, demo)
        print(f"[{key}] {'IDENTICAL retrieval + prompt' if not diffs else 'DIFFERENT'}  (job {job}, "
              f"answer changed: {official.get('llm_answer') != demo.get('llm_answer')})")
        for d in diffs:
            print("    -", d)
        ok = ok and not diffs
    print(json.dumps({"all_identical": ok}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
