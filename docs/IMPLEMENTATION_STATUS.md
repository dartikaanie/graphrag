
### Known test failures (2026-10-31), not caused by Amendment 19 work
Full suite: 3 failed, 1364 passed, 27 skipped.
- `llm/c_graphrag/tests/test_stage1_sweep.py::test_real_ctxrel_v2_summary_is_accepted_as_gate` and
  `::test_report_records_controls_gate_and_retest`: the controls summary of the stage-1 re-run records git commit
  `1138eb8096f1`, which is no longer an ancestor of HEAD (history changed). Historical gate evidence, not a code defect.
  Left as is; do not rewrite the frozen controls summary.
- `llm/tests/test_frozen_parameters.py::test_frozen_parameter_files_are_up_to_date`: `FROZEN_PARAMETERS.md` and
  `results/frozen_parameters.json` are stale (Amendments 18 and 19 rows not yet added). To be regenerated once, after
  those rows are added; the old frozen hash `fcbee86cbb25` stays the reference of the official runs.
