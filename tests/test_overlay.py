import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")

from archery_trainer.overlay import draw_overlay  # noqa: E402


def _keypoint(x=0.5, y=0.5):
    return {"x": x, "y": y, "z": 0.0, "visibility": 0.99}


def _keypoints():
    return {
        "nose": _keypoint(0.5, 0.1),
        "left_shoulder": _keypoint(0.35, 0.3),
        "right_shoulder": _keypoint(0.65, 0.3),
        "left_elbow": _keypoint(0.25, 0.5),
        "right_elbow": _keypoint(0.75, 0.5),
        "left_wrist": _keypoint(0.3, 0.7),
        "right_wrist": _keypoint(0.7, 0.7),
        "left_hip": _keypoint(0.4, 0.65),
        "right_hip": _keypoint(0.6, 0.65),
    }


def test_draw_overlay_synthetic_frame():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    result = draw_overlay(frame, _keypoints(), [])

    assert result is not None
    assert result.shape == (100, 100, 3)
    # Skeleton / fallback text should have drawn something on black frame.
    assert np.any(result != 0)


def test_draw_overlay_keypoints_none_does_not_crash():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    result = draw_overlay(frame, None, [])

    assert result is not None
    assert result.shape == (100, 100, 3)


def test_draw_overlay_issues_with_dict_does_not_crash():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    issues = [{"message": "Elbow dropped", "code": "elbow"}, {"title": "Anchor"}]
    result = draw_overlay(frame, _keypoints(), issues)

    assert result is not None
    assert result.shape == (100, 100, 3)


def test_draw_overlay_issues_as_single_dict_and_string():
    for issues in ({"message": "Bad"}, "Bad string", None):
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        assert draw_overlay(frame, _keypoints(), issues).shape == (100, 100, 3)


def test_draw_overlay_malformed_keypoints_do_not_crash():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    keypoints = {
        "nose": _keypoint(1.5, -0.5),  # out of range -> clamped
        "left_wrist": {"x": 0.2},  # missing y
        "right_wrist": "not-a-mapping",
        "left_elbow": _keypoint(0.2, 0.2),
    }
    result = draw_overlay(frame, keypoints, [None, "ok"])

    assert result is not None
    assert result.shape == (100, 100, 3)


def test_draw_overlay_none_frame_returns_none():
    assert draw_overlay(None, _keypoints(), []) is None
