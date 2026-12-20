"""Shooting distances and the per-archer, per-distance setup schema.

Only distances confirmed by a source are marked ``verified``. Sight, bow-tilt,
stance and anchor values are not published in public sources; they are left
empty and must be filled in by a coach for each archer, bow and distance.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

LOCATIONS = ("indoor", "outdoor", "field")

# Current development scope. Other bows, outdoor distances, field, wind and weather are deferred.
SCOPE = {
    "bow": "recurve",
    "location": "indoor",
    "distance_keys": ("indoor-18", "indoor-18-60"),
}

# Source identifiers (S1, S2) are defined in docs/DISTANCES.md, section 1.


@dataclass(frozen=True)
class Distance:
    """One shooting distance.

    Attributes:
        key: Stable identifier used in setups and records.
        metres: Distance in metres, or ``None`` when the distance varies per course.
        location: ``indoor``, ``outdoor`` or ``field``.
        face_cm: Target face diameter in centimetres, if fixed by the rules.
        sources: Source identifiers from ``docs/DISTANCES.md``.
        verified: ``True`` if at least one source confirms the distance and face.
        note: Short remark (for example a permitted alternative face).
    """

    key: str
    metres: float | None
    location: str
    face_cm: int | None
    sources: tuple[str, ...]
    verified: bool
    note: str = ""


DISTANCES: tuple[Distance, ...] = (
    Distance("outdoor-90", 90.0, "outdoor", 122, ("S1", "S2"), True, "men, WA metric round"),
    Distance("outdoor-70", 70.0, "outdoor", 122, ("S1", "S2"), True, "WA outdoor standard; club leagues in Germany"),
    Distance("outdoor-60", 60.0, "outdoor", 122, ("S2",), True, "women, WA metric round"),
    Distance("outdoor-50", 50.0, "outdoor", 80, ("S1", "S2"), True, "80 cm face"),
    Distance("outdoor-40", 40.0, "outdoor", 122, ("S2",), False, "named in one German round description; check against the current rules"),
    Distance("outdoor-30", 30.0, "outdoor", 80, ("S1", "S2"), True, "80 cm face; 40 cm spot permitted in some rounds"),
    Distance("indoor-18", 18.0, "indoor", 40, ("S1", "S2"), True, "standard indoor distance; faces 40 cm, 60 cm or 3-spot"),
    Distance("indoor-18-60", 18.0, "indoor", 60, ("S1", "S2"), True, "60 cm face at 18 m"),
    Distance("indoor-25", 25.0, "indoor", None, (), False, "not confirmed by the sources used here; verify before use"),
    Distance("field-variable", None, "field", None, ("S2",), False, "distances change per course; some targets have unknown distance"),
    Distance("clout", None, "outdoor", None, ("S2",), False, "more than 100 m according to the source; exact value per round"),
)


def active_distances() -> list["Distance"]:
    """Return the distances in the current development scope (recurve, indoor)."""
    return [d for d in DISTANCES if d.key in SCOPE["distance_keys"]]


def distances_for(location: str | None = None, verified_only: bool = False) -> list[Distance]:
    """Return distances, optionally filtered by location and verification status.

    Args:
        location: ``indoor``, ``outdoor`` or ``field``; ``None`` returns all.
        verified_only: If ``True``, only distances confirmed by a source.

    Raises:
        ValueError: If ``location`` is not one of ``LOCATIONS``.
    """
    if location is not None and location not in LOCATIONS:
        raise ValueError(f"unknown location: {location!r}")
    out = [d for d in DISTANCES if location is None or d.location == location]
    if verified_only:
        out = [d for d in out if d.verified]
    return out


# Per-archer setup for one distance. Values are filled by a coach; ``None`` means "not set".
SETUP_FIELDS: tuple[str, ...] = (
    "sight_mark",          # sight pin position, unit as used by the archer
    "bow_tilt_deg",        # bow cant in degrees
    "stance_width_ratio",  # target stance width / torso length (see docs/STANCE.md)
    "anchor_id",           # anchor point reference
    "draw_weight_kg",      # draw weight used at this distance
    "bow_mass_kg",         # bow with sight, stabilizers and accessories (not in public sources; coach)
    "arrow_length_cm",     # arrow length; typical 75–96 cm (source S3), coach sets it
    "arrow_mass_gr",       # complete arrow mass in grains; coach or manufacturer data
    "arrow_spine",         # spine rating as used by the arrow maker; matched to draw weight
    "notes",               # free text from the coach
)

# Environment values that are added later, after the model is validated.
ENVIRONMENT_FIELDS: tuple[str, ...] = (
    "wind_archer_mps",     # wind at the archer, metres per second
    "wind_target_mps",     # wind at the target, metres per second
)


def empty_setup(distance_key: str) -> dict[str, Any]:
    """Return a setup record for ``distance_key`` with every field unset."""
    if distance_key not in {d.key for d in DISTANCES}:
        raise ValueError(f"unknown distance key: {distance_key!r}")
    record: dict[str, Any] = {"distance": distance_key}
    record.update({f: None for f in SETUP_FIELDS})
    return record


def validate_setup(record: Mapping[str, Any]) -> list[str]:
    """Return a list of problems in a setup record (empty list means valid)."""
    problems: list[str] = []
    key = record.get("distance")
    if key not in {d.key for d in DISTANCES}:
        problems.append(f"unknown distance: {key!r}")
    for name in SETUP_FIELDS:
        if name not in record:
            problems.append(f"missing field: {name}")
    length = record.get("arrow_length_cm")
    if length is not None and not (45 <= float(length) <= 152):
        problems.append("arrow_length_cm outside 45..152 cm (historical range in S3)")
    mass = record.get("bow_mass_kg")
    if mass is not None and not (0.2 <= float(mass) <= 15):
        problems.append("bow_mass_kg outside 0.2..15 kg (plausibility check only)")
    kg = record.get("draw_weight_kg")
    if kg is not None and not (0 < float(kg) <= 120):
        problems.append("draw_weight_kg outside 0..120 kg")
    tilt = record.get("bow_tilt_deg")
    if tilt is not None and not (-30 <= float(tilt) <= 30):
        problems.append("bow_tilt_deg outside -30..30 degrees")
    return problems
