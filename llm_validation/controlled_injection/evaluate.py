"""Controlled-injection evaluation harness: plan, cost projection, dry-run, and (gated) execution.
Planned call counts are computed from config. NO call is made unless --execute is given AND the approval file exists
and names the stage. Judges receive only {sample_id, question_id, title, body, tags, reference, candidate}."""
from __future__ import annotations
import json, random, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
import yaml
from llm_validation.common import cache as ch, judge_adapter as ja
from llm_validation.common.reporting import ROOT

REPO = ROOT.parent
OFFICIAL_A = REPO / "llm/evaluation/results/panel_official_R1_judge-v2.3.jsonl"   # condition A, no context (CELLS['A'])


def cfg():
    return yaml.safe_load(open(ROOT / "config.yaml"))


def read_jsonl(p):
    p = Path(p)
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if p.exists() else []


def runs_for(c, stage):
    """Run numbers a stage executes. 'run3' = the third, final repetition only (runs 1-2 stay untouched in cache)."""
    return [3] if stage == "run3" else list(range(1, c["controlled_injection"]["evaluation_runs"] + 1))


def planned_calls(c, stage):
    ci = c["controlled_injection"]
    nq = ci["pilot"]["base_questions"] if stage == "pilot" else ci["base_questions"]
    if stage == "extend":
        nq = c["extension"]["additional_base_questions"]
    if stage == "run3":
        nq = c["extension"]["total_base_questions"]
    if stage == "evaluate":
        nq = ci["base_questions"] - (ci["pilot"]["base_questions"] if ci["pilot"]["enabled"] else 0)
    nj = len(c["judges"]["selected"])
    return {"base_questions": nq, "answers": nq * ci["variants_per_question"], "judges": nj, "runs": len(runs_for(c, stage)),
            "calls": nq * ci["variants_per_question"] * nj * len(runs_for(c, stage))}


def official_token_stats(judge_ids):
    """Mean prompt/completion tokens per judge and parse-failure (extra paid attempt) rate, from OFFICIAL condition-A
    records (same template, no retrieved context). Candidate lengths of the synthetic set may differ."""
    out = {}
    recs = [r for r in read_jsonl(OFFICIAL_A) if r.get("prompt_version") == "judge-v2.3"]
    for j in judge_ids:
        rs = [r for r in recs if r["judge_id"] == j and r.get("prompt_tokens")]
        out[j] = {"n": len(rs), "prompt": statistics.mean(r["prompt_tokens"] for r in rs),
                  "completion": statistics.mean(r["completion_tokens"] for r in rs),
                  "extra_attempt_rate": statistics.mean(max(0, (r.get("n_paid_attempts") or 1) - 1) for r in rs)}
    return out


def projection(c, stage, pending_by_judge=None):
    p = planned_calls(c, stage)
    js = {j.judge_id: j for j in ja.judges(c["judges"]["selected"])}
    st = official_token_stats(list(js))
    per_judge, total = {}, 0.0
    for jid, j in js.items():
        n = (pending_by_judge or {}).get(jid, p["answers"] * p["runs"])
        cin = st[jid]["prompt"] / 1e6 * j.price_per_m_input; cout = st[jid]["completion"] / 1e6 * j.price_per_m_output
        base = n * (cin + cout); retry = base * st[jid]["extra_attempt_rate"]
        worst = n * 3 * (cin + 2000 / 1e6 * j.price_per_m_output)
        per_judge[jid] = {"model": j.model, "pending_calls": n, "est_input_tokens": int(n * st[jid]["prompt"]), "est_output_tokens": int(n * st[jid]["completion"]),
                          "price_in_per_m": j.price_per_m_input, "price_out_per_m": j.price_per_m_output, "price_date": j.price_date,
                          "est_cost_usd": base, "retry_overhead_usd": retry, "worst_case_usd_all_retries_max_tokens": worst, "token_stats_n": st[jid]["n"]}
        total += base
    return {"stage": stage, **p, "per_judge": per_judge, "total_est_usd": total, "total_with_retry_usd": sum(v["est_cost_usd"] + v["retry_overhead_usd"] for v in per_judge.values()),
            "total_worst_case_usd": sum(v["worst_case_usd_all_retries_max_tokens"] for v in per_judge.values()),
            "dataset_construction_api_cost_usd": 0.0, "basis": "official condition-A records (no context), judge-v2.3, run 1"}


def ds_dir():
    import os
    return REPO / "llm_validation" / "datasets" / os.environ.get("LLMVAL_DATASET", "controlled_injection")


def original_question_ids():
    return {str(r["question_id"]) for r in read_jsonl(REPO / "llm_validation/datasets/controlled_injection/base_questions.jsonl")}


def stage_samples(c, stage):
    inputs = {r["sample_id"]: r for r in read_jsonl(ds_dir() / "judge_inputs.jsonl")}
    pilot_q = {str(r["question_id"]) for r in read_jsonl(ROOT.parent / c["paths"]["pilot_questions"])}
    rows = list(inputs.values())
    if stage == "orig":
        rows = [r for r in rows if str(r["question_id"]) in original_question_ids()]
    elif stage == "extend":
        rows = [r for r in rows if str(r["question_id"]) not in original_question_ids()]
    elif stage == "pilot":
        rows = [r for r in rows if str(r["question_id"]) in pilot_q]
    elif stage == "evaluate" and c["controlled_injection"]["pilot"]["enabled"]:
        rows = [r for r in rows if str(r["question_id"]) not in pilot_q]
    random.Random(c["experiment"]["random_seed"]).shuffle(rows)      # reproducible evaluation order
    return rows


