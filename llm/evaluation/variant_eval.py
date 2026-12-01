"""Hallucination of the retrieval variants `join` (no graph) and `c_noexp` (2 hops, no expansion), reusing what exists.

    python3 llm/evaluation/variant_eval.py plan                      # counts and projected cost, nothing is called
    python3 llm/evaluation/variant_eval.py generate                  # OpenAI: answers for the contexts no judged cell has
    python3 llm/evaluation/variant_eval.py judge --max-cost-usd X    # DeepInfra panel-v2 / judge-v2.3 on those answers only
    python3 llm/evaluation/variant_eval.py report                    # paired bootstrap against B, B-Acc, C-Acc

A variant's question is REUSED when its ordered answer ids equal the context of a cell that was already generated and judged
(B, B-Acc, C-Acc, C-Acc+Vote): the prompt is the same, so that cell's answer and panel label are taken. Every other question
(unique question + context) gets one generation (same prompt builder, model and call as B / C) and one judge-v2.3 panel
judgement (same three judges, same prompt, same parser). Exploratory analysis: nothing is registered as an official/main run;
the DeepInfra spend is booked in the ledger under the label `exploratory`.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO_ROOT):
    sys.path.insert(0, str(_p))

OUT = REPO_ROOT / "results" / "variant_eval"
VARIANTS = ("join", "c_noexp")
CELLS = ["B", "B-Acc", "C-Acc", "C-Acc+Vote"]
MODEL = "gpt-4o-mini"


def _specs():
    import six_cell_table as st
    return st.load_specs(str(REPO_ROOT / "results/six_cell_table/specs_bacc.json"))


def _ctx_of(rec):
    return tuple(int(i["answer_id"]) for i in rec["retrieved_context"])


def build_plan():
    """{variant: {question_id: {'ids', 'items', 'reuse': cell or None}}} and the unique new contexts."""
    import main_cells_report as mcr
    specs = _specs()
    cell_ctx = {c: {int(r["question_id"]): _ctx_of(r) for r in mcr._read(specs[c]["run_file"])} for c in CELLS}
    plan, new = {}, {}
    for v in VARIANTS:
        plan[v] = {}
        for line in open(REPO_ROOT / "results/graph_variants/test" / f"{v}.jsonl", encoding="utf-8"):
            r = json.loads(line)
            q, ids = int(r["question_id"]), tuple(int(i["answer_id"]) for i in r["retrieved_context"])
            reuse = next((c for c in CELLS if cell_ctx[c].get(q) == ids), None)
            plan[v][q] = {"ids": ids, "items": r["retrieved_context"], "reuse": reuse}
            if reuse is None:
                new.setdefault((q, ids), r["retrieved_context"])
    return plan, new


def item_id(q, ids):
    return f"VAR:{q}:{abs(hash(ids)) % 10**8:08d}" if False else f"VAR:{q}:" + "-".join(str(i) for i in ids)


def cmd_plan(_a):
    plan, new = build_plan()
    for v in VARIANTS:
        n = sum(1 for x in plan[v].values() if x["reuse"] is None)
        print(f"{v}: {len(plan[v])} questions, reused {len(plan[v]) - n}, new {n}")
    print(f"unique new generations: {len(new)}; judge calls {3 * len(new)}")
    print("projected: generation ~$%.3f, judge ~$%.3f" % (len(new) * 0.21 / 384, len(new) * 3 * 1.3737 / 1152))
    return 0


def _sample_rows():
    import duckdb
    from llm.b_rag import b_condition_b_rag as b
    b.log = lambda *a, **k: None
    qp, ap = os.getenv("QUESTIONS_PARQUET"), os.getenv("ANSWERS_PARQUET")
    con = duckdb.connect()
    cand = b.filter_by_token_limit(b.get_candidate_questions(con, qp, ap, 384 * 4, 42))
    from llm.sample_split import sample_questions_split, verify_sample
    df = sample_questions_split(cand, 384, 42, "test")
    verify_sample(df["Id"], "test", 384)
    acc = b.get_accepted_answers(con, ap, df["AcceptedAnswerId"].dropna().unique().tolist())
    df = df.merge(acc, on="AcceptedAnswerId", how="left").dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)
    return {int(r["Id"]): r for _, r in df.iterrows()}


def cmd_generate(_a):
    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    from llm.b_rag import b_condition_b_rag as b
    from llm.client_factory import get_llm_client
    from llm.prompts import build_rag_messages
    from sentence_transformers import SentenceTransformer
    plan, new = build_plan()
    rows = _sample_rows()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "generated.jsonl"
    done = {json.loads(l)["item_id"] for l in open(path)} if path.exists() else set()
    client, call_fn = get_llm_client("openai", MODEL, log=lambda *a, **k: None, with_meta=True)
    embed = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    with open(path, "a", encoding="utf-8") as f:
        for n, ((q, ids), items) in enumerate(sorted(new.items()), start=1):
            iid = item_id(q, ids)
            if iid in done:
                continue
            row = rows[q]
            retrieved = [dict(i) for i in items]
            messages = build_rag_messages(row["Title"], row["Body"], row["Tags"], retrieved, require_citation=True, require_grounding=True)
            res = call_fn(client, messages, MODEL)
            ans = res["content"]
            has_c, cited, has_v, valid = b.extract_citations(ans, retrieved)
            rec = {"item_id": iid, "question_id": q, "title": row["Title"], "tags": row["Tags"],
                   "ground_truth_answer": row["AcceptedAnswerBody"], "retrieved_context": retrieved, "llm_answer": ans,
                   "cosine_similarity": b.compute_similarity(embed, ans, row["AcceptedAnswerBody"]),
                   "has_valid_citation": has_v, "usage_full": res.get("usage_full"), "request_params": res.get("request_params"),
                   "response_model": res.get("response_model"), "finish_reason": res.get("finish_reason")}
            f.write(json.dumps(rec, default=str) + "\n")
            f.flush()
            print(f"  generated {n}/{len(new)} q={q}", flush=True)
            time.sleep(0.3)
    return 0


def _judge_items():
    from judge_panel import item_id_of
    from llm_judge_hallucination_v2_1 import format_tags
    items = []
    for line in open(OUT / "generated.jsonl", encoding="utf-8"):
        r = json.loads(line)
        items.append({"item_id": r["item_id"], "run_id": "VAR", "condition": "B", "run_label": "B-grounded",
                      "source_file": str(OUT / "generated.jsonl"), "question_id": r["question_id"], "title": r["title"],
                      "tags": format_tags(r["tags"]), "ground_truth_answer_html": r["ground_truth_answer"] or "",
                      "candidate": r["llm_answer"] or "", "retrieved_context": r["retrieved_context"], "config_hash": "variant_eval"})
    return items


def cmd_judge(a):
    from dotenv import load_dotenv
    load_dotenv(REPO_ROOT / ".env")
    import judge_panel as jp
    from _judge_common import html_to_text, load_question_bodies
    from judge_panel_config import PANELS
    from llm import run_registry as rr
    judges, panel_id = PANELS["panel-v2"], "panel-v2"
    spec = jp.judge_version_spec("judge-v2.3")
    items = _judge_items()
    out = OUT / "judge_records.jsonl"
    done_records = jp.read_jsonl(out) if out.exists() else []
    done = {jp.cache_key(r) for r in done_records}
    bodies = {q: html_to_text(b) for q, b in load_question_bodies(os.getenv("QUESTIONS_PARQUET"), sorted({i["question_id"] for i in items})).items()}
    tasks, prepared, n_cached = jp.plan_tasks(items, bodies, done, spec, judges)
    proj = jp.project_cost(tasks, [r for r in done_records if r.get("prompt_version") == spec.prompt_version], spec.max_tokens, judges, [])
    remaining = rr.deepinfra_remaining(rr.load())
    print(f"[plan] {len(items)} items x {len(judges)} judges: {len(tasks)} calls, {n_cached} cached; projected ${proj['total_usd']:.4f} "
          f"(worst case ${proj['worst_case_with_retries_usd']:.4f}); cap ${a.max_cost_usd}; ledger remaining ${remaining:.4f}")
    if proj["total_usd"] > a.max_cost_usd or proj["total_usd"] > remaining:
        print("[ABORT] projection above the cap or the remaining ledger")
        return 2
    if a.dry_run:
        return 0
    jp.reconcile_ledger(out, "exploratory", print) if out.exists() else None
    measured = {}
    budget = jp.BudgetGuard(a.max_cost_usd, spec.max_tokens, lambda msgs: sum(len(m["content"]) for m in msgs) / jp.CHARS_PER_TOKEN_EST)
    jp.run_tasks(tasks, prepared, jp.make_clients(judges), out, 6, spec=spec, panel_id=panel_id, budget=budget,
                 record_extra={"exploratory": "variant_eval"}) if tasks else None
    jp.reconcile_ledger(out, "exploratory", print)
    recs = jp.read_jsonl(out)
    panel = jp.build_panel_records(items, [r for r in recs if r["item_id"] in {i["item_id"] for i in items}], spec.prompt_version, judges, panel_id)
    with open(OUT / "judge_panel.jsonl", "w") as f:
        for p in panel:
            f.write(json.dumps(p) + "\n")
    miss = [p for p in panel if p.get("panel_label") in (None, "incomplete", "unresolved")]
    print(f"[done] panel records {len(panel)}; incomplete/unresolved {len(miss)}; budget skipped {budget.n_skipped}")
    return 0


def cmd_report(a):
    import main_cells_report as mcr
    import official_report as orp
    import six_cell_table as st
    plan, new = build_plan()
    specs = _specs()
    base_units = {c: st.cell_units(specs[c]) for c in CELLS}
    gen = {json.loads(l)["item_id"]: json.loads(l) for l in open(OUT / "generated.jsonl")}
    recs = [json.loads(l) for l in open(OUT / "judge_records.jsonl")]
    by_item = {}
    for r in recs:
        by_item.setdefault(r["item_id"], []).append(r)
    keys = ("halluc_excl_abstain", "halluc_abstain_failed", "abstain_rate", "faithfulness", "citation_support")
    units = {c: {k: base_units[c][k] for k in keys} for c in ("B", "B-Acc", "C-Acc")}
    for v in VARIANTS:
        u = {k: {} for k in keys}
        for q, x in plan[v].items():
            if x["reuse"]:
                for k in keys:
                    if q in base_units[x["reuse"]][k]:
                        u[k][q] = base_units[x["reuse"]][k][q]
            else:
                iid = item_id(q, x["ids"])
                nu = st._hall_units([{"question_id": q}], [dict(r, question_id=q) for r in by_item.get(iid, [])])
                for k in keys:
                    u[k][q] = nu[k][q]
        units[v] = u
    labels = {"join": "join (no graph)", "c_noexp": "2 hops, no expansion"}
    L = ["# Variants join and c_noexp: hallucination", "", "Paired bootstrap, 10 000 resamples, seed 42; difference = variant minus reference.",
         "", "| Metric | Cell | value | minus B | minus B-Acc | minus C-Acc |", "|---|---|---|---|---|---|"]
    for k in keys:
        pct = True
        for c in ("B", "B-Acc", "C-Acc", "join", "c_noexp"):
            val = st._ratio(units[c][k], sorted(units[c][k]))
            cols = []
            for ref in ("B", "B-Acc", "C-Acc"):
                if c == ref:
                    cols.append("-")
                else:
                    r = st.paired_bootstrap(units[c][k], units[ref][k], 10000)
                    cols.append("n/a" if not r else "%+.1f (%+.1f..%+.1f)" % (100 * r["diff"], 100 * r["ci_low"], 100 * r["ci_high"]))
            L.append(f"| {k} | {labels.get(c, c)} | {100 * val:.1f} % | " + " | ".join(cols) + " |")
    n_new = {v: sum(1 for x in plan[v].values() if x["reuse"] is None) for v in VARIANTS}
    L += ["", f"New generations: join {n_new['join']}, c_noexp {n_new['c_noexp']} questions (unique contexts {len(new)}); "
          "all other questions reuse the answer and panel label of the identical context in B, B-Acc, C-Acc or C-Acc+Vote."]
    (OUT / "variant_eval.md").write_text("\n".join(L))
    print("\n".join(L))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n, fn in (("plan", cmd_plan), ("generate", cmd_generate), ("judge", cmd_judge), ("report", cmd_report)):
        p = sub.add_parser(n)
        p.set_defaults(fn=fn)
        if n == "judge":
            p.add_argument("--max-cost-usd", type=float, required=True)
            p.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
