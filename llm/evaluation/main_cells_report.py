"""Run comparison of the final design (docs/DECISION_C_SCORING.md, Amendment 20): A, B, C-Acc and C-Acc+Vote ONLY.

    python3 llm/evaluation/main_cells_report.py [--out-dir results] [--allow-missing]

Writes results/main_cells_report.md and results/main_cells_report.json. Read-only; no API call.

DESCRIPTIVE ONLY (Amendment 20, section 5): raw counts and rates per label, per-judge breakdowns, and the number of questions
whose panel label changed between C-Acc and C-Acc+Vote (split by identical vs different retrieved context). There are no
significance tests, no intervals and no p-values anywhere in this file, and no other condition (no D, no C-v2) is listed. A
ctxrel triple (question, answer, text) that an earlier panel already judged is used as judged; the report says how many.

Sources, all by explicit path (no recursive search):
  * runs: the registry (official A and B-grounded; status 'main' generation runs, told apart by their own config switch);
  * hallucination + faithfulness: the per-judge files of the registry's hallucination judge entries (official, main);
  * answer relevance / context relevance: results/official_secondary_panel, results/posthoc_cv2_panel (judged triples only)
    and results/main_cells_panel/<metric>_panel_main_<cell>.jsonl.
`--allow-missing` lists a run or part that does not exist yet as "not available" instead of stopping.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[1]
for _p in (EVAL_DIR, REPO_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import official_report as orp  # noqa: E402
import secondary_panel as sp  # noqa: E402
from judge_binary import CATEGORY_ABSTAIN, CATEGORY_HALLUCINATED, CATEGORY_NOT_HALLUCINATED, category_of  # noqa: E402
from judge_panel_aggregate import aggregate_labels, panel_category  # noqa: E402

from llm import archive_paths  # noqa: E402

JUDGES = orp.JUDGES
RUN_LABELS = ("A", "B", "C-Acc", "C-Acc+Vote")
HALL_LABELS = ("FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN")
OUT_DEFAULT = REPO_ROOT / "results"


def _ratio(x, n):
    return round(x / n, 4) if n else None


def _read(path) -> list[dict]:
    p = archive_paths.resolve(path)
    if not p.exists():
        return []
    with open(p, encoding="utf-8") as f:
        out = []
        for line in f:
            if line.strip():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue  # a torn last line of a file that is still being written
        return out


def _canon(p) -> str:
    return str(archive_paths.canonical(p))


# ---------------------------------------------------------------------------
# One run: hallucination, faithfulness, answer relevance, context relevance
# ---------------------------------------------------------------------------

def hallucination_section(answers: list[dict], judge_records: list[dict]) -> dict:
    """Panel (2-of-3) labels per question, counts and rates, per-judge counts, faithfulness / citation support (micro, claims
    pooled over the judges). `judge_records` must already be limited to this run. Same rules as official_report.run_section."""
    by_q: dict = {}
    for r in judge_records:
        by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    qids = [int(a["question_id"]) for a in answers]
    per_q, judge_cats = {}, {j: [] for j in JUDGES}
    for q in qids:
        recs = by_q.get(q, {})
        cats = {j: (category_of(recs[j]) if j in recs else None) for j in JUDGES}
        labels = {j: (recs[j]["label"] if j in recs and cats[j] is not None else None) for j in JUDGES}
        agg = aggregate_labels(labels, orp.PANEL_ID)
        per_q[q] = {"label": agg["panel_label"], "category": panel_category(agg["panel_label"])}
        for j in JUDGES:
            judge_cats[j].append(cats[j])
    dist = Counter(v["label"] for v in per_q.values())
    cats = [v["category"] for v in per_q.values()]
    claims = {j: orp.claim_stats([by_q[q][j] for q in qids if j in by_q.get(q, {})]) for j in JUDGES}
    pooled = orp.pool_claim_stats(claims)
    return {
        "n": len(qids),
        "panel": {"label_counts": {**{lab: dist.get(lab, 0) for lab in HALL_LABELS},
                                   "other": sum(v for k, v in dist.items() if k not in HALL_LABELS)},
                  **orp.three_numbers(cats)},
        "per_judge": {j: {"label_counts": dict(Counter((by_q.get(q, {}).get(j) or {}).get("label", "missing") for q in qids)),
                          **orp.three_numbers(judge_cats[j])} for j in JUDGES},
        "faithfulness": {"micro_pooled": pooled["faithfulness"]["micro"], "n_claims_rated": pooled["faithfulness"]["n_claims_rated"],
                         "per_judge": {j: {"micro": claims[j]["faithfulness"]["micro"],
                                           "n_claims_rated": claims[j]["faithfulness"]["n_claims_rated"]} for j in JUDGES}},
        "citation_support": {"micro_pooled": pooled["citation_support"]["micro"],
                             "n_claims_cited": pooled["citation_support"]["n_claims_cited"],
                             "per_judge": {j: {"micro": claims[j]["citation_support"]["micro"],
                                               "n_claims_cited": claims[j]["citation_support"]["n_claims_cited"]} for j in JUDGES}},
        "unverifiable_claims": {"n_claims": pooled["n_claims"], "n_unverifiable": pooled["n_unverifiable"]},
        "per_question": per_q,
    }


def answers_section(answers: list[dict]) -> dict:
    cited = [a.get("has_valid_citation") for a in answers if a.get("has_valid_citation") is not None]
    return {"n": len(answers), "answers_with_valid_citation": sum(1 for c in cited if c), "citation_flag_present": len(cited)}


def secondary_section(metric: str, run_file, cond: str, record_files, items_by_question: dict | None = None) -> dict:
    """Answer relevance (ansrel) or context relevance (ctxrel) of one run from the stored per-judge records. Judged-triple reuse
    is implicit: the records of ALL given files are searched by key."""
    runs = {cond: (cond, str(run_file))}
    expected = sp.expected_keys(metric, runs)
    recs = [r for f in record_files for r in sp.sm._read_tolerant(Path(f)) if sp.key_of(r, metric) in expected]
    seen, uniq = set(), []
    for r in recs:  # a triple judged in several files counts once per judge
        k = (sp.key_of(r, metric), r.get("judge_id"))
        if k not in seen and r.get("parse_ok") and r.get("label") is not None:
            seen.add(k)
            uniq.append(r)
    panel = sp.build_panel_records(metric, uniq, expected)
    summ = sp.summarize(metric, panel, uniq)
    out = {"n_keys": summ["n_keys"], "n_decided": summ["n_decided"], "n_without_panel_label": summ["n_incomplete"] + summ["n_unresolved"],
           "panel_label_counts": summ["panel_labels"], "panel_mean_score": summ["panel_mean_score"], "per_judge": summ["per_judge"]}
    if metric == "ctxrel" and items_by_question is not None:
        rel = {tuple(p["key"]) for p in panel if p["panel_label"] == "RELEVANT"}
        out["questions"] = len(items_by_question)
        out["questions_with_a_relevant_item"] = sum(1 for keys in items_by_question.values() if any(k in rel for k in keys))
        out["share_questions_with_a_relevant_item"] = _ratio(out["questions_with_a_relevant_item"], out["questions"])
    return out


def ctx_items_by_question(run_file) -> dict:
    import llm_judge_context_relevance_v1 as cx

    by_q: dict = {}
    for it in cx.load_items([str(run_file)], None):
        by_q.setdefault(it["question_id"], set()).add((it["question_id"], it["answer_id"], it["text_hash"]))
    return by_q


# ---------------------------------------------------------------------------
# C-Acc vs C-Acc+Vote: changed labels, split by context
# ---------------------------------------------------------------------------

def context_ids(record: dict) -> list:
    return [int(i["answer_id"]) for i in record.get("retrieved_context") or []]


def compare_changed(answers_a: list[dict], per_q_a: dict, answers_b: list[dict], per_q_b: dict) -> dict:
    """Counts only. `a` and `b` are the two runs (C-Acc, C-Acc+Vote). Strata by the retrieved context of the question:
    identical = same answer ids in the same order. Changed = the panel label differs."""
    ra = {int(a["question_id"]): a for a in answers_a}
    rb = {int(a["question_id"]): a for a in answers_b}
    qids = sorted(set(ra) & set(rb) & set(per_q_a) & set(per_q_b))
    strata = {"all": [], "identical_context": [], "different_context": []}
    overlaps = []
    for q in qids:
        ia, ib = context_ids(ra[q]), context_ids(rb[q])
        overlaps.append(len(set(ia) & set(ib)) / max(len(ia), len(ib), 1))
        strata["all"].append(q)
        strata["identical_context" if ia == ib else "different_context"].append(q)
    out = {"n_questions_in_both": len(qids), "mean_top5_overlap": round(sum(overlaps) / len(overlaps), 4) if overlaps else None,
           "identical_context_as_set": sum(1 for q in qids if set(context_ids(ra[q])) == set(context_ids(rb[q])))}
    for name, qs in strata.items():
        la, lb = [per_q_a[q]["label"] for q in qs], [per_q_b[q]["label"] for q in qs]
        changed = [q for q, x, y in zip(qs, la, lb) if x != y]
        out[name] = {"n": len(qs), "changed_label": len(changed), "unchanged_label": len(qs) - len(changed),
                     "label_counts_c_acc": {k: Counter(la).get(k, 0) for k in HALL_LABELS},
                     "label_counts_c_acc_vote": {k: Counter(lb).get(k, 0) for k in HALL_LABELS},
                     "transitions": {f"{x} -> {y}": n for (x, y), n in sorted(Counter(zip(la, lb)).items()) if x != y},
                     "changed_question_ids": changed}
    return out


# ---------------------------------------------------------------------------
# Assembling the report
# ---------------------------------------------------------------------------

def build_report(specs: dict, allow_missing: bool = False) -> dict:
    """specs: label -> {"cond", "run_file", "hall_files": [..], "ansrel_files": [..], "ctxrel_files": [..]} for the labels in
    RUN_LABELS that exist. A label without a spec is listed as not available (only with allow_missing)."""
    unknown = set(specs) - set(RUN_LABELS)
    if unknown:
        raise ValueError(f"only {RUN_LABELS} may appear in this report, got {sorted(unknown)}")
    runs, per_q = {}, {}
    for label in RUN_LABELS:
        spec = specs.get(label)
        if spec is None:
            if not allow_missing:
                raise ValueError(f"{label}: no run found (use --allow-missing to list it as not available)")
            runs[label] = {"available": False}
            continue
        answers = _read(spec["run_file"])
        target = _canon(spec["run_file"])
        hall_recs = [r for f in spec.get("hall_files", []) for r in _read(f)
                     if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
                     and _canon(r.get("source_file", "")) == target]
        entry = {"available": True, "run_file": str(spec["run_file"]), "n": len(answers), "answers": answers_section(answers)}
        if hall_recs:
            h = hallucination_section(answers, hall_recs)
            per_q[label] = h.pop("per_question")
            entry["hallucination_faithfulness"] = h
        else:
            entry["hallucination_faithfulness"] = None
        ans_files = [f for f in spec.get("ansrel_files", []) if archive_paths.resolve(f).exists()]
        entry["answer_relevance"] = secondary_section("ansrel", spec["run_file"], spec["cond"], ans_files) if ans_files else None
        if spec["cond"] == "A":
            entry["context_relevance"] = {"not_applicable": "condition A has no retrieved context"}
        else:
            ctx_files = [f for f in spec.get("ctxrel_files", []) if archive_paths.resolve(f).exists()]
            entry["context_relevance"] = (secondary_section("ctxrel", spec["run_file"], spec["cond"], ctx_files,
                                                            ctx_items_by_question(spec["run_file"])) if ctx_files else None)
        runs[label] = entry
    comparison = None
    if "C-Acc" in per_q and "C-Acc+Vote" in per_q:
        comparison = compare_changed(_read(specs["C-Acc"]["run_file"]), per_q["C-Acc"],
                                     _read(specs["C-Acc+Vote"]["run_file"]), per_q["C-Acc+Vote"])
    return {"title": "Run comparison: A, B, C-Acc, C-Acc+Vote (descriptive; Amendment 20)", "runs": runs,
            "c_acc_vs_c_acc_vote": comparison,
            "notes": ["Descriptive only: raw counts and rates; nothing is tested or estimated.",
                      "Panel label = 2-of-3 of the three judges (panel-v2, judge-v2.3). Rates 'excluding ABSTAIN' drop ABSTAIN answers from "
                      "the denominator; 'ABSTAIN as failure' counts them as hallucinated.",
                      "Faithfulness / citation support are micro rates: supported claims / rated claims, pooled over the three judges.",
                      "Context relevance uses every (question, answer, text) triple judged in the official, earlier post-hoc or main-cell "
                      "panels; 'without panel label' counts triples no panel has judged yet."]}


# ---------------------------------------------------------------------------
# Registry-based specs and markdown
# ---------------------------------------------------------------------------

def _first_config(path) -> dict:
    for r in _read(path):
        return r.get("config") or {}
    return {}


def specs_from_registry(reg: dict | None = None) -> dict:
    from llm import run_registry as rr

    reg = reg if reg is not None else rr.load()
    entries = reg["runs"]
    gens = [e for e in entries if e["kind"] == "generation"]
    hall_files = [e["files"]["output"] for e in entries
                  if e["kind"] == "judge" and e["status"] in (rr.STATUS_OFFICIAL, rr.STATUS_MAIN) and "output" in (e.get("files") or {})]
    hall_files = sorted(set(hall_files))
    sec_dir_off, sec_dir_post, sec_dir_main = sp.OUT_DIR, sp.POSTHOC_DIR, sp.MAIN_DIR

    def sec(metric, cell=None):
        files = [sp.out_paths(metric)["records"], sp.out_paths(metric, tag="posthoc")["records"]]
        files += [p for p in sorted(sec_dir_main.glob(f"{metric}_panel_main_*.jsonl"))
                  if not p.name.endswith(("_panel.jsonl", "_failures.jsonl"))]
        return files

    specs: dict = {}

    def add(label, cond, e):
        specs[label] = {"cond": cond, "run_file": e["files"]["output"], "hall_files": hall_files,
                        "ansrel_files": sec("ansrel"), "ctxrel_files": sec("ctxrel")}

    a = [e for e in gens if e["status"] == rr.STATUS_OFFICIAL and e["condition"] == "A"]
    b = [e for e in gens if e["status"] == rr.STATUS_OFFICIAL and e["condition"] == "B" and e.get("grounding")]
    if len(a) == 1:
        add("A", "A", a[0])
    if len(b) == 1:
        add("B", "B", b[0])
    for e in (g for g in gens if g["status"] == rr.STATUS_MAIN and g["condition"] == "C"):
        cfg = _first_config(e["files"]["output"])
        if cfg.get("vote_trust") and not cfg.get("binary_trust"):
            add("C-Acc+Vote", "C", e)
        elif cfg.get("binary_trust") and not cfg.get("vote_trust"):
            add("C-Acc", "C", e)
    return specs


def _pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def to_markdown(rep: dict) -> str:
    runs = rep["runs"]
    cols = list(RUN_LABELS)

    def row(name, f):
        cells = []
        for c in cols:
            r = runs[c]
            try:
                cells.append(f(r) if r.get("available") else "not available")
            except (TypeError, KeyError):
                cells.append("not available")
        return f"| {name} | " + " | ".join(str(x) for x in cells) + " |"

    def hf(r, *path):
        x = r["hallucination_faithfulness"]
        for p in path:
            x = x[p]
        return x

    lines = [f"# {rep['title']}", "", *[f"- {n}" for n in rep["notes"]], "",
             "## Hallucination (reference-based, panel label, 384 answers)", "",
             "| | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for lab in HALL_LABELS:
        lines.append(row(lab, lambda r, lab=lab: hf(r, "panel", "label_counts")[lab]))
    lines += [row("hallucinated (SEBAGIAN + PENUH)", lambda r: hf(r, "panel", "hallucinated")),
              row("rate, excluding ABSTAIN", lambda r: _pct(hf(r, "panel", "rate_excl_abstain"))),
              row("rate, ABSTAIN as failure", lambda r: _pct(hf(r, "panel", "rate_abstain_as_failed"))),
              row("ABSTAIN rate", lambda r: _pct(hf(r, "panel", "abstain_rate"))),
              row("faithfulness (micro, pooled)", lambda r: _pct(hf(r, "faithfulness", "micro_pooled"))),
              row("citation support (micro, pooled)", lambda r: _pct(hf(r, "citation_support", "micro_pooled"))),
              row("answers with a valid citation", lambda r: f"{r['answers']['answers_with_valid_citation']}/{r['answers']['n']}"),
              "", "### Per judge (hallucinated / not hallucinated / ABSTAIN counts; faithfulness micro)", "",
              "| judge | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for j in JUDGES:
        lines.append(row(j, lambda r, j=j: "{} / {} / {}; faith. {}".format(
            hf(r, "per_judge")[j]["hallucinated"], hf(r, "per_judge")[j]["not_hallucinated"], hf(r, "per_judge")[j]["abstain"],
            _pct(hf(r, "faithfulness", "per_judge")[j]["micro"]))))
    lines += ["", "## Answer relevance (panel label)", "", "| | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for lab in ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB"):
        lines.append(row(lab, lambda r, lab=lab: r["answer_relevance"]["panel_label_counts"][lab]))
    lines += [row("mean panel score", lambda r: r["answer_relevance"]["panel_mean_score"]),
              row("answers without panel label", lambda r: r["answer_relevance"]["n_without_panel_label"]),
              "", "## Context relevance (panel label per retrieved item)", "", "| | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for lab in ("RELEVANT", "PARTIAL", "IRRELEVANT"):
        lines.append(row(lab, lambda r, lab=lab: r["context_relevance"]["panel_label_counts"][lab]))
    lines += [row("mean panel score", lambda r: r["context_relevance"]["panel_mean_score"]),
              row("items without panel label", lambda r: r["context_relevance"]["n_without_panel_label"]),
              row("questions with a relevant item", lambda r: "{}/{} ({})".format(
                  r["context_relevance"]["questions_with_a_relevant_item"], r["context_relevance"]["questions"],
                  _pct(r["context_relevance"]["share_questions_with_a_relevant_item"])))]
    cmp_ = rep.get("c_acc_vs_c_acc_vote")
    lines += ["", "## C-Acc vs C-Acc+Vote: changed panel labels (hallucination panel), counts only", ""]
    if not cmp_:
        lines.append("not available (needs the hallucination panel of both runs)")
    else:
        lines += [f"Mean top-5 overlap of the retrieved contexts: {cmp_['mean_top5_overlap']}; identical as a set: "
                  f"{cmp_['identical_context_as_set']} of {cmp_['n_questions_in_both']} questions.", "",
                  "| questions | n | label changed | label unchanged |", "|---|---|---|---|"]
        for name in ("all", "identical_context", "different_context"):
            s = cmp_[name]
            lines.append(f"| {name.replace('_', ' ')} | {s['n']} | {s['changed_label']} | {s['unchanged_label']} |")
        for name in ("identical_context", "different_context"):
            s = cmp_[name]
            lines += ["", f"**{name.replace('_', ' ')}** (C-Acc -> C-Acc+Vote), label counts: "
                      + ", ".join(f"{k} {s['label_counts_c_acc'][k]} -> {s['label_counts_c_acc_vote'][k]}" for k in HALL_LABELS),
                      "", *[f"- {t}: {n}" for t, n in s["transitions"].items()]]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", default=str(OUT_DEFAULT))
    ap.add_argument("--allow-missing", action="store_true")
    args = ap.parse_args(argv)
    rep = build_report(specs_from_registry(), allow_missing=args.allow_missing)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "main_cells_report.json").write_text(json.dumps(rep, indent=1, default=str))
    (out / "main_cells_report.md").write_text(to_markdown(rep))
    print(to_markdown(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
