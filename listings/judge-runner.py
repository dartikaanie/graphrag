# sumber: llm/evaluation/judge_panel.py, baris 291-352, commit 3fb62b1; llm/evaluation/judge_panel.py, baris 355-391, commit 3fb62b1; llm/evaluation/judge_panel.py, baris 401-404, commit 3fb62b1; llm/evaluation/judge_panel.py, baris 507-523, commit 3fb62b1; llm/evaluation/judge_panel.py, baris 622-654, commit 3fb62b1; llm/evaluation/judge_panel_aggregate.py, baris 78-113, commit 9040e20; llm/evaluation/judge_panel_aggregate.py, baris 116-123, commit 9040e20
def call_judge(client, judge: PanelJudge, messages: list[dict], has_context: bool, offered_items,
               max_retries: int = MAX_RETRIES, sleep=time.sleep, spec: JudgeVersionSpec | None = None) -> dict:
    """At most 1 + max_retries attempts; retries on a retryable API error or a parse failure. Returns the
    response/parse part of a per-judge record (call_failed / parse_ok say how it ended)."""
    spec = spec or judge_version_spec(DEFAULT_JUDGE_VERSION)
    retryable = _retryable_errors()
    attempts, last = [], None
    request = {"model": judge.model, "messages": messages, "temperature": spec.temperature,
               "max_tokens": spec.max_tokens}
    if spec.response_format:
        request["response_format"] = spec.response_format
    if judge.extra_body:
        request["extra_body"] = judge.extra_body
    for attempt in range(1, max_retries + 2):
        try:
            start = time.monotonic()
            response = client.chat.completions.create(**request)
            latency = round(time.monotonic() - start, 3)
        except retryable as e:
            attempts.append({"attempt": attempt, "error": f"{type(e).__name__}: {e}",
                             "status_code": getattr(e, "status_code", None)})
            if attempt <= max_retries:
                sleep(2 ** attempt + random.uniform(0, 1))
            continue
        except Exception as e:  # non-retryable (400, auth, ...): fail fast
            attempts.append({"attempt": attempt, "error": f"{type(e).__name__}: {e}",
                             "status_code": getattr(e, "status_code", None)})
            break
        message = response.choices[0].message.model_dump()
        usage = response.usage.model_dump() if response.usage else {}
        raw = message.get("content")
        parsed = spec.parse(raw, has_context, offered_items)
        parse_ok = not parsed.get("parse_error", False)
        last = {"message": message, "usage": usage, "raw": raw, "parsed": parsed, "parse_ok": parse_ok,
                "latency_s": latency, "response": response}
        attempts.append({"attempt": attempt, "error": None if parse_ok else "parse_error", "status_code": None,
                         "finish_reason": response.choices[0].finish_reason,
                         "completion_tokens": usage.get("completion_tokens")})
        if parse_ok or attempt > max_retries:
            break
        sleep(2 ** attempt + random.uniform(0, 1))

    if last is None:
        return {"call_failed": True, "parse_ok": False, "error": attempts[-1]["error"] if attempts else None,
                "attempts": attempts, "raw_response": None, "parsed_json": None, "finish_reason": None,
                "prompt_tokens": None, "completion_tokens": None, "usage_full": None, "latency_s": None,
                "response_model": None, "response_id": None, "reasoning_present": None,
                "normalized_fields": [], **{f: None for f in _PARSE_FIELDS}}
    resp, parsed = last["response"], last["parsed"]
    # tokens/cost of ALL successful attempts (a parse-failure retry is paid too)
    return {
        "call_failed": False, "parse_ok": last["parse_ok"], "parse_error": not last["parse_ok"],
        "error": None if last["parse_ok"] else "parse_error", "attempts": attempts,
        "raw_response": last["raw"], "parsed_json": _load_json(last["raw"]) if last["raw"] else None,
        "normalized_fields": parsed.get("normalized_fields", []) if last["parse_ok"] else [],
        **{f: (parsed.get(f) if last["parse_ok"] else None) for f in _PARSE_FIELDS},
        "finish_reason": resp.choices[0].finish_reason,
        "prompt_tokens": last["usage"].get("prompt_tokens"), "completion_tokens": last["usage"].get("completion_tokens"),
        "usage_full": last["usage"], "latency_s": last["latency_s"], "response_model": resp.model,
        "response_id": resp.id, "reasoning_present": reasoning_present(last["message"]),
        "reasoning_content_chars": len(last["message"].get("reasoning_content") or ""),
    }

