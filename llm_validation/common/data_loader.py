"""Loads the existing judge results as label arrays. Read-only. Y[unit][group] -> int8 (runs, items); qids sorted.
Also loads the raw per-judge records of the existing runs for parity checks (messages_sha256 per item and judge)."""
from __future__ import annotations
import json
from collections import defaultdict
from llm_validation.common import existing_analysis_adapter as ad

ex, jc = ad.ex, ad.jc
UNITS, JUDGES, CELLS, RUNS = ex.UNITS, ex.JUDGES, ex.CELLS, ex.RUNS


def load_existing():
    """Same loader as the original analysis (asserts that every judge has a label for every item and run)."""
    return ex.load_arrays()


def raw_records(run: int, cell: str):
    p = (ad.REPO / jc.CELLS[cell][1]) if run == 1 else jc.out_path(run, cell)
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def parity_report():
    """For every (cell, judge, question): are prompt hash, prompt version, model, temperature, max_tokens, response
    format and extra_body identical across runs 1-3? Returns counts of items compared / differing."""
    out = {}
    for cell in CELLS:
        by = defaultdict(dict)
        for run in RUNS:
            for r in raw_records(run, cell):
                if r.get("prompt_version") != "judge-v2.3" or not r.get("parse_ok") or r.get("call_failed"):
                    continue
                by[(r["judge_id"], r["question_id"])][run] = (r["messages_sha256"], r["prompt_version"], r["judge_model"],
                                                              r["temperature"], r["max_tokens"],
                                                              json.dumps(r["request_response_format"], sort_keys=True),
                                                              json.dumps(r["request_extra_body"], sort_keys=True))
        cmp_ = diff = 0
        for k, d in by.items():
            if len(d) >= 2:
                cmp_ += 1
                diff += len(set(d.values())) > 1
        out[cell] = {"items_compared": cmp_, "items_with_any_difference": diff}
    return out
