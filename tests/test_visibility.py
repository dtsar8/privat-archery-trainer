"""Visibility filtering in compute_metrics.

Points carrying a ``"visibility"`` below the threshold (default 0.5,
overridable via ``targets["min_visibility"]``) cause the dependent metric
to be skipped. Plain tuple points (no visibility) are computed as before,
and direct bow_arm_angle/draw_elbow_proxy calls are unaffected.
"""

from __future__ import annotations

import pytest

from archery_trainer.metrics import bow_arm_angle, compute_metrics, draw_elbow_proxy


def _pt(x: float, y: float, visibility: float = 0.9) -> dict[str, float]:
    return {"x": x, "y": y, "z": 0.0, "visibility": visibility}


def _points(bow_elbow_vis: float = 0.9, draw_wrist_vis: float = 0.9):
    return {
        "left_shoulder": _pt(0.0, 0.0),
        "left_elbow": _pt(1.0, 0.0, bow_elbow_vis),
        "left_wrist": _pt(2.0, 0.0),
        "right_shoulder": _pt(0.0, 0.0),
        "right_elbow": _pt(0.5, 0.0),
        "right_wrist": _pt(1.0, 0.0, draw_wrist_vis),
    }


def test_low_visibility_bow_elbow_skips_bow_arm_angle():
    metrics = compute_metrics(_points(bow_elbow_vis=0.3))
    assert "bow_arm_angle" not in metrics
    assert "draw_elbow_proxy" in metrics


def test_high_visibility_bow_elbow_keeps_bow_arm_angle():
    metrics = compute_metrics(_points(bow_elbow_vis=0.9))
    assert metrics["bow_arm_angle"] == pytest.approx(180.0, abs=1e-3)


def test_custom_min_visibility_allows_point():
    metrics = compute_metrics(
        _points(bow_elbow_vis=0.3), targets={"min_visibility": 0.2}
    )
    assert metrics["bow_arm_angle"] == pytest.approx(180.0, abs=1e-3)


def test_tuple_points_without_visibility_still_computed():
    points = {name: (p["x"], p["y"]) for name, p in _points().items()}
    metrics = compute_metrics(points)
    assert metrics["bow_arm_angle"] == pytest.approx(180.0, abs=1e-3)
    assert "draw_elbow_proxy" in metrics


def test_low_visibility_draw_wrist_skips_draw_elbow_proxy():
    metrics = compute_metrics(_points(draw_wrist_vis=0.3))
    assert "draw_elbow_proxy" not in metrics
    assert "bow_arm_angle" in metrics


def test_direct_calls_ignore_visibility_by_default():
    points = _points(bow_elbow_vis=0.3, draw_wrist_vis=0.3)
    assert bow_arm_angle(points, side="left") == pytest.approx(180.0, abs=1e-3)
    assert draw_elbow_proxy(points, side="right") == pytest.approx(0.0, abs=1e-3)