def judge_record(item: dict, judge: PanelJudge, messages: list[dict], prepared: dict, client,
                 sleep=time.sleep, spec: JudgeVersionSpec | None = None, panel_id: str = PANEL_ID) -> dict:
    spec = spec or judge_version_spec(DEFAULT_JUDGE_VERSION)
    out = call_judge(client, judge, messages, prepared["has_context"], prepared["offered_items"], sleep=sleep,
                     spec=spec)
    rec = {
        "panel_id": panel_id, "item_id": item["item_id"], "run_id": item["run_id"],
        "question_id": item["question_id"], "condition": item["condition"], "run_label": item["run_label"],
        "config_hash": item.get("config_hash"), "source_file": item["source_file"],
        "judge_id": judge.judge_id, "judge_model": judge.model, "provider": judge.provider,
        "prompt_version": spec.prompt_version, "blinding_version": spec.blinding_version,
        "parse_version": spec.parse_version, "temperature": spec.temperature, "max_tokens": spec.max_tokens,
        "request_response_format": spec.response_format, "request_extra_body": judge.extra_body,
        "thinking_disabled_requested": judge.thinking_disabled,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(), "messages_sha256": _messages_sha256(messages),
        "has_context": prepared["has_context"], "n_context_items": prepared["n_context_items"],
        "citation_map": prepared["citation_map"], **out,
    }
    # thinking_disabled: requested off AND no reasoning content observed in the response
    rec["thinking_disabled"] = bool(judge.thinking_disabled and rec.get("reasoning_present") is False)
    if rec.get("reasoning_present"):
        log(f"      [WARN] {judge.judge_id}: reasoning content in the response for {item['item_id']}")
    rec["served_model_mismatch"] = (rec["response_model"] is not None
                                    and rec["response_model"] != judge.expected_served_model)
    if rec["served_model_mismatch"]:
        log(f"      [WARN] {judge.judge_id}: response.model {rec['response_model']!r} != expected "
            f"{judge.expected_served_model!r}")
    rec["hallucinated"] = derive_hallucinated({**rec, "parse_error": not rec["parse_ok"]})
    paid = [a for a in rec["attempts"] if a.get("completion_tokens") is not None]
    rec["n_paid_attempts"] = len(paid)
    rec["estimated_cost_usd"] = judge_cost_usd(judge, rec["prompt_tokens"], rec["completion_tokens"])
    if rec["estimated_cost_usd"] is not None and len(paid) > 1:  # earlier parse-failure attempts were paid too
        extra_out = sum(a["completion_tokens"] for a in paid[:-1])
        rec["estimated_cost_usd"] = round(rec["estimated_cost_usd"] + (len(paid) - 1) * rec["prompt_tokens"] / 1e6
                                          * judge.price_per_m_input + extra_out / 1e6 * judge.price_per_m_output, 8)
    rec["provider_estimated_cost_usd"] = (rec.get("usage_full") or {}).get("estimated_cost")
    return rec

def append_jsonl(path: Path, record: dict) -> None:
    with _LOCK:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

def build_panel_records(items: list[dict], judge_records: list[dict], prompt_version: str = DEFAULT_JUDGE_VERSION,
                        judges=None, panel_id: str = PANEL_ID) -> list[dict]:
    """One panel record per item. A judge without a usable record (none, or parse failure) counts as missing."""
    by = {}
    for r in judge_records:
        if r.get("panel_id") == panel_id and r.get("prompt_version") == prompt_version:
            by[(r["item_id"], r["judge_model"])] = r
    out = []
    for it in items:
        labels = {}
        for j in judges or PANEL_JUDGES:
            r = by.get((it["item_id"], j.model))
            labels[j.judge_id] = r["label"] if r and r.get("parse_ok") and not r.get("call_failed") else None
        out.append({"item_id": it["item_id"], "run_id": it["run_id"], "question_id": it["question_id"],
                    "condition": it["condition"], "run_label": it["run_label"], "prompt_version": prompt_version,
                    **aggregate_labels(labels, panel_id)})
    return out

