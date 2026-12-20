"""Draw-arm angle and anchoring-start detection, adapted from a published method.

The method follows a published approach (MDPI Applied Sciences, 2024, CC BY, see
docs/SOURCES.md, item 7.1): the draw-arm elbow angle is computed from shoulder,
elbow and wrist; the anchoring phase starts when the angle is below a threshold and
its frame-to-frame change is small over a window of frames.

The default thresholds come from that paper. They were set on frontal broadcast
footage and are NOT calibrated for the side view used by this project.
"""

from __future__ import annotations

import math
from typing import Sequence

Point = tuple[float, float]


DEFAULT_MAX_ANGLE_DEG = 25.0      # paper: arm angle below 25 degrees
DEFAULT_MAX_CHANGE_DEG = 1.0      # paper: mean frame-to-frame change below 1 degree
DEFAULT_WINDOW = 10               # paper: last 10 consecutive frames


def _xy(point) -> Point:
    if isinstance(point, dict):
        return float(point["x"]), float(point["y"])
    return float(point[0]), float(point[1])


def elbow_angle_deg(shoulder, elbow, wrist) -> float:
    """Angle at the elbow in degrees (180 = straight arm, small values = strongly bent)."""
    ax, ay = _xy(shoulder)
    bx, by = _xy(elbow)
    cx, cy = _xy(wrist)
    v1 = (ax - bx, ay - by)
    v2 = (cx - bx, cy - by)
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 == 0.0 or n2 == 0.0:
        raise ValueError("elbow angle undefined: a point coincides with the elbow")
    cos = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(cos))


def anchoring_start_index(
    angles: Sequence[float],
    max_angle_deg: float = DEFAULT_MAX_ANGLE_DEG,
    max_change_deg: float = DEFAULT_MAX_CHANGE_DEG,
    window: int = DEFAULT_WINDOW,
) -> int | None:
    """Return the first frame index where the anchoring condition holds, or None.

    The condition at frame ``t`` (needs ``window`` frame-to-frame changes before it):
    the mean absolute change over the last ``window`` frames is below
    ``max_change_deg`` AND the angle at ``t`` is below ``max_angle_deg``.
    Frames with a missing angle (None) break the window.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    changes: list[float | None] = [None]
    for prev, cur in zip(angles, angles[1:]):
        if prev is None or cur is None:
            changes.append(None)
        else:
            changes.append(abs(cur - prev))
    for t in range(window, len(angles)):
        angle = angles[t]
        recent = changes[t - window + 1 : t + 1]
        if angle is None or any(c is None for c in recent):
            continue
        if angle < max_angle_deg and sum(recent) / window < max_change_deg:
            return t
    return None


def shooting_time_seconds(
    angles: Sequence[float],
    release_index: int,
    fps: float = 30.0,
    **kwargs,
) -> float | None:
    """Anchoring-to-release time in seconds, or None if no anchoring start is found."""
    if fps <= 0:
        raise ValueError("fps must be positive")
    start = anchoring_start_index(angles, **kwargs)
    if start is None or release_index < start:
        return None
    return (release_index - start) / fps
