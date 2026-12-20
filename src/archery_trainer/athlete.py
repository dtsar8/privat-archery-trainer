"""Athlete profile: age class, sex-related ergonomic flags and rule status per distance.

No adult defaults are applied to minors. Junior distances, face sizes and draw
weights are not derived here; they come from the federation rulebook and from a
coach. Body dimensions are recorded as measured values and are never converted
into derived draw lengths or draw weights by a formula.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .distances import DISTANCES

SEXES = ("female", "male", "unspecified")
FITNESS_LEVELS = ("beginner", "intermediate", "competitive")

# Age classes are defined in age_class(); sources are listed in docs/DISTANCES.md, section 1.
HEIGHT_RANGE_CM = (80.0, 230.0)
BODY_MASS_RANGE_KG = (20.0, 200.0)
AGE_RANGE_YEARS = (5, 99)


@dataclass
class AthleteProfile:
    """Measured or recorded data about one archer. ``None`` means not recorded."""

    age_years: int | None = None
    sex: str | None = None
    height_cm: float | None = None
    body_mass_kg: float | None = None
    draw_length_cm: float | None = None
    draw_weight_kg: float | None = None
    fitness_level: str | None = None


def age_class(age_years: int | None, sex: str | None = None) -> str | None:
    """Return the age class for an archer, or ``None`` if the age is unknown.

    Classes follow the list in S1: under 15, under 18, under 21, senior (21 to 49)
    and 50 plus. ``sex`` is accepted for interface stability; the classes are the
    same for both sexes.
    """
    if age_years is None:
        return None
    if age_years < 15:
        return "under_15"
    if age_years < 18:
        return "under_18"
    if age_years < 21:
        return "under_21"
    if age_years < 50:
        return "senior"
    return "fifty_plus"


def is_minor(profile: AthleteProfile) -> bool:
    """True for archers under 18 and for archers whose age is not recorded."""
    return profile.age_years is None or profile.age_years < 18


def distance_rule_status(profile: AthleteProfile) -> dict[str, str]:
    """Return a rule status per distance key for the given profile.

    Status values:
        ``age_unknown``: age not recorded; no distance can be assigned.
        ``junior_rulebook``: under 18; distances and faces must come from the rulebook.
        ``adult_list``: 18 and over; the list in ``distances.py`` applies, with the
            ``verified`` flag shown.
    """
    if profile.age_years is None:
        status = "age_unknown"
    elif profile.age_years < 18:
        status = "junior_rulebook"
    else:
        status = "adult_list"
    return {d.key: status for d in DISTANCES}


def ergonomic_flags(profile: AthleteProfile) -> list[str]:
    """Return review flags that the coach and the model must respect.

    Flags:
        ``chest_clearance_review``: for female archers, chest size can limit string
            clearance and the anchor position; chest-related measures are compared
            only with coach review.
        ``minor_no_adult_targets``: under 18 or age unknown; adult reference
            ranges must not be used.
        ``draw_weight_coach_confirmation``: draw weight set for a minor or unknown age.
    """
    flags: list[str] = []
    if profile.sex == "female":
        flags.append("chest_clearance_review")
    if is_minor(profile):
        flags.append("minor_no_adult_targets")
        if profile.draw_weight_kg is not None:
            flags.append("draw_weight_coach_confirmation")
    return flags


def validate_profile(profile: AthleteProfile) -> list[str]:
    """Return a list of problems in a profile (empty list means valid)."""
    problems: list[str] = []
    if profile.age_years is not None and not (AGE_RANGE_YEARS[0] <= profile.age_years <= AGE_RANGE_YEARS[1]):
        problems.append("age_years outside 5..99")
    if profile.sex is not None and profile.sex not in SEXES:
        problems.append(f"sex must be one of {SEXES}")
    if profile.height_cm is not None and not (HEIGHT_RANGE_CM[0] <= profile.height_cm <= HEIGHT_RANGE_CM[1]):
        problems.append("height_cm outside 80..230")
    if profile.body_mass_kg is not None and not (BODY_MASS_RANGE_KG[0] <= profile.body_mass_kg <= BODY_MASS_RANGE_KG[1]):
        problems.append("body_mass_kg outside 20..200")
    if profile.fitness_level is not None and profile.fitness_level not in FITNESS_LEVELS:
        problems.append(f"fitness_level must be one of {FITNESS_LEVELS}")
    if profile.draw_weight_kg is not None and not (0 < profile.draw_weight_kg <= 120):
        problems.append("draw_weight_kg outside 0..120 kg")
    if profile.draw_length_cm is not None and not (30 <= profile.draw_length_cm <= 100):
        problems.append("draw_length_cm outside 30..100 cm")
    return problems


def profile_from_mapping(data: Mapping[str, Any]) -> AthleteProfile:
    """Build a profile from a dictionary, ignoring unknown keys."""
    names = {f for f in AthleteProfile.__dataclass_fields__}
    return AthleteProfile(**{k: v for k, v in data.items() if k in names})
