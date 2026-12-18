"""Unit tests for archery_trainer.history (JSON-backed shot log).

Covers: add/list with an added ISO-UTC ``ts``, anchor_spread over known
samples, empty/corrupt history handling. Part 7 (Verlauf) of CONTEXT.md.
"""

import json
import math
from datetime import datetime, timezone

import pytest

from archery_trainer.history import ShotHistory


# --- add_shot / list_shots -------------------------------------------------

def test_add_then_list_shot(tmp_path):
    """A stored shot comes back with its original fields plus ``ts``."""
    history = ShotHistory(tmp_path / "history.json")
    shot = {"shot_id": 1, "score": 9, "metrics": {"draw_elbow_proxy": 0.5}}

    stored = history.add_shot(shot)
    shots = history.list_shots()

    assert shots == [stored]
    assert shots[0]["shot_id"] == 1
    assert shots[0]["score"] == 9
    assert shots[0]["metrics"] == {"draw_elbow_proxy": 0.5}
    assert "ts" in shots[0]


def test_add_shot_adds_iso_utc_timestamp_and_does_not_mutate_input(tmp_path):
    """``ts`` is a timezone-aware UTC ISO string; input dict is untouched."""
    history = ShotHistory(tmp_path / "history.json")
    shot = {"score": 8}
    original = dict(shot)

    stored = history.add_shot(shot)

    assert shot == original, "add_shot must not mutate the caller's dict"
    assert stored is not shot, "add_shot must return a copy"
    parsed = datetime.fromisoformat(stored["ts"])
    assert parsed.tzinfo is not None
    assert parsed.utcoffset().total_seconds() == 0


def test_add_multiple_shots_keeps_order(tmp_path):
    """Shots are appended and listed in insertion order."""
    history = ShotHistory(tmp_path / "history.json")
    history.add_shot({"n": 1})
    history.add_shot({"n": 2})
    history.add_shot({"n": 3})

    assert [shot["n"] for shot in history.list_shots()] == [1, 2, 3]


def test_list_shots_missing_or_corrupt_file_returns_empty(tmp_path):
    """Missing, empty and broken JSON files are handled gracefully."""
    path = tmp_path / "history.json"
    history = ShotHistory(path)

    assert history.list_shots() == []

    path.write_text("", encoding="utf-8")
    assert history.list_shots() == []

    path.write_text("{not json", encoding="utf-8")
    assert history.list_shots() == []

    path.write_text('{"not": "a list"}', encoding="utf-8")
    assert history.list_shots() == []


# --- anchor_spread ---------------------------------------------------------

def test_anchor_spread_two_shots_known_values(tmp_path):
    """Mean and population std for two known anchor samples."""
    history = ShotHistory(tmp_path / "history.json")
    history.add_shot({"metrics": {"draw_elbow_proxy": 10.0}})
    history.add_shot({"metrics": {"draw_elbow_proxy": 20.0}})

    spread = history.anchor_spread()

    assert spread == {"mean": 15.0, "std": 5.0, "n": 2}


def test_anchor_spread_three_mixed_metric_keys(tmp_path):
    """Both proxy keys count; draw_elbow_proxy wins when both are present."""
    history = ShotHistory(tmp_path / "history.json")
    history.add_shot({"metrics": {"draw_elbow_proxy": 10.0}})
    history.add_shot({"metrics": {"anchor_proxy": 12.0}})
    history.add_shot({"metrics": {"draw_elbow_proxy": 14.0, "anchor_proxy": 99.0}})

    spread = history.anchor_spread()

    assert spread["n"] == 3
    assert spread["mean"] == pytest.approx(12.0)
    assert spread["std"] == pytest.approx(math.sqrt(8.0 / 3.0))
    assert history.list_shots()[2]["metrics"]["anchor_proxy"] == 99.0


def test_anchor_spread_empty_history_is_none(tmp_path):
    """No shots at all -> None."""
    history = ShotHistory(tmp_path / "history.json")
    assert history.anchor_spread() is None


def test_anchor_spread_ignores_shots_without_usable_metrics(tmp_path):
    """Shots lacking a numeric proxy do not contribute samples."""
    history = ShotHistory(tmp_path / "history.json")
    history.add_shot({"score": 9})
    history.add_shot({"metrics": {}})
    history.add_shot({"metrics": {"draw_elbow_proxy": None, "anchor_proxy": "n/a"}})

    assert history.anchor_spread() is None

    history.add_shot({"metrics": {"anchor_proxy": 7.0}})
    assert history.anchor_spread() == {"mean": 7.0, "std": 0.0, "n": 1}


def test_add_shot_writes_parseable_json(tmp_path):
    """The on-disk file is a valid JSON list even across multiple writes."""
    path = tmp_path / "nested" / "history.json"
    history = ShotHistory(path)
    history.add_shot({"score": 10})

    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["score"] == 10
