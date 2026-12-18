"""Unit tests for shot issue evaluation (Ist vs. Zielbereich).

KTP-P1: no issue when value is in range, issue when out of range.
"""

import pytest

from archery_trainer.issues import evaluate_shot


def test_evaluate_shot_no_issue_when_in_range():
    """A metric value inside the target range produces no issues."""
    metrics = {"bow_arm_angle": 170.0}
    targets = {"bow_arm_angle": {"min": 160.0, "max": 180.0}}

    issues = evaluate_shot(metrics, targets)

    assert issues == []


def test_evaluate_shot_issue_when_below_range():
    """A metric value below the target range produces an issue."""
    metrics = {"bow_arm_angle": 140.0}
    targets = {"bow_arm_angle": {"min": 160.0, "max": 180.0}}

    issues = evaluate_shot(metrics, targets)

    assert len(issues) >= 1


def test_evaluate_shot_issue_when_above_range():
    """A metric value above the target range produces an issue (edge/out-of-range)."""
    metrics = {"draw_elbow_proxy": 15.0}
    targets = {"draw_elbow_proxy": {"min": -5.0, "max": 5.0}}

    issues = evaluate_shot(metrics, targets)

    assert len(issues) >= 1


def test_evaluate_shot_boundary_in_range():
    """A value exactly on the boundary is treated as in range (no issue)."""
    metrics = {"bow_arm_angle": 160.0}
    targets = {"bow_arm_angle": {"min": 160.0, "max": 180.0}}

    issues = evaluate_shot(metrics, targets)

    assert issues == []
