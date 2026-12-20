"""Tests for the optional RTMPose (ONNX/SimCC) backend."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from archery_trainer.rtmpose import COCO_ORDER, RTMPoseEstimator, decode_simcc


def test_decode_simcc_one_hot():
    """Argmax decoding maps bin index to input pixel via split_ratio."""
    k = 17
    simcc_x = np.zeros((1, k, 384), dtype=np.float32)
    simcc_y = np.zeros((1, k, 512), dtype=np.float32)
    simcc_x[0, :, 100] = 1.0  # 100 / 2.0 = 50
    simcc_y[0, :, 200] = 1.0  # 200 / 2.0 = 100
    pts = decode_simcc(simcc_x, simcc_y, input_w=192, input_h=256, split_ratio=2.0)
    assert len(pts) == k
    assert pts[0] == pytest.approx((50.0, 100.0))
    assert pts[5] == pytest.approx((50.0, 100.0))


def test_decode_simcc_accepts_2d():
    """Decoder also accepts [K, bins] (no batch dim)."""
    simcc_x = np.zeros((3, 10), dtype=np.float32)
    simcc_y = np.zeros((3, 10), dtype=np.float32)
    simcc_x[0, 4] = 1.0
    simcc_y[0, 6] = 1.0
    pts = decode_simcc(simcc_x, simcc_y, input_w=5, input_h=5, split_ratio=2.0)
    assert pts[0] == pytest.approx((2.0, 3.0))


def _model_path() -> Path:
    root = Path(__file__).resolve().parents[1]
    return Path(os.environ.get("RTMPOSE_MODEL", root / "models" / "rtmpose-m.onnx"))


@pytest.mark.skipif(not _model_path().exists(), reason="RTMPose ONNX model not available")
def test_estimate_runs_on_blank_frame():
    """Estimator loads model and returns a dict or None on a blank image."""
    model = _model_path()
    est = RTMPoseEstimator(model)
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = est.estimate(frame)
    assert result is None or isinstance(result, dict)
    if isinstance(result, dict):
        # Must only contain project-supported COCO names.
        for name, pt in result.items():
            assert name in COCO_ORDER
            assert 0.0 <= pt["x"] <= 1.0
            assert 0.0 <= pt["y"] <= 1.0
            assert "visibility" in pt


@pytest.mark.skipif(not _model_path().exists(), reason="RTMPose ONNX model not available")
def test_estimate_rejects_none_image():
    est = RTMPoseEstimator(_model_path())
    with pytest.raises(ValueError):
        est.estimate(None)  # type: ignore[arg-type]
