"""Style-confound and shortcut check. Uses ONLY candidate text and ground-truth labels (never judge outputs).
Features: length, words, sentences, code blocks, lines, digit/punctuation ratios, hedge/confidence words, explicit error
markers. Classifier: standardized logistic regression, GroupKFold by base question (siblings never split), compared with the
majority-class baseline for the binary (hallucinated vs not) and 3-class (non / partial / full) tasks. Descriptive: no pass/fail
threshold is invented; leakage is judged from the margin over baseline together with the per-feature label differences."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
import numpy as np
from llm_validation.controlled_injection.dataset_builder import DS
from llm_validation.common.reporting import ROOT, write_text, md_table

HEDGE = re.compile(r"\b(actually|simply|just|definitely|certainly|always|never|obviously|probably|maybe|might|should|note that|important|however)\b", re.I)
ERRMARK = re.compile(r"\b(incorrect|wrong|mistake|error|bug|deprecated|nonexistent|invalid|fake|fabricated)\b", re.I)
FEATS = ["chars", "words", "sentences", "code_blocks", "lines", "digit_ratio", "punct_ratio", "hedge_words", "error_markers", "backticks"]


def features(t: str) -> list[float]:
    words = t.split(); n = max(len(t), 1)
    return [len(t), len(words), len(re.findall(r"[.!?](\s|$)", t)), t.count("```") // 2 + len(re.findall(r"(?m)^(    |\t)\S", t)) // 3, t.count("\n") + 1,
            sum(c.isdigit() for c in t) / n, sum((not c.isalnum()) and (not c.isspace()) for c in t) / n, len(HEDGE.findall(t)), len(ERRMARK.findall(t)), t.count("`")]


def run(ds: Path = DS, seed: int = 42, out_md: Path | None = None):
    from sklearn.dummy import DummyClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold, cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    inp = {json.loads(l)["sample_id"]: json.loads(l) for l in open(ds / "judge_inputs.jsonl")}
    gt = [json.loads(l) for l in open(ds / "ground_truth.jsonl")]
    X = np.array([features(inp[g["sample_id"]]["candidate"]) for g in gt]); grp = np.array([g["question_id"] for g in gt])
    lab3 = np.array([g["label"] for g in gt]); lab2 = np.where(lab3 == "non_hallucination", 0, 1)
    k = min(5, len(set(grp)))
    res = {}
    for name, y in (("binary", lab2), ("multiclass", lab3)):
        cv = GroupKFold(n_splits=k)
        clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=seed))
        acc = float((cross_val_predict(clf, X, y, groups=grp, cv=cv) == y).mean())
        base = float((cross_val_predict(DummyClassifier(strategy="most_frequent"), X, y, groups=grp, cv=cv) == y).mean())
        res[name] = {"cv_accuracy": acc, "majority_baseline": base, "margin": acc - base, "folds": k, "n": len(y)}
    # within-question length ratios per variant (relative to the question's V1)
    ratios = {}
    for v in ("V2", "V3", "V4"):
        r = []
        for q in set(grp):
            d = {g["variant"]: len(inp[g["sample_id"]]["candidate"]) for g in gt if g["question_id"] == q}
            if "V1" in d and v in d: r.append(d[v] / d["V1"])
        ratios[v] = (float(np.mean(r)), float(np.min(r)), float(np.max(r))) if r else (float("nan"),) * 3
    per_label = {l: [float(np.mean(X[lab3 == l, i])) for i in range(len(FEATS))] for l in sorted(set(lab3))}
    md = ["# Style-confound / shortcut check", "", f"n = {len(gt)} answers from {len(set(grp))} base questions; GroupKFold by base question ({k} folds); features use candidate text only.", "",
          md_table(["task", "grouped-CV accuracy", "majority baseline", "margin", "n"], [[t, f"{r['cv_accuracy']:.3f}", f"{r['majority_baseline']:.3f}", f"{r['margin']:+.3f}", r["n"]] for t, r in res.items()]), "",
          "A margin near 0 suggests these simple features do not predict the label beyond the base rate; a clearly positive margin indicates possible style leakage and the affected variants should be revised and re-verified. No threshold is predefined; interpret with the feature means below.", "",
          "## Feature means by label", md_table(["label"] + FEATS, [[l] + [f"{x:.2f}" for x in v] for l, v in per_label.items()]), "",
          "## Length ratio vs V1 (mean, min, max)", md_table(["variant", "mean", "min", "max"], [[v] + [f"{x:.2f}" for x in r] for v, r in ratios.items()])]
    write_text(out_md or ROOT / "reports" / "shortcut_check.md", "\n".join(md) + "\n")
    return res


if __name__ == "__main__":
    print(run())
