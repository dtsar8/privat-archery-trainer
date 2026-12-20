"""Pose estimation for archery form analysis.

Provides a small wrapper around MediaPipe Pose Tasks to extract the
body keypoints needed for MVP archery metrics. Coordinates are
normalized to the image frame in the [0, 1] range.
"""

from __future__ import annotations

from typing import Any

# Keypoints required by the MVP (see CONTEXT.md / IDEA metrics).
REQUIRED_KEYPOINTS = (
    "nose",
    "left_shoulder",
    "right_shoulder",
    "left_elbow",
    "right_elbow",
    "left_wrist",
    "right_wrist",
    "left_hip",
    "right_hip",
    "left_knee",
    "right_knee",
    "left_ankle",
    "right_ankle",
    "left_heel",
    "right_heel",
    "left_foot_index",
    "right_foot_index",
)

# MediaPipe Pose landmark indices for the required keypoints.
# Reference: https://developers.google.com/mediapipe/solutions/vision/pose_landmarker
_MP_LANDMARK_INDEX = {
    "nose": 0,
    "left_shoulder": 11,
    "right_shoulder": 12,
    "left_elbow": 13,
    "right_elbow": 14,
    "left_wrist": 15,
    "right_wrist": 16,
    "left_hip": 23,
    "right_hip": 24,
    "left_knee": 25,
    "right_knee": 26,
    "left_ankle": 27,
    "right_ankle": 28,
    "left_heel": 29,
    "right_heel": 30,
    "left_foot_index": 31,
    "right_foot_index": 32,
}


class PoseEstimator:
    """Estimate body pose keypoints from a BGR image frame.

    The estimator uses MediaPipe Pose Landmarker (Tasks API) when the
    ``mediapipe`` package is available. If it is not available, the
    class can still be imported, but calling :meth:`estimate` raises a
    clear error describing the missing dependency.

    Args:
        model_path: Optional path to a ``.task`` Pose Landmarker model.
            When ``None``, the caller is expected to provide a model path
            supported by their local MediaPipe setup.
        min_detection_confidence: Minimum confidence for pose detection.
        min_presence_confidence: Minimum confidence for landmark presence.
        min_tracking_confidence: Minimum confidence for pose tracking.
    """

    def __init__(
        self,
        model_path: str | None = None,
        min_detection_confidence: float = 0.5,
        min_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        self.model_path = model_path
        self.min_detection_confidence = min_detection_confidence
        self.min_presence_confidence = min_presence_confidence
        self.min_tracking_confidence = min_tracking_confidence
        self._landmarker = None
        self._backend: str | None = None

    def _ensure_backend(self) -> None:
        """Initialize the MediaPipe Tasks backend lazily.

        Raises:
            NotImplementedError: If ``mediapipe`` is installed but the
                Tasks Pose Landmarker API is not available in the current
                environment.
            ImportError: If ``mediapipe`` is not installed.
        """
        if self._backend is not None:
            return

        try:
            import mediapipe as mp  # type: ignore
        except ImportError as exc:
            # TODO: Add a lightweight fallback backend (e.g. RTMPose ONNX)
            # for environments where mediapipe is not installed.
            raise ImportError(
                "mediapipe is required for PoseEstimator. "
                "Install a compatible mediapipe build to enable pose estimation."
            ) from exc

        try:
            vision = mp.tasks.vision
            base_options = mp.tasks.BaseOptions(model_asset_path=self.model_path)
            options = vision.PoseLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.IMAGE,
                min_pose_detection_confidence=self.min_detection_confidence,
                min_pose_presence_confidence=self.min_presence_confidence,
                min_tracking_confidence=self.min_tracking_confidence,
            )
            self._landmarker = vision.PoseLandmarker.create_from_options(options)
            self._backend = "mediapipe_tasks"
        except Exception as exc:
            # TODO: Support older mediapipe.solutions.pose API as a fallback
            # when Tasks API/model bundle is unavailable.
            raise NotImplementedError(
                "MediaPipe Pose Tasks backend could not be initialized. "
                "Provide a valid Pose Landmarker .task model_path and a "
                "mediapipe version with mp.tasks.vision.PoseLandmarker support."
            ) from exc

    def estimate(self, image_bgr: Any) -> dict[str, dict[str, float]] | None:
        """Estimate pose keypoints from a BGR image.

        Args:
            image_bgr: Input image as a NumPy BGR array (OpenCV convention).

        Returns:
            A dictionary mapping keypoint names to normalized coordinates,
            or ``None`` if no pose was detected. Each keypoint contains:
            ``x``, ``y`` (normalized to [0, 1]), ``z`` (model-relative
            depth), and ``visibility`` (confidence in [0, 1]).

            Example::

                {
                    "nose": {"x": 0.51, "y": 0.12, "z": -0.03, "visibility": 0.99},
                    "left_shoulder": {...},
                    ...
                }

        Raises:
            ImportError: If mediapipe is not installed.
            NotImplementedError: If no supported pose backend is available.
            ValueError: If the input image is missing or invalid.
        """
        if image_bgr is None:
            raise ValueError("image_bgr must not be None")

        self._ensure_backend()

        try:
            import cv2  # type: ignore
            import mediapipe as mp  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "cv2 and mediapipe are required to run pose estimation."
            ) from exc

        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        result = self._landmarker.detect(mp_image)

        if not result.pose_landmarks:
            return None

        landmarks = result.pose_landmarks[0]
        keypoints: dict[str, dict[str, float]] = {}
        for name in REQUIRED_KEYPOINTS:
            idx = _MP_LANDMARK_INDEX[name]
            if idx >= len(landmarks):
                return None
            lm = landmarks[idx]
            keypoints[name] = {
                "x": float(lm.x),
                "y": float(lm.y),
                "z": float(getattr(lm, "z", 0.0)),
                "visibility": float(getattr(lm, "visibility", 0.0)),
            }

        # Clamp normalized image coordinates to [0, 1] for downstream metrics.
        for point in keypoints.values():
            point["x"] = min(1.0, max(0.0, point["x"]))
            point["y"] = min(1.0, max(0.0, point["y"]))

        return keypoints
