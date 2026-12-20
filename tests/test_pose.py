import importlib.util

import pytest

from archery_trainer.pose import REQUIRED_KEYPOINTS, PoseEstimator


def _has_mediapipe():
    return importlib.util.find_spec("mediapipe") is not None


def test_required_keypoints_contains_wrists():
    assert "left_wrist" in REQUIRED_KEYPOINTS
    assert "right_wrist" in REQUIRED_KEYPOINTS


def test_required_keypoints_contains_knees():
    assert "left_knee" in REQUIRED_KEYPOINTS
    assert "right_knee" in REQUIRED_KEYPOINTS


def test_pose_estimator_importable_and_constructible_without_mediapipe():
    # Importing the module and constructing the estimator must not require
    # mediapipe (backend is initialized lazily in estimate()).
    estimator = PoseEstimator()
    assert estimator.min_detection_confidence == 0.5
    assert estimator.min_presence_confidence == 0.5
    assert estimator.min_tracking_confidence == 0.5
    assert estimator.model_path is None


def test_estimate_none_raises_value_error():
    # Documented in pose.estimate: None is rejected before any backend
    # initialization, regardless of mediapipe availability.
    with pytest.raises(ValueError):
        PoseEstimator().estimate(None)


def test_estimate_without_mediapipe_raises_import_error():
    if _has_mediapipe():
        pytest.skip("mediapipe is installed; ImportError path not applicable")

    np = pytest.importorskip("numpy")
    frame = np.zeros((10, 10, 3), dtype=np.uint8)
    with pytest.raises(ImportError):
        PoseEstimator().estimate(frame)


def test_estimate_empty_input_without_mediapipe_raises_import_error():
    if _has_mediapipe():
        pytest.skip("mediapipe is installed; ImportError path not applicable")

    # A non-None sentinel reaches _ensure_backend() before cv2 conversion,
    # so missing mediapipe surfaces as ImportError.
    with pytest.raises(ImportError):
        PoseEstimator().estimate(object())
