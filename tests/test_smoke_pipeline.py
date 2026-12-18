"""Smoke test for the dependency-free pipeline demo.

Loads ``examples/smoke_pipeline.py`` by path because ``examples`` is not an
installed package. The demo must run without cv2/mediapipe/numpy and return 0.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

_EXAMPLES_FILE = (
    Path(__file__).resolve().parents[1] / "examples" / "smoke_pipeline.py"
)


@pytest.fixture(scope="module")
def smoke_module():
    """Import the demo module from its file path."""
    spec = importlib.util.spec_from_file_location("smoke_pipeline", _EXAMPLES_FILE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_main_returns_zero_and_prints_json(smoke_module, capsys):
    """main() exits cleanly and prints a JSON result with all four keys."""
    rc = smoke_module.main()
    out = capsys.readouterr().out

    assert rc == 0
    result = json.loads(out)
    assert set(result) == {"keypoints", "metrics", "issues", "overlay"}
    assert set(result["keypoints"]) == {
        "nose",
        "left_shoulder",
        "right_shoulder",
        "left_elbow",
        "right_elbow",
        "left_wrist",
        "right_wrist",
        "left_hip",
        "right_hip",
    }


def test_fake_pose_keypoints_are_normalized(smoke_module):
    """All synthetic coordinates stay in the [0, 1] range."""
    keypoints = smoke_module.FakePoseEstimator().estimate(None)

    for point in keypoints.values():
        assert 0.0 <= point["x"] <= 1.0
        assert 0.0 <= point["y"] <= 1.0
