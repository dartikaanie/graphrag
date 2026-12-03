"""Judge adapter: builds the judge-v2.3 request EXACTLY as the main experiment does for a no-context condition (A):
spec.prepare_judge_input(candidate, None, False) + spec.build_messages(title, body, tags, reference, candidate, prepared).
Request parameters come from the official config/functions; no top_p / seed is added. Judge inputs carry only
question text, accepted reference and candidate - never labels, categories, variants or evidence."""
from __future__ import annotations
import sys
from llm_validation.common import existing_analysis_adapter as ad  # puts llm/evaluation on sys.path

import judge_panel as jp  # noqa: E402
from judge_panel_config import PANELS  # noqa: E402

PANEL = "panel-v2"
JUDGE_VERSION = "judge-v2.3"
INPUT_FIELDS = ("sample_id", "question_id", "title", "body", "tags", "reference", "candidate")
FORBIDDEN_KEYS = ("label", "ground_truth", "variant", "category", "evidence", "severity", "v2_subtype", "expected")


def spec():
    return jp.judge_version_spec(JUDGE_VERSION)


def judges(selected=None):
    js = PANELS[PANEL]
    return [j for j in js if selected is None or j.judge_id in selected]


def check_input(rec: dict):
    bad = [k for k in rec if any(f in k.lower() for f in FORBIDDEN_KEYS)]
    if bad or set(rec) != set(INPUT_FIELDS):
        raise ValueError(f"judge input must have exactly {INPUT_FIELDS}; offending/extra keys: {sorted(set(rec) ^ set(INPUT_FIELDS))}")


def build(rec: dict):
    check_input(rec)
    s = spec()
    prepared = s.prepare_judge_input(rec["candidate"], None, False)
    messages = s.build_messages(rec["title"], rec["body"], rec["tags"], rec["reference"], rec["candidate"], prepared=prepared)
    return messages, prepared


def request_payload(judge, messages) -> dict:
    s = spec()
    req = {"model": judge.model, "messages": messages, "temperature": s.temperature, "max_tokens": s.max_tokens}
    if s.response_format:
        req["response_format"] = s.response_format
    if judge.extra_body:
        req["extra_body"] = judge.extra_body
    return req


def model_config(judge) -> dict:
    s = spec()
    return {k: v for k, v in request_payload(judge, []).items() if k != "messages"} | {"parse_version": s.parse_version, "blinding": s.blinding_version}


def call(rec: dict, judge, client, run_id: int):
    """One independent inference request through the official record builder (retries, parsing, cost fields)."""
    messages, prepared = build(rec)
    item = {"item_id": rec["sample_id"], "run_id": f"validation-run{run_id}", "question_id": rec["question_id"],
            "condition": "A", "run_label": f"controlled-injection-run{run_id}", "source_file": "llm_validation/datasets/controlled_injection/judge_inputs.jsonl"}
    return jp.judge_record(item, judge, messages, prepared, client, spec=spec(), panel_id=PANEL), messages
