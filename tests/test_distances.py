"""Tests for shooting distances and the setup schema."""

import pytest

from archery_trainer.distances import (
    DISTANCES,
    LOCATIONS,
    SETUP_FIELDS,
    distances_for,
    empty_setup,
    validate_setup,
)


def test_keys_are_unique():
    keys = [d.key for d in DISTANCES]
    assert len(keys) == len(set(keys))


def test_all_locations_are_known():
    assert {d.location for d in DISTANCES} <= set(LOCATIONS)


def test_standard_outdoor_and_indoor_distances_are_verified():
    verified = {d.key for d in distances_for(verified_only=True)}
    assert {"outdoor-70", "outdoor-50", "outdoor-30", "indoor-18"} <= verified


def test_indoor_and_outdoor_are_separated():
    indoor = distances_for("indoor")
    outdoor = distances_for("outdoor")
    assert indoor and outdoor
    assert all(d.location == "indoor" for d in indoor)
    assert all(d.location == "outdoor" for d in outdoor)
    assert not set(d.key for d in indoor) & set(d.key for d in outdoor)


def test_field_distances_have_no_fixed_metres():
    assert all(d.metres is None for d in distances_for("field"))


def test_unknown_location_raises():
    with pytest.raises(ValueError):
        distances_for("underwater")


def test_empty_setup_has_all_fields_unset():
    rec = empty_setup("outdoor-70")
    assert rec["distance"] == "outdoor-70"
    assert all(rec[f] is None for f in SETUP_FIELDS)
    assert validate_setup(rec) == []


def test_empty_setup_rejects_unknown_distance():
    with pytest.raises(ValueError):
        empty_setup("outdoor-999")


def test_validate_reports_bad_values():
    rec = empty_setup("indoor-18")
    rec["draw_weight_kg"] = 200
    rec["bow_tilt_deg"] = 45
    problems = validate_setup(rec)
    assert any("draw_weight_kg" in p for p in problems)
    assert any("bow_tilt_deg" in p for p in problems)


def test_validate_reports_missing_field_and_unknown_distance():
    problems = validate_setup({"distance": "nope"})
    assert any("unknown distance" in p for p in problems)
    assert any("missing field" in p for p in problems)
