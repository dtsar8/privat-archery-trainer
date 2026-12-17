# PLAN — Implementation Plan (SDLC)

> Project specification for archery-form-trainer. Requirements source: `/DATA/ARCHERY/CONTEXT.en.md`.

## SDLC Phases

1. **Initiation** — capture requirements, agree on scope (MVP: desktop PC, MediaPipe Pose Tasks, manual arrows, no cloud, MIT).
2. **Analysis** — risks, uncalibrated target thresholds, 2D-proxy limitations, list of 2D proxies (stance, bow arm, draw arm, anchor, head, release/follow-through).
3. **Design** — ADR (stack, PC MVP, MediaPipe Pose Tasks, manual arrows, no cloud), pipeline architecture: capture → pose → metrics → diagnostics → visualization → arrow-based verification.
4. **Implementation** — implement parts (contract, camera/capture, pose estimation, metrics/diagnostics, issue list, overlay, arrow-based verification, platform), with unit tests and threshold coverage.
5. **Testing** — unit / integration / e2e green; sign-off by the controlling party.
6. **Deployment** — PC MVP (local processing, no network).
7. **Support** — later: RTMPose benchmark via ONNX Runtime on Android; adjust target thresholds/rules after calibration with video/coach.

## Control Gates (KTP)

- **KTP-0 (Initiation):** requirements captured, scope agreed (direktor, soderlimo).
- **KTP-1 (Analysis):** risks, uncalibrated thresholds, 2D proxies documented (kontrolq).
- **KTP-2 (Design):** ADR approved (stack, PC MVP, MediaPipe Pose Tasks, manual arrows, no cloud).
- **KTP-P1 … KTP-P8 (Implementation):** part implemented + unit tests, coverage ≥ thresholds.
  - KTP-P1 — Part 1: contract and requirements (requirements, MVP scope).
  - KTP-P2 — Part 2: camera and capture (side view, tripod, manual marking/cropping, local storage).
  - KTP-P3 — Part 3: pose estimation (MediaPipe Pose Tasks, 33 keypoints, wrist instead of finger).
  - KTP-P4 — Part 4: metrics and diagnostics (geometry from keypoints, 2D proxies: stance, bow arm, draw arm, anchor, head, release/follow-through).
  - KTP-P5 — Part 5: error diagnostics (issue list, actual vs. target rules).
  - KTP-P6 — Part 6: visualization (annotated overlay on the shot).
  - KTP-P7 — Part 7: arrow-based verification (results history, JSON/CSV storage).
  - KTP-P8 — Part 8: platform and operations (local processing, no network).
- **KTP-TEST (Testing):** unit/integration/e2e green; sign-off by kontrolq (coverage thresholds).
- **KTP-DEPLOY (Deployment):** PC MVP.
- **KTP-ANDROID (Support):** later — RTMPose benchmark on Android (ONNX Runtime, FPS, thermals; no verification at the current stage).

## Tests for Coverage

### Levels

- **Unit (pytest, synthetic keypoints):**
  - metric geometry (part 4.x): bow arm angle, draw elbow proxy, as well as checks for the remaining proxies (stance, anchor, head, release/follow-through);
  - issue list (part 5.x): error generation rules, actual vs. target.
  - overlay (part 6.x): rendering of the annotated skeleton/video on the shot.
- **Integration (stub MediaPipe):** capture → pose → metrics pipeline on synthetic keypoints, without real MediaPipe.
- **E2E (synthetic video/frames):** full cycle on a shot → annotated output + issue list.

### Target Coverage Thresholds

- core logic (metrics, issue rules): ≥ 80%;
- glue/pipeline (pipeline, capture, integration): ≥ 60%.
