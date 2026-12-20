"""Unit tests for stance metrics (synthetic keypoints).

Layout: shoulders (-0.1, 0)/(0.1, 0) -> shoulder_mid (0, 0);
hips (-0.08, 0.2)/(0.08, 0.2) -> hip_mid (0, 0.2), torso length 0.2;
ankles (-0.075, 1.0)/(0.075, 1.0) -> ankle distance 0.15, ankle_mid (0, 1.0).
Hence stance_width_ratio = 0.15 / 0.2 = 0.75 and com_offset_ratio = 0.0,
both inside the (uncalibrated) DEFAULT_TARGETS ranges; see docs/STANCE.md.
"""

from __future__ import annotations

import pytest

from archery_trainer.issues import DEFAULT_TARGETS, evaluate_shot
from archery_trainer.metrics import (
    com_offset_ratio,
    compute_metrics,
    stance_width_ratio,
    support_position_ratio,
)
from archery_trainer.pose import REQUIRED_KEYPOINTS


def _kp(hip_shift_x: float = 0.0, ankle_vis: float | None = None):
    """Build synthetic tuple (or dict, if ankle_vis given) keypoints.

    When ``ankle_vis`` is given, all points are dicts; only the ankles
    carry that visibility, the rest carry 0.9.
    """

    def pt(x: float, y: float, vis: float | None = None):
        if ankle_vis is None:
            return (x, y)
        return {"x": x, "y": y, "z": 0.0, "visibility": 0.9 if vis is None else vis}

    return {
        "left_shoulder": pt(-0.1, 0.0),
        "right_shoulder": pt(0.1, 0.0),
        "left_hip": pt(-0.08 + hip_shift_x, 0.2),
        "right_hip": pt(0.08 + hip_shift_x, 0.2),
        "left_ankle": pt(-0.075, 1.0, vis=ankle_vis),
        "right_ankle": pt(0.075, 1.0, vis=ankle_vis),
    }


# --- pose keypoints ---------------------------------------------------------

def test_required_keypoints_include_ankles_and_feet():
    for name in (
        "left_ankle",
        "right_ankle",
        "left_heel",
        "right_heel",
        "left_foot_index",
        "right_foot_index",
    ):
        assert name in REQUIRED_KEYPOINTS


# --- stance_width_ratio -----------------------------------------------------

def test_stance_width_ratio_synthetic():
    """0.15 ankle distance / 0.2 torso = 0.75."""
    assert stance_width_ratio(_kp()) == pytest.approx(0.75, abs=1e-9)


def test_stance_width_ratio_in_default_targets():
    value = stance_width_ratio(_kp())
    target = DEFAULT_TARGETS["stance_width_ratio"]
    assert target["min"] <= value <= target["max"]
    assert evaluate_shot({"stance_width_ratio": value}) == []


def test_stance_width_ratio_missing_ankle_raises_key_error():
    kp = _kp()
    del kp["left_ankle"]
    with pytest.raises(KeyError):
        stance_width_ratio(kp)


# --- com_offset_ratio -------------------------------------------------------

def test_com_offset_ratio_centered():
    """hip_mid_x == ankle_mid_x == 0 -> 0.0."""
    assert com_offset_ratio(_kp()) == pytest.approx(0.0, abs=1e-9)


def test_com_offset_ratio_in_default_targets():
    value = com_offset_ratio(_kp())
    target = DEFAULT_TARGETS["com_offset_ratio"]
    assert target["min"] <= value <= target["max"]
    assert evaluate_shot({"com_offset_ratio": value}) == []


def test_com_offset_ratio_hip_shift_boundary():
    """Hips shifted +0.04 in x: nominally 0.04 / 0.2 = 0.2 (upper boundary).

    Torso length is the Euclidean shoulder_mid->hip_mid distance, so the
    diagonal shift lengthens it slightly (sqrt(0.04**2 + 0.2**2) ~= 0.204)
    and the ratio lands just below 0.2 (~0.196) -- effectively at the
    boundary, and in range per evaluate_shot's inclusive comparison.
    """
    value = com_offset_ratio(_kp(hip_shift_x=0.04))
    assert value == pytest.approx(0.2, abs=0.01)
    assert evaluate_shot({"com_offset_ratio": value}) == []


