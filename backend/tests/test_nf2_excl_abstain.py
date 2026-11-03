"""NF2 excluding ABSTAIN = answers with a valid citation / (N - answers whose
hallucination-panel label is ABSTAIN), joined per question_id with the run's
panel file. Fixture JSONL only: no LLM calls, no real run files."""

import json

from app.services import panel_results_service as svc


def _jsonl(path, rows):
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def _setup(tmp_path, panel_rows, answer_rows):
    out = tmp_path / "run.jsonl"
    _jsonl(out, answer_rows)
    labels = {}
    for r in panel_rows:
        labels.setdefault("C-x", {})[r["question_id"]] = r
    return str(out), labels


def _answers(valid_flags):
    return [{"question_id": i, "has_valid_citation": v} for i, v in enumerate(valid_flags)]


def _panel(labels, incomplete=()):
    return [{"run_id": "C-x", "question_id": i, "panel_label": lab, "panel_incomplete": i in incomplete}
            for i, lab in enumerate(labels)]


def test_ok_counts_valid_over_n_minus_abstain(tmp_path):
    # 5 answers: 3 valid; 2 ABSTAIN (no citation) -> 3 / (5 - 2)
    out, labels = _setup(
        tmp_path, _panel(["FAKTUAL", "ABSTAIN", "HALUSINASI_PENUH", "ABSTAIN", "FAKTUAL"]),
        _answers([True, False, True, False, True]))
    r = svc.nf2_excl_abstain("C-x", "C", out, labels)
    assert (r["status"], r["valid"], r["denominator"], r["pct"]) == ("ok", 3, 3, 100.0)


def test_abstain_answers_are_excluded_from_numerator_and_denominator(tmp_path):
    # answers 0,1 valid; answer 1 is ABSTAIN -> only answer 0 counts: 1 / (4 - 1) = 33.3%
    out, labels = _setup(tmp_path, _panel(["FAKTUAL", "ABSTAIN", "FAKTUAL", "FAKTUAL"]),
                         _answers([True, True, False, False]))
    r = svc.nf2_excl_abstain("C-x", "B", out, labels)
    assert (r["valid"], r["denominator"], r["pct"], r["n_abstain_with_valid_citation"]) == (1, 3, 33.3, 1)


def test_matches_the_report_nf2(tmp_path):
    """Same function as results/posthoc_cv2_report.md uses -> identical rate."""
    answers = _answers([True, True, False, True, None])
    labels_l = ["FAKTUAL", "ABSTAIN", "HALUSINASI_PENUH", "FAKTUAL", "FAKTUAL"]
    out, labels = _setup(tmp_path, _panel(labels_l), answers)
    pq = {str(i): ("ABSTAIN" if lab == "ABSTAIN" else lab) for i, lab in enumerate(labels_l)}
    expected = svc._report_nf2()(answers, pq, True)
    r = svc.nf2_excl_abstain("C-x", "C", out, labels)
    assert (r["denominator"], r["pct"]) == (expected["n"], round(100 * expected["rate"], 1))


def test_condition_a_is_na(tmp_path):
    assert svc.nf2_excl_abstain("A-x", "A", None, {}) == {"status": "n/a"}


def test_missing_panel_or_output(tmp_path):
    out, labels = _setup(tmp_path, _panel(["FAKTUAL"]), _answers([True]))
    assert svc.nf2_excl_abstain("C-y", "C", out, labels)["status"] == "missing"  # no panel for this run
    assert svc.nf2_excl_abstain("C-x", "C", str(tmp_path / "nope.jsonl"), labels)["status"] == "missing"


def test_incomplete_when_panel_misses_a_question_or_is_incomplete(tmp_path):
    out, labels = _setup(tmp_path, _panel(["FAKTUAL", "FAKTUAL"]), _answers([True, True, True]))
    assert svc.nf2_excl_abstain("C-x", "C", out, labels)["status"] == "incomplete"  # question 2 unjoined
    out, labels = _setup(tmp_path, _panel(["FAKTUAL", "FAKTUAL"], incomplete={1}), _answers([True, True]))
    assert svc.nf2_excl_abstain("C-x", "C", out, labels)["status"] == "incomplete"
