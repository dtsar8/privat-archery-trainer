"""Geometric metrics computed from 2D pose keypoints.

This module operates on synthetic or estimated pose keypoints and provides
simple, uncalibrated proxies for archery form evaluation. All functions are
pure and side-effect free so they can be unit-tested without a pose model.

Keypoints are expected as a mapping of landmark names to points. A point may be
either a sequence ``(x, y)`` (2D or 3D) or a mapping with ``"x"`` and ``"y"``
keys, such as the dicts returned by ``pose.PoseEstimator.estimate``.
Required landmark names for the provided helpers are:
``nose``, ``left_shoulder``, ``right_shoulder``, ``left_elbow``,
``right_elbow``, ``left_wrist``, ``right_wrist``, ``left_hip``,
``right_hip``.
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Sequence, Union

Point = Union[Sequence[float], Mapping[str, float]]
Keypoints = Mapping[str, Point]

_VALID_SIDES = {"left", "right"}


def _as_xy(point: Point) -> tuple[float, float]:
    """Normalize a point to an ``(x, y)`` float tuple.

    Accepts either a sequence whose first two items are x and y, or a mapping
    with ``"x"`` and ``"y"`` keys (e.g. ``{"x": 0.5, "y": 0.1, "z": 0.0,
    "visibility": 0.9}``). Extra coordinates or fields are ignored.

    Args:
        point: Sequence ``(x, y)`` or mapping with ``"x"`` and ``"y"``.

    Returns:
        A tuple ``(x, y)`` of floats.

    Raises:
        KeyError: If a mapping point lacks ``"x"`` or ``"y"``.
        ValueError: If a sequence point has fewer than two coordinates.
    """
    if isinstance(point, Mapping):
        return float(point["x"]), float(point["y"])
    if len(point) < 2:
        raise ValueError("Point must contain at least x and y coordinates")
    return float(point[0]), float(point[1])


def _get_point(keypoints: Keypoints, name: str) -> tuple[float, float]:
    """Return a named point from a keypoints mapping as ``(x, y)``.

    Args:
        keypoints: Mapping of landmark names to points (sequences or
            ``"x"``/``"y"`` mappings).
        name: Landmark name to retrieve.

    Returns:
        The ``(x, y)`` tuple associated with ``name``.

    Raises:
        KeyError: If ``name`` is not present in ``keypoints``.
        ValueError: If the point does not contain at least x and y coordinates.
    """
    if name not in keypoints:
        raise KeyError(f"Missing keypoint: {name!r}")
    try:
        return _as_xy(keypoints[name])
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ValueError(
            f"Keypoint {name!r} must contain at least x and y coordinates"
        ) from exc


def _side_point(keypoints: Keypoints, base: str, side: str) -> tuple[float, float]:
    """Return a side-specific landmark (e.g. ``left_shoulder``).

    Args:
        keypoints: Mapping of landmark names to points.
        base: Base landmark name such as ``"shoulder"`` or ``"elbow"``.
        side: Body side, either ``"left"`` or ``"right"``.

    Returns:
        The point for ``f"{side}_{base}"``.

    Raises:
        ValueError: If ``side`` is not supported.
        KeyError: If the requested landmark is missing.
    """
    if side not in _VALID_SIDES:
        raise ValueError(f"Invalid side {side!r}; expected one of {sorted(_VALID_SIDES)!r}")
    return _get_point(keypoints, f"{side}_{base}")


def angle_3pts(a: Point, b: Point, c: Point) -> float:
    """Compute the angle at point ``b`` formed by points ``a-b-c``.

    The angle is measured between vectors ``b -> a`` and ``b -> c`` and is
    returned in degrees in the range ``[0, 180]``.

    Args:
        a: First point.
        b: Vertex point where the angle is measured.
        c: Third point.

    Returns:
        Angle at ``b`` in degrees.

    Raises:
        ValueError: If either vector has zero length, making the angle undefined.
    """
    bax = float(a[0]) - float(b[0])
    bay = float(a[1]) - float(b[1])
    bcx = float(c[0]) - float(b[0])
    bcy = float(c[1]) - float(b[1])

    norm_ba = math.hypot(bax, bay)
    norm_bc = math.hypot(bcx, bcy)
    if norm_ba == 0.0 or norm_bc == 0.0:
        raise ValueError("Cannot compute angle: a zero-length vector was provided")

    cosine = (bax * bcx + bay * bcy) / (norm_ba * norm_bc)
    # Clamp for numerical stability (floating point drift can push slightly outside [-1, 1]).
    cosine = max(-1.0, min(1.0, cosine))
    return math.degrees(math.acos(cosine))


def bow_arm_angle(keypoints: Keypoints, side: str = "left") -> float:
    """Return the bow-arm elbow angle in degrees.

    The angle is measured at the elbow between the shoulder-elbow and
    wrist-elbow segments (i.e. ``shoulder - elbow - wrist``). A fully straight
    arm corresponds to approximately 180 degrees; smaller values indicate a more
    flexed bow arm.

    Args:
        keypoints: Mapping of landmark names to points.
        side: Bow-arm side, either ``"left"`` or ``"right"``. Defaults to
            ``"left"``.

    Returns:
        Elbow angle of the bow arm in degrees.

    Raises:
        ValueError: If ``side`` is invalid or the angle is undefined.
        KeyError: If required landmarks are missing.
    """
    shoulder = _side_point(keypoints, "shoulder", side)
    elbow = _side_point(keypoints, "elbow", side)
    wrist = _side_point(keypoints, "wrist", side)
    return angle_3pts(shoulder, elbow, wrist)


def draw_elbow_proxy(keypoints: Keypoints, side: str = "right") -> float:
    """Return a vertical-displacement proxy for the draw elbow.

    This metric estimates how far the draw elbow sits above or below the
    shoulder-wrist line in image coordinates. It is a 2D proxy (not a true 3D
    measurement) and is intended for uncalibrated MVP evaluation.

    The value is computed as ``elbow_y - line_y_at_elbow_x``, where
    ``line_y_at_elbow_x`` is the y coordinate of the straight line connecting
    shoulder and wrist evaluated at the elbow's x position. In image coordinates
    (y increases downward), a positive value means the elbow is below the
    shoulder-wrist line and a negative value means it is above it.

    Args:
        keypoints: Mapping of landmark names to points.
        side: Draw-arm side, either ``"left"`` or ``"right"``. Defaults to
            ``"right"``.

    Returns:
        Vertical displacement of the draw elbow relative to the shoulder-wrist
        line, in the same coordinate units as the input keypoints.

    Raises:
        ValueError: If ``side`` is invalid or shoulder and wrist share the same
            x coordinate (the proxy is undefined for a vertical shoulder-wrist
            line in this formulation).
        KeyError: If required landmarks are missing.
    """
    shoulder = _side_point(keypoints, "shoulder", side)
    elbow = _side_point(keypoints, "elbow", side)
    wrist = _side_point(keypoints, "wrist", side)

    shoulder_x, shoulder_y = shoulder
    elbow_x, elbow_y = elbow
    wrist_x, wrist_y = wrist

    dx = wrist_x - shoulder_x
    if dx == 0.0:
        raise ValueError(
            "Cannot compute draw_elbow_proxy: shoulder and wrist have identical x coordinates"
        )

    # Linear interpolation/extrapolation of the shoulder-wrist line at elbow_x.
    t = (elbow_x - shoulder_x) / dx
    line_y_at_elbow_x = shoulder_y + t * (wrist_y - shoulder_y)
    return elbow_y - line_y_at_elbow_x


def compute_metrics(
    keypoints: Keypoints,
    targets: Mapping[str, Any] | None = None,
) -> dict[str, float]:
    """Compute all available shot metrics from pose keypoints.

    Currently computes ``"bow_arm_angle"`` and ``"draw_elbow_proxy"``. Sides
    are read from ``targets`` (keys ``"bow_side"`` and ``"draw_side"``) and
    default to ``"left"`` for the bow arm and ``"right"`` for the draw arm.
    A metric is omitted, rather than raising, when its landmarks are missing
    or when it is mathematically undefined for the given points.

    Args:
        keypoints: Mapping of landmark names to points. Points may be ``(x, y)``
            sequences or mappings with ``"x"`` and ``"y"`` keys.
        targets: Optional settings. Only the ``"bow_side"`` and ``"draw_side"``
            entries are read here; other entries are ignored.

    Returns:
        Mapping of metric name to value. Empty if no metric could be computed.
    """
    options = targets or {}
    bow_side = options.get("bow_side", "left")
    draw_side = options.get("draw_side", "right")

    metrics: dict[str, float] = {}
    try:
        metrics["bow_arm_angle"] = bow_arm_angle(keypoints, side=bow_side)
    except (KeyError, ValueError):
        pass
    try:
        metrics["draw_elbow_proxy"] = draw_elbow_proxy(keypoints, side=draw_side)
    except (KeyError, ValueError):
        pass
    return metrics
