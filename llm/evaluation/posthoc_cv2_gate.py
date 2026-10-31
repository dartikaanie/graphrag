"""The one narrow exception to the Amendment 14 --official rule: judging the registered `post-hoc` C-v2 test cell
(docs/DECISION_C_SCORING.md, Amendment 19) without making it an official run. Modelled on the generation gate
(--allow-posthoc-cv2-cell, llm/c_graphrag/official_params.check_cv2_posthoc_run).

Accepted ONLY: exactly one run file whose registry entry has status `post-hoc` and is Condition C, n = 384,
alpha = alpha_c_v2 of a `selected` c_v2_params.json, and whose records match the frozen C-v2 setup (v5 pins, grounded,
leakage thread, test split; run_registry.generation_entry re-checks them); an output file that is clearly post-hoc and
not an official panel file. Everything else still needs --official. The judge setup stays the frozen one (the callers
keep requiring judge-v2.3 / panel-v2 and the same three judges and prompts). No heavy imports.
"""

from __future__ import annotations

from pathlib import Path

FLAG = "--allow-posthoc-cv2-cell"
LABEL = "post-hoc"


class PosthocGuardError(RuntimeError):
    pass


def assert_posthoc_cv2_files(run_files, reg=None, c_v2=None) -> dict:
    """Registry entry of the post-hoc C-v2 cell, or PosthocGuardError."""
    from llm import run_registry as rr
    from llm.c_graphrag.official_params import load_c_v2_params

    files = list(run_files)
    if len(files) != 1:
        raise PosthocGuardError(f"{FLAG} judges exactly one run file (the post-hoc C-v2 cell), got {len(files)}")
    c_v2 = load_c_v2_params() if c_v2 is None else c_v2
    if not c_v2 or c_v2.get("status") != "selected" or c_v2.get("alpha_c_v2") is None:
        raise PosthocGuardError("c_v2_params.json is missing or not 'selected'")
    try:
        entry = rr.assert_reportable(files, (rr.STATUS_POSTHOC,), reg=reg)[0]
        rr.generation_entry(files[0], rr.STATUS_POSTHOC)  # the records match the frozen C-v2 setup (pins, grounding, ...)
    except rr.RegistryError as e:
        raise PosthocGuardError(f"{files[0]}: not the registered post-hoc C-v2 cell: {e}")
    bad = [k for k, want in (("condition", "C"), ("n", 384), ("alpha", float(c_v2["alpha_c_v2"])))
           if entry.get(k) != want]
    if bad:
        raise PosthocGuardError(f"{files[0]}: registry entry differs from the C-v2 cell on {bad}")
    return entry


def assert_posthoc_output(out, reg=None) -> None:
    """The output file is clearly post-hoc, outside the official panel folder and not listed by an official run."""
    from llm import run_registry as rr

    out = Path(out)
    if LABEL.replace("-", "") not in out.name.replace("-", "").lower():
        raise PosthocGuardError(f"{FLAG}: the output file name must contain 'posthoc' (got {out.name})")
    if "official" in out.name.lower() or "official_secondary_panel" in out.resolve().parts:
        raise PosthocGuardError(f"{FLAG}: {out.name} is (or looks like) an official panel file")
    reg = reg if reg is not None else rr.load()
    rel = rr._rel(out)
    for r in reg["runs"]:
        if r.get("status") == rr.STATUS_OFFICIAL and rel in (r.get("files") or {}).values():
            raise PosthocGuardError(f"{FLAG}: {out.name} belongs to an official run")
