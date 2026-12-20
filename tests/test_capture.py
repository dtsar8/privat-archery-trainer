import inspect

import pytest

from archery_trainer.capture import load_video_frames, manual_shot_markers


def test_manual_shot_markers_returns_list():
    result = manual_shot_markers()
    assert isinstance(result, list)


def test_manual_shot_markers_with_path_returns_list():
    assert isinstance(manual_shot_markers("some/video.mp4"), list)
    assert isinstance(manual_shot_markers(None), list)


def test_load_video_frames_is_generator_function():
    assert inspect.isgeneratorfunction(load_video_frames)


def test_load_video_frames_nonexistent_file_raises_on_iteration(tmp_path):
    # load_video_frames is a generator function: merely calling it does not
    # raise; FileNotFoundError is raised when iteration starts.
    missing = tmp_path / "does_not_exist.mp4"
    gen = load_video_frames(missing)
    with pytest.raises(FileNotFoundError):
        next(gen)


def test_load_video_frames_empty_file_raises_value_error(tmp_path):
    pytest.importorskip("cv2")
    empty = tmp_path / "empty.mp4"
    empty.write_bytes(b"")
    with pytest.raises(ValueError):
        list(load_video_frames(empty))