def plan(c, stage, root=None):
    root = Path(root or ROOT.parent / c["paths"]["results_root"])
    rows = stage_samples(c, stage)
    tasks, cached = [], 0
    for jd in ja.judges(c["judges"]["selected"]):
        for run in runs_for(c, stage):
            done = ch.load_done(ch.run_file(root, run, jd.judge_id))
            for r in rows:
                messages, _ = ja.build({k: r[k] for k in ja.INPUT_FIELDS})
                key = ch.cache_key(r["sample_id"], jd.model, run, ja.JUDGE_VERSION, ch.input_hash(messages), ja.model_config(jd))
                if key in done: cached += 1
                else: tasks.append((r, jd, run, key))
    return tasks, cached


def approved(c, stage) -> bool:
    f = ROOT.parent / c["execution"]["approval_file"]
    return f.exists() and stage in f.read_text().split()


def execute(c, stage, max_cost_usd, make_clients=None, root=None, log=print):
    if not approved(c, stage):
        raise PermissionError(f"paid execution of stage '{stage}' needs the approval file {c['execution']['approval_file']} naming the stage; it is created by the user only")
    root = Path(root or ROOT.parent / c["paths"]["results_root"])
    tasks, cached = plan(c, stage, root)
    proj = projection(c, stage, {jd.judge_id: sum(1 for t in tasks if t[1].judge_id == jd.judge_id) for jd in ja.judges(c["judges"]["selected"])})
    if proj["total_worst_case_usd"] > max_cost_usd:
        raise RuntimeError(f"worst-case cost {proj['total_worst_case_usd']:.2f} USD exceeds --max-cost-usd {max_cost_usd}")
    clients = (make_clients or ja.jp.make_clients)(ja.judges(c["judges"]["selected"]))
    spent = 0.0; n_done = 0
    def one(t):
        r, jd, run, key = t
        rec, msgs = ja.call({k: r[k] for k in ja.INPUT_FIELDS}, jd, clients[jd.judge_id], run)
        rec.update({"cache_key": key, "validation_run": run, "validation_stage": stage, "input_sha256": ch.input_hash(msgs), "sample_id": r["sample_id"]})
        p = ch.run_file(root, run, jd.judge_id); p.parent.mkdir(parents=True, exist_ok=True)
        ja.jp.append_jsonl(p, rec); return rec
    with ThreadPoolExecutor(c["execution"]["concurrency"]) as ex_:
        futs = [ex_.submit(one, t) for t in tasks]
        for fu in as_completed(futs):
            rec = fu.result(); n_done += 1; spent += rec.get("estimated_cost_usd") or 0.0
            if n_done % 20 == 0: log(f"[{n_done}/{len(tasks)}] spent ~{spent:.3f} USD")
    return {"executed": n_done, "cached": cached, "spent_usd": spent}


def prepared_projection(c, stage):
    """Cost from the ACTUAL rendered prompts of the frozen dataset. Input tokens = tiktoken(cl100k) count of the rendered
    messages x a per-judge calibration ratio (provider prompt_tokens / tiktoken count) measured on official condition-A
    prompts; output tokens = mean official completion tokens per judge (condition A). Estimate, not a quote."""
    import tiktoken, os
    enc = tiktoken.get_encoding("cl100k_base")
    tok = lambda msgs: sum(len(enc.encode(m["content"])) for m in msgs)
    rows = stage_samples(c, stage)
    sizes = [tok(ja.build({k: r[k] for k in ja.INPUT_FIELDS})[0]) for r in rows]
    # calibration on official A items (first 8 items per judge)
    from llm_validation.common import existing_analysis_adapter as ad
    from _judge_common import html_to_text, load_question_bodies
    from dotenv import load_dotenv; load_dotenv(REPO / ".env")
    js = ja.judges(c["judges"]["selected"]); sp = ja.spec()
    items, tasks, prepared, official = ad.jc.build_cell("A", sp, js, 8)
    ratio = {}
    for jd in js:
        rr = [official[(it["item_id"], jd.model)]["prompt_tokens"] / tok(m) for it, j, m in tasks if j.judge_id == jd.judge_id]
        ratio[jd.judge_id] = sum(rr) / len(rr)
    st = official_token_stats([j.judge_id for j in js]); nruns = len(runs_for(c, stage))
    out, tot, totr, totw = {}, 0.0, 0.0, 0.0
    for jd in js:
        n = len(rows) * nruns; tin = sum(sizes) * nruns * ratio[jd.judge_id]; tout = n * st[jd.judge_id]["completion"]
        cost = tin / 1e6 * jd.price_per_m_input + tout / 1e6 * jd.price_per_m_output
        retry = cost * st[jd.judge_id]["extra_attempt_rate"]; worst = n * 3 * (tin / n / 1e6 * jd.price_per_m_input + 2000 / 1e6 * jd.price_per_m_output)
        out[jd.judge_id] = {"model": jd.model, "pending_calls": n, "est_input_tokens": int(tin), "est_output_tokens": int(tout), "price_in_per_m": jd.price_per_m_input,
                            "price_out_per_m": jd.price_per_m_output, "price_date": jd.price_date, "tiktoken_calibration_ratio": round(ratio[jd.judge_id], 3),
                            "est_cost_usd": cost, "retry_overhead_usd": retry, "worst_case_usd": worst}
        tot += cost; totr += cost + retry; totw += worst
    return {"stage": stage, "answers": len(rows), "calls": len(rows) * nruns * len(js), "per_judge": out, "total_est_usd": tot, "total_with_retry_usd": totr, "total_worst_case_usd": totw}
