# DECOMPOSITION — Breaking the idea into parts

Breaking the idea into 8 parts, their subtasks, and implementation approaches (data from section 3.1 CONTEXT).

| # | Part | Subtasks | Implementation approaches |
|---|---|---|---|
| 1 | Contract and requirements | 1.1 Collect/fix requirements from the README; 1.2 Define MVP scope (PC, MediaPipe Pose Tasks, shots marked manually); 1.3 Fix constraints (2D proxies, no cloud, MIT) | Documents (requirements.md, LIMITS.md), ADR; director approves |
| 2 | Camera and capture | 2.1 Capture: side view, smartphone on a tripod; 2.2 Manual shot marking/trimming (no auto-segmentation); 2.3 Local storage, no cloud | OpenCV/ffmpeg, labeling UI, local files |
| 3 | Pose estimation | 3.1 MediaPipe Pose Tasks (33 keypoints, wrist instead of fingers); 3.2 Keypoint extraction (shoulder, elbow, wrist, head); 3.3 MVP metrics: bow-arm angle, draw-elbow proxy | Python mediapipe, numpy, stubs in tests |
| 4 | Metrics and diagnosis | 4.1 Stance and shoulder alignment; 4.2 Bow-shoulder height, elbow angle (shrug, bent arm); 4.3 Draw elbow relative to the bow-arm line; 4.4 Anchor consistency (wrist/hand, spread across shots); 4.5 Head position; 4.6 Release/follow-through | Geometry over keypoints, 2D proxies |
| 5 | Error diagnosis | 5.1 Rule for generating issues (actual vs. target range); 5.2 Per-shot issue list | Target config (initial, uncalibrated) |
| 6 | Visualization | 6.1 Annotated overlay (video/skeleton) per shot | MediaPipe overlay, cv2/ffmpeg |
| 7 | History | 7.1 History across shots (result storage) | JSON/CSV |
| 8 | Platform and operations | 8.1 Local processing without network; 8.2 Later: RTMPose via ONNX Runtime on Android (benchmark); 8.3 Privacy/consent, tripod outside the shooting line | Later |
