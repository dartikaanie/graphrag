"""
run_registry.py
===============
results/run_registry.json: one entry per generation / retrieval / judge run,
with a status that decides where it may be read:

    "official"    official evaluation runs (Amendment 14); the default view of
                  the dashboard and of every summary script
    "dev-stage2"  alpha stage-2 runs on the dev split (stage2_report.py)
    "archived"    pre-official data (archive of 2026-10-19); reachable only
                  through an explicit "show archive" / --include-archived

Entry fields: run_id, status, kind, condition, grounding, alpha, n, seed,
generator, judge_config, commit, created_at, files (role -> ORIGINAL repo-
relative path; open through llm/archive_paths.resolve), cost_usd, cost_source,
notes. The top-level "budget" and "deepinfra_spend" ledger are used by the
judging budget guard.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from llm import archive_paths

REPO_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = REPO_ROOT / "results" / "run_registry.json"

STATUS_OFFICIAL, STATUS_DEV_STAGE2, STATUS_ARCHIVED = "official", "dev-stage2", "archived"
STATUS_POSTHOC = "post-hoc"  # Amendment 19 C-v2 test cell: never in the official view, refused by the official report
STATUS_ABLATION = "ablation"  # C-noTrust exploratory cell (docs/ABLATION_CV2_BINARYTRUST.md): same exclusions as post-hoc
STATUS_MAIN = "main"  # Amendment 20: C-Acc / C-Acc+Vote, the main C conditions (post-hoc evidence); not in DEFAULT_VIEW
STATUSES = (STATUS_OFFICIAL, STATUS_DEV_STAGE2, STATUS_ARCHIVED, STATUS_POSTHOC, STATUS_ABLATION, STATUS_MAIN)
MAIN_ALPHA = 0.25  # Amendment 20: inherited from the C-v2 dev-large selection, never re-selected
DEFAULT_VIEW = (STATUS_OFFICIAL,)
ENTRY_FIELDS = ("run_id", "status", "kind", "condition", "grounding", "alpha", "n", "seed", "generator",
                "judge_config", "commit", "created_at", "files", "cost_usd", "cost_source", "notes")


class RegistryError(RuntimeError):
    pass


def empty_registry() -> dict:
    return {"schema_version": 1, "statuses": list(STATUSES),
            "budget": {"deepinfra_budget_usd": None, "set_by": None, "set_at": None},
            "deepinfra_spend": [], "deepinfra_deposits": [], "runs": []}


def load(path: Path | None = None) -> dict:
    path = Path(path or REGISTRY_PATH)
    if not path.exists():
        return empty_registry()
    return json.loads(path.read_text())


def save(reg: dict, path: Path | None = None) -> Path:
    path = Path(path or REGISTRY_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n")
    tmp.replace(path)
    return path


def validate_entry(entry: dict) -> None:
    missing = [f for f in ENTRY_FIELDS if f not in entry]
    if missing:
        raise RegistryError(f"registry entry {entry.get('run_id')!r} lacks fields {missing}")
    if entry["status"] not in STATUSES:
        raise RegistryError(f"status {entry['status']!r} not in {STATUSES}")
    if not isinstance(entry["files"], dict) or not entry["files"]:
        raise RegistryError(f"registry entry {entry['run_id']!r} has no files")


def register(entry: dict, path: Path | None = None) -> dict:
    """Adds one entry (run_id must be new). Returns the saved registry."""
    validate_entry(entry)
    reg = load(path)
    if any(r["run_id"] == entry["run_id"] for r in reg["runs"]):
        raise RegistryError(f"run_id {entry['run_id']!r} is already registered")
    reg["runs"].append(entry)
    save(reg, path)
    return reg


def runs(statuses=DEFAULT_VIEW, include_archived: bool = False, reg: dict | None = None) -> list[dict]:
    """Entries in `statuses` (default: official only); include_archived adds
    the archived ones -- the explicit "show archive" toggle."""
    reg = reg if reg is not None else load()
    wanted = set(statuses) | ({STATUS_ARCHIVED} if include_archived else set())
    return [r for r in reg["runs"] if r["status"] in wanted]


def _rel(p) -> str | None:
    rel = archive_paths.repo_rel(archive_paths.canonical(p))
    return rel


def find_by_path(p, reg: dict | None = None) -> dict | None:
    """The entry that lists file `p` (original or archived path) among its files."""
    rel = _rel(p)
    reg = reg if reg is not None else load()
    for r in reg["runs"]:
        if rel in (r.get("files") or {}).values():
            return r
    return None


def assert_reportable(paths, allowed=DEFAULT_VIEW, include_archived: bool = False, reg: dict | None = None) -> list[dict]:
    """Summary-script guard: every input file must belong to a registered run
    whose status is in `allowed` (archived runs only with include_archived).
    Raises RegistryError naming each refused file."""
    reg = reg if reg is not None else load()
    ok = set(allowed) | ({STATUS_ARCHIVED} if include_archived else set())
    found, problems = [], []
    for p in paths:
        if p is None:
            continue
        r = find_by_path(p, reg)
        if r is None:
            problems.append(f"{p}: not in {REGISTRY_PATH.name}")
        elif r["status"] not in ok:
            problems.append(f"{p}: status {r['status']!r} (allowed: {sorted(ok)})")
        else:
            found.append(r)
    if problems:
        raise RegistryError("refusing non-official input (pass --include-archived to read archived runs "
                            "explicitly): " + "; ".join(problems))
    return found


def add_cli_flag(parser) -> None:
    parser.add_argument("--include-archived", action="store_true",
                        help="Also accept archived (pre-official) runs as input; official runs only by default")


def guard_cli(paths, include_archived: bool, allowed=DEFAULT_VIEW, log=print) -> list[dict]:
    """assert_reportable for a summary script's CLI: prints the refusal and exits with status 2."""
    try:
        return assert_reportable([p for p in paths if p], allowed, include_archived)
    except RegistryError as e:
        log(f"[REFUSED] {e}")
        raise SystemExit(2)


