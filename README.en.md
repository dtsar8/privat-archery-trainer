# README — archery-form-trainer

Project: archery-form-trainer (the project repository).

## Project Overview

**Goal:** A program that records an archer from a front/side camera view (side view), with a phone on a tripod, estimates body pose (MediaPipe Pose / RTMPose), and reports typical form errors based on measurable quantities: stance and shoulder alignment, bow shoulder joint height, bow arm angle (elbow angle), draw elbow proxy, anchor consistency (repeatability across shots), head position, and release/follow-through behavior.

**Functionality:**
- shot recording: the archer is recorded from a front/side camera view (side view), with a phone on a tripod;
- body pose estimation (MediaPipe Pose / RTMPose);
- reporting of typical form errors derived from measurable quantities;
- per-shot output: an annotated overlay (video/skeleton) + a short issue list (actual vs. target range);
- shot history.

**Planned stack (PC MVP):** MediaPipe Pose Tasks (33 keypoints, wrist instead of finger) on existing recordings; shots are marked/cropped manually (no auto-segmentation); MVP metrics: bow arm angle (elbow angle) and draw elbow proxy; later — RTMPose via ONNX Runtime on Android (benchmark; variant/FPS/thermal behavior not yet verified).

**Limitations / Limits:**
- 2D pose from a single side view: depth error (e.g., the exact arrow line) is only an approximation;
- the camera must be stationary (tripod, side view);
- bonus/background and lighting affect pose detection;
- the goal is not to replace a coach's assessment; target ranges are initial values and require calibration with your own video/coach;
- no medical advice: stop training if you feel pain.

## Team

| Role | Responsibility |
|---|---|
| HR | process, SDLC, mitigations, coordination |
| Tehlid | design, architecture, implementation approaches, ADR |
| Timlid | timing, effort estimation, schedule |
| direktor | scope, risks, final approval |
| kontrolq | control gates (KTP), coverage thresholds, tests, acceptance |
| soderlimo zapolneniq | content review (README, requirements, plan against the idea) |

## Getting Started

First, read the original project specification:

- [CONTEXT.en.md](CONTEXT.en.md) — original project specification.
- [IDEA.en.md](IDEA.en.md) — idea analysis (repository README, limitations, 2D proxies, planned stack).
- [TEAM.en.md](TEAM.en.md) — team (roles and responsibilities).
- [DECOMPOSITION.en.md](DECOMPOSITION.en.md) — parts, subtasks, implementation approaches.
- [PLAN.en.md](PLAN.en.md) — SDLC plan with control gates (KTP) and coverage tests.

## Status

Idea/Concept (2026-12-14). No code, no benchmarks, all thresholds uncalibrated.
