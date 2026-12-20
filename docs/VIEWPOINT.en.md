# VIEWPOINT — Camera position and body points

German version: [VIEWPOINT.md](VIEWPOINT.md)

> Status: schema defined. No data recorded yet. Video files are not stored.

## 1. What is recorded

The geometry of the shot and the positions of body points, not the video itself:

| Field | Meaning | Values |
|---|---|---|
| `viewpoint_class` | rough camera position relative to the shooter | `front`, `three_quarter`, `side`, `back` |
| `camera_height` | camera height above the ground | `low`, `shoulder`, `high` (estimated from the image) |
| `camera_distance` | distance to the shooter | `near`, `medium`, `far` |
| `shooter_side` | shooter shoots from left or right | `left`, `right` |
| `full_body_in_frame` | whole body, feet and bow visible | `yes`, `partial`, `no` |
| `shot_phases_visible` | phases fully contained in the clip | list from stance, set-up, draw, anchor, expansion, release, follow-through |
| `keypoints_file` | coordinates of the points per frame (Parquet, see `multidim-storage`) | file name |

## 2. Why this matters for calibration

The camera direction determines which angles can be measured at all. From the front, angles in
the shooting plane are hidden; from the side, depth angles are not visible. Values can only be
compared between clips with the same `viewpoint_class`.

## 3. Legal

- Videos are not downloaded where the platform or the rights holder forbids it.
- Only numbers are stored (coordinates, times, camera classes), with the source given.
- For images with identifiable people: coordinates only, no facial features.
- Before any analysis, the licence of each source is checked (see `docs/SOURCES.en.md`).

## 4. Own recordings

Calibration needs our own side recordings with coach timings. External clips only extend the
coverage of viewing angles.
