# archery-form-trainer

Deutsche Version: [README.md](README.md)

## Purpose

The project develops a specialised local model that helps an archer identify flaws in their own technique with the classic Olympic recurve bow. The model is trained on data recorded by cameras during the shooting itself. It does not replace a coach and does not produce sporting scores: it shows in which phase of the shot, and by how much, the body position deviates from the reference described in instructional material.

## What the system does

- Records shooting with one or more cameras (at least one, side view, fixed tripod). Each shot is cut into a separate clip.
- Estimates pose: torso, head, facial contour (chin and lips for the anchor), hands, knees and feet.
- Computes measurable quantities per shot phase: stance, set-up, draw, anchor, expansion, release, follow-through.
- Compares the quantities with reference ranges and reports which parameter deviates and in which phase.
- Produces a slow-motion replay of the shot with the actual position and the reference drawn as contours, with a text note on what should happen instead.
- Stores the shot history locally.

## What the system does not do

- It does not score results.
- It does not give medical advice.
- It does not send video or data to the cloud; processing is local.
- It does not identify individuals.

## Model and training

- Base: ready-made pose weights RTMPose and RTMW (COCO-17 and whole-body) with open licences; MediaPipe Pose serves as the baseline for comparison.
- Fine-tuning: a specialised local model fine-tuned on a labelled set of shooting frames. The set is built from open sources (see `docs/SOURCES.md`) and from own recordings made with written consent of the participants.
- Training hardware: single-board NVIDIA Jetson Orin Nano (CUDA, 8 GB memory). Inference runs on a PC and on the Jetson.
- Reference ranges are initial and uncalibrated. Calibration requires a verified recording set and expert labelling.

**Current training status:** fine-tuning has not been run. Automatic pseudo-labels exist for nine photographs and about forty frames of one video. They are used only to test the pipeline.

## Sources

All sources used for training, validation and reference (titles, links, terms of use) are listed in [`docs/SOURCES.md`](docs/SOURCES.md). Third-party video and image files are not included in the repository. The repository contains only code, tests, configurations, model weights and documents.

## Camera data and privacy

- Video is stored locally only and is not published.
- Reports and output show the skeleton and contours; faces are not stored.
- Recording third parties is done only with their consent.

## Limitations

- Two-dimensional projection: depth errors and the arrow line are approximate. Three-dimensional quantities require calibrated multi-camera recording.
- Background, lighting and clothing affect pose estimation quality.
- Thresholds do not replace a coach's judgement and need calibration.
- Training stops when pain occurs.

## Status (2026-12-20)

- Implemented: metric modules, assessment rules, processing pipeline, frame overlay, shot history, command-line interface, RTMPose backend (ONNX). 88 tests pass, none skipped.
- Pose metrics verified on open photographs: bow-arm angle, stance, pelvis position relative to the feet.
- Not implemented: model training and fine-tuning, own recording set, multi-camera capture, shot phase recognition, slow-motion replay with reference.

## Documents

- [`IDEA.md`](IDEA.md) — concept.
- [`docs/SOURCES.md`](docs/SOURCES.md) — sources.
- [`docs/STANCE.md`](docs/STANCE.md) — stance metrics.
- [`docs/LIMITS.en.md`](docs/LIMITS.en.md) — limitations.
- [`docs/adr/`](docs/adr/) — architecture decisions.
- [`PLAN.md`](PLAN.md), [`DECOMPOSITION.md`](DECOMPOSITION.md), [`TEAM.md`](TEAM.md) — plan, decomposition, roles.

## Licence

MIT (see `LICENSE`). Licences of the weights and data used are listed in `docs/SOURCES.md`.
