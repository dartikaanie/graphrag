"""Demo presets must reproduce the official thesis configurations exactly."""

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from llm.manifest import compute_config_hash  # noqa: E402

from app.demo.presets import PRESETS, get_preset  # noqa: E402


def test_five_thesis_conditions_only():
    assert [p.key for p in PRESETS] == ["A", "B-vec", "B-Acc", "C-Acc", "C-Acc+Vote"]


@pytest.mark.parametrize("preset", PRESETS, ids=lambda p: p.key)
def test_hash_matches_official(preset):
    assert compute_config_hash(preset.config) == preset.config_hash


@pytest.mark.parametrize("preset", PRESETS, ids=lambda p: p.key)
def test_config_equals_official_record(preset):
    path = REPO / preset.official_file
    if not path.exists():
        pytest.skip(f"official file not present: {preset.official_file}")
    with path.open() as f:
        rec = json.loads(f.readline())
    assert rec["config_hash"] == preset.config_hash
    assert rec["config"] == preset.config


def test_unknown_condition_rejected():
    with pytest.raises(KeyError):
        get_preset("D")


@pytest.mark.parametrize("preset", PRESETS, ids=lambda p: p.key)
def test_runner_rebuilds_identical_config(preset):
    """The demo runner's build_config() (the condition module's own build_config, CLI arguments) == frozen preset."""
    from app.demo import runner

    assert runner.build_config(preset) == preset.config


def test_runner_rejects_non_test_question():
    from app.demo import runner

    with pytest.raises(runner.DemoError):
        runner.start("C-Acc", 1)
