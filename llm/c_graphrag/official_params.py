"""Official Condition C parameters (docs/DECISION_C_SCORING.md, Amendment 10).

official_params.json holds the frozen C parameters for the test sample:
C-primary runs at `alpha_primary` (the only alpha of the 4-run design, Amendment 16) (the stage-2 winner, α*) and C-ablation at
`alpha_ablation` (the other stage-2 candidate). Both are null and `status` is
"pending_selection" until the Outcome section and the Amendment 10 Record are
filled in; then `status` becomes "selected".

check_c_test_run() is the one launch rule for a Condition C run on the test
sample, used by the CLI (c_graphrag.py) and the dashboard (engine_service.py):
c_retrieval_version must be v3, the params must be selected, alpha must be
alpha_primary or alpha_ablation, and the other locked keys must match. Dev
runs are never checked here.

No heavy imports: the dashboard backend imports this module directly.
"""

import json
from pathlib import Path

OFFICIAL_PARAMS_PATH = Path(__file__).resolve().parent / "official_params.json"

OFFICIAL_C_RETRIEVAL_VERSION = "v4"  # Amendment 17: v3 ranking + answerable anchors (v3 stays reproducible)
STATUS_PENDING = "pending_selection"
STATUS_SELECTED = "selected"
STATUSES = (STATUS_PENDING, STATUS_SELECTED)

ROLE_PRIMARY = "c_primary"
ROLE_ABLATION = "c_ablation"

# Locked alongside alpha; compared as given (edge_types as a sorted list).
LOCKED_KEYS = ("c_retrieval_version", "sample_split", "max_hops", "edge_types", "use_author_trust", "accepted_only")


class OfficialParamsError(ValueError):
    """A test-sample Condition C run does not match the official parameters."""


def load_official_params(path=OFFICIAL_PARAMS_PATH) -> dict | None:
    path = Path(path)
    if not path.exists():
        return None
    return json.loads(path.read_text())


def official_alphas(official: dict) -> dict:
    """{role: alpha} for the two official C runs; empty while pending."""
    if not official or official.get("status") != STATUS_SELECTED:
        return {}
    return {ROLE_PRIMARY: official["alpha_primary"], ROLE_ABLATION: official["alpha_ablation"]}


def role_for_alpha(official: dict | None, alpha) -> str | None:
    """"c_primary" / "c_ablation" for this alpha under the selected official
    params, else None. Pure lookup -- check_c_test_run() is the launch rule."""
    if alpha is None:
        return None
    for role, value in official_alphas(official).items():
        if value is not None and float(value) == float(alpha):
            return role
    return None


# ---------------------------------------------------------------------
# C-v2 post-hoc test cell (Amendment 19): NOT an official run. Its alpha lives in c_v2_params.json (a block of
# docs/DECISION_C_SCORING.md), never in official_params.json; the official checks above are untouched.
# ---------------------------------------------------------------------
C_V2_PARAMS_PATH = Path(__file__).resolve().parent / "c_v2_params.json"
C_V2_N_SAMPLE = 384
C_V2_FLAG = "--allow-posthoc-cv2-cell"


def load_c_v2_params(path=C_V2_PARAMS_PATH) -> dict | None:
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else None


def _cv2_frozen_mismatches(c_v2: dict | None, official: dict | None, *, alpha, n_sample, require_grounding,
                           leakage_mode, max_hops, edge_types, use_author_trust, accepted_only) -> list[str]:
    """The C-v2 frozen setup (n = 384, alpha_c_v2, grounded, leakage thread, the official graph switches), shared by
    the post-hoc cell and the C-noTrust ablation cell. Returns the mismatching keys; raises when alpha_c_v2 is unset."""
    if not c_v2 or c_v2.get("status") != STATUS_SELECTED or c_v2.get("alpha_c_v2") is None:
        raise OfficialParamsError("c_v2_params.json is missing or not 'selected': alpha_c_v2 is not chosen yet.")
    want = {"alpha": float(c_v2["alpha_c_v2"]), "n_sample": C_V2_N_SAMPLE, "require_grounding": True,
            "leakage_mode": "thread", "max_hops": 2, "use_author_trust": False, "accepted_only": False}
    got = {"alpha": None if alpha is None else float(alpha), "n_sample": n_sample, "require_grounding": require_grounding,
           "leakage_mode": leakage_mode, "max_hops": max_hops, "use_author_trust": use_author_trust,
           "accepted_only": accepted_only}
    bad = [f"{k} ({got[k]!r} != {v!r})" for k, v in want.items() if got[k] != v]
    if official and sorted(edge_types) != sorted(official.get("edge_types") or edge_types):
        bad.append("edge_types")
    return bad


