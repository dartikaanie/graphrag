"""
judge_consistency.py
--------------------
Judge-consistency repeat (seminar feedback): re-run ONLY the judge stage on the frozen answers/contexts of the five
cells A, B-Vec, B-Acc, C-Acc, C-Acc+Vote with the official panel-v2 / judge-v2.3 setup. The official run is run 1;
this script produces run_2 and run_3 under results/judge_consistency/run_N/.

It re-uses the official functions of judge_panel.py unchanged (load_panel_items, plan_tasks, run_tasks/call_judge,
BudgetGuard). Nothing is re-implemented: request parameters, parsing, retry and labels are the official ones.

Safety:
  * The final prompt of every task must hash (messages_sha256) to the value stored in the OFFICIAL record of the same
    (item_id, judge). Any difference, any missing official record -> abort before the first API call.
  * Output goes to its own file per (run, cell); resume reads ONLY that file. Official files are only read.
  * --max-cost-usd is required; the official BudgetGuard enforces it across all cells of one invocation.
  * No registry/ledger writes. API key is read from .env by the official make_clients() and never printed.

Usage:
  python llm/evaluation/judge_consistency.py --run 2 --max-cost-usd 7.8 --dry-run
  python llm/evaluation/judge_consistency.py --run 2 --max-cost-usd 7.8
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import judge_panel as jp  # noqa: E402
from judge_panel_config import PANELS  # noqa: E402

PANEL_ID = "panel-v2"
JUDGE_VERSION = "judge-v2.3"
OUT_ROOT = REPO_ROOT / "results" / "judge_consistency"

# cell -> (frozen answer file, official judge-record file = run 1)
CELLS = {
    "A": ("llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl",
          "llm/evaluation/results/panel_official_R1_judge-v2.3.jsonl"),
    "B-Vec": ("llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl",
              "llm/evaluation/results/panel_official_R3_judge-v2.3.jsonl"),
    "B-Acc": ("llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_rerank-acc_v3_66824f10e9.jsonl",
              "results/main_cells_panel/panel_main_bacc.jsonl"),
    "C-Acc": ("llm/c_graphrag/results/ablation_cv2_binarytrust_test/"
              "condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl",
              "results/ablation_cv2_panel/panel_ablation_cv2_binarytrust.jsonl"),
    "C-Acc+Vote": ("llm/c_graphrag/results/main_cells/cacc_vote/"
                   "condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl",
                   "results/main_cells_panel/panel_main_cacc_vote.jsonl"),
}


class ParityError(RuntimeError):
    pass


def out_path(run: int, cell: str, root: Path = OUT_ROOT) -> Path:
    return root / f"run_{run}" / f"{cell.replace('+', 'plus')}.jsonl"


def request_payload(judge, messages, spec) -> dict:
    """The request exactly as jp.call_judge builds it (for --dry-run). No key, no headers."""
    req = {"model": judge.model, "messages": messages, "temperature": spec.temperature, "max_tokens": spec.max_tokens}
    if spec.response_format:
        req["response_format"] = spec.response_format
    if judge.extra_body:
        req["extra_body"] = judge.extra_body
    return req


def build_cell(cell: str, spec, judges, limit: int | None = None, parquet: str | None = None, repo_root: Path = REPO_ROOT):
    """items, tasks (all of them, nothing cached), prepared, official records by (item_id, judge_model)."""
    from _judge_common import html_to_text, load_question_bodies

    run_file, official_file = CELLS[cell]
    items = jp.load_panel_items([str((repo_root / run_file).resolve())])
    if limit:
        items = items[:limit]
    parquet = parquet or os.getenv("QUESTIONS_PARQUET")
    if not parquet or not Path(parquet).exists():
        raise ParityError(f"questions parquet not available ({parquet!r})")
    bodies = {q: html_to_text(b) for q, b in
              load_question_bodies(parquet, sorted({it["question_id"] for it in items})).items()}
    tasks, prepared, _ = jp.plan_tasks(items, bodies, set(), spec, judges)
    official = {(r["item_id"], r["judge_model"]): r for r in jp.read_jsonl(repo_root / official_file)
                if r.get("prompt_version") == spec.prompt_version}
    return items, tasks, prepared, official


def check_parity(cell: str, tasks, official: dict, spec) -> int:
    """Final-prompt hash and request parameters must equal the official record of the same (item, judge)."""
    for it, judge, messages in tasks:
        o = official.get((it["item_id"], judge.model))
        if o is None:
            raise ParityError(f"{cell}: no official record for {it['item_id']} / {judge.model}")
        h = jp._messages_sha256(messages)
        if h != o["messages_sha256"]:
            raise ParityError(f"{cell}: prompt hash differs for {it['item_id']} / {judge.judge_id}: "
                              f"{h[:12]} != official {o['messages_sha256'][:12]}")
        for k, v in (("temperature", spec.temperature), ("max_tokens", spec.max_tokens),
                     ("request_response_format", spec.response_format), ("request_extra_body", judge.extra_body),
                     ("prompt_version", spec.prompt_version), ("parse_version", spec.parse_version)):
            if o.get(k) != v:
                raise ParityError(f"{cell}: request parameter {k} differs from official: {v!r} != {o.get(k)!r}")
    return len(tasks)


def main(argv=None, clients_factory=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=int, choices=(2, 3, 4), required=True)   # 4 = diagnostic repeat, kept apart from the 3-run tables
    ap.add_argument("--cells", nargs="+", choices=list(CELLS), default=list(CELLS))
    ap.add_argument("--max-cost-usd", type=float, required=True)
    ap.add_argument("--concurrency", type=int, default=6, help="official default: 6")
    ap.add_argument("--limit", type=int, default=None, help="first N items per cell (smoke test only)")
    ap.add_argument("--out-root", default=str(OUT_ROOT))
    ap.add_argument("--dry-run", action="store_true", help="parity check + payload + cost; no API call")
    args = ap.parse_args(argv)

    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    spec = jp.judge_version_spec(JUDGE_VERSION)
    judges = PANELS[PANEL_ID]
    root = Path(args.out_root)
    if "judge_consistency" not in root.parts:
        print("[ERROR] --out-root must be inside a judge_consistency folder (official files are never written)")
        return 2

    plan = {}
    for cell in args.cells:
        try:
            items, tasks, prepared, official = build_cell(cell, spec, judges, args.limit)
            n = check_parity(cell, tasks, official, spec)
        except ParityError as e:
            print(f"[ABORT] parity: {e}")
            return 2
        out = out_path(args.run, cell, root)
        out.parent.mkdir(parents=True, exist_ok=True)
        from llm.common.resume import repair_torn_tail
        repair_torn_tail(out, print)
        repair_torn_tail(jp.failures_path_of(out), print)
        done = {jp.cache_key(r) for r in jp.read_jsonl(out) if r.get("consistency_run") == args.run}  # own file only
        todo = [t for t in tasks if (t[0]["item_id"], t[1].model, spec.prompt_version) not in done]
        print(f"[parity] {cell}: {n} prompt hashes identical to the official run; {len(todo)} calls to make, "
              f"{len(tasks) - len(todo)} already done in {out.name}")
        plan[cell] = (items, todo, prepared, official, out)

    all_tasks = [t for v in plan.values() for t in v[1]]
    basis = [r for v in plan.values() for r in v[3].values()]
    projection = jp.project_cost(all_tasks, [], spec.max_tokens, judges, basis)
    print(f"[cost] projected ${projection['total_usd']:.4f} for {len(all_tasks)} calls "
          f"(worst case with retries ${projection['worst_case_with_retries_usd']:.4f}); limit ${args.max_cost_usd:.4f}")
    print(json.dumps(projection["per_judge"], indent=2))
    if all_tasks and projection["total_usd"] > args.max_cost_usd:
        print("[ABORT] projected cost exceeds --max-cost-usd")
        return 2
    if args.dry_run:
        seen = set()
        for cell, (_, todo, *_r) in plan.items():
            for it, j, m in todo:
                if j.judge_id not in seen:
                    seen.add(j.judge_id)
                    print(f"\n[dry-run payload] cell={cell} item={it['item_id']} judge={j.judge_id} "
                          f"sha256={jp._messages_sha256(m)[:16]}")
                    print(json.dumps(request_payload(j, m, spec), indent=1, ensure_ascii=False)[:3500])
        print("\n[dry-run] no API call was made")
        return 0

    measured = {r["messages_sha256"]: r["prompt_tokens"] for r in basis if r.get("prompt_tokens")}
    budget = jp.BudgetGuard(args.max_cost_usd, spec.max_tokens,
                            lambda msgs: measured.get(jp._messages_sha256(msgs))
                            or sum(len(m["content"]) for m in msgs) / jp.CHARS_PER_TOKEN_EST)
    clients = (clients_factory or jp.make_clients)(judges)
    for cell, (items, todo, prepared, official, out) in plan.items():
        if not todo:
            continue
        extra = {"consistency_run": args.run, "consistency_cell": cell, "official_run_label": "run_1",
                 "official_source_file": CELLS[cell][1], "consistency_started_utc": datetime.now(timezone.utc).isoformat()}
        new = jp.run_tasks(todo, prepared, clients, out, args.concurrency, spec=spec, panel_id=PANEL_ID,
                           budget=budget, record_extra=extra)
        bad = [r for r in new if not (r["parse_ok"] and not r["call_failed"])]
        print(f"[{cell}] {len(new)} calls, {len(bad)} failed/unparsed (kept in {jp.failures_path_of(out).name}, "
              f"never turned into a label)")
        if budget.n_skipped:
            print(f"[BUDGET] {budget.n_skipped} call(s) not made (cap ${args.max_cost_usd}); re-run the same command "
                  f"with a higher cap to resume")
            return 3
    print(f"[done] spent ~${budget.spent:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
