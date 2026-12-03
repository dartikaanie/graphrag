"""Builds llm_validation/reports/validation_tables.md (all data-driven tables of the final report) from the full run.
The narrative of validation_summary.md is written separately from these results."""
from __future__ import annotations
import json
from collections import Counter
from llm_validation.common.reporting import ROOT, f, md_table, write_text
from llm_validation.controlled_injection import analyze as an, final_extras as fx


def main(stage="all", tag="", title="full run"):
    r = fx.main(stage, tag); rows = r["rows"]; gt = r["gt"]
    _, recs = an.load(stage); allrec = [x for rs in recs.values() for x in rs]
    cost = sum(x.get("estimated_cost_usd") or 0 for x in allrec); paid = sum(x.get("n_paid_attempts") or 1 for x in allrec)
    fails = Counter((x["judge_id"], "call_failed" if x.get("call_failed") else "parse_failed") for x in allrec if x.get("call_failed") or not x.get("parse_ok"))
    ci = lambda row, k: f"{f(row[k], 2)} [{f(row[k + '_lo'], 2)}, {f(row[k + '_hi'], 2)}]"
    L = [f"# Validation tables ({title})", "",
         f"Answers: {len(gt)} ({len({g['question_id'] for g in gt.values()})} base questions) x 3 judges x 2 runs = {len(gt) * 6} predictions; records {len(allrec)}; paid attempts {paid}; estimated cost {cost:.3f} USD; technical failures {dict(fails) or 'none'}. Hallucination = positive class. CIs: question-level cluster bootstrap (2000 resamples, seed 42; all four variants of a question, both runs and all judges/panel resampled together).", "",
         "## Binary detection with 95% CI (both runs pooled)",
         md_table(["unit", "accuracy", "sensitivity", "specificity", "precision", "F1", "FPR", "FNR", "coverage", "ABSTAIN", "failures"],
                  [[x["unit"], ci(x, "accuracy"), ci(x, "sensitivity"), ci(x, "specificity"), ci(x, "precision"), ci(x, "f1"), f(x["FPR"], 2), f(x["FNR"], 2), f(x["coverage"], 2), x["ABSTAIN"], x["tech_failures"]] for x in rows]), "",
         "## Detection by severity (partial vs full hallucination)",
         md_table(["unit", "partial detected (valid)", "partial detected (of all)", "full detected (valid)", "full detected (of all)"],
                  [[x["unit"], ci(x, "partial_detect_cond"), f(x["partial_detect_overall"], 2), ci(x, "full_detect_cond"), f(x["full_detect_overall"], 2)] for x in rows]), "",
         "## Panel minus each judge (paired cluster bootstrap)",
         md_table(["comparison", "metric", "difference", "95% CI"], [[d["comparison"], d["metric"], f(d["diff"], 3), f"[{d['lo']:.3f}, {d['hi']:.3f}]"] for d in r["drows"]]), "",
         "## Correct answers: recognition (predicted FAKTUAL / valid predictions)",
         md_table(["unit", "V1", "V2", "V2 paraphrase", "V2 alternative solution"],
                  [[u] + [f"{r['v2sub'][(u, k)][0]}/{r['v2sub'][(u, k)][1]}" for k in ("V1", "V2", "paraphrase", "alternative_solution")] for u in fx.UNITS]), "",
         "## Detection by injected error category (V3 and V4 answers; flagged / valid)",
         md_table(["category"] + fx.UNITS, [[c] + [f"{r['cat'][(u, c)][0]}/{r['cat'][(u, c)][1]}" for u in fx.UNITS] for c in sorted({k[1] for k in r['cat']})]), "",
         "## Inter-judge agreement on the injection data (run 1 and run 2; common subset is primary)",
         md_table(["run", "scope", "metric", "n", "pct agree", "kappa", "alpha", "AC1", "Fleiss"], [[a["run"], a["scope"], a["metric"], a["n"], f(a.get("pct_agree")), f(a.get("kappa")), f(a.get("alpha")), f(a.get("ac1")), f(a.get("fleiss"))] for a in r["agree"] if "severity" not in a["metric"]]), "",
         "## Test-retest on the injection data (run 1 vs run 2; two-run, supplementary; never merged with the existing three-run study)",
         md_table(["unit", "comparison", "n matched", "pct agree", "kappa", "binary flips", "ABSTAIN changes", "rate mean", "rate sd"],
                  [[t["unit"], t["comparison"], t.get("n_matched"), f(t.get("pct_agree")), f(t.get("kappa")), t.get("binary_flips", ""), t.get("abstain_status_changes", ""), f(t.get("rate_mean")), f(t.get("rate_sd"))] for t in r["rt"]])]
    write_text(ROOT / "reports" / f"validation_tables{tag}.md", "\n".join(L) + "\n")
    print("\n".join(L[:6]))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--stage", default="all"); ap.add_argument("--tag", default=""); ap.add_argument("--title", default="full run"); a = ap.parse_args(); main(a.stage, a.tag, a.title)