def check_cv2_posthoc_run(c_v2: dict | None, official: dict | None, *, allow_flag: bool, alpha, n_sample,
                          require_grounding, leakage_mode, max_hops, edge_types, use_author_trust,
                          accepted_only, binary_trust: bool = False) -> None:
    """Gate of a v5 run on the TEST split: refused unless the explicit flag is given AND the run is exactly the C-v2 cell
    (n = 384, alpha_c_v2, grounded, leakage thread, the official graph switches). A binary-trust run is never the C-v2
    cell (it has its own gate, check_cv2_binarytrust_run). Raises OfficialParamsError."""
    if binary_trust:
        raise OfficialParamsError(f"--binary-trust is the C-noTrust ablation cell, not the C-v2 post-hoc cell: pass "
                                  f"{ABLATION_FLAG}, not {C_V2_FLAG}.")
    if not allow_flag:
        raise OfficialParamsError(
            f"--c-retrieval-version v5 on the test split is refused: C-v2 is a post-hoc cell, not an official run "
            f"(Amendment 19). Pass {C_V2_FLAG} to run it deliberately.")
    bad = _cv2_frozen_mismatches(c_v2, official, alpha=alpha, n_sample=n_sample, require_grounding=require_grounding,
                                 leakage_mode=leakage_mode, max_hops=max_hops, edge_types=edge_types,
                                 use_author_trust=use_author_trust, accepted_only=accepted_only)
    if bad:
        raise OfficialParamsError("The C-v2 post-hoc cell differs from its frozen setup on: " + ", ".join(bad))


# ---------------------------------------------------------------------
# C-noTrust ablation cell (docs/ABLATION_CV2_BINARYTRUST.md): C-v2 with the binary answer weight. Exploratory, never an
# official run; registered with status "ablation". The net-score-filter-on variant is a retrieval-only diagnostic.
# ---------------------------------------------------------------------
ABLATION_FLAG = "--allow-ablation-cell"


def check_cv2_binarytrust_run(c_v2: dict | None, official: dict | None, *, allow_flag: bool, binary_trust: bool,
                              net_score_filter: bool, retrieval_only: bool, alpha, n_sample, require_grounding,
                              leakage_mode, max_hops, edge_types, use_author_trust, accepted_only) -> None:
    """Gate of a v5 --binary-trust run on the TEST split: refused unless the explicit flag is given AND the run is the
    C-v2 frozen setup with only the answer weight changed. Keeping the net-score filter is allowed for retrieval only
    (the diagnostic). Raises OfficialParamsError."""
    if not binary_trust:
        raise OfficialParamsError(f"{ABLATION_FLAG} is only for the C-noTrust cell (--binary-trust).")
    if not allow_flag:
        raise OfficialParamsError(
            f"--binary-trust on the test split is refused: C-noTrust is an exploratory ablation cell, not an official "
            f"run. Pass {ABLATION_FLAG} to run it deliberately.")
    if net_score_filter and not retrieval_only:
        raise OfficialParamsError("--keep-net-score-filter is a retrieval-only diagnostic: add --retrieval-only.")
    bad = _cv2_frozen_mismatches(c_v2, official, alpha=alpha, n_sample=n_sample, require_grounding=require_grounding,
                                 leakage_mode=leakage_mode, max_hops=max_hops, edge_types=edge_types,
                                 use_author_trust=use_author_trust, accepted_only=accepted_only)
    if bad:
        raise OfficialParamsError("The C-noTrust ablation cell differs from the C-v2 frozen setup on: " + ", ".join(bad))


# ---------------------------------------------------------------------
# Main C cells (docs/DECISION_C_SCORING.md, Amendment 20): C-Acc (--binary-trust) and C-Acc+Vote (--vote-trust). One gate,
# one flag, exactly one of the two answer weights, everything else frozen. Registered with status "main".
# ---------------------------------------------------------------------
MAIN_FLAG = "--allow-main-cell"
FILTER_FLAG = "--allow-filter-cell"  # exploratory filter-on variants of the main cells (docs/filter_cell_setup.md); never a main run
MAIN_ALPHA = 0.25  # inherited from the C-v2 dev-large selection, never re-selected for these weights


