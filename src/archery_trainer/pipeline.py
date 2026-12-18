"""End-to-end analysis pipeline for a single shot frame.

The pipeline connects pose estimation, metric extraction, issue
generation, and overlay rendering. It is intentionally small for the
MVP and tolerates missing downstream modules while the project is being
built out.
"""

from __future__ import annotations

from typing import Any, Mapping


def _safe_compute_metrics(
    keypoints: Mapping[str, Any] | None,
    targets: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute metrics from keypoints using the metrics module when available.

    Args:
        keypoints: Pose keypoints dictionary or ``None``.
        targets: Optional target/calibration values.

    Returns:
        A metrics dictionary. Returns an empty dict when no keypoints are
        available or when the metrics module is not implemented yet.
    """
    if keypoints is None:
        return {}

    try:
        from . import metrics as metrics_module  # type: ignore
    except Exception:
        # TODO: Implement archery_trainer.metrics and expose a compute_metrics function.
        return {}

    compute = getattr(metrics_module, "compute_metrics", None)
    if compute is None:
        # TODO: Add compute_metrics(keypoints, targets=None) to metrics module.
        return {}

    try:
        result = compute(keypoints, targets=targets)
        return dict(result) if isinstance(result, Mapping) else {"value": result}
    except Exception as exc:
        return {"error": f"metrics_failed: {exc}"}


def _safe_detect_issues(
    metrics: Mapping[str, Any],
    targets: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Detect issues from metrics using the issues module when available.

    Args:
        metrics: Computed metric values.
        targets: Optional target/calibration values.

    Returns:
        A list of issue dictionaries. Returns an empty list when the
        issues module is not implemented yet.
    """
    if not metrics:
        return []

    try:
        from . import issues as issues_module  # type: ignore
    except Exception:
        # TODO: Implement archery_trainer.issues and expose a detect_issues function.
        return []

    detect = getattr(issues_module, "detect_issues", None)
    if detect is None:
        # TODO: Add detect_issues(metrics, targets=None) to issues module.
        return []

    try:
        result = detect(metrics, targets=targets)
        if result is None:
            return []
        if isinstance(result, list):
            return [dict(item) if isinstance(item, Mapping) else {"message": str(item)} for item in result]
        return [{"message": str(result)}]
    except Exception as exc:
        return [{"code": "issues_error", "message": f"issue detection failed: {exc}"}]


def analyze_shot(
    frame: Any,
    pose_estimator: Any,
    targets: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Analyze a single shot frame and return structured results.

    The function runs the MVP pipeline:
    1. Estimate pose keypoints from the frame.
    2. Compute metrics from keypoints (if metrics module is available).
    3. Detect issues from metrics (if issues module is available).
    4. Draw an overlay with skeleton and issue list.

    Args:
        frame: BGR image frame (NumPy array).
        pose_estimator: Object providing ``estimate(image_bgr) -> dict|None``.
        targets: Optional calibration/target ranges for metrics and issues.

    Returns:
        A dictionary with analysis results::

            {
                "keypoints": {...} | None,
                "metrics": {...},
                "issues": [...],
                "overlay": <annotated frame>,
            }

        The function is defensive: pose/metrics/issues failures are captured
        as issue entries when possible, and overlay drawing is attempted even
        when keypoints are missing.
    """
    from .overlay import draw_overlay

    keypoints: Mapping[str, Any] | None = None
    metrics: dict[str, Any] = {}
    issues: list[dict[str, Any]] = []

    try:
        keypoints = pose_estimator.estimate(frame)
    except Exception as exc:
        issues.append({"code": "pose_error", "message": f"pose estimation failed: {exc}"})
        keypoints = None

    if keypoints is None and not any(issue.get("code") == "pose_error" for issue in issues):
        issues.append({"code": "no_pose", "message": "No pose detected in frame."})

    if keypoints is not None:
        metrics = _safe_compute_metrics(keypoints, targets=targets)
        issues.extend(_safe_detect_issues(metrics, targets=targets))

    # Draw overlay last so it reflects all known issues.
    try:
        annotated = draw_overlay(frame, keypoints, issues)
    except Exception:
        # Overlay should not crash the pipeline; return the original frame.
        annotated = frame

    return {
        "keypoints": dict(keypoints) if isinstance(keypoints, Mapping) else None,
        "metrics": metrics,
        "issues": issues,
        "overlay": annotated,
    }
