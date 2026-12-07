"""Frozen presets for the five thesis conditions (dashboard demo, single request).

Each `config` is copied verbatim from the first record of the official n=384 run
named by `config_hash`. The dashboard demo runs a condition only through these
presets, so a demo answer is produced with exactly the thesis configuration
(only n_sample/question selection differ: demo is one question at a time).

Guarded by backend/tests/test_demo_presets.py:
  * compute_config_hash(config) must equal config_hash;
  * config must equal the `config` stored in the official file.

Exploratory variants (C-v2, C alpha=0.5, B-Acc+Vote) and D are deliberately absent.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

_COMMON = {"provider": "openai", "model": "gpt-4o-mini", "n_sample": 384, "seed": 42, "oversample_pool": 1536}

_B_GROUNDED = {
    "condition": "B", **_COMMON, "top_k": 5, "require_citation": True, "require_grounding": True,
    "corpus": "kg_answers_v1_tok400", "leakage": "thread", "provenance_version": "v3",
}

_C_V5_BASE = {
    "condition": "C", **_COMMON, "top_k": 5, "n_anchor": 3, "n_semantic_expansion": 3,
    "fusion_mode": "trust_weighted", "fusion_w_path_trust": 1.0, "fusion_w_intrinsic": 0.0,
    "semantic_expansion_trust_cap": 0.4, "require_grounding": True, "enable_semantic_expansion": True,
    "c_retrieval_version": "v5", "alpha": 0.25,
}

_C_TAIL = {"leakage": "thread", "expansion_require_answer": True, "expansion_overfetch": 20, "provenance_version": "v3"}


@dataclass(frozen=True)
class ConditionPreset:
    key: str                 # stable id used in URLs/API
    label: str               # thesis label
    description: str
    engine_condition: str    # A | B | C (engine entry point)
    config_hash: str         # official run hash
    official_file: str       # repo-relative path of the official n=384 generation file
    config: dict[str, Any] = field(default_factory=dict)


PRESETS: tuple[ConditionPreset, ...] = (
    ConditionPreset(
        key="A", label="A", engine_condition="A", config_hash="24bf2a629b",
        description="LLM murni, tanpa konteks retrieval.",
        official_file="06_hasil/1_generasi/kondisi_a/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl",
        config={"condition": "A", **_COMMON},
    ),
    ConditionPreset(
        key="B-vec", label="B-vec", engine_condition="B", config_hash="4313f6c578",
        description="RAG vektor (FAISS) atas jawaban KG, top-5, grounded.",
        official_file="06_hasil/1_generasi/kondisi_b/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl",
        config=dict(_B_GROUNDED),
    ),
    ConditionPreset(
        key="B-Acc", label="B-Acc", engine_condition="B", config_hash="66824f10e9",
        description="RAG vektor, pool 10 di-rerank dengan bobot accepted (1/0).",
        official_file="06_hasil/1_generasi/kondisi_b/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_rerank-acc_v3_66824f10e9.jsonl",
        config={**_B_GROUNDED, "rerank": {"mode": "acc", "pool": 10,
                                          "formula": "c_retrieval_v5 (1-alpha)*sim_norm+alpha*w"}},
    ),
    ConditionPreset(
        key="C-Acc", label="C-Acc", engine_condition="C", config_hash="7048606315",
        description="GraphRAG v5 (anchor, traversal, semantic expansion), bobot accepted biner, alpha 0.25.",
        official_file=("06_hasil/1_generasi/kondisi_c/ablation_cv2_binarytrust_test/"
                       "condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl"),
        config={**_C_V5_BASE,
                "v5": {"n_b_answers": 10, "answer_scan_max": 50, "answer_weight": "accepted=1.0 else 0.0",
                       "filter": "none", "b_only_w_qq": 1.0},
                "binary_trust": True, **_C_TAIL},
    ),
    ConditionPreset(
        key="C-Acc+Vote", label="C-Acc+Vote", engine_condition="C", config_hash="b71a886f71",
        description="GraphRAG v5, bobot 0.7*accepted + 0.3*log-score vote, alpha 0.25.",
        official_file=("06_hasil/1_generasi/kondisi_c/main_cells/cacc_vote/"
                       "condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl"),
        config={**_C_V5_BASE,
                "v5": {"n_b_answers": 10, "answer_scan_max": 50,
                       "answer_weight": "0.7*accepted+0.3*norm_log(score;P99_A=46.0)",
                       "filter": "none", "b_only_w_qq": 1.0},
                "vote_trust": True, **_C_TAIL},
    ),
)

PRESETS_BY_KEY: dict[str, ConditionPreset] = {p.key: p for p in PRESETS}


def get_preset(key: str) -> ConditionPreset:
    try:
        return PRESETS_BY_KEY[key]
    except KeyError:
        raise KeyError(f"unknown condition {key!r}; expected one of {list(PRESETS_BY_KEY)}") from None
