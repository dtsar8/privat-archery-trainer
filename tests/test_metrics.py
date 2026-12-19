"""Unit tests for archery_trainer.metrics (synthetic keypoints).

Covers: angle_3pts, bow_arm_angle, draw_elbow_proxy.
KTP-P1: normal cases + edge case per function.
"""

import math

import pytest

from archery_trainer.metrics import angle_3pts, bow_arm_angle, draw_elbow_proxy


# --- angle_3pts -----------------------------------------------------------

def test_angle_3pts_right_angle():
    """90 degrees at vertex b."""
    a = (0.0, 1.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    assert angle_3pts(a, b, c) == pytest.approx(90.0, abs=1e-3)


def test_angle_3pts_straight_line():
    """180 degrees (collinear) at vertex b — edge case."""
    a = (-1.0, 0.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    assert angle_3pts(a, b, c) == pytest.approx(180.0, abs=1e-3)


def test_angle_3pts_acute_45():
    """45 degrees at vertex b."""
    a = (1.0, 1.0)
    b = (0.0, 0.0)
    c = (1.0, 0.0)
    assert angle_3pts(a, b, c) == pytest.approx(45.0, abs=1e-3)


# --- bow_arm_angle --------------------------------------------------------

def test_bow_arm_angle_straight():
    """Straight bow arm (shoulder-elbow-wrist collinear) -> ~180 degrees."""
    keypoints = {
        "left_shoulder": (0.0, 0.0),
        "left_elbow": (1.0, 0.0),
        "left_wrist": (2.0, 0.0),
    }
    assert bow_arm_angle(keypoints, side="left") == pytest.approx(180.0, abs=1e-3)


def test_bow_arm_angle_bent_90():
    """Bent bow arm at 90 degrees -> typical 'broken' bow arm signal."""
    keypoints = {
        "left_shoulder": (0.0, 1.0),
        "left_elbow": (0.0, 0.0),
        "left_wrist": (1.0, 0.0),
    }
    assert bow_arm_angle(keypoints, side="left") == pytest.approx(90.0, abs=1e-3)


def test_bow_arm_angle_slightly_bent():
    """Slightly bent bow arm (realistic) -> just under 180 degrees."""
    keypoints = {
        "left_shoulder": (0.0, 0.0),
        "left_elbow": (1.0, 0.1),
        "left_wrist": (2.0, 0.0),
    }
    angle = bow_arm_angle(keypoints, side="left")
    assert 150.0 < angle < 180.0


# --- draw_elbow_proxy -----------------------------------------------------

def _draw_kp(elbow_y: float):
    """Helper: build minimal keypoints for draw_elbow_proxy.

    Shoulder-wrist line is horizontal (y=0) from right shoulder to right wrist.
    Draw side is 'right'; elbow x lies between shoulder and wrist, y is the variable.
    With this layout the reference line is y=0 at elbow x, so the proxy equals elbow_y.
    """
    return {
        "right_shoulder": (0.0, 0.0),
        "right_elbow": (0.5, elbow_y),
        "right_wrist": (1.0, 0.0),
        "left_shoulder": (1.0, 0.0),
    }


def test_draw_elbow_proxy_level():
    """Elbow exactly on the shoulder line -> proxy is zero (edge/baseline)."""
    assert draw_elbow_proxy(_draw_kp(0.0), side="right") == pytest.approx(0.0, abs=1e-3)


def test_draw_elbow_proxy_offset_nonzero():
    """Elbow off the shoulder line -> non-zero proxy magnitude."""
    val = draw_elbow_proxy(_draw_kp(0.3), side="right")
    assert abs(val) > 0.0


def test_draw_elbow_proxy_symmetric():
    """Opposite offsets produce opposite signs (symmetry property)."""
    above = draw_elbow_proxy(_draw_kp(0.3), side="right")
    below = draw_elbow_proxy(_draw_kp(-0.3), side="right")
    assert above == pytest.approx(-below, abs=1e-3)
