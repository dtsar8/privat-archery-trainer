"""RTMPose (ONNX/SimCC) pose estimator backend.

Optional backend that reuses ready-made RTMPose weights instead of
training a model from scratch. It is top-down: the caller must provide a
person bounding box (or accept the whole-image fallback).

Model reference (weights used in this project):
    bukuroo/RTMPose-ONNX, file ``rtmpose-m.onnx`` (COCO-17, SimCC).
    Input:  [1, 3, 256, 192] (H, W), RGB, ImageNet mean/std.
    Output: simcc_x [1, 17, 384], simcc_y [1, 17, 512], split_ratio 2.0.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from .pose import REQUIRED_KEYPOINTS

# COCO-17 keypoint order used by RTMPose-M (SimCC) models.
COCO_ORDER: tuple[str, ...] = (
    "nose",
    "left_eye",
    "right_eye",
    "left_ear",
    "right_ear",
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
)

# Keypoints this project can consume (COCO names that exist in our schema).
# heel/foot_index are not present in COCO-17 and are therefore omitted.
_SUPPORTED = tuple(name for name in COCO_ORDER if name in set(REQUIRED_KEYPOINTS))

_IMAGENET_MEAN = np.array([123.675, 116.28, 103.53], dtype=np.float32)
_IMAGENET_STD = np.array([58.395, 57.12, 57.375], dtype=np.float32)


def decode_simcc(
    simcc_x: np.ndarray,
    simcc_y: np.ndarray,
    input_w: int = 192,
    input_h: int = 256,
    split_ratio: float = 2.0,
) -> list[tuple[float, float]]:
    """Decode SimCC outputs to keypoint coordinates in input-image pixels.

    Args:
        simcc_x: Array of shape ``[1, K, W*bins]`` (or ``[K, bins]``).
        simcc_y: Array of shape ``[1, K, H*bins]`` (or ``[K, bins]``).
        input_w: Model input width in pixels.
        input_h: Model input height in pixels.
        split_ratio: SimCC split ratio (bins per pixel).

    Returns:
        List of ``(x, y)`` coordinates in model-input pixel space.
    """
    sx = np.asarray(simcc_x)
    sy = np.asarray(simcc_y)
    if sx.ndim == 3:
        sx = sx[0]
    if sy.ndim == 3:
        sy = sy[0]
    xs = np.argmax(sx, axis=1).astype(np.float32) / float(split_ratio)
    ys = np.argmax(sy, axis=1).astype(np.float32) / float(split_ratio)
    return [(float(x), float(y)) for x, y in zip(xs, ys)]


def _aspect_affine(
    bbox: tuple[float, float, float, float],
    input_w: int,
    input_h: int,
    padding: float = 1.25,
) -> tuple[np.ndarray, float, float, float, float]:
    """Build an affine matrix mapping the image crop to model input.

    Args:
        bbox: ``(x_min, y_min, x_max, y_max)`` in source-image pixels.
        input_w: Model input width.
        input_h: Model input height.
        padding: Scale padding around the bbox (1.25 is a common default).

    Returns:
        ``(M, cx, cy, crop_w, crop_h)`` where ``M`` is a 2x3 affine matrix
        suitable for ``cv2.warpAffine``.
    """
    x0, y0, x1, y1 = (float(v) for v in bbox)
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    bw = max(1.0, x1 - x0)
    bh = max(1.0, y1 - y0)
    scale = max(bw / float(input_w), bh / float(input_h)) * float(padding)
    crop_w = scale * float(input_w)
    crop_h = scale * float(input_h)
    m = np.array(
        [
            [input_w / crop_w, 0.0, input_w / 2.0 - cx * input_w / crop_w],
            [0.0, input_h / crop_h, input_h / 2.0 - cy * input_h / crop_h],
        ],
        dtype=np.float32,
    )
    return m, cx, cy, crop_w, crop_h


class RTMPoseEstimator:
    """Top-down RTMPose (SimCC, ONNX) keypoint estimator.

    This backend uses pre-trained RTMPose weights and does not train a
    model. It is optional: importing the class does not require
    ``onnxruntime``; the dependency is checked when the session is loaded.

    Args:
        model_path: Path to an RTMPose ONNX model (e.g. ``rtmpose-m.onnx``).
        input_w: Model input width.
        input_h: Model input height.
        split_ratio: SimCC split ratio.

    Notes:
        The estimator is *top-down*: it expects either a person ``bbox`` or
        (fallback) will stretch the whole image to the model input. For best
        results the caller should supply a tight bbox (e.g. derived from a
        person detector or from previously detected landmarks).
    """

    def __init__(
        self,
        model_path: str | Path,
        input_w: int = 192,
        input_h: int = 256,
        split_ratio: float = 2.0,
    ) -> None:
        self.model_path = Path(model_path)
        self.input_w = int(input_w)
        self.input_h = int(input_h)
        self.split_ratio = float(split_ratio)
        self._session: Any = None
        self._input_name: str | None = None

    def _ensure_session(self) -> None:
        """Load the ONNX Runtime session lazily.

        Raises:
            ImportError: If ``onnxruntime`` is not installed.
            FileNotFoundError: If the model file does not exist.
        """
        if self._session is not None:
            return
        try:
            import onnxruntime as ort  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "onnxruntime is required for RTMPoseEstimator. "
                "Install it (pip install onnxruntime) to use the RTMPose backend."
            ) from exc
        if not self.model_path.exists():
            raise FileNotFoundError(f"RTMPose model not found: {self.model_path}")
        self._session = ort.InferenceSession(
            str(self.model_path), providers=["CPUExecutionProvider"]
        )
        self._input_name = self._session.get_inputs()[0].name

    def _preprocess(
        self, image_bgr: np.ndarray, bbox: tuple[float, float, float, float] | None
    ) -> tuple[np.ndarray, tuple[float, float, float, float] | None]:
        """Crop/resize and normalize an image for the model.

        Args:
            image_bgr: Input image in OpenCV BGR format.
            bbox: Optional ``(x_min, y_min, x_max, y_max)`` in pixels. When
                ``None`` the whole image is stretched to the model input
                (fallback, less accurate for off-center subjects).

        Returns:
            ``(input_tensor, affine_params)`` where ``input_tensor`` is
            ``[1,3,H,W]`` float32 and ``affine_params`` is ``(cx, cy, crop_w,
            crop_h)`` or ``None`` for the whole-image fallback.
        """
        import cv2  # local import to keep module import-light

        h, w = image_bgr.shape[:2]
        affine_params: tuple[float, float, float, float] | None = None
        if bbox is not None:
            m, cx, cy, crop_w, crop_h = _aspect_affine(
                bbox, self.input_w, self.input_h, padding=1.25
            )
            warped = cv2.warpAffine(
                image_bgr, m, (self.input_w, self.input_h), borderValue=(0, 0, 0)
            )
            affine_params = (cx, cy, crop_w, crop_h)
        else:
            # Fallback: whole-image stretch (no person detector available).
            warped = cv2.resize(image_bgr, (self.input_w, self.input_h))
        rgb = cv2.cvtColor(warped, cv2.COLOR_BGR2RGB)
        x = (rgb.astype(np.float32) - _IMAGENET_MEAN) / _IMAGENET_STD
        tensor = np.transpose(x, (2, 0, 1))[None].astype(np.float32)
        return tensor, affine_params

    def _decode_to_image(
        self,
        simcc_x: np.ndarray,
        simcc_y: np.ndarray,
        image_shape: tuple[int, ...],
        affine_params: tuple[float, float, float, float] | None,
    ) -> np.ndarray:
        """Decode SimCC outputs to source-image normalized coordinates.

        Args:
            simcc_x: SimCC x output.
            simcc_y: SimCC y output.
            image_shape: Original image shape ``(H, W, ...)``.
            affine_params: Crop parameters or ``None`` for whole-image mode.

        Returns:
            Array of shape ``(K, 2)`` with ``(x, y)`` in ``[0, 1]`` relative
            to the source image.
        """
        h, w = int(image_shape[0]), int(image_shape[1])
        pts_in = np.array(
            decode_simcc(simcc_x, simcc_y, self.input_w, self.input_h, self.split_ratio),
            dtype=np.float32,
        )
        if affine_params is None:
            xs = pts_in[:, 0] / float(self.input_w)
            ys = pts_in[:, 1] / float(self.input_h)
        else:
            cx, cy, crop_w, crop_h = affine_params
            px = (pts_in[:, 0] - self.input_w / 2.0) / (self.input_w / crop_w) + cx
            py = (pts_in[:, 1] - self.input_h / 2.0) / (self.input_h / crop_h) + cy
            xs = px / float(w)
            ys = py / float(h)
        return np.stack([xs, ys], axis=1).astype(np.float32)

    def estimate(
        self,
        image_bgr: Any,
        bbox: tuple[float, float, float, float] | None = None,
    ) -> dict[str, dict[str, float]] | None:
        """Estimate pose keypoints from a BGR image.

        Args:
            image_bgr: Input image (OpenCV BGR NumPy array).
            bbox: Optional person bbox ``(x_min, y_min, x_max, y_max)`` in
                pixels. When omitted the whole image is used (fallback).

        Returns:
            Mapping of keypoint name to ``{"x","y","z","visibility"}`` with
            coordinates normalized to ``[0, 1]``, or ``None`` when the decoded
            pose is clearly invalid (many points far outside the image).

        Raises:
            ImportError: If ``onnxruntime`` is not installed.
            FileNotFoundError: If the model file is missing.
            ValueError: If ``image_bgr`` is missing/invalid.
        """
        if image_bgr is None:
            raise ValueError("image_bgr must not be None")
        shape = getattr(image_bgr, "shape", None)
        if shape is None or len(shape) < 2:
            raise ValueError("image_bgr must be an image array with shape (H, W, ...)")

        self._ensure_session()
        if self._session is None or self._input_name is None:
            raise RuntimeError("RTMPose session is not initialised")

        tensor, affine_params = self._preprocess(image_bgr, bbox)
        outputs = self._session.run(None, {self._input_name: tensor})
        if len(outputs) < 2:
            return None
        simcc_x, simcc_y = outputs[0], outputs[1]
        pts_norm = self._decode_to_image(simcc_x, simcc_y, shape, affine_params)

        # Guard: if many points are far outside [0,1], treat as invalid.
        margin = 0.2
        inside = ((pts_norm[:, 0] >= -margin) & (pts_norm[:, 0] <= 1.0 + margin)
                  & (pts_norm[:, 1] >= -margin) & (pts_norm[:, 1] <= 1.0 + margin))
        if inside.mean() < 0.5:
            return None

        result: dict[str, dict[str, float]] = {}
        for name, (x, y) in zip(COCO_ORDER, pts_norm):
            if name not in _SUPPORTED:
                continue
            result[name] = {
                "x": float(min(1.0, max(0.0, x))),
                "y": float(min(1.0, max(0.0, y))),
                "z": 0.0,
                "visibility": 1.0,
            }
        return result or None
