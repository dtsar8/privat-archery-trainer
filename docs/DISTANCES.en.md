# Shooting distances and settings

German version: [DISTANCES.md](DISTANCES.md)

This document lists the shooting distances that are common in Germany and Europe, and describes
which settings are recorded per distance and per archer. The list is also held in code, in
`src/archery_trainer/distances.py`.

A distance counts as **verified** if at least one of the sources below gives it together with a
target size. The settings (sight, bow tilt, stance, anchor) are not published in public sources.
A coach sets them for each archer, bow and distance.

> **Current scope:** recurve bow, indoor, 18 m (keys `indoor-18` and `indoor-18-60`).
> This is the simplest case: no wind, no weather, few external factors.
> Deferred but planned: compound bow, outdoor, field/3D, wind at the archer and at the target.

## 1. Sources

- **S1** — Wikipedia (English), article "Target archery", licence CC BY-SA 4.0,
  https://en.wikipedia.org/wiki/Target_archery (retrieved 2026-12-20).
- **S2** — Wikipedia (German), article "Bogenschießen", licence CC BY-SA 4.0,
  https://de.wikipedia.org/wiki/Bogenschie%C3%9Fen (retrieved 2026-12-20).
- **S3** — Wikipedia (English), article "Arrow", licence CC BY-SA 4.0,
  https://en.wikipedia.org/wiki/Arrow (retrieved 2026-12-20).
- **S4** — arXiv 1511.02250, "The physics of archery: bow, arrow and shooting" (abstract only read),
  https://arxiv.org/abs/1511.02250 (retrieved 2026-12-20).
- **S5** — Wikibooks (German), textbook "Bogenschießen" (archery), licence CC BY-SA, https://de.wikibooks.org/wiki/Bogenschie%C3%9Fen (retrieved 2026-12-20).
  Method: measure the draw length first (measuring arrow), then choose arrows; draw weight is referred to 28 inches. No numeric table for arrow mass or spine.

Both articles refer to the rules of World Archery (WA) and of the German Shooting Sport and
Archery Federation (DSB). The rulebooks themselves were not opened for this list. Before any
official use, the current rulebook of the federation must be checked.

## 2. Distances

| Key | Distance | Location | Face (cm) | Source | verified | Note |
|---|---|---|---|---|---|---|
| `outdoor-90` | 90 m | Outdoor | 122 | S1, S2 | yes | men, WA metric round |
| `outdoor-70` | 70 m | Outdoor | 122 | S1, S2 | yes | WA outdoor standard; outdoor league (DBSV) |
| `outdoor-60` | 60 m | Outdoor | 122 | S2 | yes | women, WA metric round |
| `outdoor-50` | 50 m | Outdoor | 80 | S1, S2 | yes | outdoor league (DSB): 3 arrows per archer |
| `outdoor-40` | 40 m | Outdoor | 122 | S2 | no | named only in one round description; check against the current rules |
| `outdoor-30` | 30 m | Outdoor | 80 | S1, S2 | yes | 40 cm spot allowed as an alternative in some rounds |
| `indoor-18` | 18 m | Indoor | 40 / 60 / 3-spot | S1, S2 | yes | indoor standard; the 3-spot prevents damage to the archer's own arrows |
| `indoor-18-60` | 18 m | Indoor | 60 | S1, S2 | yes | 60 cm face at 18 m |
| `indoor-25` | 25 m | Indoor | — | — | no | not confirmed by the sources used here; check before use |
| `field-variable` | varies | Field (3D) | — | S2 | no | distances change per course; for about half of the targets they are unknown |
| `clout` | over 100 m | Outdoor | — | S2 | no | flag in the ground; distance per rules |

Notes:
- Outdoor distances from 30 to 90 m use 80 cm or 122 cm faces.
- Indoors, the 10-ring is 4 cm for recurve and 2 cm for compound (S2).
- The individual WA outdoor round is usually shot at 70 m (S2).

## 3. Draw weight

Draw weight is given in pounds (lb); 1 lb = 0.453 kg. According to S2, it ranges from a few
pounds for children's bows to more than 60 lb for trained archers. For WA target competitions,
S2 states a limit of 60 lb.

The archer's draw weight is recorded in kilograms (`draw_weight_kg`). The code accepts values
from 0 to 120 kg.

