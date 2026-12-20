"""Overlay rendering for pose and issue feedback.

Draws a simple skeleton and per-shot issue list on a frame. The drawing
is defensive: missing keypoints or malformed issues do not crash the MVP.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

# Skeleton connections for the MVP keypoint subset.
_SKELETON_CONNECTIONS: tuple[tuple[str, str], ...] = (
    ("left_shoulder", "right_shoulder"),
    ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"),
    ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"),
    ("left_shoulder", "left_hip"),
    ("right_shoulder", "right_hip"),
    ("left_hip", "right_hip"),
    ("nose", "left_shoulder"),
    ("nose", "right_shoulder"),
    ("left_hip", "left_knee"),
    ("left_knee", "left_ankle"),
    ("right_hip", "right_knee"),
    ("right_knee", "right_ankle"),
    ("left_ankle", "left_foot_index"),
    ("right_ankle", "right_foot_index"),
    ("left_heel", "left_foot_index"),
    ("right_heel", "right_foot_index"),
)

_POINT_COLOR = (0, 255, 255)  # BGR: yellow
_LINE_COLOR = (0, 200, 0)  # BGR: green
_TEXT_COLOR = (255, 255, 255)  # BGR: white
_TEXT_BG_COLOR = (0, 0, 0)  # BGR: black
_SUPPORT_LINE_COLOR = (255, 0, 255)  # BGR: magenta
_COM_LINE_COLOR = (0, 165, 255)  # BGR: orange
_COM_POINT_COLOR = (0, 0, 255)  # BGR: red

_MIN_VISIBILITY = 0.5


def _is_visible(point: Any) -> bool:
    """Return whether a keypoint passes the visibility gate.

    Points without a ``visibility`` key are drawn as before; points with
    ``visibility < 0.5`` are neither drawn nor connected.
    """
    if not isinstance(point, Mapping) or "visibility" not in point:
        return True
    try:
        return float(point["visibility"]) >= _MIN_VISIBILITY
    except (TypeError, ValueError):
        return True


def _to_pixel(point: Mapping[str, Any], width: int, height: int) -> tuple[int, int] | None:
    """Convert a normalized keypoint to pixel coordinates."""
    try:
        x = float(point["x"])
        y = float(point["y"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
        # Keep drawing robust for slightly out-of-range predictions.
        x = min(1.0, max(0.0, x))
        y = min(1.0, max(0.0, y))
    return int(x * (width - 1)), int(y * (height - 1))


def _normalize_issues(issues: Any) -> list[str]:
    """Convert issues into printable text lines without raising."""
    if issues is None:
        return []
    if isinstance(issues, str):
        return [issues]
    if isinstance(issues, Mapping):
        # Common shape: {"code": "...", "message": "..."} or similar.
        message = issues.get("message") or issues.get("title") or str(issues)
        return [str(message)]
    if isinstance(issues, (list, tuple)):
        lines: list[str] = []
        for item in issues:
            if item is None:
                continue
            if isinstance(item, Mapping):
                message = item.get("message") or item.get("title") or str(item)
                lines.append(str(message))
            else:
                lines.append(str(item))
        return lines
    return [str(issues)]


def draw_overlay(frame: Any, keypoints: Mapping[str, Any] | None, issues: Sequence[Any] | Any) -> Any:
    """Draw pose skeleton and issue labels on a frame.

    Args:
        frame: BGR image frame (NumPy array). The frame is modified in
            place for OpenCV drawing convenience and also returned.
        keypoints: Mapping of keypoint name to normalized coordinates
            (``x``, ``y`` in [0, 1]). May be ``None`` when no pose was
            detected.
        issues: A list of issue strings/dicts, or any printable value.
            ``None`` or empty values are handled safely.

    Returns:
        The annotated frame. If drawing is not possible (e.g. invalid
        frame or missing OpenCV), the original frame is returned.
    """
    if frame is None:
        return frame

    try:
        import cv2  # type: ignore
    except ImportError:
        return frame

    try:
        height, width = frame.shape[:2]
    except Exception:
        return frame

    # Draw skeleton/points when keypoints are available.
    if isinstance(keypoints, Mapping):
        pixel_points: dict[str, tuple[int, int]] = {}
        for name, point in keypoints.items():
            if not isinstance(point, Mapping):
                continue
            if not _is_visible(point):
                continue
            px = _to_pixel(point, width, height)
            if px is not None:
                pixel_points[name] = px

        for a, b in _SKELETON_CONNECTIONS:
            pa = pixel_points.get(a)
            pb = pixel_points.get(b)
            if pa is not None and pb is not None:
                cv2.line(frame, pa, pb, _LINE_COLOR, 2, cv2.LINE_AA)

        for px in pixel_points.values():
            cv2.circle(frame, px, 4, _POINT_COLOR, -1, cv2.LINE_AA)

        # Support line (ankle-to-ankle) and centre-of-mass proxy at the
        # hip midpoint: vertical drop to the lower ankle and a marker.
        # Defensive: missing/gated points simply skip the extra drawing.
        try:
            left_ankle_px = pixel_points.get("left_ankle")
            right_ankle_px = pixel_points.get("right_ankle")
            if left_ankle_px is not None and right_ankle_px is not None:
                cv2.line(
                    frame,
                    left_ankle_px,
                    right_ankle_px,
                    _SUPPORT_LINE_COLOR,
                    3,
                    cv2.LINE_AA,
                )

            left_hip_px = pixel_points.get("left_hip")
            right_hip_px = pixel_points.get("right_hip")
            if left_hip_px is not None and right_hip_px is not None:
                hip_mid_px = (
                    (left_hip_px[0] + right_hip_px[0]) // 2,
                    (left_hip_px[1] + right_hip_px[1]) // 2,
                )
                if left_ankle_px is not None and right_ankle_px is not None:
                    ground_y = max(left_ankle_px[1], right_ankle_px[1])
                    cv2.line(
                        frame,
                        hip_mid_px,
                        (hip_mid_px[0], ground_y),
                        _COM_LINE_COLOR,
                        2,
                        cv2.LINE_AA,
                    )
                cv2.circle(frame, hip_mid_px, 7, _COM_POINT_COLOR, -1, cv2.LINE_AA)
        except Exception:
            pass

    # Draw issue text block.
    lines = _normalize_issues(issues)
    if not lines:
        lines = ["No issues detected"]

    x, y = 10, 24
    line_height = 22
    for line in lines[:12]:  # keep overlay readable
        text = str(line)
        (tw, th), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
        top_left = (x - 4, y - th - 4)
        bottom_right = (x + tw + 4, y + baseline + 4)
        cv2.rectangle(frame, top_left, bottom_right, _TEXT_BG_COLOR, -1)
        cv2.putText(
            frame,
            text,
            (x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            _TEXT_COLOR,
            1,
            cv2.LINE_AA,
        )
        y += line_height
        if y > height - 10:
            break

    return frame
