"""Overlap and anchor-difference functions of check_query_parity (mocked vectors, no data)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "analysis"))
import check_query_parity as qp  # noqa: E402


def test_set_overlap_and_anchor_difference():
    assert qp.set_overlap([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == 1.0
    assert qp.set_overlap([1, 2, 3, 4, 5], [1, 2, 3, 9, 8]) == pytest.approx(0.6)
    assert qp.set_overlap([], []) == 1.0
    assert qp.anchors_differing([1, 2, 3], [3, 2, 1]) == 0
    assert qp.anchors_differing([1, 2, 3], [1, 2, 9]) == 1
    assert qp.cosine(np.array([1, 0]), np.array([1, 1])) == pytest.approx(2 ** -0.5)


def _row(cos, a, b, aa, ab):
    return {"cos": cos, "top10_a": a, "top10_b": b, "anchors_a": aa, "anchors_b": ab}


def test_summary_and_verdict():
    same = list(range(10))
    rows = [_row(1.0, same, same, [1, 2, 3], [1, 2, 3]),
            _row(0.94, same, [0, 1, 2, 3, 9, 5, 6, 7, 8, 4], [1, 2, 3], [1, 2, 7])]
    s = qp.summarize(rows)
    assert s["n"] == 2 and s["cos_min"] == 0.94 and s["share_cos_below_0.95"] == 0.5 and s["share_cos_below_0.99"] == 0.5
    assert s["top5_overlap_mean"] == pytest.approx(0.9) and s["top5_overlap_min"] == pytest.approx(0.8)
    assert s["top5_identical_sets"] == 0.5 and s["top5_identical_order"] == 0.5
    assert s["top10_identical_sets"] == 1.0 and s["share_anchors_differ"] == 0.5 and s["mean_anchors_differ"] == 0.5
    assert qp.verdict(s) == "material"
    ident = qp.summarize([_row(1.0, same, same, [1, 2, 3], [1, 2, 3])])
    assert qp.verdict(ident) == "identical"
    minor = qp.summarize([_row(0.999, same, same, [1, 2, 3], [1, 2, 3])] * 39 + [_row(0.99, same, same[::-1], [1, 2, 3], [1, 2, 4])])
    assert qp.verdict(minor) == "minor"
