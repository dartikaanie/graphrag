"""C-v2 post-hoc test cell (Amendment 19): a v5 test-split run needs the explicit flag and the exact frozen setup; it is
registered as 'post-hoc', which the official report refuses. Official checks are unchanged. Offline."""

import argparse
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_graphrag as cg  # noqa: E402

from llm import run_registry as rr  # noqa: E402
from llm.c_graphrag import official_params as op  # noqa: E402

OFFICIAL = {"status": "selected", "c_retrieval_version": "v4", "alpha_primary": 0.5, "alpha_ablation": 0.25,
            "sample_split": "test", "max_hops": 2, "use_author_trust": False, "accepted_only": False,
            "edge_types": ["EMBED_SIM", "HAS_ACCEPTED_ANSWER", "HAS_ANSWER", "IS_RELATED_TO", "TAG_COOCCUR"]}
CV2 = {"status": "selected", "alpha_c_v2": 0.25}


def _args(**kw):
    base = dict(sample_split="test", c_retrieval_version="v5", alpha=0.25, n_sample=384, require_grounding=True,
                max_hops=2, edge_types=None, use_author_trust=False, accepted_only=False,
                allow_posthoc_cv2_cell=True, allow_legacy_cells=False)
    return argparse.Namespace(**{**base, **kw})


def _role(args, cv2=CV2, leakage="thread"):
    return cg.official_role_for_args(args, OFFICIAL, cv2, leakage)


def test_v5_test_split_is_refused_without_the_flag():
    with pytest.raises(op.OfficialParamsError, match="allow-posthoc-cv2-cell"):
        _role(_args(allow_posthoc_cv2_cell=False))


def test_with_the_flag_the_exact_cell_passes_and_has_no_official_role():
    assert _role(_args()) is None


@pytest.mark.parametrize("change", [dict(alpha=0.1), dict(alpha=0.5), dict(n_sample=100), dict(require_grounding=False),
                                    dict(max_hops=1), dict(accepted_only=True), dict(use_author_trust=True)])
def test_any_other_setup_is_refused_even_with_the_flag(change):
    with pytest.raises(op.OfficialParamsError, match="differs from its frozen setup"):
        _role(_args(**change))


def test_other_leakage_and_unselected_params_are_refused():
    with pytest.raises(op.OfficialParamsError, match="leakage_mode"):
        _role(_args(), leakage="dup")
    with pytest.raises(op.OfficialParamsError, match="not 'selected'"):
        _role(_args(), cv2={"status": "pending_selection", "alpha_c_v2": None})


def test_official_runs_are_untouched():
    # v4 on the test split still resolves to its official role; a v4 run does not need or accept the flag
    assert cg.official_role_for_args(_args(c_retrieval_version="v4", alpha=0.5), OFFICIAL) == "c_primary"
    with pytest.raises(op.OfficialParamsError):
        cg.official_role_for_args(_args(c_retrieval_version="v4", alpha=0.25), OFFICIAL)  # legacy cell
    assert cg.official_role_for_args(_args(sample_split="devlarge", allow_posthoc_cv2_cell=False), OFFICIAL) is None


def _gen_file(tmp_path, cfg, n=384):
    import json
    p = tmp_path / "condition_c_posthoc.jsonl"
    p.write_text("".join(json.dumps({"question_id": i, "config": cfg, "config_hash": "h",
                                     "usage_full": {"prompt_tokens": 1000, "completion_tokens": 300},
                                     "answer_started_at_utc": "2026-11-01T00:00:00.000+00:00",
                                     "end_to_end_latency_sec": 5.0}) + "\n" for i in range(n)))
    return p


CFG = {"condition": "C", "provider": "openai", "model": "gpt-4o-mini", "seed": 42, "oversample_pool": 1536,
       "sample_split": "test", "n_sample": 384, "top_k": 5, "leakage": "thread", "c_retrieval_version": "v5",
       "n_anchor": 3, "n_semantic_expansion": 3, "expansion_require_answer": True, "fusion_mode": "trust_weighted",
       "fusion_w_path_trust": 1.0, "fusion_w_intrinsic": 0.0, "semantic_expansion_trust_cap": 0.4, "alpha": 0.25,
       "require_grounding": True}


def test_posthoc_registration_and_the_official_report_refuses_it(tmp_path, monkeypatch):
    reg = tmp_path / "reg.json"
    monkeypatch.setattr(rr, "REGISTRY_PATH", reg)
    monkeypatch.setattr(op, "load_c_v2_params", lambda *a, **k: CV2)
    e = rr.generation_entry(_gen_file(tmp_path, CFG), "post-hoc")
    assert e["status"] == "post-hoc" and e["alpha"] == 0.25 and e["n"] == 384
    for bad in ({**CFG, "alpha": 0.1}, {**CFG, "fusion_w_intrinsic": 0.3}, {**CFG, "c_retrieval_version": "v4"}):
        with pytest.raises(rr.RegistryError):
            rr.generation_entry(_gen_file(tmp_path, bad), "post-hoc")
    with pytest.raises(rr.RegistryError):  # the same file is not an official run
        rr.generation_entry(_gen_file(tmp_path, CFG), "official")
    e["files"] = {"output": "results/c_v2_posthoc.jsonl"}  # the test file lives outside the repo
    monkeypatch.setattr(rr, "_rel", lambda p: str(p))
    rr.register(e)
    assert rr.runs((rr.STATUS_OFFICIAL,)) == []  # not in the official view
    with pytest.raises(rr.RegistryError, match="post-hoc"):  # the official report's reportable check refuses it
        rr.assert_reportable(["results/c_v2_posthoc.jsonl"], (rr.STATUS_OFFICIAL,))
