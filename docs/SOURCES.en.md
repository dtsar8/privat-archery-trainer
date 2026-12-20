# Sources

German version: [SOURCES.md](SOURCES.md)

This document lists all sources used by the project: for training, for validation and for
reference. For each source it gives the title, the publisher or channel, the link, the terms
of use and the actual role in the project. Video files and images of third parties are not
included in the repository. Names of individual people are not given; the links allow the
source to be checked.

The status states the actual use as of the document date (2026-12-20). The entry "reference"
means the material was read and its statements were taken into the metric definitions, but
excerpts were not copied and not used as training data.

## 1. Instructional material on archery technique

| No. | Title | Publisher / channel | Link | Terms of use | Role in the project | Status |
|---|---|---|---|---|---|---|
| 1.1 | Recurve Form Series, episode 4: "Set Position: Stance and Posture" | Public coaching video from a recurve coaching channel | https://www.youtube.com/watch?v=wbiTcJg9zaU | Standard YouTube licence, no redistribution | Reference: stance rules (opening 10–15°, hips over feet, weight distribution 60/40, chest down) | Read; statements reflected in `docs/STANCE.md` and the stance metrics |
| 1.2 | Fivics Technical, Kapitel 1: Haltung | Fivics Technical channel | https://www.youtube.com/watch?v=hikR4N_qfD4 | Standard YouTube licence | Reference: stance types (square, open) | Reviewed by chapter overview, not used for training |
| 1.3 | How To Shoot A Recurve Bow – Olympic Archery Technique | Video material on Olympic recurve technique | https://www.youtube.com/watch?v=rDlLPWyKJwY | Standard YouTube licence | Reference: sequence of shot phases (stance, set-up, draw, anchor, expansion, release, follow-through) | Reviewed by chapter overview, not used for training |
| 1.4 | Archery (article) | Wikipedia (English) | https://en.wikipedia.org/wiki/Archery | CC BY-SA 4.0 | Reference: neutral and open stance, description of modern form | Read, not used for training |
| 1.5 | Archery in slow motion S01E05 | Slow-motion archery video series, YouTube channel | https://www.youtube.com/watch?v=Vea873hZ82A | Standard YouTube licence; local use for research | Training candidate: 421 frames, of which 43 (every tenth) carry automatic labels | Frames selected and automatically labelled (pseudo-labels); manual review not yet done |
| 1.6 | Arrow (article) | Wikipedia (English) | https://en.wikipedia.org/wiki/Arrow | CC BY-SA 4.0 | Reference: typical arrow length 75–96 cm; historical range 45–152 cm; stronger bows need stiffer arrows (more spine) | Read; arrow values are starting values and checks, not training data |
| 1.7 | The physics of archery: bow, arrow and shooting (arXiv 1511.02250) | Scientific preprint, arXiv | https://arxiv.org/abs/1511.02250 | arXiv licence as stated on the entry (openly accessible) | Reference: mechanics of bow and arrow, arrow flight | Abstract only read; full text and figures not evaluated |

## 2. Images for validation and reference

All images come from the open image catalogue Openverse and are kept in local storage. They are
not included in the repository.

| No. | Description | Source | Licence | Role in the project |
|---|---|---|---|---|
| 2.1 | Archer at the Olympic Games London 2012, recurve bow, full draw line | Flickr, ID 7791797448 | CC BY-NC-ND | Reference image for validating pose and metrics (bow-arm elbow angle 151.4°) |
| 2.2 | Archer full length, traditional bow, side view | Flickr, ID 2284364148 | CC BY-NC-SA | Pose validation |
| 2.3 | Archers in a park, two images (one from behind, one with a child in frame) | Flickr, IDs 4753078608, 4753078598 | CC BY-SA | Robustness validation |
| 2.4 | Archer with recurve bow, photo from 2018 (holds a bundle of arrows in frame, not shooting) | Wikimedia Commons | CC BY-SA | Detection check only; metrics for this image are not interpreted |

Exact IDs and download dates are kept in the local register and match this list.

## 3. Pose model weights

