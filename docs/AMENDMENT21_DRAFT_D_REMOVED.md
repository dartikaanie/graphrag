# Amendment 21 (DRAFT, NOT applied): Condition D removed from the thesis

Status: **draft**. Not yet added to `docs/DECISION_C_SCORING.md`. No code, report or result file has been changed for it.
Decided by the author on 2026-12-08: option (b), remove D completely and recompute the statistics without D.

## 1. Decision

Condition D (dual-level retrieval, LightRAG adaptation; `llm/d_lightrag/`, official run R9) is removed from the thesis.
The thesis compares **A, B (B-vec, B-Acc) and C (C-Acc, C-Acc+Vote)**. The D code stays in the repo, unused by the thesis, because shared modules, the dashboard and tests import it.

## 2. Reason

_To be written by the author._

## 3. What this replaces

| Earlier decision | Earlier content | After Amendment 21 |
|---|---|---|
| Amendment 16 (four-run design) | official runs R1 A, R3 B-grounded, R5 C-primary-grounded, R9 D-grounded; pre-registered comparisons C vs A, C vs B, **C vs D** | R9 and the comparison C vs D are dropped. R9 stays in the registry as data that was generated and judged; the run is not deleted or re-labelled. |
| Amendment 17 | answerable anchors for C **and D**, D fills up to k | the D part no longer applies to the thesis |
| Amendment 20 | main cells A, B, C-Acc, C-Acc+Vote | unchanged; `main_cells_report.py` already lists no D |

Dropping a pre-registered comparison after the results are known is a **deviation**. The thesis must report it as one, together with the D result that was obtained (for example in an appendix), so the removal cannot be read as dropping an unfavourable comparison.

## 4. Effect on the statistics (checked against the code)

| Test | Where | Multiplicity correction | Effect of removing D |
|---|---|---|---|
| Exact McNemar on panel labels | `llm/evaluation/official_report.py` (`mcnemar_exact`, "No multiplicity adjustment is made or claimed"), `posthoc_cv2_report.py`, `results/bab5_fill_in_v2.py` P10 | none | each pair is tested on its own: the p-values of C vs A and C vs B **do not change**; only the C vs D rows go |
| Wilcoxon on cosine | `results/bab5_fill_in_v2.py` P9 ("Tanpa koreksi multiplisitas") | none | same: C vs A and C vs B unchanged |
| Wilcoxon + Holm per metric | `llm/evaluation/compare_conditions_stats.py` | Holm over all pairs given | p_holm changes only if this script is used; running it without `--d-path` leaves D out. Its output is not the source of the Bab 5 figures |
| Descriptive main-cell report | `llm/evaluation/main_cells_report.py` | no tests | unchanged (no D) |

So "recompute without D" removes rows and columns; it does not change any remaining p-value, rate or count. Pooled figures that mix conditions (for example inter-judge agreement over all answers, or totals over B/C/D) **do** change and must be recomputed.

## 5. Changes needed to apply this amendment (not done)

| File | Change |
|---|---|
| `docs/DECISION_C_SCORING.md` | append this amendment |
| `docs/OFFICIAL_RUN_MATRIX.md`, `llm/official_run_matrix.py`, `llm/tests/test_official_run_matrix.py` | mark R9 as outside the thesis, or keep the matrix as the historical design and point to this amendment |
| `llm/evaluation/official_report.py` | `COMPARISONS`: drop `("R5", "R9", "C vs D")`; regenerate `results/official_report.{md,json}` |
| `llm/evaluation/posthoc_cv2_report.py` | `OFFICIAL_LABELS`, `COMPARE`: drop R9; regenerate `results/posthoc_cv2_report.{md,json}` |
| `results/bab5_common.py`, `results/bab5_fill_in_v2.py` | `CONDS = ("A", "B", "C")`, drop `CELL["D"]` and D text; regenerate `results/bab5_fill_in_v2.md`, `bab5_numbers.json`, `bab5_per_item.csv` |
| `laporan_hasil/` | rerun `hitung_ulang.py`, `laporan_tulis.py`, `verifikasi_angka.py` |
| pooled judge analyses (`llm/evaluation/judge_consistency*.py`, `judge_interjudge_analysis.py`, `llm_validation/`) | check whether D answers are pooled; recompute if so |
| `README.md`, `docs/code_flow/CODE_FLOW.md` | mark D as outside the thesis |

All of these read stored outputs only; none calls an LLM.
