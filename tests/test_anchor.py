"""Tests for the draw-arm angle and anchoring-start detection."""

import pytest

from archery_trainer.anchor import (
    anchoring_start_index,
    elbow_angle_deg,
    shooting_time_seconds,
)


def test_straight_arm_is_180_degrees():
    assert elbow_angle_deg((0, 0), (1, 0), (2, 0)) == pytest.approx(180.0, abs=1e-6)


def test_right_angle_elbow_is_90_degrees():
    assert elbow_angle_deg((0, 1), (0, 0), (1, 0)) == pytest.approx(90.0, abs=1e-6)


def test_accepts_dict_points():
    assert elbow_angle_deg({"x": 0.0, "y": 1.0}, {"x": 0.0, "y": 0.0}, {"x": 1.0, "y": 0.0}) == pytest.approx(90.0)


def test_coincident_point_raises():
    with pytest.raises(ValueError):
        elbow_angle_deg((0, 0), (0, 0), (1, 0))


def _steady(angle, n):
    return [angle] * n


def test_steady_low_angle_detected_after_window():
    # drawing: angle falls quickly from 120 to 20, then holds steady
    draw = [120 - 10 * i for i in range(11)]          # 120 .. 20
    seq = draw + _steady(20.0, 15)
    idx = anchoring_start_index(seq)
    assert idx is not None
    assert seq[idx] < 25.0
    assert idx >= 10  # needs a full window of frame changes


def test_no_anchoring_when_angle_stays_high():
    assert anchoring_start_index(_steady(90.0, 40)) is None


def test_no_anchoring_when_angle_still_changing():
    seq = [20.0 + 2.0 * i * (-1) ** i for i in range(40)]  # jitters by 2 deg per frame
    assert anchoring_start_index(seq) is None


def test_missing_angles_break_the_window():
    seq = [20.0] * 5 + [None] + [20.0] * 15
    idx = anchoring_start_index(seq, window=10)
    assert idx is not None and idx >= 11


def test_shooting_time_uses_fps():
    seq = [120 - 10 * i for i in range(11)] + _steady(20.0, 30)
    start = anchoring_start_index(seq)
    t = shooting_time_seconds(seq, release_index=start + 30, fps=30.0)
    assert t == pytest.approx(1.0)


def test_shooting_time_none_without_anchoring():
    assert shooting_time_seconds(_steady(90.0, 40), release_index=30) is None


def test_invalid_window_and_fps():
    with pytest.raises(ValueError):
        anchoring_start_index([1.0] * 5, window=0)
    with pytest.raises(ValueError):
        shooting_time_seconds([20.0] * 40, release_index=30, fps=0)
