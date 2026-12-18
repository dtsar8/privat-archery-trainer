"""Video capture and manual shot marking utilities.

MVP capture reads existing local recordings frame-by-frame. Shot
segmentation is manual (no automatic shot detection in MVP).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Generator


def load_video_frames(path: str | Path) -> Generator[Any, None, None]:
    """Yield frames from a local video file using OpenCV.

    Args:
        path: Path to a local video file.

    Yields:
        BGR frames as NumPy arrays (OpenCV convention), in file order.

    Raises:
        FileNotFoundError: If the video path does not exist.
        ImportError: If ``cv2`` is not installed.
        ValueError: If the video cannot be opened.

    Notes:
        The caller is responsible for consuming or closing the generator.
        This function releases the underlying ``VideoCapture`` when the
        generator is exhausted or closed.
    """
    video_path = Path(path)
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    try:
        import cv2  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "opencv-python (cv2) is required to read video frames."
        ) from exc

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        cap.release()
        raise ValueError(f"Could not open video file: {video_path}")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            yield frame
    finally:
        cap.release()


def manual_shot_markers(path: str | Path | None = None) -> list[dict[str, Any]]:
    """Return manually defined shot markers for a recording.

    MVP shot segmentation is intentionally manual. This placeholder
    documents the expected marker shape so the pipeline can consume
    markers before an interactive UI exists.

    Args:
        path: Optional path to a recording or sidecar marker file.
            Reserved for future use.

    Returns:
        A list of shot marker dictionaries. Each marker should contain
        enough information to locate a shot, for example::

            [
                {"shot_id": 1, "frame_index": 120, "label": "anchor"},
                {"shot_id": 1, "start_frame": 100, "end_frame": 160},
            ]

    Notes:
        TODO: Replace this placeholder with a real manual marking flow
        (CLI prompts, JSON sidecar file, or simple UI) that lets a user
        mark shot moments/trim ranges on local footage.
    """
    # Manual marking is required in MVP: no automatic shot segmentation.
    _ = path
    return []