| No. | Model | Origin | Licence (per upstream) | Role in the project |
|---|---|---|---|---|
| 3.1 | MediaPipe Pose Landmarker (`pose_landmarker_full`, `pose_landmarker_lite`) | Google, package `mediapipe` 0.10.30 | Apache-2.0 | Baseline for pose estimation, 33 points |
| 3.2 | RTMPose-M, ONNX, COCO-17 | Repository `bukuroo/RTMPose-ONNX` on Hugging Face, original model from MMPose | Apache-2.0 (MMPose) | RTMPose backend in `src/archery_trainer/rtmpose.py`, validation on the reference image; local file `models/rtmpose-m.onnx` (not in the repository) |
| 3.3 | RTMW-x-L whole-body (COCO-WholeBody, 133 points) | OpenMMLab via the package `rtmlib` | Apache-2.0 (MMPose) | Automatic annotation of body, face and hands for training candidates |
| 3.4 | YOLOX-M (person detector) | OpenMMLab via the package `rtmlib` | Apache-2.0 | Person detection in frames for annotation |

Licences are given per upstream source and must be checked again before a trained model is
published.

## 4. Software dependencies

| Package | Purpose | Licence |
|---|---|---|
| OpenCV (`opencv-python`) | Reading video, drawing | Apache-2.0 |
| NumPy | Computation | BSD-3-Clause |
| ONNX Runtime | RTMPose inference | MIT |
| yt-dlp | Downloading videos for research | Unlicense |
| rtmlib | Wrapper for OpenMMLab weights | Apache-2.0 |
| pytest | Tests | MIT |

## 5. Reviewed but unused sources

Manufacturers of bows and arrows (catalogue pages, tuning guides, video channels). They were
reviewed but not used, because they mainly describe equipment and do not describe shot phases.

## 6. Rules for maintaining the list

- Every new source is added before it is downloaded or used.
- A source without clear terms of use is not used for training.
- Videos and images that prohibit commercial or derivative use serve validation only and are
  not used to train a published model.

## 7. Scientific articles (recurve, posture, pose analysis)

Search in open databases (OpenAlex, arXiv) on 2026-12-20. Only titles and abstracts were
checked; full texts are not yet evaluated. Author names are not given.

| No. | Title | Venue, year | DOI / link | Licence | Role in the project |
|---|---|---|---|---|---|
| 7.1 | AI-Based Analysis of Archery Shooting Time from Anchoring to Release Using Pose Estimation and Computer Vision | Applied Sciences, 2024 | https://doi.org/10.3390/app142411838 | CC BY | Method for the anchor-to-release duration from pose; comparison with manual timing (MAE 0.34 s). Full text read, see [`ANCHOR.en.md`](ANCHOR.en.md) |
| 7.2 | Postural adjustments preceding string release in trained archers | arXiv, 2024 | https://arxiv.org/abs/2402.12389 | arXiv (as stated on the entry) | Postural adjustments before release; force plates |
| 7.3 | Accuracy Evaluation of 2D MediaPipe-Based Pose Estimation for Archery Posture Detection | JTI, 2026 | https://doi.org/10.15408/jti.v19i1.49778 | open access (licence not checked) | Accuracy of 2D MediaPipe for shooting posture |
| 7.4 | STRAIGHT: Toward Consistent Archery Form via Video Pose Analysis and Language-Model-Based Feedback | ACM, 2026 | https://doi.org/10.1145/3830397.3841796 | not checked | Video analysis and feedback; title only read |
| 7.5 | Identification of temporal factors related to shot performance for indoor recurve archery | 2016 | https://doi.org/10.1080/02640414.2016.1211730 | open access (licence not checked) | Temporal factors in indoor recurve shooting (18 m) |
| 7.6 | Technical performance differences in elite Olympic recurve archers | 2024 | https://doi.org/10.1080/24748668.2024.2416739 | open access (licence not checked) | Technical differences among Olympic recurve archers |
| 7.7 | Bow oscillation and its association with shooting accuracy in junior elite recurve archers | 2026 | https://doi.org/10.47197/retos.v83.119720 | open access (licence not checked) | Bow oscillation and shot accuracy |
| 7.8 | The Biomechanical Construction of Kinetic Chain Synergy in Competitive Recurve Archery | 2025 | https://doi.org/10.70767/jmetp.v2i3.594 | open access (licence not checked) | Kinetic chain in competitive recurve |
| 7.9 | The Uncontrolled Manifold Concept Reveals That the Structure of Postural Control in Recurve Archers | Journal of Functional Morphology and Kinesiology, 2018 | https://doi.org/10.3390/jfmk3030048 | open access (licence not checked) | Postural control in recurve shooting |
| 7.10 | Anticipatory postural adjustments during an archery performance | European Journal of Sport Science, 2024 | https://doi.org/10.1002/ejsc.12099 | not checked | Anticipatory postural adjustment |
| 7.11 | Effect of exercise devised to reduce arm tremor in the sighting phase of archery | PLOS ONE, 2023 | https://doi.org/10.1371/journal.pone.0285223 | open access (licence not checked) | Arm tremor in the aiming phase |
| 7.12 | Can a Robot Shoot an Olympic Recurve Bow? A preliminary study | arXiv, 2022 | https://arxiv.org/abs/2212.11071 | arXiv (as stated on the entry) | Preliminary study, motion model of the recurve bow |

