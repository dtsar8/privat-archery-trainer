"""Tests for the pipeline wiring: pose -> compute_metrics -> detect_issues.

Uses a stub pose estimator (no cv2/mediapipe). Covers the dict point format
returned by ``PoseEstimator.estimate``, missing-landmark handling, and the
issue-detection path against ``DEFAULT_TARGETS``.
"""

from __future__ import annotations

import pytest

from archery_trainer.issues import DEFAULT_TARGETS, detect_issues
from archery_trainer.metrics import compute_metrics
from archery_trainer.pipeline import analyze_shot


def _pt(x: float, y: float) -> dict[str, float]:
    """Build a point in the same dict format as PoseEstimator.estimate."""
    return {"x": x, "y": y, "z": 0.0, "visibility": 1.0}


def _frame_points(bow_elbow: tuple[float, float]) -> dict[str, dict[str, float]]:
    """Return all required keypoints with a straight bow arm by default.

    Bow arm (left): shoulder (0,0), elbow ``bow_elbow``, wrist (2,0).
    Draw arm (right): shoulder (0,0), elbow (0.5,0), wrist (1,0) -> proxy 0.
    """
    return {
        "nose": _pt(0.5, -1.0),
        "left_shoulder": _pt(0.0, 0.0),
        "right_shoulder": _pt(0.0, 0.0),
        "left_elbow": _pt(*bow_elbow),
        "right_elbow": _pt(0.5, 0.0),
        "left_wrist": _pt(2.0, 0.0),
        "right_wrist": _pt(1.0, 0.0),
        "left_hip": _pt(0.0, 2.0),
        "right_hip": _pt(0.0, 2.0),
    }


def _as_tuples(points: dict[str, dict[str, float]]) -> dict[str, tuple[float, float]]:
    """Convert dict points to (x, y) tuples with the same coordinates."""
    return {name: (p["x"], p["y"]) for name, p in points.items()}


class StubEstimator:
    """Pose estimator stub returning a fixed result or raising."""

    def __init__(self, result=None, exc: Exception | None = None):
        self._result = result
        self._exc = exc

    def estimate(self, frame):
        if self._exc is not None:
            raise self._exc
        return self._result


# --- analyze_shot ---------------------------------------------------------


def test_normal_frame_produces_metrics():
    """A normal frame yields both metrics computed from dict-format points."""
    estimator = StubEstimator(_frame_points(bow_elbow=(1.0, 0.0)))

    result = analyze_shot(None, estimator)

    assert "bow_arm_angle" in result["metrics"]
    assert "draw_elbow_proxy" in result["metrics"]
    assert result["metrics"]["bow_arm_angle"] == pytest.approx(180.0, abs=1e-3)
    assert result["metrics"]["draw_elbow_proxy"] == pytest.approx(0.0, abs=1e-3)
    assert not [i for i in result["issues"] if i.get("code", "").endswith("_error")]


def test_bent_bow_arm_produces_out_of_range_issue():
    """A strongly bent bow arm is outside the default target and is reported."""
    estimator = StubEstimator(_frame_points(bow_elbow=(0.0, 1.0)))
    # shoulder (0,0), elbow (0,1), wrist (2,0): angle at elbow is arccos(1/sqrt(5)), about 63.4 degrees.

    result = analyze_shot(None, estimator)

    codes = [issue.get("code") for issue in result["issues"]]
    assert "bow_arm_angle_out_of_range" in codes


def test_no_pose_yields_no_pose_issue():
    """estimate() returning None -> no_pose issue and empty metrics."""
    result = analyze_shot(None, StubEstimator(result=None))

    assert any(issue.get("code") == "no_pose" for issue in result["issues"])
    assert result["metrics"] == {}


def test_estimator_exception_yields_pose_error():
    """estimate() raising -> pose_error issue and empty metrics."""
    result = analyze_shot(None, StubEstimator(exc=RuntimeError("boom")))

    assert any(issue.get("code") == "pose_error" for issue in result["issues"])
    assert result["metrics"] == {}


# --- compute_metrics ------------------------------------------------------


