# ADR-001: MVP on PC with MediaPipe Pose Tasks

> German version: [ADR-001-mvp-pc-mediapipe.md](ADR-001-mvp-pc-mediapipe.md)

- **Status:** Accepted (KTP-2)
- **Date:** 2026-12-18
- **Deciders:** tehlid (architecture), direktor (scope/approval)

## Context

The project needs a first working form-analysis pipeline for archery shots. The
constraints are: no existing code or benchmarks, uncalibrated thresholds,
single-side 2D view, and a strong privacy requirement (no cloud). A mobile
on-device path (RTMPose via ONNX Runtime on Android) is a possible future
target but is not verified for variant, FPS, or thermals.

## Decision

Build the MVP as a **local PC pipeline**:

- **Pose estimation:** MediaPipe Pose Tasks (33 keypoints). Use wrist landmarks
  as hand proxies (no finger landmarks).
- **Input:** existing recordings (side view, camera on tripod). Shots are
  **manually marked/trimmed** by the user; no automatic shot segmentation.
- **MVP metrics:** bow-arm elbow angle (`Bogenarm-Winkel`) and draw-elbow proxy
  relative to the bow-arm/shoulder line (`Zug-Ellenbogen-Proxy`). Other 2D
  proxies (stance, anchor consistency, head, release/follow-through) are defined
  but remain uncalibrated start values.
- **Output:** per-shot annotated overlay (video/skeleton) and a short issue
  list (actual vs. target range) plus per-shot history.
- **Storage/processing:** fully local, no cloud, no network dependency. Files
  stay on the user's machine.

## Consequences

- **Positive:** fast to implement and test on synthetic keypoints; reproducible;
  preserves privacy; no device-specific runtime risk for the MVP.
- **Negative / limits:** 2D single-view proxies are approximate (depth errors,
  e.g. exact arrow line, are not measurable); manual shot marking adds user
  effort; thresholds are start values and must be calibrated with own
  video/coach.
- **Follow-up:** benchmark RTMPose (ONNX Runtime) on Android as a separate
  decision after MVP validation (KTP-ANDROID).
