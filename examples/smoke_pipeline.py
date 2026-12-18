"""Dependency-free smoke demo of the local archery analysis pipeline.

The demo drives ``archery_trainer.pipeline.analyze_shot`` with a synthetic
pose estimator, so it needs neither a camera nor OpenCV, MediaPipe or NumPy.
The frame is deliberately ``None``: overlay drawing is skipped in that case,
which keeps this demo importable in a plain standard-library environment.

Run from anywhere::

    python3 examples/smoke_pipeline.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# The package lives in src/ and is not necessarily installed. Make the
# in-tree copy importable without touching the package itself.
_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from archery_trainer.pipeline import analyze_shot  # noqa: E402

# Uncalibrated placeholder targets (Ist vs. Zielbereich), matching the shape
# expected by the pipeline/metrics/issues modules.
_TARGETS: dict[str, dict[str, Any]] = {
    "bow_arm_angle": {
        "min": 150.0,
        "max": 175.0,
        "unit": "deg",
        "label": "Bow arm elbow angle",
    },
    "draw_elbow_proxy": {
        "min": -40.0,
        "max": 40.0,
        "unit": "px",
        "label": "Draw elbow vertical offset from shoulder-wrist line",
    },
}


class FakePoseEstimator:
    """Return a fixed, synthetic archery pose instead of running a model.

    Each keypoint is a normalized point with ``x`` and ``y`` in ``[0, 1]``,
    plus the ``z``/``visibility`` fields used by the real pose estimator.
    The geometry is roughly that of an archer at full draw: a straight bow
    arm on the left, a drawn right elbow, and the head above the shoulders.
    """

    _KEYPOINTS: dict[str, dict[str, float]] = {
        "nose": {"x": 0.50, "y": 0.22, "z": 0.0, "visibility": 1.0},
        "left_shoulder": {"x": 0.42, "y": 0.35, "z": 0.0, "visibility": 1.0},
        "right_shoulder": {"x": 0.60, "y": 0.35, "z": 0.0, "visibility": 1.0},
        "left_elbow": {"x": 0.30, "y": 0.36, "z": 0.0, "visibility": 1.0},
        "right_elbow": {"x": 0.70, "y": 0.44, "z": 0.0, "visibility": 1.0},
        "left_wrist": {"x": 0.18, "y": 0.37, "z": 0.0, "visibility": 1.0},
        "right_wrist": {"x": 0.56, "y": 0.40, "z": 0.0, "visibility": 1.0},
        "left_hip": {"x": 0.45, "y": 0.62, "z": 0.0, "visibility": 1.0},
        "right_hip": {"x": 0.57, "y": 0.62, "z": 0.0, "visibility": 1.0},
    }

    def estimate(self, frame: Any = None) -> dict[str, dict[str, float]]:
        """Return a fresh copy of the synthetic keypoints.

        Args:
            frame: Ignored; present to match the real estimator's signature.

        Returns:
            A mapping of landmark name to normalized point coordinates.
        """
        return {name: dict(point) for name, point in self._KEYPOINTS.items()}


def main() -> int:
    """Run the smoke pipeline and print its structured result as JSON.

    Returns:
        ``0`` on completion. Failures of optional downstream modules are
        reported on stderr instead of aborting this dependency-free demo.
    """
    estimator = FakePoseEstimator()
    try:
        result: Any = analyze_shot(
            frame=None,
            pose_estimator=estimator,
            targets=_TARGETS,
        )
    except Exception as exc:  # defensive: a smoke demo must never crash
        print(f"analyze_shot fell back to a synthetic result: {exc}", file=sys.stderr)
        result = {
            "keypoints": estimator.estimate(None),
            "metrics": {},
            "issues": [],
            "overlay": None,
        }

    print(json.dumps(result, ensure_ascii=False, default=str, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover - manual entry point
    raise SystemExit(main())
