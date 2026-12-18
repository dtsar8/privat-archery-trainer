"""Per-shot history stored in a local JSON file.

This module is a small, dependency-free persistence layer for shot results.
It uses only the Python standard library (``json``, ``pathlib``, ``datetime``,
``os``, ``statistics`` and ``tempfile``) and keeps every record on disk, so
the trainer never needs a network connection.

Each record is a plain dictionary. On insertion a UTC ISO-8601 timestamp
(``ts``) is added so shots can be ordered or grouped later. Missing, empty or
malformed files are treated as an empty history instead of raising, which
keeps the MVP resilient to partially written files.
"""

from __future__ import annotations

import json
import os
import statistics
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ShotHistory:
    """A JSON-backed log of archery shots.

    Args:
        path: Location of the JSON file used for persistence. The file is
            created lazily on the first :meth:`add_shot` call; a missing file
            is treated as an empty history.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def _load(self) -> list[dict[str, Any]]:
        """Read and parse the history file.

        Returns:
            A list of shot dictionaries. Missing, empty and malformed files
            are represented by an empty list. Non-list JSON payloads and
            non-dict entries are ignored so callers always get ``list[dict]``.
        """
        try:
            text = self.path.read_text(encoding="utf-8")
        except (FileNotFoundError, OSError):
            return []

        if not text.strip():
            return []

        try:
            data = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            return []

        if not isinstance(data, list):
            return []

        return [entry for entry in data if isinstance(entry, dict)]

    def _save(self, shots: list[dict[str, Any]]) -> None:
        """Atomically persist ``shots`` to the configured file.

        The data is first written to a temporary file in the same directory
        and then moved into place with :func:`os.replace`, so a crash or a
        concurrent reader never observes a partially written JSON document.

        Args:
            shots: Complete list of shot records to write.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(shots, ensure_ascii=False, indent=2)

        fd, tmp_name = tempfile.mkstemp(
            prefix=f".{self.path.name}.", suffix=".tmp", dir=str(self.path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(payload)
                handle.write("\n")
            os.replace(tmp_name, self.path)
        except BaseException:
            # Remove the temporary file if writing or replacing failed.
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    def add_shot(self, shot: dict) -> dict:
        """Append a shot record with a fresh UTC timestamp.

        The input dictionary is copied (shallow copy) and never mutated. An
        existing ``ts`` value in ``shot`` is replaced so the field always
        reflects when the record was stored. The whole history is rewritten
        atomically.

        Args:
            shot: Mapping describing a single shot.

        Returns:
            The stored copy of the record, including its new ``ts`` field.
        """
        record = dict(shot)
        record["ts"] = datetime.now(timezone.utc).isoformat()

        shots = self._load()
        shots.append(record)
        self._save(shots)
        return record

    def list_shots(self) -> list[dict]:
        """Return all stored shots in insertion order.

        Returns:
            A list of shot dictionaries, or an empty list when the history
            file is missing, empty, malformed or does not contain a list.
        """
        return self._load()

    def anchor_spread(self) -> dict | None:
        """Summarise anchor consistency across shots.

        For every shot whose ``metrics`` mapping exposes a numeric
        ``draw_elbow_proxy`` or ``anchor_proxy`` value, one sample is taken
        (``draw_elbow_proxy`` takes precedence when both are present).
        The mean and *population* standard deviation of these samples are
        returned. Only :mod:`statistics` is used, no NumPy or other externals.

        Returns:
            ``{"mean": float, "std": float, "n": int}`` when at least one
            usable sample exists, otherwise ``None``.
        """
        values: list[float] = []
        for shot in self._load():
            metrics = shot.get("metrics")
            if not isinstance(metrics, dict):
                continue

            raw = metrics.get("draw_elbow_proxy")
            if raw is None:
                raw = metrics.get("anchor_proxy")
            if isinstance(raw, bool):
                continue
            try:
                values.append(float(raw))
            except (TypeError, ValueError):
                continue

        if not values:
            return None

        return {
            "mean": statistics.fmean(values),
            "std": statistics.pstdev(values),
            "n": len(values),
        }