def test_com_offset_ratio_hip_shift_beyond_boundary_is_issue():
    value = com_offset_ratio(_kp(hip_shift_x=0.06))
    # Euclidean torso: sqrt(0.06**2 + 0.2**2) ~= 0.209, ratio ~= 0.287 (> 0.2).
    assert value == pytest.approx(0.287, abs=1e-3)
    assert value > DEFAULT_TARGETS["com_offset_ratio"]["max"]
    issues = evaluate_shot({"com_offset_ratio": value})
    assert [i["code"] for i in issues] == ["com_offset_ratio_out_of_range"]


# --- support_position_ratio ---------------------------------------------------


def _support_kp(
    hip_mid_x: float = 0.4,
    left_ankle_x: float = 0.2,
    right_ankle_x: float = 0.6,
    ankle_vis: float | None = None,
):
    """Synthetic keypoints for support_position_ratio.

    Hips are symmetric about ``hip_mid_x``; ankles default to x=0.2/0.6
    (span 0.4). When ``ankle_vis`` is given, all points are dicts; only
    the ankles carry that visibility, the rest carry 0.9.
    """

    def pt(x: float, y: float, vis: float | None = None):
        if ankle_vis is None:
            return (x, y)
        return {"x": x, "y": y, "z": 0.0, "visibility": 0.9 if vis is None else vis}

    return {
        "left_hip": pt(hip_mid_x - 0.05, 0.5),
        "right_hip": pt(hip_mid_x + 0.05, 0.5),
        "left_ankle": pt(left_ankle_x, 1.0, vis=ankle_vis),
        "right_ankle": pt(right_ankle_x, 1.0, vis=ankle_vis),
    }


def test_support_position_ratio_midway():
    """hip_mid_x=0.4 between ankles 0.2..0.6 -> (0.4-0.2)/0.4 = 0.5."""
    assert support_position_ratio(_support_kp()) == pytest.approx(0.5, abs=1e-9)


def test_support_position_ratio_at_left_ankle():
    """hip_mid_x=0.2 == left ankle x -> 0.0."""
    kp = _support_kp(hip_mid_x=0.2)
    assert support_position_ratio(kp) == pytest.approx(0.0, abs=1e-9)


def test_support_position_ratio_zero_span_raises_and_is_skipped():
    kp = _support_kp(hip_mid_x=0.4, left_ankle_x=0.4, right_ankle_x=0.4)
    with pytest.raises(ValueError):
        support_position_ratio(kp)
    assert "support_position_ratio" not in compute_metrics(kp)


def test_support_position_ratio_low_ankle_visibility_skipped_in_compute_metrics():
    """Ankle visibility 0.3 (< default 0.5) -> skipped in compute_metrics."""
    metrics = compute_metrics(_support_kp(ankle_vis=0.3))
    assert "support_position_ratio" not in metrics


def test_support_position_ratio_in_compute_metrics_and_default_targets():
    metrics = compute_metrics(_support_kp())
    assert metrics["support_position_ratio"] == pytest.approx(0.5, abs=1e-9)
    target = DEFAULT_TARGETS["support_position_ratio"]
    assert target["min"] == 0.25
    assert target["max"] == 0.75
    assert evaluate_shot({"support_position_ratio": 0.5}) == []


# --- compute_metrics integration --------------------------------------------

def test_compute_metrics_includes_stance_metrics():
    metrics = compute_metrics(_kp())
    assert metrics["stance_width_ratio"] == pytest.approx(0.75, abs=1e-9)
    assert metrics["com_offset_ratio"] == pytest.approx(0.0, abs=1e-9)
    # hip_mid_x=0 midway between ankles -0.075..0.075 -> 0.5
    assert metrics["support_position_ratio"] == pytest.approx(0.5, abs=1e-9)


def test_compute_metrics_low_ankle_visibility_skips_both_stance_metrics():
    """Dict points with ankle visibility 0.3 (< default 0.5) -> both skipped."""
    metrics = compute_metrics(_kp(ankle_vis=0.3))
    assert "stance_width_ratio" not in metrics
    assert "com_offset_ratio" not in metrics
    assert "support_position_ratio" not in metrics


def test_compute_metrics_missing_ankles_skips_without_raising():
    kp = _kp()
    del kp["left_ankle"]
    del kp["right_ankle"]
    metrics = compute_metrics(kp)  # must not raise
    assert "stance_width_ratio" not in metrics
    assert "com_offset_ratio" not in metrics
    assert "support_position_ratio" not in metrics