def deepinfra_spent(reg: dict | None = None) -> float:
    reg = reg if reg is not None else load()
    return round(sum(float(e.get("cost_usd") or 0) for e in reg.get("deepinfra_spend") or []), 6)


def deepinfra_deposited(reg: dict | None = None) -> float:
    """Sum of the top-ups ("deepinfra_deposits", append-only). A deposit raises the budget; it is not negative spend."""
    reg = reg if reg is not None else load()
    return round(sum(float(e.get("amount_usd") or 0) for e in reg.get("deepinfra_deposits") or []), 6)


def deepinfra_budget_total(reg: dict | None = None) -> float | None:
    """The budget set with set_budget() plus all deposits; None while no budget is set."""
    reg = reg if reg is not None else load()
    budget = (reg.get("budget") or {}).get("deepinfra_budget_usd")
    return None if budget is None else round(float(budget) + deepinfra_deposited(reg), 6)


def deepinfra_remaining(reg: dict | None = None) -> float | None:
    reg = reg if reg is not None else load()
    total = deepinfra_budget_total(reg)
    return None if total is None else round(total - deepinfra_spent(reg), 6)


def record_deepinfra_spend(label: str, cost_usd: float, run_id: str | None = None, path: Path | None = None,
                           file: str | None = None) -> dict:
    """`file`: name of the judge output file the amount belongs to (entries written since 2026-10-26 carry it, so the
    ledger can be reconciled against the stored records of that file; see judge_panel.reconcile_ledger)."""
    reg = load(path)
    entry = {"label": label, "run_id": run_id, "cost_usd": round(float(cost_usd), 6),
             "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    if file is not None:
        entry["file"] = file
    reg.setdefault("deepinfra_spend", []).append(entry)
    save(reg, path)
    return reg


def record_deepinfra_deposit(amount_usd: float, label: str, path: Path | None = None, **details) -> dict:
    """Append a top-up (a budget increase, never a negative spend entry) to "deepinfra_deposits"."""
    if float(amount_usd) <= 0:
        raise RegistryError("a deposit must be positive")
    reg = load(path)
    entry = {"label": label, "amount_usd": round(float(amount_usd), 6),
             "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **details}
    reg.setdefault("deepinfra_deposits", []).append(entry)
    save(reg, path)
    return reg


# ---------------------------------------------------------------------------
# Registration of new runs (Amendment 14 draft, plan step 7a)
# ---------------------------------------------------------------------------

FROZEN_PARAMS_JSON = REPO_ROOT / "results" / "frozen_parameters.json"
GEN_PRICE_PER_M = (0.15, 0.60)  # gpt-4o-mini input / output, USD


def frozen_params_hash() -> str:
    """Hash of the frozen parameter table (llm/frozen_parameters.py) the run is checked against."""
    return json.loads(FROZEN_PARAMS_JSON.read_text())["table_hash"]


def expected_generation_config(status: str, condition: str) -> dict:
    """The frozen values a generation run's config must carry (official_run_matrix + Amendments 8/9)."""
    from llm import official_run_matrix as orm
    exp = {"provider": orm.PROVIDER, "model": orm.MODEL, "seed": orm.SEED, "oversample_pool": orm.OVERSAMPLE_POOL,
           "sample_split": "test" if status == STATUS_OFFICIAL else "dev",
           "n_sample": orm.N_SAMPLE if status == STATUS_OFFICIAL else 50}
    if condition in ("B", "C", "D"):
        exp.update(top_k=orm.TOP_K, leakage=orm.LEAKAGE_MODE)
    if status == STATUS_OFFICIAL and condition in ("B", "C", "D"):
        exp.update(require_grounding=True)  # Amendment 16: the four official runs are grounded; plain cells are legacy
    if condition == "B" and status == STATUS_OFFICIAL:
        exp.update(require_citation=True)
    if condition == "C":
        exp.update(c_retrieval_version=orm.C_RETRIEVAL_VERSION, n_anchor=orm.N_ANCHOR, n_semantic_expansion=orm.N_SEMANTIC_EXPANSION,
                   expansion_require_answer=True, fusion_mode="trust_weighted",
                   fusion_w_path_trust=orm.FUSION_W_PATH_TRUST, fusion_w_intrinsic=orm.FUSION_W_INTRINSIC,
                   semantic_expansion_trust_cap=orm.SEMANTIC_EXPANSION_TRUST_CAP)
    if condition == "D":
        exp.update(d_retrieval_version=orm.D_RETRIEVAL_VERSION, n_low_level=orm.N_LOW_LEVEL,
                   n_high_level=orm.N_HIGH_LEVEL)
    return exp


# Amendment 19 stage 2 (C-v2 on dev-large): a SEPARATE profile; the dev-50 / v4 profile above is untouched. Used only
# for dev-stage2 files whose config says sample_split == "devlarge".
A19_STAGE2_ALPHAS = (0.1, 0.25)


def expected_generation_config_a19_stage2() -> dict:
    exp = expected_generation_config(STATUS_DEV_STAGE2, "C")  # same pins for everything not listed here
    exp.update(sample_split="devlarge", n_sample=150, c_retrieval_version="v5", fusion_w_path_trust=1.0,
               fusion_w_intrinsic=0.0, semantic_expansion_trust_cap=0.4, require_grounding=True)
    return exp


def expected_generation_config_posthoc_cv2() -> dict:
    """The C-v2 post-hoc test cell: the dev-large pins on the test sample, alpha = alpha_c_v2 (checked separately)."""
    exp = expected_generation_config_a19_stage2()
    exp.update(sample_split="test", n_sample=384)
    return exp


def expected_generation_config_ablation_cv2() -> dict:
    """The C-noTrust ablation cell: the C-v2 post-hoc cell with the binary answer weight and no net-score filter."""
    exp = expected_generation_config_posthoc_cv2()
    exp.update(binary_trust=True)
    return exp


def expected_generation_config_main(cfg: dict) -> tuple[dict, dict]:
    """Amendment 20 main cells: the C-v2 post-hoc pins with EXACTLY ONE of binary_trust (C-Acc) / vote_trust (C-Acc+Vote).
    Returns (expected, wrong): `wrong` is non-empty when neither or both switches are present."""
    exp = expected_generation_config_posthoc_cv2()
    bt, vt = bool(cfg.get("binary_trust")), bool(cfg.get("vote_trust"))
    wrong = {}
    if bt == vt:
        wrong["binary_trust/vote_trust"] = ((bt, vt), "exactly one of binary_trust (C-Acc) or vote_trust (C-Acc+Vote)")
    if bt and not vt:
        exp.update(binary_trust=True)
    elif vt and not bt:
        exp.update(vote_trust=True)
    exp["alpha"] = MAIN_ALPHA
    return exp, wrong


def generation_entry(run_file, status: str) -> dict:
    """A registry entry for a generation run, after checking its config against the frozen values."""
    if status not in (STATUS_OFFICIAL, STATUS_DEV_STAGE2, STATUS_POSTHOC, STATUS_ABLATION, STATUS_MAIN):
        raise RegistryError(f"new runs are registered as {STATUS_OFFICIAL!r}, {STATUS_DEV_STAGE2!r}, {STATUS_POSTHOC!r}, "
                            f"{STATUS_ABLATION!r} or {STATUS_MAIN!r}")
    path = archive_paths.resolve(run_file)
    recs = [json.loads(line) for line in open(path) if line.strip()]
    if not recs:
        raise RegistryError(f"{path}: empty run file")
    cfg = recs[0].get("config") or {}
    if len({json.dumps(r.get("config"), sort_keys=True) for r in recs}) != 1:
        raise RegistryError(f"{path.name}: records carry more than one config")
    cond = cfg.get("condition")
    a19 = status == STATUS_DEV_STAGE2 and cfg.get("sample_split") == "devlarge"
    ablation = status == STATUS_ABLATION
    main = status == STATUS_MAIN
    # B-Acc / B-Acc+Vote (docs/c_0_b_acc_setup.md): Condition B (grounded, KG corpus) with a `rerank` mode; the B official pins
    b_main = main and cond == "B" and bool(cfg.get("rerank"))
    posthoc = status == STATUS_POSTHOC or ablation or (main and not b_main)  # the ablation / main cells are the C-v2 cell plus a new answer weight
    main_wrong = {}
    if b_main:
        main_exp = {**expected_generation_config(STATUS_OFFICIAL, "B"), "require_grounding": True}
        if (cfg.get("rerank") or {}).get("mode") not in ("acc", "acc_vote"):
            main_wrong["rerank"] = (cfg.get("rerank"), "mode acc or acc_vote")
    elif main:
        main_exp, main_wrong = expected_generation_config_main(cfg)
    exp = (main_exp if main else expected_generation_config_ablation_cv2() if ablation else
           expected_generation_config_posthoc_cv2() if posthoc else
           expected_generation_config_a19_stage2() if a19 else expected_generation_config(status, cond))
    defaults = {"sample_split": "test"}  # keys left out of a config when at their default (config_hash stability)
    wrong = {k: (cfg.get(k, defaults.get(k)), v) for k, v in exp.items() if cfg.get(k, defaults.get(k)) != v}
    if cond == "B" and not str(cfg.get("corpus", "")).startswith("kg_answers"):
        wrong["corpus"] = (cfg.get("corpus"), "kg_answers_*")
    if status == STATUS_OFFICIAL and cond == "C":  # the one alpha of the official runs (Amendment 16)
        from llm.c_graphrag.official_params import load_official_params
        official = load_official_params() or {}
        if official.get("status") != "selected" or cfg.get("alpha") != official.get("alpha_primary"):
            wrong["alpha"] = (cfg.get("alpha"), f"alpha_primary of a 'selected' official_params.json "
                                                f"({official.get('status')}, {official.get('alpha_primary')})")
    if posthoc:
        from llm.c_graphrag.official_params import load_c_v2_params
        c_v2 = load_c_v2_params() or {}
        if cond != "C" or c_v2.get("status") != "selected" or cfg.get("alpha") != c_v2.get("alpha_c_v2"):
            wrong["condition/alpha"] = ((cond, cfg.get("alpha")), f"C with alpha_c_v2 of a 'selected' c_v2_params.json "
                                        f"({c_v2.get('status')}, {c_v2.get('alpha_c_v2')})")
        if not ablation and not main and (cfg.get("binary_trust") or cfg.get("vote_trust")):
            wrong["binary_trust/vote_trust"] = (True, "absent (a binary-/vote-trust run is not the C-v2 post-hoc cell)")
        if (ablation or main) and (cfg.get("v5") or {}).get("filter") != "none":
            wrong["v5.filter"] = ((cfg.get("v5") or {}).get("filter"), "none (the filter-on run is a diagnostic only)")
        if ablation and cfg.get("vote_trust"):
            wrong["vote_trust"] = (True, "absent (C-Acc+Vote is registered as a main cell)")
        wrong.update(main_wrong)
    elif b_main:
        wrong.update(main_wrong)
    elif a19:
        if cond != "C" or cfg.get("alpha") not in A19_STAGE2_ALPHAS:
            wrong["condition/alpha"] = ((cond, cfg.get("alpha")), f"C with alpha in {list(A19_STAGE2_ALPHAS)} "
                                        "(Amendment 19 stage 2)")
    elif status == STATUS_DEV_STAGE2:
        from llm.c_graphrag.stage2_candidates import EXPLORATORY_ALPHAS, STAGE2_ALPHAS
        allowed = (*STAGE2_ALPHAS, *EXPLORATORY_ALPHAS)
        if cond != "C" or cfg.get("alpha") not in allowed:
            wrong["condition/alpha"] = ((cond, cfg.get("alpha")), f"C with alpha in {list(allowed)} (stage-2 candidates "
                                        f"{list(STAGE2_ALPHAS)} + exploratory {list(EXPLORATORY_ALPHAS)})")
    if wrong:
        raise RegistryError(f"{path.name}: config differs from the frozen values (got, expected): {wrong}")
    no_timing = sum(1 for r in recs if r.get("end_to_end_latency_sec") is None or r.get("answer_started_at_utc") is None)
    if no_timing:
        raise RegistryError(f"{path.name}: {no_timing} records without per-answer end-to-end timing (record schema "
                            "r3; NF3 cannot be computed) -- generate with the current code")
    if len(recs) != exp["n_sample"]:
        raise RegistryError(f"{path.name}: {len(recs)} records, expected {exp['n_sample']}")
    ids = [r.get("question_id") for r in recs]
    if len(set(ids)) != len(ids):  # a resumed run must not leave duplicates; order in the file does not matter (ids pair)
        dup = sorted({i for i in ids if ids.count(i) > 1})[:5]
        raise RegistryError(f"{path.name}: duplicate question ids in the output file (e.g. {dup})")
    manifest_path = path.with_name(path.name + ".manifest.json")
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    tin = sum((r.get("usage_full") or {}).get("prompt_tokens", 0) for r in recs)
    tout = sum((r.get("usage_full") or {}).get("completion_tokens", 0) for r in recs)
    rel = archive_paths.repo_rel(archive_paths.canonical(path))
    files = {"output": rel}
    if manifest_path.exists():
        files["manifest"] = rel + ".manifest.json"
    return {
        "run_id": f"{path.stem}", "status": status, "kind": "generation", "condition": cond,
        "grounding": cfg.get("require_grounding"), "alpha": cfg.get("alpha"), "n": len(recs), "seed": cfg.get("seed"),
        "generator": cfg.get("model"), "judge_config": None,
        "commit": ((manifest.get("git") or {}).get("commit_sha") or "")[:7] or None,
        "created_at": manifest.get("started_at_utc"), "files": files,
        "cost_usd": round((tin * GEN_PRICE_PER_M[0] + tout * GEN_PRICE_PER_M[1]) / 1e6, 6),
        "cost_source": f"usage_full ({tin} in, {tout} out) at gpt-4o-mini list price",
        "notes": "", "config_hash": recs[0].get("config_hash"), "frozen_params_hash": frozen_params_hash(),
        "git_dirty": (manifest.get("git") or {}).get("dirty"),
    }


def set_budget(usd: float, who: str = "author", path: Path | None = None) -> dict:
    reg = load(path)
    reg["budget"] = {"deepinfra_budget_usd": float(usd), "set_by": who,
                     "set_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    save(reg, path)
    return reg


def reclassify_to_main(run_ids, note: str, path: Path | None = None) -> list[dict]:
    """Amendment 20: moves entries from 'ablation' to 'main' (same run, same files, same hash) and records why. A generation
    entry is re-checked against the main profile first; nothing else is edited and no run file is touched. Atomic: either
    every entry moves or none does."""
    if not note.strip():
        raise RegistryError("a reclassification needs a note")
    reg = load(path)
    by_id = {r["run_id"]: r for r in reg["runs"]}
    todo = []
    for rid in run_ids:
        e = by_id.get(rid)
        if e is None:
            raise RegistryError(f"{rid}: not in the registry")
        if e["status"] != STATUS_ABLATION:
            raise RegistryError(f"{rid}: status {e['status']!r}, only {STATUS_ABLATION!r} can be reclassified to {STATUS_MAIN!r}")
        if e.get("kind") == "generation":
            generation_entry((e.get("files") or {}).get("output"), STATUS_MAIN)  # raises RegistryError if it does not fit
        todo.append(e)
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for e in todo:
        e["reclassified"] = {"from": STATUS_ABLATION, "to": STATUS_MAIN, "at": at, "note": note}
        e["status"] = STATUS_MAIN
    save(reg, path)
    return todo


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="results/run_registry.json: budget, registration, overview")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("set-budget", help="Set the DeepInfra budget (USD) the judging guard enforces")
    b.add_argument("usd", type=float)
    r = sub.add_parser("register", help="Register generation run file(s) after checking them against the frozen values")
    r.add_argument("--status", choices=[STATUS_OFFICIAL, STATUS_DEV_STAGE2, STATUS_POSTHOC, STATUS_ABLATION, STATUS_MAIN],
                   required=True)
    r.add_argument("run_files", nargs="+")
    rc = sub.add_parser("reclassify", help="Move registry entries from 'ablation' to 'main' (Amendment 20), with a note; "
                                           "no run file is touched")
    rc.add_argument("run_ids", nargs="+")
    rc.add_argument("--note", required=True)
    sub.add_parser("show", help="Counts, budget and spend")
    args = ap.parse_args(argv)
    if args.cmd == "set-budget":
        reg = set_budget(args.usd)
        print(f"DeepInfra budget ${args.usd:.2f}; spent ${deepinfra_spent(reg):.4f}; remaining ${deepinfra_remaining(reg):.4f}")
    elif args.cmd == "register":
        for f in args.run_files:
            try:
                e = generation_entry(f, args.status)
                register(e)
                print(f"[registered] {e['run_id']} ({e['status']}, {e['condition']}, grounding {e['grounding']}, "
                      f"alpha {e['alpha']}, n {e['n']}, ${e['cost_usd']:.4f})")
            except RegistryError as err:
                print(f"[REFUSED] {err}")
                return 2
    elif args.cmd == "reclassify":
        try:
            done = reclassify_to_main(args.run_ids, args.note)
        except RegistryError as err:
            print(f"[REFUSED] {err}")
            return 2
        for e in done:
            print(f"[reclassified] {e['run_id']} ablation -> main")
    else:
        reg = load()
        print({s: sum(1 for x in reg["runs"] if x["status"] == s) for s in STATUSES}, "budget", reg.get("budget"),
              "spent", deepinfra_spent(reg), "remaining", deepinfra_remaining(reg))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
