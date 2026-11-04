"""Judge-side gate of the C-noTrust ablation cell (docs/ABLATION_CV2_BINARYTRUST.md, Amendment 1): judging the registered
`ablation` test cell with the HALLUCINATION panel only, without making it an official run. Modelled on posthoc_cv2_gate.py.

Accepted ONLY: exactly one run file whose registry entry has status `ablation` and is Condition C, n = 384,
alpha = alpha_c_v2 of a `selected` c_v2_params.json, and whose records match the C-v2 setup with the binary answer weight
and no net-score filter (run_registry.generation_entry re-checks them); an output file that is clearly an ablation file
and not an official / post-hoc panel file. Only judge_panel.py wires this gate: secondary_panel.py (answer relevance,
context relevance) deliberately does not, so those metrics stay refused for this cell until the owner decides otherwise.
The judge setup stays the frozen one (judge-v2.3 / panel-v2, same three judges and prompts). No heavy imports.
"""

from __future__ import annotations

from pathlib import Path

FLAG = "--allow-ablation-cell"
LABEL = "ablation"


class AblationGuardError(RuntimeError):
    pass


def assert_ablation_cv2_files(run_files, reg=None, c_v2=None) -> dict:
    """Registry entry of the C-noTrust ablation cell, or AblationGuardError."""
    from llm import run_registry as rr
    from llm.c_graphrag.official_params import load_c_v2_params

    files = list(run_files)
    if len(files) != 1:
        raise AblationGuardError(f"{FLAG} judges exactly one run file (the C-noTrust ablation cell), got {len(files)}")
    c_v2 = load_c_v2_params() if c_v2 is None else c_v2
    if not c_v2 or c_v2.get("status") != "selected" or c_v2.get("alpha_c_v2") is None:
        raise AblationGuardError("c_v2_params.json is missing or not 'selected'")
    try:
        entry = rr.assert_reportable(files, (rr.STATUS_ABLATION,), reg=reg)[0]
        rr.generation_entry(files[0], rr.STATUS_ABLATION)  # records match the frozen setup (pins, binary_trust, filter off)
    except rr.RegistryError as e:
        raise AblationGuardError(f"{files[0]}: not the registered C-noTrust ablation cell: {e}")
    bad = [k for k, want in (("condition", "C"), ("n", 384), ("alpha", float(c_v2["alpha_c_v2"])))
           if entry.get(k) != want]
    if bad:
        raise AblationGuardError(f"{files[0]}: registry entry differs from the ablation cell on {bad}")
    return entry


def assert_ablation_output(out, reg=None) -> None:
    """The output file is clearly an ablation file, outside the official panel folder, not post-hoc and not listed by an
    official or post-hoc run."""
    from llm import run_registry as rr

    out = Path(out)
    name = out.name.lower()
    if LABEL not in name:
        raise AblationGuardError(f"{FLAG}: the output file name must contain 'ablation' (got {out.name})")
    if "official" in name or "posthoc" in name.replace("-", "") or "official_secondary_panel" in out.resolve().parts:
        raise AblationGuardError(f"{FLAG}: {out.name} is (or looks like) an official or post-hoc panel file")
    reg = reg if reg is not None else rr.load()
    rel = rr._rel(out)
    for r in reg["runs"]:
        if r.get("status") in (rr.STATUS_OFFICIAL, rr.STATUS_POSTHOC) and rel in (r.get("files") or {}).values():
            raise AblationGuardError(f"{FLAG}: {out.name} belongs to an official or post-hoc run")
