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
``right_hip``, ``left_ankle``, ``right_ankle`` (the stance metrics also
accept points with ``left_heel``/``right_heel`` and
``left_foot_index``/``right_foot_index`` in the mapping, but do not use
them yet).
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Sequence, Union

Point = Union[Sequence[float], Mapping[str, float]]
Keypoints = Mapping[str, Point]

_VALID_SIDES = {"left", "right"}


def _as_xy(
    point: Point, min_visibility: float | None = None
) -> tuple[float, float]:
    """Normalize a point to an ``(x, y)`` float tuple.

    Accepts either a sequence whose first two items are x and y, or a mapping
    with ``"x"`` and ``"y"`` keys (e.g. ``{"x": 0.5, "y": 0.1, "z": 0.0,
    "visibility": 0.9}``). Extra coordinates or fields are ignored.

    Args:
        point: Sequence ``(x, y)`` or mapping with ``"x"`` and ``"y"``.
        min_visibility: Optional visibility threshold. When not ``None`` and
            the point is a mapping containing ``"visibility"`` with a value
            below the threshold, the point is rejected. Points without a
            ``"visibility"`` key (e.g. plain sequences) are never rejected
            for visibility.

    Returns:
        A tuple ``(x, y)`` of floats.

    Raises:
        KeyError: If a mapping point lacks ``"x"`` or ``"y"``.
        ValueError: If a sequence point has fewer than two coordinates, or
            the point's ``"visibility"`` is below ``min_visibility``
            (``"low visibility"``).
    """
    if isinstance(point, Mapping):
        if (
            min_visibility is not None
            and "visibility" in point
            and float(point["visibility"]) < min_visibility
        ):
            raise ValueError("low visibility")
        return float(point["x"]), float(point["y"])
    if len(point) < 2:
        raise ValueError("Point must contain at least x and y coordinates")
    return float(point[0]), float(point[1])


def _get_point(
    keypoints: Keypoints, name: str, min_visibility: float | None = None
) -> tuple[float, float]:
    """Return a named point from a keypoints mapping as ``(x, y)``.

    Args:
        keypoints: Mapping of landmark names to points (sequences or
            ``"x"``/``"y"`` mappings).
        name: Landmark name to retrieve.
        min_visibility: Optional visibility threshold forwarded to
            :func:`_as_xy`; ``None`` (default) disables visibility filtering.

    Returns:
        The ``(x, y)`` tuple associated with ``name``.

    Raises:
        KeyError: If ``name`` is not present in ``keypoints``.
        ValueError: If the point does not contain at least x and y coordinates,
            or its ``"visibility"`` is below ``min_visibility``.
    """
    if name not in keypoints:
        raise KeyError(f"Missing keypoint: {name!r}")
    try:
        return _as_xy(keypoints[name], min_visibility=min_visibility)
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        if str(exc) == "low visibility":
            raise ValueError("low visibility") from exc
        raise ValueError(
            f"Keypoint {name!r} must contain at least x and y coordinates"
        ) from exc


def _side_point(
    keypoints: Keypoints, base: str, side: str, min_visibility: float | None = None
) -> tuple[float, float]:
    """Return a side-specific landmark (e.g. ``left_shoulder``).

    Args:
        keypoints: Mapping of landmark names to points.
        base: Base landmark name such as ``"shoulder"`` or ``"elbow"``.
        side: Body side, either ``"left"`` or ``"right"``.
        min_visibility: Optional visibility threshold forwarded to
            :func:`_get_point`; ``None`` (default) disables filtering.

    Returns:
        The point for ``f"{side}_{base}"``.

    Raises:
        ValueError: If ``side`` is not supported, or the point's
            ``"visibility"`` is below ``min_visibility``.
        KeyError: If the requested landmark is missing.
    """
    if side not in _VALID_SIDES:
        raise ValueError(f"Invalid side {side!r}; expected one of {sorted(_VALID_SIDES)!r}")
    return _get_point(keypoints, f"{side}_{base}", min_visibility=min_visibility)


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