"open access (licence not checked)" comes from OpenAlex. Before anything beyond citing the
article and its figures, check the licence on the publisher's page. Articles are cited, not
copied.

## 8. Methodological sources on equipment and biomechanics (Russian, Ukrainian)

Search on 2026-12-20; full text checked, numbers taken with the source given. Author names are not listed.

| No. | Title | Venue, year | Link | Licence | Content for the project |
|---|---|---|---|---|---|
| 8.1 | Modelling of vibration processes in the archer–bow–arrow system (Ukrainian) | Theory and Methodology of Physical Education, 2008, No. 6 | https://www.tmfv.com.ua/journal/article/download/431/425 | open access (licence not checked) | Draw force of modern bows; arrow mass and length (example values, not norms) |
| 8.2 | Influence of the human factor on the archer–bow system (Ukrainian) | Theory and Methodology of Physical Education, 2008, No. 6 | https://www.tmfv.com.ua/journal/article/download/427/422 | open access (licence not checked) | Draw force by sex: men 20–23 kgf, women 17–19 kgf; shoulder-girdle muscle reactions |
| 8.3 | Electromyographic analysis of the technical phases of the shot from a bow (Russian) | Russian journal, 2025 | https://cyberleninka.ru/article/n/elektromiograficheskiy-analiz-tehnicheskih-faz-vystrela-iz-luka | open access (licence not checked) | Four phases of the shot (draw, anchor, release, follow-through); phase limits from high-speed video; five elite archers |

Additional values from 8.1 (example model, not a norm): arrow length to diameter about 100:1;
maximum bending vibration up to 3 % of arrow length; example tip mass 4.5 g.
Not found: relation of draw length to body height or arm span in open sources.
The Moscow sports standard (СМКС-01-023-09) contains no bow or arrow specifications.

## 9. Open datasets and review articles (status 2026-12-21)

Search of open repositories (Zenodo, Hugging Face). Author names and usernames are not listed.

| No. | Title | Venue | Link | Licence | Content for the project |
|---|---|---|---|---|---|
| 9.1 | Literature Review: Kinematic Analysis of the Drawing and Release Phases in Archery Using TIASPORTS | Zenodo, 2026 (DOI 10.5281/zenodo.18607737) | https://doi.org/10.5281/zenodo.18607737 | CC BY 4.0 | Kinematics of the draw and release phases; overview of measurement methods |
| 9.2 | Biomechanical Analysis of Archery Technique Movements based on Android Studio | Zenodo, 2025 (DOI 10.5281/zenodo.17076964) | https://doi.org/10.5281/zenodo.17076964 | CC BY 4.0 | Descriptive study of release technique in 14 male club archers; figures with source given |
| 9.3 | Hugging Face dataset "Archery Front/Lateral View" (COCO keypoints, 17 points) | Hugging Face, licence not stated | https://huggingface.co/datasets/agomezj/ArcheryFrontLateralView-COCOKeypoints | **not stated** | **Not used.** The description states that the videos were taken from the public web; origin and licence are unclear. Annotations are not taken over either. |

For 9.1 and 9.2, CC BY 4.0 applies: the source (title and DOI) must be credited; commercial use is also permitted.
Entry 9.3 stays excluded until the dataset operator clarifies the licence.
