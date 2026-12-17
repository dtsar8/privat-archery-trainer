# Project idea: archery-form-trainer

> Specification for the archery-form-trainer project (the project repository).
> Source: README of the the project repository repository.

## Status

Concept (2026-12-14). No code, no benchmarks, all thresholds are uncalibrated.

## Goal

A program that records an archer using a smartphone camera (side view, tripod),
estimates body pose (MediaPipe Pose / RTMPose), and reports typical form errors
based on measurable quantities: stance and shoulder alignment, bow-shoulder height
(bow-arm height), draw elbow relative to the arrow line, anchor consistency
(repeatability across shots), head position, and behavior during release/follow-through.
For each shot, the program produces an annotated video/skeleton overlay
and a short list of issues (actual vs. target range); it also provides a history across shots.
Processing is local, with no cloud.

## Features

- **Capture:** the shot is recorded from the side with a smartphone camera; the phone is mounted on a tripod.
- **Body pose estimation:** MediaPipe Pose / RTMPose.
- **Diagnosis:** reports typical form errors based on measurable quantities.
- **Per-shot output:** for each shot — an annotated overlay (video/skeleton) plus a short issue list (actual vs. target range).
- **History:** history of results across shots.

## Planned stack

- PC MVP: MediaPipe Pose Tasks (33 keypoints, wrist instead of fingers) on existing recordings;
  shots are manually marked/trimmed (no automatic shot segmentation).
- MVP metrics: bow-arm angle (bow-arm elbow angle) and draw-elbow proxy.
- Later: RTMPose via ONNX Runtime on Android — benchmark (variant/FPS/thermals not yet verified).

## MVP scope

- PC: MediaPipe Pose Tasks, manual shot marking, local processing with no cloud.
- MVP metrics: bow-arm angle (bow-arm elbow angle) and draw-elbow proxy.

## Limitations

- 2D pose from a single view: depth is error-prone (e.g., the exact arrow line) — only an approximation.
- The camera must be stationary (tripod, side view); lighting and background affect detection.
- Not a replacement for a coach's judgment; target ranges are initial values and must be calibrated with your own video/coach.
- No medical advice; stop training if you feel pain.

## 2D proxies (not directly measurable)

| Area | Metric | Typical error |
|---|---|---|
| Stance | Visible foot / shoulder line in the image plane (approximation) | An open/closed stance can only be assessed roughly (foot orientation is not measurable with COCO pose) |
| Bow arm | Shoulder height, elbow angle | Shoulder raised (shrug), bent bow-arm elbow |
| Draw arm | Elbow height relative to the shoulder-anchor line in the image plane (approximation) | Draw elbow too low or too high relative to the anchor line |
| Anchor | Wrist/hand position near the chin/face as a proxy; spread across shots | Unstable anchor under the chin/at the face |
| Head | Head tilt/stability in the image | Head leaning toward the sight; gaze direction is not measurable from pose |
| Release / Follow-through | Coarse movement of the draw elbow after release (finger release is not measurable) | Elbow drops down/forward instead of going back/up |

## License

MIT.
