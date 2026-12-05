"""Unified CLI. Zero-cost methods and dry-run run freely; paid execution is gated (see evaluate.execute)."""
from __future__ import annotations
import argparse, json, sys
from llm_validation.controlled_injection import evaluate as ev


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", required=True, choices=["all", "controlled-injection", "inter-judge-agreement", "test-retest", "judge-sensitivity", "regression", "report"])
    ap.add_argument("--stage", choices=["prepare", "pilot", "evaluate", "extend", "run3", "analyze"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--execute", action="store_true", help="paid calls; requires the approval file and --max-cost-usd")
    ap.add_argument("--max-cost-usd", type=float)
    a = ap.parse_args(argv)
    c = ev.cfg()
    if a.dry_run:
        out = {s: ev.projection(c, s) for s in ("pilot", "evaluate")}
        out["total_calls"] = sum(v["calls"] for v in out.values())
        print(json.dumps(out, indent=1, default=str)); return 0
    if a.method in ("regression", "all"):
        from llm_validation.common import regression_check; regression_check.main()
    if a.method in ("inter-judge-agreement", "all"):
        from llm_validation.inter_judge_agreement import analyze; analyze.main()
    if a.method in ("test-retest", "all"):
        from llm_validation.test_retest_consistency import analyze; analyze.main()
    if a.method in ("judge-sensitivity", "all"):
        from llm_validation.judge_sensitivity import analyze; analyze.main()
    if a.method == "controlled-injection":
        if a.stage in ("pilot", "evaluate", "extend", "run3"):
            if not a.execute:
                tasks, cached = ev.plan(c, a.stage); print(f"pending {len(tasks)}, cached {cached}; add --execute (needs approval file) to run"); return 0
            print(ev.execute(c, a.stage, a.max_cost_usd or 0.0))
        else:
            print(f"stage {a.stage}: not implemented yet (dataset preparation pending)"); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