## 4. Settings per archer and distance

Each distance has its own record with the fields below. All fields are empty when created.

| Field | Meaning | Filled in by |
|---|---|---|
| `sight_mark` | position of the sight pin (unit of the sight) | coach, per bow and distance |
| `bow_tilt_deg` | bow tilt in degrees | coach |
| `stance_width_ratio` | target stance width (foot distance / torso length), see `docs/STANCE.en.md` | coach |
| `anchor_id` | reference to the anchor point | coach |
| `draw_weight_kg` | draw weight used at this distance | archer, confirmed by the coach |
| `notes` | free text | coach |

The settings are not taken from any source. They come from shooting practice and are calibrated
for each archer.

**Equipment per archer and distance** (also in `SETUP_FIELDS`):
- `bow_mass_kg`: mass of the bow with sight, stabilizers and accessories. The public sources
  (S1, S2, S3) give no value. The coach records it.
- `arrow_length_cm`: typical length per S3 is 75–96 cm; historical range 45–152 cm. Length depends on
  the archer and the draw length. The sources give no formula; the coach sets the length.
- `arrow_mass_gr` and `arrow_spine`: arrow mass and spine come from the manufacturer or the coach. Arrow selection starts from the measured draw length (S5).
  According to S3, stronger bows need stiffer arrows. The sources used contain no numeric table.
- Checks in `validate_setup`: arrow length 45 to 152 cm (historical range in S3), bow mass
  0.2 to 15 kg (plausibility check only, not sourced).

## 5. Environment (outdoor)

Wind will be recorded later, once the model is validated. The fields exist and are empty:

| Field | Meaning |
|---|---|
| `wind_archer_mps` | wind at the archer, metres per second |
| `wind_target_mps` | wind at the target, metres per second |

## 6. Archer profile

The profile records age, sex, height, body mass, draw length, draw weight and physical
preparation. One profile belongs to one archer. Values are measured or recorded by the coach;
they are not derived from other quantities.

**Age classes** (per S1; the limits apply to the age in the competition year):

| Class | Age | Rule in the model |
|---|---|---|
| `under_15` | under 15 | youth rules; distances and faces from the rulebook |
| `under_18` | 15 to 17 | youth rules; distances and faces from the rulebook |
| `under_21` | 18 to 20 | youth rules; distances and faces from the rulebook |
| `senior` | 21 to 49 | list in `distances.py`, verification status as stated |
| `fifty_plus` | 50 and over | list in `distances.py`, verification status as stated |

According to S2, youth and junior classes partly follow different rules for distances and face
sizes. S1 names the classes. The specific junior distances are in the federation rulebook
(World Archery, Book 3), which was not opened for this list.

**Rule status per distance** (`distance_rule_status`):
- `age_unknown`: age not recorded; no rule can be assigned to any distance.
- `junior_rulebook`: under 18; distances and faces only from the rulebook. Adult values are
  not used.
- `adult_list`: 18 and over; the list in section 2 applies, showing whether the distance is
  verified.

**Ergonomic review flags** (`ergonomic_flags`):
- `chest_clearance_review`: for female archers the chest can limit the clearance for the string
  and the anchor position. Chest-related measures are compared only after review by the coach.
  According to the instructional video (source 1.1 in `docs/SOURCES.en.md`), a chest protector
  is the usual solution.
- `minor_no_adult_targets`: under 18 or age unknown; adult reference values are not applied.
- `draw_weight_coach_confirmation`: draw weight recorded for a minor or unknown age; the coach
  must confirm it.

**Body data** (ranges per `validate_profile`):
- height 80 to 230 cm, body mass 20 to 200 kg, draw length 30 to 100 cm, draw weight 0 to 120 kg.
- Draw length is measured, not calculated from height.
- Draw weight is set together with the archer. There is no default for young archers.

**Physical preparation** (`fitness_level`): beginner, intermediate, competitive. The levels are
starting values without calibration.

**Target values** are kept separately for each age class and distance. An adult reference value
is never transferred to a young archer or to an archer whose age is unknown.

## 7. Limits

- The list is not a rules reference. The federation's rulebooks are binding.
- Four entries are not verified (`outdoor-40`, `indoor-25`, field, clout). They stay in the list
  so that they remain visible; they are not used for evaluations.
- The settings are not recommendations. A coach sets them.
