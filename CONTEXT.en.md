# Project Context: archery-form-trainer (the project repository)

> Specification for generating documents (TEAM.md, IDEA.md, DECOMPOSITION.md, PLAN.md, README.md).
> All free agents (helpers) must read this file and follow it.

---

## 1. Idea (source: repository README)

**Status:** Idea/Concept (2026-12-14). No code, no benchmarks, all thresholds not calibrated.

**Goal:** A program that records an archer with a smartphone (side view, phone on a tripod),
estimates body pose (MediaPipe Pose / RTMPose), and reports typical form errors based on measurable
values: stance and shoulder orientation, bow-arm elbow height, draw elbow relative to the bow-arm
line, anchor consistency (repeatability across shots), head position, and behavior during
release/follow-through.
For each shot, the program provides an annotated overlay (video/skeleton) and a short list of
issues (actual vs. target range); there is a history (Verlauf) across shots.
Processing is local, with no cloud.

**Functionality:**
- capture: the shot is recorded from a front/side camera view (side); the phone stands on a tripod;
- body pose estimation (MediaPipe Pose / RTMPose);
- diagnostics: reporting of typical form errors based on measurable values;
- per-shot output: for each shot — an annotated overlay (video/skeleton) + a short issue list (actual vs. target range);
- Verlauf: history of results across shots.

**Planned stack:**
- PC MVP: MediaPipe Pose Tasks (33 keypoints, wrist instead of fingers) on existing recordings,
  shots manually marked/trimmed (no automatic shot segmentation).
- MVP metrics: bow-arm angle and draw-elbow proxy (proxy relative to the bow-arm line).
- RTMPose via ONNX Runtime on Android is a later benchmark goal (variant/FPS/thermals unverified).

**Constraints / Limits:**
- 2D pose from a single view: depth errors (e.g., exact arrow line) are only an approximation.
- Camera must be fixed (tripod, side view); lighting and background affect detection.
- No substitute for a coach's judgment; target ranges are starting values and must be calibrated with your own video/coach.
- No medical advice; stop training if in pain.

**2D proxies to investigate (uncalibrated):**

| Area | Metric | Typical error |
|---|---|---|
| Stance | Visible foot / shoulder line in the image plane (approximation) | Cramped/twisted posture only roughly estimable (foot orientation not reliable from COCO pose) |
| Bow arm | Shoulder height, elbow angle | Raised shoulder (shrug), bent bow arm |
| Draw arm | Elbow height relative to the shoulder-anchor line in the image plane (approximation) | Dropping or overly raised draw elbow |
| Anchor | Wrist position near chin/cheek as a proxy; scatter across shots | Inconsistent anchor below cheek/chin |
| Head | Tilt/stability of the head in the image | Head tilted toward the string (gaze direction is not measurable from pose) |
| Release / Follow-through | Coarse draw-elbow movement after release (no finger release measurable) | Elbow drops down/forward instead of going back |

**License:** MIT.

---

## 2. Team (group roles)

| Role | Responsibility |
|---|---|
| HR | process, SDLC, mitigations, coordination |
| Tehlid | design, architecture, implementation approaches, ADR |
| Timlid | timing, effort estimation, schedule |
| direktor | scope, risks, final approval |
| kontrolq | control gates (KTP), coverage thresholds, tests, acceptance |
| soderlimo zapolneniq | content review (README, requirements, plan against the idea) |

---

## 3. Decomposition of the idea into parts, subtasks, and implementation approaches

### 3.1 Parts

| No. | Part | Subtasks | Implementation approaches |
|---|---|---|---|
| 1 | Contract and requirements | 1.1 Collect/fix requirements from README; 1.2 Define MVP scope (PC, MediaPipe Pose Tasks, manual shots); 1.3 Fix constraints (2D proxies, no cloud, MIT) | Documents (requirements.md, LIMITS.md), ADR; approved by direktor |
| 2 | Camera and capture | 2.1 Capture: side view, smartphone on a tripod; 2.2 Manual shot marking/trimming (no auto-segmentation); 2.3 Local storage, no cloud | OpenCV/ffmpeg, labeling UI, local files |
| 3 | Pose estimation | 3.1 MediaPipe Pose Tasks (33 keypoints, wrist instead of fingers); 3.2 Keypoint extraction (shoulder, elbow, wrist, head); 3.3 MVP metrics: bow-arm angle, draw-elbow proxy | Python mediapipe, numpy, stubs in tests |
| 4 | Metrics and diagnostics | 4.1 Stance and shoulder orientation; 4.2 Bow-shoulder height, elbow angle (shrug, bent arm); 4.3 Draw elbow relative to the bow-arm line; 4.4 Anchor consistency (wrist/chin, scatter across shots); 4.5 Head position; 4.6 Release/follow-through | Geometry over keypoints, 2D proxies |
| 5 | Error diagnostics | 5.1 Issue generation rule (actual vs. target range); 5.2 Per-shot issue list | Target config (initial, not calibrated) |
| 6 | Visualization | 6.1 Annotated overlay (video/skeleton) per shot | MediaPipe overlay, cv2/ffmpeg |
| 7 | Verlauf | 7.1 History across shots (result storage) | JSON/CSV |
| 8 | Platform and operations | 8.1 Local processing without network; 8.2 Later: RTMPose via ONNX Runtime on Android (benchmark); 8.3 Privacy/consent, tripod outside the shooting line | Later |

### 3.2 SDLC and control gates (KTP)

SDLC phases: 1 Initiation, 2 Analysis, 3 Design, 4 Implementation, 5 Testing, 6 Deployment, 7 Maintenance.

Control gates:
- KTP-0 (Initiation): requirements fixed, scope agreed (direktor, soderlimo).
- KTP-1 (Analysis): risks, uncalibrated thresholds, 2D proxies documented (kontrolq).
- KTP-2 (Design): ADR approved (stack, PC MVP, MediaPipe Pose Tasks, manual shots, no cloud).
- KTP-P1 … KTP-P8 (Implementation): part implementation + unit tests, coverage ≥ thresholds.
- KTP-TEST (Testing): unit/integration/e2e green; kontrolq sign-off.
- KTP-DEPLOY (Deployment): PC MVP.
- KTP-ANDROID (Maintenance): later RTMPose benchmark on Android.

### 3.3 Tests for coverage

Levels:
- Unit (pytest, synthetic keypoints): metric geometry (4.x), issue list (5.x), overlay (6.x).
- Integration (stub MediaPipe): capture → pose → metrics pipeline.
- E2E (synthetic video/frames): full cycle on a shot → annotated output + issue list.

Target coverage thresholds: core logic (metrics, issue rules) ≥ 80%; glue/pipeline ≥ 60%.

---

## 4. File requirements

- `TEAM.md` — team (roles and responsibilities).
- `IDEA.md` — idea analysis (from README, constraints, 2D proxies, planned stack).
- `DECOMPOSITION.md` — parts, subtasks, implementation approaches.
- `PLAN.md` — SDLC plan with control gates (KTP) and tests for coverage.
- `README.md` — project overview and how to get started.
- This file (`CONTEXT.md`) — source specification, not a final project document.
