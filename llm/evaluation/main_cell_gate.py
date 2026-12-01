"""Judge-side gate of the main C cells (docs/DECISION_C_SCORING.md, Amendment 20): C-Acc (`--binary-trust`) and C-Acc+Vote
(`--vote-trust`), judged WITHOUT being an official run. Modelled on posthoc_cv2_gate.py / ablation_cv2_gate.py.

Accepted ONLY: exactly one run file whose registry entry has status `main`, is Condition C, n = 384, alpha = 0.25, and whose
records match the main profile (run_registry.generation_entry re-checks them: v5 pins, exactly one of binary_trust / vote_trust,
net-score filter off, grounded, leakage thread, test split); an output file whose name contains 'main' and is not an
official / post-hoc / ablation panel file. The judge setup stays the frozen one (judge-v2.3 / panel-v2). No heavy imports.
"""

from __future__ import annotations

from pathlib import Path

FLAG = "--allow-main-cell"
LABEL = "main"


class MainCellGuardError(RuntimeError):
    pass


def assert_main_files(run_files, reg=None) -> dict:
    """Registry entry of the main cell, or MainCellGuardError."""
    from llm import run_registry as rr

    files = list(run_files)
    if len(files) != 1:
        raise MainCellGuardError(f"{FLAG} judges exactly one run file (one main cell), got {len(files)}")
    try:
        entry = rr.assert_reportable(files, (rr.STATUS_MAIN,), reg=reg)[0]
        rr.generation_entry(files[0], rr.STATUS_MAIN)
    except rr.RegistryError as e:
        raise MainCellGuardError(f"{files[0]}: not a registered main C cell: {e}")
    if entry.get("condition") == "B":  # B-Acc / B-Acc+Vote: a registered main B cell with a rerank mode (no alpha field)
        bad = [k for k, want in (("n", 384),) if entry.get(k) != want]
        try:
            if main_cell_name(files[0]) not in ("bacc", "bacc_vote"):
                bad.append("rerank")
        except Exception:  # unreadable file / no rerank mode in its config: not a B-Acc cell
            bad.append("rerank")
    else:
        bad = [k for k, want in (("condition", "C"), ("n", 384), ("alpha", rr.MAIN_ALPHA)) if entry.get(k) != want]
    if bad:
        raise MainCellGuardError(f"{files[0]}: registry entry differs from the main cell on {bad}")
    return entry


CELL_NAMES = {"binary_trust": "cacc", "vote_trust": "cacc_vote"}


def main_cell_name(run_file) -> str:
    """'cacc' (C-Acc, --binary-trust) or 'cacc_vote' (C-Acc+Vote, --vote-trust) from the run file's own config. Each main cell
    writes its own secondary-panel files (ctxrel_panel_main_<cell>.jsonl, ...) in one folder. Raises MainCellGuardError when
    the file carries neither or both switches."""
    import json

    from llm import archive_paths

    path = archive_paths.resolve(run_file)
    with open(path, encoding="utf-8") as f:
        first = next((json.loads(line) for line in f if line.strip()), None)
    cfg = (first or {}).get("config") or {}
    if cfg.get("condition") == "B" and cfg.get("rerank"):
        return {"acc": "bacc", "acc_vote": "bacc_vote"}[cfg["rerank"]["mode"]]
    on = [name for key, name in CELL_NAMES.items() if cfg.get(key)]
    if len(on) != 1:
        raise MainCellGuardError(f"{run_file}: expected exactly one of binary_trust / vote_trust in the config, got {on}")
    return on[0]


def assert_main_output(out, reg=None) -> None:
    """The output file is clearly a main-cell file, outside the official panel folder, and not listed by an official,
    post-hoc or ablation run."""
    from llm import run_registry as rr

    out = Path(out)
    name = out.name.lower()
    if LABEL not in name:
        raise MainCellGuardError(f"{FLAG}: the output file name must contain 'main' (got {out.name})")
    if "official" in name or "posthoc" in name.replace("-", "") or "ablation" in name or \
            "official_secondary_panel" in out.resolve().parts:
        raise MainCellGuardError(f"{FLAG}: {out.name} is (or looks like) an official, post-hoc or ablation panel file")
    reg = reg if reg is not None else rr.load()
    rel = rr._rel(out)
    for r in reg["runs"]:
        if r.get("status") in (rr.STATUS_OFFICIAL, rr.STATUS_POSTHOC, rr.STATUS_ABLATION) and \
                rel in (r.get("files") or {}).values():
            raise MainCellGuardError(f"{FLAG}: {out.name} belongs to an official, post-hoc or ablation run")
