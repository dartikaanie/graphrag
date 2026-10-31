"""
posthoc_cv2_report.py
=====================
Row R10 ("C-v2 (post-hoc, Amendment 19)") next to the official rows R1, R3, R5, R9 of results/official_report.json,
plus an exploratory post-hoc comparison section. Stored outputs only -- no API call, no Neo4j.

The ONE narrow exception to the "official runs only" report rule: the exact registered post-hoc C-v2 cell
(posthoc_cv2_gate.assert_posthoc_cv2_files: registry status `post-hoc`, Condition C, n 384, alpha_c_v2 of a `selected`
c_v2_params.json, records matching the frozen C-v2 setup). run_registry.assert_reportable is NOT changed, the registry
status of C-v2 stays `post-hoc`, and the official rows are copied verbatim from results/official_report.json (never
recomputed, never modified). Comparisons are labelled post-hoc / exploratory; the pre-registered comparisons stay
defined for R5 only (official_report.py). Exact McNemar p-values carry no multiplicity claim.

    python3 llm/evaluation/posthoc_cv2_report.py            # results/posthoc_cv2_report.{md,json}
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parents[1]
for p in (EVAL_DIR, REPO_ROOT, REPO_ROOT / "llm" / "c_graphrag"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import official_report as orp  # noqa: E402
import posthoc_cv2_gate as gate  # noqa: E402
from judge_binary import CATEGORY_ABSTAIN, CATEGORY_HALLUCINATED, category_of  # noqa: E402
from llm import archive_paths  # noqa: E402

OFFICIAL_REPORT = REPO_ROOT / "results" / "official_report.json"
POSTHOC_DIR = REPO_ROOT / "results" / "posthoc_cv2_panel"
PANEL_FILES = {"hallucination": "panel_posthoc_cv2.jsonl", "ctxrel": "ctxrel_panel_posthoc_panel.jsonl",
               "ansrel": "ansrel_panel_posthoc_panel.jsonl"}
OUT = REPO_ROOT / "results" / "posthoc_cv2_report"
R10_ID = "R10"
R10_LABEL = "R10 C-v2 (post-hoc, Amendment 19)"
OFFICIAL_LABELS = ("R1", "R3", "R5", "R9")
# R10 against: label -> name (C (v4) is the official R5)
COMPARE = (("R1", "A"), ("R3", "B"), ("R5", "C (v4)"), ("R9", "D"))
JUDGES = orp.JUDGES
UNUSABLE_LIMIT = 0.02


class R10Error(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# The narrow exception
# ---------------------------------------------------------------------------

def assert_r10_inputs(cell_file, panel_files: dict, reg=None, c_v2=None) -> dict:
    """Registry entry of the post-hoc C-v2 cell, or R10Error / PosthocGuardError. Only the exact cell is accepted; the
    panel files must be post-hoc files (never official ones)."""
    if "invocations" in Path(cell_file).name:
        raise R10Error(f"{cell_file}: pass the generation file, not the *.invocations.jsonl file")
    entry = gate.assert_posthoc_cv2_files([cell_file], reg=reg, c_v2=c_v2)
    for name, f in panel_files.items():
        gate.assert_posthoc_output(f, reg=reg)
    return entry


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _read(path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def sha256_json(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


def _direction(diff) -> str:
    if diff is None:
        return "n/a"
    return "C-v2 lower" if diff < 0 else "C-v2 higher" if diff > 0 else "equal"


def judge_maps(records: list[dict], qids: list[int]) -> dict:
    """{judge: {str(question_id): 3-category label or None}} from per-judge panel records."""
    by = {}
    for r in records:
        by.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    return {j: {str(q): (category_of(by[q][j]) if j in by.get(q, {}) else None) for q in qids} for j in JUDGES}


def nf2(answers: list[dict], pq: dict, exclude_abstain: bool) -> dict:
    cited = [(a.get("has_valid_citation"), pq.get(str(a["question_id"]))) for a in answers
             if a.get("has_valid_citation") is not None]
    if exclude_abstain:
        cited = [c for c in cited if c[1] != CATEGORY_ABSTAIN]
    return {"n": len(cited), "rate": orp._ratio(sum(1 for c, _ in cited if c), len(cited)) if cited else None}


def ansrel_mean(panel: list[dict], target: str, pq: dict, exclude_abstain: bool) -> dict:
    recs = [r for r in panel if str(archive_paths.canonical(r["key"][0])) == target]
    sel = [r for r in recs if r.get("panel_score") is not None
           and not (exclude_abstain and pq.get(str(r["key"][1])) == CATEGORY_ABSTAIN)]
    return {"n_judged": len(sel), "mean": round(sum(r["panel_score"] for r in sel) / len(sel), 4) if sel else None}


def unusable_per_judge(panel: list[dict]) -> dict:
    """Share of panel keys on which a judge gave no usable label (Amendment 18 completion rule: <= 2% per judge)."""
    n = len(panel)
    out = {}
    for j in JUDGES:
        k = sum(1 for r in panel if (r.get("judge_labels") or {}).get(j) is None)
        out[j] = {"unusable": k, "n": n, "rate": orp._ratio(k, n), "within_2pct": (k / n <= UNUSABLE_LIMIT) if n else None}
    return out


def ctx_summary(run_file, panel: list[dict]) -> dict:
    import llm_judge_context_relevance_v1 as cx

    by_key = {tuple(p["key"]): {"label": p["panel_label"]} for p in panel
              if p.get("panel_label") not in ("INCOMPLETE", "UNRESOLVED")}
    return cx.compute_run_context_relevance(str(archive_paths.resolve(run_file)), by_key)


# ---------------------------------------------------------------------------
# R10 row (the same per-run section as official_report.py, other sources)
# ---------------------------------------------------------------------------

class PosthocStore:
    """The read-side interface run_section needs, backed by the post-hoc cell and its panel file."""
    mock = False

    def __init__(self, entry: dict, answers: list[dict], records: list[dict], manifest: dict):
        self.entry, self._answers, self._records, self._manifest = entry, answers, records, manifest

    def generation_runs(self):
        return [self.entry]

    def answers(self, run):
        return self._answers

    def judge_records(self, run):
        target = str(archive_paths.canonical(run["files"]["output"]))
        return [r for r in self._records if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
                and str(archive_paths.canonical(r.get("source_file", ""))) == target]

    def manifest(self, run):
        return self._manifest

    def unresolved_failures(self, run):
        return 0


def r10_row(entry, answers, records, manifest, ctx_panel, ansrel_panel, ctx_fn=ctx_summary) -> dict:
    run = {**entry, "_label": R10_ID}
    row = orp.run_section(PosthocStore(entry, answers, records, manifest), run, None)
    target = str(archive_paths.canonical(entry["files"]["output"]))
    row["label"], row["matrix_id"] = R10_LABEL, R10_ID
    row["secondary"] = {"judge": "panel-v2 (post-hoc files)",
                        "context_relevance": ctx_fn(entry["files"]["output"], ctx_panel) if ctx_panel else None,
                        "answer_relevance": _ansrel_section(ansrel_panel, target)}
    return row


def _ansrel_section(panel: list[dict], target: str) -> dict | None:
    recs = [r for r in panel if str(archive_paths.canonical(r["key"][0])) == target]
    if not recs:
        return None
    decided = [r for r in recs if r.get("panel_score") is not None]
    return {"judge": "panel (Llama-3.3-70B, DeepSeek-V3.2, Qwen3-235B; 2-of-3 majority, median if all differ)",
            "n_keys": len(recs), "n_judged": len(decided),
            "n_unresolved": sum(r["panel_label"] == "UNRESOLVED" for r in recs),
            "n_incomplete": sum(r["panel_label"] == "INCOMPLETE" for r in recs),
            "mean_score": round(sum(r["panel_score"] for r in decided) / len(decided), 4) if decided else None,
            "label_share": {k: round(sum(1 for r in decided if r["panel_label"] == k) / len(decided), 4)
                            for k in ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB")} if decided else None}


# ---------------------------------------------------------------------------
# Post-hoc comparisons and side-by-side metrics
# ---------------------------------------------------------------------------

def comparisons_r10(r10: dict, official_rows: dict, r10_judge_cats: dict, official_judge_cats: dict) -> list[dict]:
    out = []
    pq10 = r10["per_question_panel"]
    for label, name in COMPARE:
        pqx = official_rows[label]["per_question_panel"]
        paired = {"primary_excl_abstain": orp.paired_counts(pq10, pqx),
                  "abstain_as_failed": orp.paired_counts(pq10, pqx, abstain_as_failed=True)}
        mc = {k: orp.mcnemar_exact(paired[k]["cells"]["only_c"], paired[k]["cells"]["only_other"]) for k in paired}
        per_judge = {}
        for j in JUDGES:
            c10, cx = r10_judge_cats[j], official_judge_cats[label][j]
            pc, rd = orp.paired_counts(c10, cx), orp.paired_rate_difference(c10, cx)
            per_judge[j] = {"paired_excl_abstain": pc, "rate_difference": rd["difference"], "rate_c_v2": rd["rate_a"],
                            "rate_other": rd["rate_b"], "direction": _direction(rd["difference"])}
        out.append({"comparison": f"{R10_ID} vs {label}", "name": f"C-v2 vs {name}", "other": label,
                    "n_shared_questions": len(set(pq10) & set(pqx)),
                    "difference_panel_paired": orp.paired_rate_difference(pq10, pqx), "paired": paired,
                    "mcnemar_exact": mc, "per_judge": per_judge,
                    "label": "POST-HOC, exploratory; no multiplicity claim"})
    return out


def side_by_side(r10: dict, official_rows: dict, answers: dict, ctx: dict, ansrel_all: dict, ansrel_nonabs: dict) -> dict:
    """One entry per run (R10 and the official B, C (v4), D; A where defined)."""
    rows = {**{k: v for k, v in official_rows.items()}, R10_ID: r10}
    out = {}
    for label, r in rows.items():
        res, pq = r["results"], r["per_question_panel"]
        fc = res["faithfulness_citation"]
        n = r["n"]
        out[label] = {
            "name": "C-v2 (post-hoc)" if label == R10_ID else dict(COMPARE).get(label, label),
            "abstain_rate": res["panel"]["abstain_rate"],
            "hallucination_a": res["panel"]["rate_excl_abstain"], "hallucination_b": res["panel"]["rate_abstain_as_failed"],
            "nf2_all": nf2(answers[label], pq, False) if r["condition"] != "A" else None,
            "nf2_excl_abstain": nf2(answers[label], pq, True) if r["condition"] != "A" else None,
            "faithfulness": fc["pooled"]["faithfulness"] if fc else None,
            "citation_support": fc["pooled"]["citation_support"] if fc else None,
            "context_relevance": ({"mean_relevance_score": ctx[label].get("mean_relevance_score"),
                                   "pct_questions_with_relevant": ctx[label].get("pct_questions_with_relevant"),
                                   "n_items_judged": ctx[label].get("n_items_judged")} if ctx.get(label) else None),
            "answer_relevance_all": ansrel_all.get(label), "answer_relevance_excl_abstain": ansrel_nonabs.get(label),
            "end_to_end_p95_sec": r["latency"]["end_to_end_sec"]["p95"],
            "nf3": r["results"]["latency_vs_nf3"],
            "unusable_per_judge_hallucination": {j: {"unusable": r["judging"]["missing_judge_records"][j], "n": n,
                                                     "rate": orp._ratio(r["judging"]["missing_judge_records"][j], n)}
                                                 for j in JUDGES}}
    return out


# ---------------------------------------------------------------------------
# Build / render
# ---------------------------------------------------------------------------

def build(inp: dict) -> dict:
    """Pure: everything is passed in `inp` (see load_inputs). The official rows are copied, never recomputed."""
    official = inp["official_report"]
    meta = official.get("meta") or {}
    if meta.get("mock"):
        raise R10Error("results/official_report.json is a MOCK report")
    by_label = {r["label"]: r for r in official["runs"]}
    missing = [l for l in OFFICIAL_LABELS if l not in by_label]
    if missing:
        raise R10Error(f"official rows missing in official_report.json: {missing}")
    rows = {l: by_label[l] for l in OFFICIAL_LABELS}
    bad = [l for l, r in rows.items() if r["status"] != "official"]
    if bad:
        raise R10Error(f"rows not official: {bad}")
    before = sha256_json([rows[l] for l in OFFICIAL_LABELS])

    entry = inp["entry"]
    r10 = r10_row(entry, inp["r10_answers"], inp["r10_records"], inp["r10_manifest"], inp["r10_ctx_panel"],
                  inp["r10_ansrel_panel"], inp.get("ctx_fn", ctx_summary))
    qids = [int(a["question_id"]) for a in inp["r10_answers"]]
    r10_jc = judge_maps(PosthocStore(entry, [], inp["r10_records"], {}).judge_records({"files": entry["files"]}), qids)

    ctx = {R10_ID: r10["secondary"]["context_relevance"], **inp["official_ctx"]}
    target10 = str(archive_paths.canonical(entry["files"]["output"]))
    ansrel_all = {R10_ID: ansrel_mean(inp["r10_ansrel_panel"], target10, r10["per_question_panel"], False),
                  **{l: ansrel_mean(inp["official_ansrel_panel"], inp["official_targets"][l], rows[l]["per_question_panel"], False)
                     for l in OFFICIAL_LABELS}}
    ansrel_non = {R10_ID: ansrel_mean(inp["r10_ansrel_panel"], target10, r10["per_question_panel"], True),
                  **{l: ansrel_mean(inp["official_ansrel_panel"], inp["official_targets"][l], rows[l]["per_question_panel"], True)
                     for l in OFFICIAL_LABELS}}
    answers = {R10_ID: inp["r10_answers"], **inp["official_answers"]}
    rep_rows = copy.deepcopy([rows[l] for l in OFFICIAL_LABELS])
    assert sha256_json(rep_rows) == before
    return {
        "meta": {"generated_at": inp.get("generated_at"), "kind": "POST-HOC report (row R10), exploratory",
                 "panel": orp.PANEL_ID, "judge_version": orp.PROMPT_VERSION, "mock": False,
                 "r10_registry_status": entry["status"], "official_rows_sha256": before,
                 "official_report_generated_at": meta.get("generated_at"),
                 "pre_registered_comparisons": "defined for R5 only (official_report.py); nothing here replaces them"},
        "runs": rep_rows + [r10],
        "official_rows": "copied verbatim from results/official_report.json (R1, R3, R5, R9)",
        "comparisons_posthoc": comparisons_r10(r10, rows, r10_jc, inp["official_judge_cats"]),
        "side_by_side": side_by_side(r10, rows, answers, ctx, ansrel_all, ansrel_non),
        "r10_unusable": {"ansrel": unusable_per_judge(inp["r10_ansrel_panel"]),
                         "ctxrel": unusable_per_judge(inp["r10_ctx_panel"])},
        "official_report_rest": {k: official[k] for k in ("alpha_selection", "budget") if k in official},
    }


def markdown(rep: dict) -> str:
    base = {**{"meta": {"mock": False, "generated_at": rep["meta"]["generated_at"], "panel": rep["meta"]["panel"],
                        "judge_version": rep["meta"]["judge_version"], "wording": "panel-detected hallucination rates"},
               "runs": rep["runs"], "comparisons": [], "alpha_selection": {"stage1": {"top_two": None}, "stage2": None,
                                                                              "official_params_status": None},
               "budget": {"budget": None, "spent_usd": None, "remaining_usd": None}}}
    text = orp.markdown(base)
    head = text[text.index("## Hallucination rate"):text.index("## Pre-registered comparisons")]
    rel = text[text.index("## Judge reliability"):text.index("## Alpha selection")]
    lines = ["# Post-hoc C-v2 report: row R10 next to the official rows", "",
             f"Generated {rep['meta']['generated_at']}; {rep['meta']['panel']}, {rep['meta']['judge_version']}. "
             "R1, R3, R5, R9 are the official rows of results/official_report.json, copied unchanged "
             f"(sha256 of the four rows {rep['meta']['official_rows_sha256']}). R10 is the post-hoc C-v2 cell (registry status "
             f"`{rep['meta']['r10_registry_status']}`, Amendment 19, alpha 0.25, n 384, leakage thread): it is NOT an official "
             "run. Everything below is exploratory. The pre-registered comparisons stay defined for R5 only.", "",
             head.rstrip(), "", rel.rstrip(), "", "## Post-hoc comparisons for R10 (exploratory)", "",
             "POST-HOC, not in the frozen analysis plan. Paired per question on the 384 shared questions; exact two-sided "
             "McNemar test on the discordant cells; NO multiplicity adjustment is made or claimed. (a) = pairs where both "
             "answers are non-ABSTAIN by the panel label; (b) = ABSTAIN counted as failed. Cells: only C-v2 hallucinated / "
             "only the other / both / neither.", "",
             "| Comparison | Version | shared q | pairs left out | only C-v2 | only other | both | neither | "
             "C-v2 better / equal / worse | rate C-v2 vs other (paired, a) | McNemar exact p |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in rep["comparisons_posthoc"]:
        rd = c["difference_panel_paired"]
        for key, tag in (("primary_excl_abstain", "(a)"), ("abstain_as_failed", "(b)")):
            p, m, cl = c["paired"][key], c["mcnemar_exact"][key], c["paired"][key]["cells"]
            rates = f"{rd['rate_a']} vs {rd['rate_b']} (diff {rd['difference']})" if key == "primary_excl_abstain" else "--"
            lines.append(f"| {c['name']} | {tag} | {c['n_shared_questions']} | {p['n_excluded']} | {cl['only_c']} | "
                         f"{cl['only_other']} | {cl['both']} | {cl['neither']} | {p['c_better']} / {p['equal']} / "
                         f"{p['c_worse']} | {rates} | {m['p_exact']} |")
    lines += ["", "### Direction per judge (hallucination rate excl. ABSTAIN, paired; descriptive, no p-values)", "",
              "| Comparison | " + " | ".join(f"{j} rate C-v2 vs other (diff), direction" for j in JUDGES) + " |",
              "|---|" + "---|" * len(JUDGES)]
    for c in rep["comparisons_posthoc"]:
        cells = [f"{c['per_judge'][j]['rate_c_v2']} vs {c['per_judge'][j]['rate_other']} "
                 f"({c['per_judge'][j]['rate_difference']}), {c['per_judge'][j]['direction']}" for j in JUDGES]
        lines.append(f"| {c['name']} | " + " | ".join(cells) + " |")
    sbs = rep["side_by_side"]
    order = [R10_ID, "R5", "R3", "R9", "R1"]
    lines += ["", "### Side-by-side metrics (R10 and the official rows; exploratory)", "",
              "NF2 = share of answers with a valid citation (B, C, D; A has no context). 'excl. ABSTAIN' drops the answers the "
              "hallucination panel labelled ABSTAIN. Context relevance and answer relevance: panel-v2 (ctxrel-v2, ansrel-v1); "
              "the context-relevance figures of R3/R5/R9 are read here from the official ctxrel panel file (the official "
              "report does not list them). End-to-end p95 = NF3 basis (end_to_end_latency_sec).", "",
              "| Run | ABSTAIN rate | NF2 all | NF2 excl. ABSTAIN | Faithfulness | Citation support | Context rel. mean | "
              "Context: share q with >=1 RELEVANT | Answer rel. mean (all) | Answer rel. mean (excl. ABSTAIN) | "
              "end-to-end p95 s |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for l in order:
        s = sbs[l]
        n1 = s["nf2_all"]["rate"] if s["nf2_all"] else "--"
        n2 = s["nf2_excl_abstain"]["rate"] if s["nf2_excl_abstain"] else "--"
        cx = s["context_relevance"] or {}
        lines.append(f"| {l} {s['name']} | {s['abstain_rate']} | {n1} | {n2} | "
                     f"{(s['faithfulness'] or {}).get('micro', '--')} | {(s['citation_support'] or {}).get('micro', '--')} | "
                     f"{cx.get('mean_relevance_score', '--')} | {cx.get('pct_questions_with_relevant', '--')} | "
                     f"{s['answer_relevance_all']['mean']} | {s['answer_relevance_excl_abstain']['mean']} | "
                     f"{s['end_to_end_p95_sec']}{' (fallback)' if s['nf3']['fallback'] else ''} |")
    lines += ["", "### Unusable rate per judge (completion rule: <= 2% per judge)", "",
              "| Run / metric | " + " | ".join(JUDGES) + " |", "|---|" + "---|" * len(JUDGES)]
    for l in order:
        u = sbs[l]["unusable_per_judge_hallucination"]
        lines.append(f"| {l} hallucination | " + " | ".join(_pct_cell(u[j]["rate"]) for j in JUDGES) + " |")
    for m in ("ansrel", "ctxrel"):
        u = rep["r10_unusable"][m]
        lines.append(f"| R10 {m} | " + " | ".join(_pct_cell(u[j]["rate"]) for j in JUDGES) + " |")
    return "\n".join(lines) + "\n"


def _pct_cell(x):
    return "--" if x is None else f"{100 * x:.2f}%"


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------

def load_inputs(cell_file=None, out_dir=POSTHOC_DIR, official_report_path=OFFICIAL_REPORT, reg=None) -> dict:
    """Reads stored files only. The cell file defaults to the one post-hoc generation entry of the registry."""
    from llm import run_registry as rr

    reg = reg if reg is not None else rr.load()
    if cell_file is None:
        cands = [r for r in reg["runs"] if r.get("status") == rr.STATUS_POSTHOC and r.get("kind") == "generation"]
        if len(cands) != 1:
            raise R10Error(f"expected exactly one post-hoc generation entry in the registry, found {len(cands)}")
        cell_file = REPO_ROOT / cands[0]["files"]["output"]
    panel_files = {k: Path(out_dir) / v for k, v in PANEL_FILES.items()}
    entry = assert_r10_inputs(cell_file, panel_files, reg=reg)
    official = json.loads(Path(official_report_path).read_text())
    store = orp.RegistryStore()
    gen = {r["run_id"]: r for r in store.generation_runs()}
    labelled = {r["label"]: gen[r["run_id"]] for r in official["runs"] if r["label"] in OFFICIAL_LABELS}
    records = [r for r in _read(panel_files["hallucination"].with_name("panel_posthoc_cv2.jsonl"))]
    off_ctx_panel = _read(REPO_ROOT / "results" / "official_secondary_panel" / "ctxrel_panel_official_panel.jsonl")
    manifest_path = archive_paths.resolve(entry["files"]["manifest"])
    return {
        "official_report": official, "entry": entry,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "r10_answers": orp._read(entry["files"]["output"]), "r10_records": records,
        "r10_manifest": json.loads(manifest_path.read_text()) if manifest_path.exists() else {},
        "r10_ctx_panel": _read(panel_files["ctxrel"]), "r10_ansrel_panel": _read(panel_files["ansrel"]),
        "official_answers": {l: store.answers(r) for l, r in labelled.items()},
        "official_judge_cats": {l: judge_maps(store.judge_records(r), [int(a["question_id"]) for a in store.answers(r)])
                                for l, r in labelled.items()},
        "official_ctx": {l: ctx_summary(r["files"]["output"], off_ctx_panel) for l, r in labelled.items() if l != "R1"},
        "official_ansrel_panel": _read(orp.ANSREL_PANEL_FILE),
        "official_targets": {l: str(archive_paths.canonical(r["files"]["output"])) for l, r in labelled.items()},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell-file", default=None, help="the post-hoc C-v2 generation file (default: the registered one)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    rep = build(load_inputs(args.cell_file))
    out = Path(args.out) if args.out else OUT
    out.with_name(out.name + ".json").write_text(json.dumps(rep, indent=1, default=str) + "\n")
    out.with_name(out.name + ".md").write_text(markdown(rep))
    print(markdown(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
