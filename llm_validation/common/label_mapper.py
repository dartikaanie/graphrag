"""Label mapping, identical to the repo: codes -1 ABSTAIN, 0 FAKTUAL, 1 SEBAGIAN, 2 PENUH.
hallucinated = SEBAGIAN or PENUH (judge_consistency_extra.CODE; judge_panel_aggregate.HALLUCINATED_LABELS also
contains the severity-unspecified label, which has no code in the existing analysis and is not present in panel-v2 data)."""
CODE = {"FAKTUAL": 0, "HALUSINASI_SEBAGIAN": 1, "HALUSINASI_PENUH": 2, "ABSTAIN": -1}
NAME = {v: k for k, v in CODE.items()}


def to_code(label):
    if label not in CODE:
        raise ValueError(f"unmapped label {label!r} (never converted silently)")
    return CODE[label]


def is_hallucinated(code):
    return code >= 1


def is_abstain(code):
    return code == -1
