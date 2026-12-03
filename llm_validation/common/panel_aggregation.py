"""Thin wrapper over the official aggregation (judge_panel_aggregate.aggregate_labels, panel-v2). Nothing re-implemented."""
from llm_validation.common import existing_analysis_adapter as ad
from llm_validation.common.label_mapper import CODE

agg = ad.agg
PANEL_ID = "panel-v2"


def panel_label(judge_labels: dict) -> dict:
    """judge_labels {judge_id: label or None (technical failure)}. None is never turned into ABSTAIN/hallucinated here:
    the official function yields UNRESOLVED when fewer than 2 judges are valid."""
    return agg.aggregate_labels(judge_labels, PANEL_ID)


def panel_code(judge_labels: dict):
    """Integer code of the panel label (-1 ABSTAIN, 0, 1, 2) or None for UNRESOLVED / SEVERITY_UNSPECIFIED."""
    return CODE.get(panel_label(judge_labels)["panel_label"])