def bow_arm_angle(
    keypoints: Keypoints, side: str = "left", min_visibility: float | None = None
) -> float:
    """Return the bow-arm elbow angle in degrees.

    The angle is measured at the elbow between the shoulder-elbow and
    wrist-elbow segments (i.e. ``shoulder - elbow - wrist``). A fully straight
    arm corresponds to approximately 180 degrees; smaller values indicate a more
    flexed bow arm.

    Args:
        keypoints: Mapping of landmark names to points.
        side: Bow-arm side, either ``"left"`` or ``"right"``. Defaults to
            ``"left"``.
        min_visibility: Optional visibility threshold; ``None`` (default)
            disables filtering, preserving the direct-call behaviour.
            :func:`compute_metrics` passes its threshold explicitly.

    Returns:
        Elbow angle of the bow arm in degrees.

    Raises:
        ValueError: If ``side`` is invalid, the angle is undefined, or a
            point's ``"visibility"`` is below ``min_visibility``.
        KeyError: If required landmarks are missing.
    """
    shoulder = _side_point(keypoints, "shoulder", side, min_visibility=min_visibility)
    elbow = _side_point(keypoints, "elbow", side, min_visibility=min_visibility)
    wrist = _side_point(keypoints, "wrist", side, min_visibility=min_visibility)
    return angle_3pts(shoulder, elbow, wrist)


