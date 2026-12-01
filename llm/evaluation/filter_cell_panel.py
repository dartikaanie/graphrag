"""Hallucination panel and report for the filter-on cells (docs/filter_cell_setup.md). Exploratory, post hoc, not a registered run.

    python3 llm/evaluation/filter_cell_panel.py plan   --cell C-Acc --run <filter-on run> --changed-json <J>
    python3 llm/evaluation/filter_cell_panel.py judge  --cell C-Acc --run <filter-on run> --changed-json <J> --max-cost-usd X [--dry-run]
    python3 llm/evaluation/filter_cell_panel.py report --cell C-Acc --run <filter-on run> --changed-json <J>

`plan` and `report` call nothing. `judge` calls the frozen panel-v2 / judge-v2.3 ONLY for the questions whose context changed
(the generation of the others was copied from the base run by filter_cell_seed.py, so their panel labels are copied from the
base panel too: same prompt, same answer, same context). Output, in results/exploratory_panel/ (read by the dashboard):
  panel_exploratory_<cell>.jsonl         per-judge records, all 384 questions (changed = new calls, others = copies, marked)
  panel_exploratory_<cell>_panel.jsonl   panel records, all 384 questions
  filter_cell_<cell>.md / .json          hallucination rate, paired bootstrap against the base cell, list of changed questions
The DeepInfra spend is booked in the ledger under the label `exploratory`. No gate, registry status or base file is touched.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
for _p in (str(HERE), str(REPO_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

OUT = REPO_ROOT / "results" / "exploratory_panel"
# base cell -> (per-judge file, panel file) of the existing judged main cell, and its entry in the six-cell spec
BASE = {
    "C-Acc": ("results/ablation_cv2_panel/panel_ablation_cv2_binarytrust.jsonl",
              "results/ablation_cv2_panel/panel_ablation_cv2_binarytrust_panel.jsonl"),
    "C-Acc+Vote": ("results/main_cells_panel/panel_main_cacc_vote.jsonl",
                   "results/main_cells_panel/panel_main_cacc_vote_panel.jsonl"),
}
KEYS = ("halluc_excl_abstain", "halluc_abstain_failed", "abstain_rate", "faithfulness", "citation_support")


def slug(cell: str) -> str:
    return cell.lower().replace("+", "_").replace("-", "")


def read_jsonl(path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def merge_records(base_recs: list[dict], new_recs: list[dict], changed: set[int], new_run_id: str, run_label: str | None = None) -> list[dict]:
    """Per-judge or panel records for all questions: new records for the changed questions, copies of the base records (with
    the new run id / item id and a `copied_from_base` mark) for the others. Pure."""
    from judge_panel import item_id_of
    out = [dict(r) for r in new_recs if int(r["question_id"]) in changed]
    for r in base_recs:
        q = int(r["question_id"])
        if q in changed:
            continue
        c = dict(r)
        c.update(run_id=new_run_id, item_id=item_id_of(new_run_id, q),
                 copied_from_base={"run_id": r.get("run_id"), "item_id": r.get("item_id")})
        if run_label:
            c["run_label"] = run_label
        out.append(c)
    return out


def _load(a):
    changed = set(json.load(open(a.changed_json))["changed"])
    return changed


def cmd_plan(a):
    changed = _load(a)
    n = len(changed)
    print(f"{a.cell}: {n} questions to generate and judge; judge calls {3 * n}")
    print("projected: generation ~$%.4f, judge ~$%.4f (hallucination + faithfulness panel, 3 judges)" % (n * 0.00056, n * 0.0036))
    return 0


def cmd_judge(a):
    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    import judge_panel as jp
    from _judge_common import html_to_text, load_question_bodies
    from _run_metadata import resolve_run_metadata
    from judge_panel_config import PANELS
    from llm import run_registry as rr
    changed = _load(a)
    judges, panel_id = PANELS["panel-v2"], "panel-v2"
    spec = jp.judge_version_spec("judge-v2.3")
    items = jp.load_panel_items([a.run], question_ids=sorted(changed))
    if len(items) != len(changed):
        print(f"[ABORT] {len(items)} items in the run for {len(changed)} changed questions; generate them first")
        return 2
    if any(not (i["candidate"] or "").strip() for i in items):
        print("[ABORT] a changed question has no generated answer yet")
        return 2
    (OUT / "work").mkdir(parents=True, exist_ok=True)  # new calls only; kept out of the dashboard's glob
    s = slug(a.cell)
    raw = OUT / "work" / f"{s}_new_calls.jsonl"
    done_records = jp.read_jsonl(raw) if raw.exists() else []
    done = {jp.cache_key(r) for r in done_records}
    bodies = {q: html_to_text(b) for q, b in
              load_question_bodies(os.getenv("QUESTIONS_PARQUET"), sorted({i["question_id"] for i in items})).items()}
    tasks, prepared, n_cached = jp.plan_tasks(items, bodies, done, spec, judges)
    proj = jp.project_cost(tasks, [r for r in done_records if r.get("prompt_version") == spec.prompt_version],
                           spec.max_tokens, judges, [])
    remaining = rr.deepinfra_remaining(rr.load())
    print(f"[plan] {len(items)} items x {len(judges)} judges: {len(tasks)} calls, {n_cached} cached; projected "
          f"${proj['total_usd']:.4f} (worst case ${proj['worst_case_with_retries_usd']:.4f}); cap ${a.max_cost_usd}; "
          f"ledger remaining ${remaining:.4f}")
    if proj["total_usd"] > a.max_cost_usd or proj["total_usd"] > remaining:
        print("[ABORT] projection above the cap or the remaining ledger")
        return 2
    if a.dry_run:
        return 0
    if raw.exists():
        jp.reconcile_ledger(raw, "exploratory", print)
    budget = jp.BudgetGuard(a.max_cost_usd, spec.max_tokens,
                            lambda msgs: sum(len(m["content"]) for m in msgs) / jp.CHARS_PER_TOKEN_EST)
    if tasks:
        jp.run_tasks(tasks, prepared, jp.make_clients(judges), raw, 6, spec=spec, panel_id=panel_id, budget=budget,
                     record_extra={"exploratory": f"filter_cell:{a.cell}"})
    jp.reconcile_ledger(raw, "exploratory", print)
    new_raw = [r for r in jp.read_jsonl(raw) if r["item_id"] in {i["item_id"] for i in items}]
    new_panel = jp.build_panel_records(items, new_raw, spec.prompt_version, judges, panel_id)
    meta = resolve_run_metadata(a.run)
    run_id, label = meta["run_id"], meta.get("run_label")
    base_raw_p, base_panel_p = BASE[a.cell]
    merged_raw = merge_records(read_jsonl(REPO_ROOT / base_raw_p), new_raw, changed, run_id, label)
    merged_panel = merge_records(read_jsonl(REPO_ROOT / base_panel_p), new_panel, changed, run_id, label)
    for name, recs in ((f"panel_exploratory_{s}.jsonl", merged_raw), (f"panel_exploratory_{s}_panel.jsonl", merged_panel)):
        with open(OUT / name, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, default=str) + "\n")
    miss = [p for p in new_panel if p.get("panel_label") in (None, "INCOMPLETE", "UNRESOLVED")]
    print(f"[done] merged panel records {len(merged_panel)} (new {len(new_panel)}); incomplete/unresolved among new {len(miss)}; "
          f"budget skipped {budget.n_skipped}")
    return 0


def cmd_report(a):
    import six_cell_table as st
    changed = _load(a)
    s = slug(a.cell)
    panel = read_jsonl(OUT / f"panel_exploratory_{s}_panel.jsonl")
    raw = read_jsonl(OUT / f"panel_exploratory_{s}.jsonl")
    if len(panel) != 384:
        print(f"[ABORT] merged panel has {len(panel)} records, expected 384; run `judge` first")
        return 2
    spec = st.load_specs(str(REPO_ROOT / "results/six_cell_table/specs_bacc.json"))[a.cell]
    base = st.cell_units(spec)
    qs = sorted(int(r["question_id"]) for r in panel)
    nu = st._hall_units([{"question_id": q} for q in qs], [dict(r, question_id=int(r["question_id"])) for r in raw])
    base_panel = {int(r["question_id"]): r.get("panel_label") for r in read_jsonl(REPO_ROOT / BASE[a.cell][1])}
    L = [f"# {a.cell}-filter: hallucination with the net-score filter on (exploratory, post hoc)", "",
         f"Questions whose context changed: {len(changed)} of {len(qs)}; the other {len(qs) - len(changed)} copy the generation and "
         f"panel label of {a.cell}. Paired bootstrap, 10 000 resamples, seed 42; difference = filter-on minus {a.cell}.", "",
         f"| Metric | {a.cell} | {a.cell}-filter | difference (95 % CI) |", "|---|---|---|---|"]
    res = {}
    for k in KEYS:
        v0, v1 = st._ratio(base[k], sorted(base[k])), st._ratio(nu[k], sorted(nu[k]))
        b = st.paired_bootstrap(nu[k], base[k], 10000)
        res[k] = {"base": v0, "filter": v1, "boot": b}
        d = "n/a" if not b else "%+.1f (%+.1f..%+.1f)" % (100 * b["diff"], 100 * b["ci_low"], 100 * b["ci_high"])
        L.append(f"| {k} | {100 * v0:.1f} % | {100 * v1:.1f} % | {d} |")
    L += ["", "## Changed questions (panel label before -> after)", "", "| question | before | after |", "|---|---|---|"]
    new_label = {int(r["question_id"]): r.get("panel_label") for r in panel}
    for q in sorted(changed):
        L.append(f"| {q} | {base_panel.get(q)} | {new_label.get(q)} |")
    L += ["", "With so few changed questions the difference is not expected to be measurable: read the table above as a "
          "description of which answers changed, not as a test."]
    (OUT / f"filter_cell_{s}.md").write_text("\n".join(L), encoding="utf-8")
    (OUT / f"filter_cell_{s}.json").write_text(json.dumps({"cell": a.cell, "changed": sorted(changed), "metrics": res}, default=str))
    print("\n".join(L))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n, fn in (("plan", cmd_plan), ("judge", cmd_judge), ("report", cmd_report)):
        p = sub.add_parser(n)
        p.set_defaults(fn=fn)
        p.add_argument("--cell", choices=list(BASE), required=True)
        p.add_argument("--run", required=True, help="the filter-on run file (seeded + generated)")
        p.add_argument("--changed-json", required=True)
        if n == "judge":
            p.add_argument("--max-cost-usd", type=float, required=True)
            p.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
