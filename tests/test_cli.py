"""Unit tests for the stdlib-only archery_trainer CLI.

Only the dependency-free parts are exercised: reading the shot history
(CONTEXT.md part 7) and the ``analyze`` placeholder for capture/manual
marking (CONTEXT.md part 2). All calls go through ``main([...])`` with an
explicit ``--history`` path or with ``monkeypatch.chdir`` for the default.
"""

import json

from archery_trainer.cli import main


# --- shots list ------------------------------------------------------------

def test_shots_list_on_empty_history(capsys, tmp_path):
    """A missing history file lists as an empty JSON array."""
    history_path = tmp_path / "history.json"

    rc = main(["shots", "list", "--history", str(history_path)])
    out = capsys.readouterr().out

    assert rc == 0
    assert json.loads(out) == []


def test_shots_list_uses_default_history_in_cwd(capsys, tmp_path, monkeypatch):
    """Without --history, the default 'history.json' in the cwd is read."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "history.json").write_text(
        json.dumps([{"score": 10}]), encoding="utf-8"
    )

    rc = main(["shots", "list"])
    out = capsys.readouterr().out

    assert rc == 0
    assert json.loads(out) == [{"score": 10}]


# --- shots summarize -------------------------------------------------------

def test_shots_summarize_empty_history_is_null(capsys, tmp_path):
    """anchor_spread() is None on empty history and is printed as 'null'."""
    history_path = tmp_path / "history.json"

    rc = main(["shots", "summarize", "--history", str(history_path)])
    out = capsys.readouterr().out

    assert rc == 0
    assert out.strip() == "null"


def test_shots_summarize_prints_anchor_spread_as_json(capsys, tmp_path):
    """Known samples produce the expected JSON summary."""
    history_path = tmp_path / "history.json"
    history_path.write_text(
        json.dumps(
            [
                {"metrics": {"draw_elbow_proxy": 10.0}},
                {"metrics": {"draw_elbow_proxy": 20.0}},
            ]
        ),
        encoding="utf-8",
    )

    rc = main(["shots", "summarize", "--history", str(history_path)])
    out = capsys.readouterr().out

    assert rc == 0
    assert json.loads(out) == {"mean": 15.0, "std": 5.0, "n": 2}


# --- analyze placeholder ---------------------------------------------------

def test_analyze_returns_zero_and_explains_todo(capsys):
    """analyze is a documented stub: no cv2/mediapipe import, exit code 0."""
    rc = main(["analyze"])
    out = capsys.readouterr().out

    assert rc == 0
    assert "TODO" in out
    assert "cv2" in out
    assert "mediapipe" in out