def check_main_cell_run(c_v2: dict | None, official: dict | None, *, allow_flag: bool, binary_trust: bool,
                        vote_trust: bool, net_score_filter: bool, c_retrieval_version: str, alpha, n_sample,
                        require_grounding, leakage_mode, max_hops, edge_types, use_author_trust, accepted_only,
                        other_cell_flags: tuple = (), uniform_trust: bool = False, filter_cell: bool = False) -> str:
    """Gate of a test-split run of a main C cell. Accepts exactly one of binary_trust (C-Acc) / vote_trust (C-Acc+Vote) and
    REJECTS every other mode: the C-v2 weight (neither switch), both switches, a retrieval version other than v5, the net-score
    filter on, accepted_only / use_author_trust on, alpha other than 0.25, n other than 384, grounding off, a leakage mode other
    than 'thread', max_hops / edge_types off the frozen values, or another cell's flag together with this one. Returns the
    cell name ("C-Acc" / "C-Acc+Vote"); raises OfficialParamsError."""
    flag = FILTER_FLAG if filter_cell else MAIN_FLAG
    if not allow_flag:
        raise OfficialParamsError(f"a {'filter-on exploratory' if filter_cell else 'main'} C cell on the test split needs the "
                                  f"explicit flag {flag}" + ("" if filter_cell else " (Amendment 20)."))
    bad = []
    if filter_cell and uniform_trust:
        bad.append("--uniform-trust has no filter-on cell (only --binary-trust and --vote-trust)")
    if int(binary_trust) + int(vote_trust) + int(uniform_trust) != 1:
        bad.append("exactly one of --binary-trust (C-Acc), --vote-trust (C-Acc+Vote) or --uniform-trust (C-0) is required "
                   f"(got binary_trust={binary_trust}, vote_trust={vote_trust}, uniform_trust={uniform_trust})")
    if c_retrieval_version != "v5":
        bad.append(f"c_retrieval_version ({c_retrieval_version!r} != 'v5')")
    if bool(net_score_filter) != bool(filter_cell):
        bad.append(f"net_score_filter ({'on' if net_score_filter else 'off'} != {'on' if filter_cell else 'off'})")
    if alpha is None or float(alpha) != MAIN_ALPHA:
        bad.append(f"alpha ({alpha!r} != {MAIN_ALPHA})")
    if other_cell_flags:
        bad.append(f"{flag} excludes {', '.join(other_cell_flags)}")
    if bad:
        raise OfficialParamsError("The main C cell differs from its frozen setup: " + "; ".join(bad))
    mism = _cv2_frozen_mismatches(c_v2, official, alpha=alpha, n_sample=n_sample, require_grounding=require_grounding,
                                  leakage_mode=leakage_mode, max_hops=max_hops, edge_types=edge_types,
                                  use_author_trust=use_author_trust, accepted_only=accepted_only)
    if mism:
        raise OfficialParamsError("The main C cell differs from its frozen setup on: " + ", ".join(mism))
    name = "C-Acc" if binary_trust else "C-0" if uniform_trust else "C-Acc+Vote"
    return name + "-filter" if filter_cell else name


def _norm(key, value):
    if key == "edge_types" and value is not None:
        return sorted(value)
    return value


def check_c_test_run(official: dict | None, *, c_retrieval_version: str, alpha, max_hops, edge_types,
                     use_author_trust: bool, accepted_only: bool, sample_split: str = "test",
                     allow_legacy: bool = False) -> str:
    """Role ("c_primary" / "c_ablation") of a test-sample C run, or
    OfficialParamsError explaining why it may not run. The four-run design uses only c_primary; c_ablation is a
    legacy cell and is refused unless allow_legacy (--allow-legacy-cells)."""
    if sample_split != "test":
        raise ValueError("check_c_test_run is for --sample-split test only")
    if official is None:
        raise OfficialParamsError(f"{OFFICIAL_PARAMS_PATH} not found -- an official C run needs it.")
    if c_retrieval_version != OFFICIAL_C_RETRIEVAL_VERSION:
        raise OfficialParamsError(
            f"Condition C on the test sample requires --c-retrieval-version {OFFICIAL_C_RETRIEVAL_VERSION} (got {c_retrieval_version!r}); "
            "see docs/DECISION_C_SCORING.md, Amendment 10.")
    if official.get("status") != STATUS_SELECTED:
        raise OfficialParamsError(
            f"official_params.json status is {official.get('status')!r}, not {STATUS_SELECTED!r}: alpha_primary/"
            "alpha_ablation are not selected yet (stage 2 pending). Test-sample C runs are refused until the "
            "Outcome section and the Amendment 10 Record are filled in.")
    requested = {"c_retrieval_version": c_retrieval_version, "sample_split": sample_split, "max_hops": max_hops,
                 "edge_types": edge_types, "use_author_trust": use_author_trust, "accepted_only": accepted_only}
    mismatched = [k for k in LOCKED_KEYS if _norm(k, requested[k]) != _norm(k, official.get(k))]
    if mismatched:
        raise OfficialParamsError(
            "Test-sample C run differs from official_params.json on: "
            + ", ".join(f"{k} ({requested[k]!r} != {official.get(k)!r})" for k in mismatched))
    roles = official_alphas(official)
    if None in roles.values() or roles[ROLE_PRIMARY] == roles[ROLE_ABLATION]:
        raise OfficialParamsError(
            f"official_params.json is 'selected' but alpha_primary={roles[ROLE_PRIMARY]!r} and "
            f"alpha_ablation={roles[ROLE_ABLATION]!r} are not two distinct values (Amendment 10).")
    for role, value in roles.items():
        if alpha is not None and float(alpha) == float(value):
            if role == ROLE_ABLATION and not allow_legacy:
                raise OfficialParamsError(
                    f"alpha={alpha!r} is alpha_ablation: a legacy cell, not part of the four official runs "
                    "(Amendment 16). Pass --allow-legacy-cells to run it deliberately.")
            return role
    raise OfficialParamsError(
        f"alpha={alpha!r} is not an official alpha: alpha_primary={official['alpha_primary']!r}, "
        f"alpha_ablation={official['alpha_ablation']!r} (official_params.json).")
