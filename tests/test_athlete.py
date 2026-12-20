"""Tests for the athlete profile and its rule flags."""

import pytest

from archery_trainer.athlete import (
    AthleteProfile,
    age_class,
    distance_rule_status,
    ergonomic_flags,
    profile_from_mapping,
    validate_profile,
)


@pytest.mark.parametrize(
    "age, expected",
    [(12, "under_15"), (15, "under_18"), (17, "under_18"), (18, "under_21"),
     (20, "under_21"), (21, "senior"), (49, "senior"), (50, "fifty_plus"), (None, None)],
)
def test_age_class_boundaries(age, expected):
    assert age_class(age) == expected


def test_minor_gets_junior_status_and_no_adult_status():
    status = distance_rule_status(AthleteProfile(age_years=14))
    assert set(status.values()) == {"junior_rulebook"}


def test_unknown_age_gets_unknown_status():
    status = distance_rule_status(AthleteProfile())
    assert set(status.values()) == {"age_unknown"}


def test_adult_gets_adult_list_status():
    status = distance_rule_status(AthleteProfile(age_years=30))
    assert set(status.values()) == {"adult_list"}


def test_female_gets_chest_clearance_review():
    assert "chest_clearance_review" in ergonomic_flags(AthleteProfile(age_years=30, sex="female"))
    assert "chest_clearance_review" not in ergonomic_flags(AthleteProfile(age_years=30, sex="male"))


def test_minor_gets_no_adult_targets_flag():
    flags = ergonomic_flags(AthleteProfile(age_years=13, draw_weight_kg=12))
    assert "minor_no_adult_targets" in flags
    assert "draw_weight_coach_confirmation" in flags


def test_unknown_age_is_treated_as_minor():
    assert "minor_no_adult_targets" in ergonomic_flags(AthleteProfile())


def test_validate_profile_reports_out_of_range_values():
    p = AthleteProfile(age_years=120, sex="x", height_cm=300, body_mass_kg=5,
                       draw_weight_kg=500, draw_length_cm=10, fitness_level="pro")
    problems = validate_profile(p)
    assert len(problems) == 7


def test_valid_profile_has_no_problems():
    p = AthleteProfile(age_years=30, sex="female", height_cm=170, body_mass_kg=65,
                       draw_length_cm=70, draw_weight_kg=25, fitness_level="intermediate")
    assert validate_profile(p) == []


def test_profile_from_mapping_ignores_unknown_keys():
    p = profile_from_mapping({"age_years": 16, "unknown": 1})
    assert p.age_years == 16