def draw_elbow_proxy(
    keypoints: Keypoints, side: str = "right", min_visibility: float | None = None
) -> float:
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
        min_visibility: Optional visibility threshold; ``None`` (default)
            disables filtering, preserving the direct-call behaviour.
            :func:`compute_metrics` passes its threshold explicitly.

    Returns:
        Vertical displacement of the draw elbow relative to the shoulder-wrist
        line, in the same coordinate units as the input keypoints.

    Raises:
        ValueError: If ``side`` is invalid or shoulder and wrist share the same
            x coordinate (the proxy is undefined for a vertical shoulder-wrist
            line in this formulation).
        KeyError: If required landmarks are missing.
    """
    shoulder = _side_point(keypoints, "shoulder", side, min_visibility=min_visibility)
    elbow = _side_point(keypoints, "elbow", side, min_visibility=min_visibility)
    wrist = _side_point(keypoints, "wrist", side, min_visibility=min_visibility)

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


def _midpoint(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    """Return the midpoint of two ``(x, y)`` points."""
    return ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)


def _torso_geometry(
    keypoints: Keypoints, min_visibility: float | None = None
) -> tuple[tuple[float, float], tuple[float, float], float]:
    """Return ``(shoulder_mid, hip_mid, torso_length)``.

    Torso length is the distance between the midpoint of the shoulders
    and the midpoint of the hips. Raises ``ValueError`` if that distance
    is zero and ``KeyError`` if any required landmark is missing.
    """
    shoulder_mid = _midpoint(
        _get_point(keypoints, "left_shoulder", min_visibility=min_visibility),
        _get_point(keypoints, "right_shoulder", min_visibility=min_visibility),
    )
    hip_mid = _midpoint(
        _get_point(keypoints, "left_hip", min_visibility=min_visibility),
        _get_point(keypoints, "right_hip", min_visibility=min_visibility),
    )
    torso_length = math.hypot(
        shoulder_mid[0] - hip_mid[0], shoulder_mid[1] - hip_mid[1]
    )
    if torso_length == 0.0:
        raise ValueError(
            "Cannot compute stance metric: torso length is zero "
            "(shoulder_mid and hip_mid coincide)"
        )
    return shoulder_mid, hip_mid, torso_length


def stance_width_ratio(
    keypoints: Keypoints, min_visibility: float | None = None
) -> float:
    """Return ankle distance normalized by torso length.

    This is a 2D proxy for stance width ("feet roughly shoulder-width
    apart", in a neutral stance; Wikipedia, "Modern form"). [name removed]
    [name removed]'s *Recurve Form Series* Ep. 4 ("Set Position: Stance and
    Posture") describes an open stance turned 10-15 degrees toward the
    target line with the feet slightly wider than the shoulders; the
    open-stance angle itself is *not* measured here (see docs/STANCE.md).

    The value is ``distance(left_ankle, right_ankle) / torso_length``,
    where torso length is the distance between the shoulder midpoint
    and the hip midpoint (see :func:`_torso_geometry`). It is
    dimensionless and therefore comparable across zoom/framing.

    Args:
        keypoints: Mapping of landmark names to points (``(x, y)``
            sequences or mappings with ``"x"``/``"y"`` keys).
        min_visibility: Optional visibility threshold; ``None`` (default)
            disables filtering, preserving the direct-call behaviour.
            :func:`compute_metrics` passes its threshold explicitly.

    Returns:
        Ankle-to-ankle distance divided by torso length.

    Raises:
        KeyError: If required landmarks (shoulders, hips, ankles) are missing.
        ValueError: If torso length is zero, or a point's ``"visibility"``
            is below ``min_visibility``.
    """
    _, _, torso_length = _torso_geometry(keypoints, min_visibility=min_visibility)
    left_ankle = _get_point(keypoints, "left_ankle", min_visibility=min_visibility)
    right_ankle = _get_point(keypoints, "right_ankle", min_visibility=min_visibility)
    ankle_distance = math.hypot(
        left_ankle[0] - right_ankle[0], left_ankle[1] - right_ankle[1]
    )
    return ankle_distance / torso_length


def com_offset_ratio(
    keypoints: Keypoints, min_visibility: float | None = None
) -> float:
    """Return hip-midpoint offset from ankle midpoint, normalized by torso length.

    This is a 2D proxy for the "hips over feet" element of the set
    position ([name removed], *Recurve Form Series* Ep. 4): the pelvis should
    sit roughly over the feet rather than turned/thrown toward the
    target, with the centre of pressure balanced between the feet. The
    60/40 forefoot/heel weight distribution [name removed] describes is *not*
    measured by pose alone (see docs/STANCE.md); this metric only
    captures the horizontal (image-x) alignment of hips over ankles.

    The value is ``(hip_mid_x - ankle_mid_x) / torso_length``. Sign
    convention: positive means the hip midpoint is further toward
    ``+x`` in the image — i.e. toward the target *only if* the target is
    in the ``+x`` direction in this frame. The target direction in the
    image is not fixed (it depends on camera side/mirroring), so this is
    honestly a 2D proxy in image coordinates, not a signed
    toward/away-from-target measurement.

    Args:
        keypoints: Mapping of landmark names to points (``(x, y)``
            sequences or mappings with ``"x"``/``"y"`` keys).
        min_visibility: Optional visibility threshold; ``None`` (default)
            disables filtering, preserving the direct-call behaviour.
            :func:`compute_metrics` passes its threshold explicitly.

    Returns:
        ``(hip_mid_x - ankle_mid_x) / torso_length`` (dimensionless).

    Raises:
        KeyError: If required landmarks (shoulders, hips, ankles) are missing.
        ValueError: If torso length is zero, or a point's ``"visibility"``
            is below ``min_visibility``.
    """
    _, hip_mid, torso_length = _torso_geometry(keypoints, min_visibility=min_visibility)
    ankle_mid = _midpoint(
        _get_point(keypoints, "left_ankle", min_visibility=min_visibility),
        _get_point(keypoints, "right_ankle", min_visibility=min_visibility),
    )
    return (hip_mid[0] - ankle_mid[0]) / torso_length


def support_position_ratio(
    keypoints: Keypoints, min_visibility: float | None = None
) -> float:
    """Return hip-midpoint position within the ankle-to-ankle span (image-x).

    The value is ``(hip_mid_x - min(ankleL_x, ankleR_x)) /
    (max(ankleL_x, ankleR_x) - min(ankleL_x, ankleR_x))``: 0.5 when the
    hip midpoint sits midway between the ankles, 0.0/1.0 at the ankles
    themselves. It is a 2D proxy in image coordinates (see
    :func:`com_offset_ratio` for the related torso-normalized variant).

    Args:
        keypoints: Mapping of landmark names to points (``(x, y)``
            sequences or mappings with ``"x"``/``"y"`` keys).
        min_visibility: Optional visibility threshold; ``None`` (default)
            disables filtering, preserving the direct-call behaviour.
            :func:`compute_metrics` passes its threshold explicitly.

    Returns:
        Hip-midpoint position within the ankle span (dimensionless).

    Raises:
        KeyError: If required landmarks (hips, ankles) are missing.
        ValueError: If both ankles share the same x (span is zero), or a
            point's ``"visibility"`` is below ``min_visibility``.
    """
    hip_mid = _midpoint(
        _get_point(keypoints, "left_hip", min_visibility=min_visibility),
        _get_point(keypoints, "right_hip", min_visibility=min_visibility),
    )
    left_ankle = _get_point(keypoints, "left_ankle", min_visibility=min_visibility)
    right_ankle = _get_point(keypoints, "right_ankle", min_visibility=min_visibility)
    min_ankle_x = min(left_ankle[0], right_ankle[0])
    max_ankle_x = max(left_ankle[0], right_ankle[0])
    span = max_ankle_x - min_ankle_x
    if span == 0.0:
        raise ValueError(
            "Cannot compute support_position_ratio: ankle x span is zero "
            "(both ankles share the same x coordinate)"
        )
    return (hip_mid[0] - min_ankle_x) / span


def compute_metrics(
    keypoints: Keypoints,
    targets: Mapping[str, Any] | None = None,
) -> dict[str, float]:
    """Compute all available shot metrics from pose keypoints.

    Currently computes ``"bow_arm_angle"``, ``"draw_elbow_proxy"``,
    ``"stance_width_ratio"``, ``"com_offset_ratio"`` and
    ``"support_position_ratio"`` (the latter three have
    no side settings). Sides
    are read from ``targets`` (keys ``"bow_side"`` and ``"draw_side"``) and
    default to ``"left"`` for the bow arm and ``"right"`` for the draw arm.
    A metric is omitted, rather than raising, when its landmarks are missing,
    when it is mathematically undefined for the given points, or when any of
    its points carries a ``"visibility"`` below the threshold. The threshold
    is read from ``targets["min_visibility"]`` and defaults to ``0.5``;
    points without a ``"visibility"`` key (e.g. plain ``(x, y)`` tuples) are
    never rejected for visibility. This filtering applies only here: direct
    calls to :func:`bow_arm_angle` / :func:`draw_elbow_proxy` /
    :func:`stance_width_ratio` / :func:`com_offset_ratio` /
    :func:`support_position_ratio` without an
    explicit ``min_visibility`` behave as before.

    Args:
        keypoints: Mapping of landmark names to points. Points may be ``(x, y)``
            sequences or mappings with ``"x"`` and ``"y"`` keys.
        targets: Optional settings. Only the ``"bow_side"``, ``"draw_side"``
            and ``"min_visibility"`` entries are read here; other entries are
            ignored.

    Returns:
        Mapping of metric name to value. Empty if no metric could be computed.
    """
    options = targets or {}
    bow_side = options.get("bow_side", "left")
    draw_side = options.get("draw_side", "right")
    min_vis = float(options.get("min_visibility", 0.5))

    metrics: dict[str, float] = {}
    try:
        metrics["bow_arm_angle"] = bow_arm_angle(
            keypoints, side=bow_side, min_visibility=min_vis
        )
    except (KeyError, ValueError):
        pass
    try:
        metrics["draw_elbow_proxy"] = draw_elbow_proxy(
            keypoints, side=draw_side, min_visibility=min_vis
        )
    except (KeyError, ValueError):
        pass
    try:
        metrics["stance_width_ratio"] = stance_width_ratio(
            keypoints, min_visibility=min_vis
        )
    except (KeyError, ValueError):
        pass
    try:
        metrics["com_offset_ratio"] = com_offset_ratio(
            keypoints, min_visibility=min_vis
        )
    except (KeyError, ValueError):
        pass
    try:
        metrics["support_position_ratio"] = support_position_ratio(
            keypoints, min_visibility=min_vis
        )
    except (KeyError, ValueError):
        pass
    return metrics
