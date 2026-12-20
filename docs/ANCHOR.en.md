# ANCHOR — Anchoring start from the draw-arm angle

German version: [ANCHOR.md](ANCHOR.md)

> Status: implemented as a pure function (`src/archery_trainer/anchor.py`), with tests.
> The thresholds come from a published study and are **not** calibrated for this project's side view.

## 1. Source and method

Source 7.1 in [`SOURCES.en.md`](SOURCES.en.md) (Applied Sciences, 2024, CC BY). Read in full:

- Data: 58 clips from public broadcasts (Olympic Games Paris 2024, one national team), 1080p,
  **front view**, right arm in frame, manual reference measured in Dartfish (25 or 30 fps per clip).
- Pose: MediaPipe (33 points), angle at the shoulder, elbow and wrist of the **right** arm.
- Anchoring start: mean frame-to-frame angle change over the last 10 frames below **1°** and angle
  below **25°**.
- Shooting time: (release frame − anchoring frame) / 30 fps.
- Result: MAE 0.34 s, R² 0.95 (58 clips). Bowstring in the face region only: MAE 1.4 s.
- Speed: above 30 frames/s on a desktop CPU (not a Jetson).

## 2. What is implemented

| Function | Purpose |
|---|---|
| `elbow_angle_deg(shoulder, elbow, wrist)` | elbow angle in degrees (180 = straight) |
| `anchoring_start_index(angles, max_angle_deg=25, max_change_deg=1, window=10)` | first frame index where the anchoring condition holds |
| `shooting_time_seconds(angles, release_index, fps=30)` | time from anchoring to release |

Interpretation of the source: the angle change is the absolute difference between consecutive
frames; the condition holds at frame `t` if the mean of the last 10 changes is below 1° **and**
the angle at `t` is below 25°. Missing angles break the window.

## 3. Comparison with our metrics

| Aspect | Source (frontal, broadcast) | Project (side view, tripod) |
|---|---|---|
| View | from the front | from the side (initial requirement) |
| Arm | right (draw) arm | draw and bow arm; draw arm via `draw_elbow_proxy`, bow arm via `bow_arm_angle` |
| Thresholds | 25° and 1° | not calibrated |
| Reference | manual timing (Dartfish) | none yet |
| Frame rate | 25/30 fps | 30 to 240 fps (slow motion around the shot) |

Conclusion: the shoulder–elbow–wrist angle is a sound draw-arm angle, also from the side. The
thresholds must not be taken over until reference measurements from our own recordings exist.

## 4. Limits

- The face region (bowstring) is harder to detect from the side; only the angle is implemented.
- The method measures duration. It does not assess technique.
- For short clips at 240 fps the sampling needs review (at 30 frames, times below 0.1 s are not resolved).
