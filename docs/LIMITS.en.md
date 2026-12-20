# LIMITS — Known Limitations

Deutsche Version: [LIMITS.md](LIMITS.md)

> Status: idea/MVP scope. All thresholds and target ranges are uncalibrated
> start values until validated against own video and coach feedback.

## Measurement and geometry

- **2D proxies, uncalibrated.** All metrics are 2D image-plane proxies derived
  from pose keypoints. They are not calibrated measurements. Depth-dependent
  quantities (e.g. the exact arrow line, true 3D joint angles, out-of-plane
  rotation) are only rough approximations or not measurable from a single view.
- **Single side view only.** The MVP assumes one camera viewing the archer from
  the side. Front/back errors, torso rotation, and foot orientation cannot be
  reliably assessed from this view.
- **Camera must be stable (tripod).** The phone/camera must be fixed on a
  tripod at side view. Camera motion, changing zoom, or unstable placement
  degrades keypoint quality and makes shot-to-shot comparisons invalid.
- **Lighting and background matter.** Poor lighting, occlusion, cluttered
  background, or loose clothing can reduce pose-detection accuracy.

## Not a trainer, not medical advice

- **No trainer replacement.** The tool highlights measurable signals; it does
  not replace a qualified archery coach. Target ranges are starting points and
  must be calibrated with your own video and coach.
- **No medical advice.** The tool provides no medical, physiotherapy, or injury
  diagnosis. Stop training and seek professional advice if you feel pain.

## Privacy and consent

- **Local processing only.** Video and pose data are processed and stored
  locally. There is no cloud upload and no network dependency in the MVP.
- **Consent and responsible use.** Record only people who have given informed
  consent. Store recordings securely, respect local privacy law, and do not use
  the tool for surveillance or evaluation without the subject's knowledge.
- **Keep the tripod out of the shooting line.** Place equipment so it does not
  create a safety hazard on the range.
