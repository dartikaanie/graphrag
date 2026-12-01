# sumber: llm/evaluation/official_report.py, baris 104-139, commit bd64767; llm/evaluation/official_report.py, baris 142-151, commit bd64767; llm/evaluation/official_report.py, baris 469-475, commit bd64767; llm/evaluation/official_report.py, baris 478-490, commit bd64767; llm/latency_report.py, baris 34-47, commit 1b01a38; llm/latency_report.py, baris 50-55, commit 1b01a38; llm/latency_report.py, baris 58-61, commit 1b01a38
def claim_stats(records: list[dict]) -> dict:
    """From usable, attempted judge records: unverifiable-claim share and the faithfulness / citation-support
    aggregates. Denominators (docs/OFFICIAL_RUN_MATRIX.md):
      unverifiable  = UNVERIFIABLE claims / all claims
      faithfulness  = claims with supported_by_context == YES / claims with a YES or NO value (micro, over claims);
                      macro = mean over answers of the same ratio (answers with >= 1 rated claim)
      citation_sup. = cited claims with cited_item_supports == YES / cited claims with a YES or NO value
    Claims with a null value are left out of the denominator, never imputed."""
    n_claims = n_unv = f_yes = f_n = c_yes = c_n = 0
    f_macro, c_macro = [], []
    for r in records:
        if is_unusable(r) or not r.get("answer_attempted"):
            continue
        fy = fn = cy = cn = 0
        for cl in r.get("claims") or []:
            n_claims += 1
            n_unv += str(cl.get("verdict", "")).upper() == "UNVERIFIABLE"
            sup = str(cl.get("supported_by_context") or "").upper()
            if sup in ("YES", "NO"):
                fn += 1
                fy += sup == "YES"
            cs = str(cl.get("cited_item_supports") or "").upper()
            if cs in ("YES", "NO"):
                cn += 1
                cy += cs == "YES"
        f_yes, f_n, c_yes, c_n = f_yes + fy, f_n + fn, c_yes + cy, c_n + cn
        if fn:
            f_macro.append(fy / fn)
        if cn:
            c_macro.append(cy / cn)
    mean = lambda xs: round(sum(xs) / len(xs), 4) if xs else None  # noqa: E731
    return {"n_claims": n_claims, "n_unverifiable": n_unv, "unverifiable_share": _ratio(n_unv, n_claims),
            "faithfulness": {"micro": _ratio(f_yes, f_n), "n_claims_rated": f_n, "macro": mean(f_macro),
                             "n_answers": len(f_macro)},
            "citation_support": {"micro": _ratio(c_yes, c_n), "n_claims_cited": c_n, "macro": mean(c_macro),
                                 "n_answers": len(c_macro)}}

def pool_claim_stats(per_judge: dict) -> dict:
    """Pool the three judges' claim counts (they judge the same answers, each with their own claim list)."""
    n_claims = sum(v["n_claims"] for v in per_judge.values())
    n_unv = sum(v["n_unverifiable"] for v in per_judge.values())
    out = {"n_claims": n_claims, "n_unverifiable": n_unv, "unverifiable_share": _ratio(n_unv, n_claims)}
    for key, num_key in (("faithfulness", "n_claims_rated"), ("citation_support", "n_claims_cited")):
        den = sum(v[key][num_key] for v in per_judge.values())
        num = sum((v[key]["micro"] or 0) * v[key][num_key] for v in per_judge.values())
        out[key] = {"micro": round(num / den, 4) if den else None, num_key: den}
    return out

def latency_section(answers: list[dict], sec_per_answer, condition: str) -> dict:
    """Per-answer latencies (record schema r3): end-to-end (retrieval + generation) and generation only."""
    return {"end_to_end_sec": _pcts([a.get("end_to_end_latency_sec") for a in answers]),
            "generation_sec": _pcts([a.get("generation_latency_sec") for a in answers]),
            "retrieval_sec": _pcts([a.get("retrieval_latency_sec") for a in answers]),
            "run_duration_per_answer_sec": sec_per_answer,
            "schema_r3_answers": sum(1 for a in answers if a.get("end_to_end_latency_sec") is not None)}

def nf3(answers: list[dict], sec_per_answer, condition: str) -> dict:
    """NF3 = p95 of per-answer end-to-end latency, Condition C, target <= 15 s. Records without the r3 timing
    (archived runs) fall back to run duration / answers, labelled as a fallback (no p95 is possible from it)."""
    e2e = [a.get("end_to_end_latency_sec") for a in answers]
    applies = condition == NF3_CONDITION
    if answers and all(x is not None for x in e2e):
        p95 = _pcts(e2e)["p95"]
        return {"method": "p95 of end_to_end_latency_sec (per answer, schema r3)", "fallback": False,
                "value_sec": p95, "target_sec": NF3_TARGET_SEC, "nf3_applies": applies,
                "meets": (p95 <= NF3_TARGET_SEC) if applies else None}
    return {"method": "FALLBACK: run duration / answers (records without per-answer end-to-end timing)",
            "fallback": True, "value_sec": sec_per_answer, "target_sec": NF3_TARGET_SEC, "nf3_applies": applies,
            "meets": None}

def read_latencies(paths) -> dict[str, dict[str, list[float]]]:
    """{condition: {"retrieval": [...], "total": [...]}} from the [latency] lines of the given logs."""
    out: dict[str, dict[str, list[float]]] = {}
    for path in paths:
        for line in Path(path).read_text(errors="replace").splitlines():
            m = LINE.search(line)
            if not m:
                continue
            bucket = out.setdefault(m["cond"], {"retrieval": [], "total": []})
            for key in ("retrieval", "total"):
                value = _num(m[key])
                if value is not None:
                    bucket[key].append(value)
    return out

def percentile(values: list[float], q: float) -> float:
    xs = sorted(values)
    pos = (len(xs) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)

def summarize(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "p50": None, "p95": None, "max": None}
    return {"n": len(values), "p50": percentile(values, 0.5), "p95": percentile(values, 0.95), "max": max(values)}
