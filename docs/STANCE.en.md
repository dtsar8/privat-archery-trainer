# STANCE — Stance in the MVP

German version: [STANCE.md](STANCE.md)

> Status: MVP, uncalibrated starting ranges. All thresholds below are starting values
> before calibration with own recordings and a coach.

## Sources

- ***Recurve Form Series*, episode 4 (public coaching video) "Set Position: Stance and
  Posture"** (chapter on stance):
  - open stance: feet angled about 10–15° towards the target line;
  - feet slightly wider than the shoulders;
  - hips over feet: the hips are not turned towards the target;
  - weight: about 60% on the balls of the feet / 40% on the heels — achieved through
    posture (chest down, pelvis slightly tucked), not by leaning the body;
  - centre of pressure between the feet evenly distributed left–right (50/50).
- **Wikipedia, "Modern form"**: neutral stance, feet about shoulder-width apart.

## What is measured

Only 2D proxies based on pose keypoints (MediaPipe, full frame). The ankle, heel and
toe points are included in `REQUIRED_KEYPOINTS` (`left_ankle`/`right_ankle`,
`left_heel`/`right_heel`, `left_foot_index`/`right_foot_index`); at present the metrics
use the ankles.

Torso length = distance between the midpoints of the shoulders and of the hips.

- **`stance_width_ratio`** = distance between the ankles / torso length. A dimensionless
  2D proxy of stance width ("feet slightly wider than the shoulders" / "about
  shoulder-width apart" — but in a side projection and normalised by torso length, not
  directly by shoulder width).
- **`com_offset_ratio`** = `(hip_mid_x − ankle_mid_x) / torso_length`, where `hip_mid` is
  the midpoint of the hips and `ankle_mid` the midpoint of the ankles. A proxy for the
  position of the pelvis above the feet in image coordinates (+x — to the right in the
  frame). The direction towards the target is not fixed in the image (it depends on the
  camera side and mirroring), so the sign is a sign in image axes, not a reliable
  statement "towards / away from the target".
- **`support_position_ratio`** = `(hip_mid_x − min(ankleL_x, ankleR_x)) /
  (max(ankleL_x, ankleR_x) − min(ankleL_x, ankleR_x))` — position of the midpoint of the
  pelvis within the span between the ankles in x (0.5 — exactly in the middle, 0/1 —
  above one of the ankles). Uncalibrated target range 0.25…0.75 (`issues.DEFAULT_TARGETS`);
  measured on a reference Olympic photo (London 2012) ≈ 0.59 (hip_mid_x 0.333, ankles
  0.246…0.394: (0.333−0.246)/0.148 ≈ 0.588).

On the overlay (`overlay.draw_overlay`) the legs are now drawn in full (hip→knee→ankle,
knees — `left_knee`/`right_knee` from MediaPipe 25/26) and the feet (heel→foot index,
ankle→foot index), the support line between the ankles (magenta), a vertical line from
hip_mid down to the level of the ankles (orange), and a red dot for the centre of mass
(hip_mid). Points with `visibility < 0.5` are neither drawn nor connected; if points are
missing, the support line and centre of mass are skipped.

## Target ranges and their origin

Ranges in `issues.DEFAULT_TARGETS` (uncalibrated starting values):

| Metric | Range | Origin |
| --- | --- | --- |
| `stance_width_ratio` | 0.55 … 0.95 | measurements on full frames (`pose_landmarker_full`): ≈0.74–0.75 |
| `com_offset_ratio` | −0.20 … +0.20 | measurements: hip_mid_x − ankle_mid_x ≈ −0.07..+0.06 torso lengths |

Actual measurements (images "kibo" and "english", full frames):

- kibo: `stance_width_ratio ≈ 0.74`, `com_offset_ratio ≈ +0.06`;
- english: `stance_width_ratio ≈ 0.75`, `com_offset_ratio ≈ −0.07`.

The ranges are deliberately wider than the measurements and not calibrated: they are
starting reference points, not a norm.

## Limitations (what the MVP does not include)

- **The opening angle of 10–15° around the vertical axis is not measured.** Turning the
  feet/pelvis towards the target line is a rotation about the vertical; in a 2D side
  projection it is not visible (foreshortening; feet and pelvis look different than in
  3D). Deferred until 3D or a second camera.
- **The 60/40 weight distribution (balls of the feet / heels) is not measured by posture.**
  It requires heel and toe points (`left_heel`/`right_heel`, `left_foot_index`/
  `right_foot_index` — already collected), plus the known target direction in the image
  and the ability to separate the centre of pressure from the projection of the pelvis.
  Until then, only the `com_offset_ratio` proxy is used (pelvis above the feet in x in
  the image).
- **The 50/50 centre of pressure between the feet, left–right,** is likewise not measured
  in the side projection (left/right of the feet is image depth).
- **All thresholds are uncalibrated.** One side camera, 2D proxies, dependence on
  viewing angle, camera position and keypoint quality (low `visibility` of the ankles →
  metrics are skipped in `compute_metrics`).