def test_compute_metrics_tuples_and_dicts_match():
    """(x, y) tuples and {"x","y",...} dicts give identical metrics."""
    dict_points = _frame_points(bow_elbow=(1.0, 0.1))
    tuple_points = _as_tuples(dict_points)

    from_dicts = compute_metrics(dict_points)
    from_tuples = compute_metrics(tuple_points)

    assert from_dicts.keys() == from_tuples.keys() == {"bow_arm_angle", "draw_elbow_proxy"}
    for key in from_tuples:
        assert from_dicts[key] == pytest.approx(from_tuples[key], abs=1e-9)


def test_compute_metrics_respects_side_targets():
    """bow_side/draw_side in targets select the mirrored arm."""
    points = _frame_points(bow_elbow=(1.0, 0.0))
    # Mirror: put a straight arm on the right side instead.
    points["right_shoulder"] = _pt(0.0, 0.0)
    points["right_elbow"] = _pt(1.0, 0.0)
    points["right_wrist"] = _pt(2.0, 0.0)
    points["left_wrist"] = _pt(0.0, 1.0)  # same x as left shoulder -> draw proxy undefined

    metrics = compute_metrics(points, targets={"bow_side": "right", "draw_side": "left"})

    assert metrics["bow_arm_angle"] == pytest.approx(180.0, abs=1e-3)
    assert "draw_elbow_proxy" not in metrics  # undefined for left arm -> skipped


def test_compute_metrics_skips_missing_point():
    """A missing landmark omits its metric without raising."""
    points = _frame_points(bow_elbow=(1.0, 0.0))
    del points["left_elbow"]

    metrics = compute_metrics(points)

    assert "bow_arm_angle" not in metrics
    assert metrics["draw_elbow_proxy"] == pytest.approx(0.0, abs=1e-3)


def test_compute_metrics_skips_undefined_draw_proxy():
    """Shoulder and wrist with identical x -> draw_elbow_proxy skipped, no error."""
    points = _frame_points(bow_elbow=(1.0, 0.0))
    points["right_wrist"] = _pt(0.0, 1.0)  # same x as right shoulder

    metrics = compute_metrics(points)

    assert "draw_elbow_proxy" not in metrics
    assert "bow_arm_angle" in metrics


def test_compute_metrics_missing_point_field_is_skipped():
    """A dict point without "y" is treated as missing and skipped."""
    points = _frame_points(bow_elbow=(1.0, 0.0))
    points["left_wrist"] = {"x": 2.0}

    metrics = compute_metrics(points)

    assert "bow_arm_angle" not in metrics
    assert "draw_elbow_proxy" in metrics


# --- detect_issues --------------------------------------------------------


def test_detect_issues_outside_default_range_reports_issue():
    """A value below the bow_arm_angle target minimum produces an issue."""
    low, high = DEFAULT_TARGETS["bow_arm_angle"]["min"], DEFAULT_TARGETS["bow_arm_angle"]["max"]

    issues = detect_issues({"bow_arm_angle": low - 10.0})

    assert [issue["code"] for issue in issues] == ["bow_arm_angle_out_of_range"]
    assert issues[0]["target_range"] == [low, high]
    assert issues[0]["actual"] == pytest.approx(low - 10.0)


def test_detect_issues_above_range_reports_issue():
    """A value above the draw_elbow_proxy target maximum produces an issue."""
    high = DEFAULT_TARGETS["draw_elbow_proxy"]["max"]

    issues = detect_issues({"draw_elbow_proxy": high + 5.0})

    assert [issue["code"] for issue in issues] == ["draw_elbow_proxy_out_of_range"]


def test_detect_issues_inside_range_reports_nothing():
    """Values inside both target ranges produce no issues."""
    inside = {
        "bow_arm_angle": (DEFAULT_TARGETS["bow_arm_angle"]["min"] + DEFAULT_TARGETS["bow_arm_angle"]["max"]) / 2,
        "draw_elbow_proxy": 0.0,
    }

    assert detect_issues(inside) == []


def test_detect_issues_ignores_non_range_targets():
    """Side settings in targets (no min/max) must not crash detection."""
    targets = {**DEFAULT_TARGETS, "bow_side": "left", "draw_side": "right"}

    issues = detect_issues({"bow_arm_angle": 120.0}, targets=targets)

    assert [issue["code"] for issue in issues] == ["bow_arm_angle_out_of_range"]


def test_detect_issues_ignores_metrics_without_target():
    """Metrics with no entry in targets are not evaluated."""
    issues = detect_issues({"unknown_metric": 9999.0}, targets=DEFAULT_TARGETS)

    assert issues == []