def run_tasks(tasks: list[tuple], prepared_by_item: dict, clients: dict, out: Path, concurrency: int,
              sleep=time.sleep, spec: JudgeVersionSpec | None = None, panel_id: str = PANEL_ID,
              budget: BudgetGuard | None = None, record_extra: dict | None = None) -> list[dict]:
    """Item-major submission, so an item's three judges run concurrently (bounded by `concurrency`). With a
    budget guard, a call that could push the spend over the cap is not made (counted in budget.n_skipped)."""
    new = []

    def _one(task):
        it, j, messages = task
        held = budget.reserve(j, messages) if budget else 0.0
        if held is None:
            return None
        rec = judge_record(it, j, messages, prepared_by_item[it["item_id"]], clients[j.judge_id], sleep=sleep,
                           spec=spec, panel_id=panel_id)
        if budget:
            budget.settle(held, rec.get("estimated_cost_usd"))
        if record_extra:  # e.g. the frozen configuration a panel-v2 record was produced under
            rec.update(record_extra)
        return rec

    # as_completed, not pool.map: every finished call is written at once. With pool.map one stalled call at the head of
    # the queue held back the writing of all later (already paid) results, and killing the run lost them.
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        for fut in as_completed([pool.submit(_one, t) for t in tasks]):
            rec = fut.result()
            if rec is None:
                continue
            usable = rec["parse_ok"] and not rec["call_failed"]
            append_jsonl(out if usable else failures_path_of(out), rec)
            new.append(rec)
            log(f"  {rec['item_id']} {rec['judge_id']:<8} label={rec['label']} parse_ok={rec['parse_ok']} "
                f"finish={rec['finish_reason']} tokens={rec['prompt_tokens']}/{rec['completion_tokens']}")
    return new

def aggregate_labels(judge_labels: dict[str, str | None], panel_id: str = "panel-v1") -> dict:
    """`judge_labels`: {judge_id: label, or None for a judge with no valid result (failed call or parse error
    after retries)}. Returns the panel part of the panel record (see module docstring)."""
    for jid, lab in judge_labels.items():
        if lab is not None and lab not in VALID_JUDGE_LABELS:
            raise ValueError(f"judge {jid!r}: unknown label {lab!r}")
    valid = {jid: lab for jid, lab in judge_labels.items() if lab is not None}
    labels = list(valid.values())

    if len(judge_labels) == 3 and len(valid) == 3:
        panel_label, incomplete = _aggregate_three(labels), False
    elif len(valid) == 2:
        panel_label = _aggregate_two(labels)
        incomplete = panel_label != UNRESOLVED
    else:
        panel_label, incomplete = UNRESOLVED, False

    hallucinated = None if panel_label in (UNRESOLVED, ABSTAIN) else panel_label in HALLUCINATED_LABELS
    votes = {lab: labels.count(lab) for lab in VALID_JUDGE_LABELS if lab in labels}
    return {
        "panel_id": panel_id,
        "judge_labels": dict(judge_labels),
        "vote_breakdown": {
            "labels": votes,
            "n_valid": len(valid),
            "n_missing": len(judge_labels) - len(valid),
            "n_abstain": labels.count(ABSTAIN),
            "n_hallucinated": sum(1 for lab in labels if lab in HALLUCINATED_LABELS),
            "n_not_hallucinated": labels.count(FAKTUAL),
        },
        "panel_label": panel_label,
        "panel_hallucinated": hallucinated,
        "panel_abstain": panel_label == ABSTAIN if panel_label != UNRESOLVED else None,
        "panel_incomplete": incomplete,
        "unanimous": len(valid) == 3 and len(judge_labels) == 3 and len(set(labels)) == 1,
    }

def panel_category(panel_label: str) -> str | None:
    """Panel label -> judge_binary's 3-category scale (ABSTAIN / NOT_HALLUCINATED / HALLUCINATED);
    None for UNRESOLVED."""
    if panel_label == UNRESOLVED:
        return None
    if panel_label == ABSTAIN:
        return "ABSTAIN"
    return "HALLUCINATED" if panel_label in HALLUCINATED_LABELS else "NOT_HALLUCINATED"
