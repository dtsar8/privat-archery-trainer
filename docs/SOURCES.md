# Quellen

English version: [SOURCES.en.md](SOURCES.en.md)

Dieses Dokument listet alle Quellen, die das Projekt verwendet: für das Training, für die
Prüfung und als Referenz. Für jede Quelle sind Titel, Herausgeber bzw. Kanal, Link,
Nutzungsbedingungen und die tatsächliche Rolle im Projekt angegeben. Videodateien und
Bilder Dritter sind nicht im Repository enthalten. Namen einzelner Personen werden nicht
genannt; die Links ermöglichen die Prüfung der Quelle.

Der Status gibt die tatsächliche Nutzung zum Stichtag des Dokuments an (2026-12-20). Die
Angabe „Referenz“ bedeutet, dass das Material gelesen wurde und seine Aussagen in die
Metrikdefinitionen eingeflossen sind, Ausschnitte aber nicht kopiert und nicht als
Trainingsdaten verwendet wurden.

## 1. Lehrmaterial zur Schießtechnik

| Nr. | Titel | Herausgeber / Kanal | Link | Nutzungsbedingungen | Rolle im Projekt | Status |
|---|---|---|---|---|---|---|
| 1.1 | Recurve Form Series, Episode 4: „Set Position: Stance and Posture“ | Öffentliches Coaching-Video eines Trainerkanals für Recurvebogen | https://www.youtube.com/watch?v=wbiTcJg9zaU | Standardlizenz YouTube, keine Weiterveröffentlichung | Referenz: Regeln für den Stand (Öffnung 10–15°, Becken über den Füßen, Gewichtsverteilung 60/40, Brust nach unten) | Gelesen, Aussagen in `docs/STANCE.md` und den Standmetriken berücksichtigt |
| 1.2 | Fivics Technical, Kapitel 1: Haltung | Kanal Fivics Technical | https://www.youtube.com/watch?v=hikR4N_qfD4 | Standardlizenz YouTube | Referenz: Standarten (square, open) | Nach Kapitelübersicht gesichtet, nicht für Training genutzt |
| 1.3 | How To Shoot A Recurve Bow – Olympic Archery Technique | Videomaterial zur Technik des olympischen Recurvebogens | https://www.youtube.com/watch?v=rDlLPWyKJwY | Standardlizenz YouTube | Referenz: Abfolge der Schussphasen (Stand, Vorbereitung, Auszug, Anker, Öffnung, Lösen, Nachhalten) | Nach Kapitelübersicht gesichtet, nicht für Training genutzt |
| 1.4 | Archery (Artikel) | Wikipedia (Englisch) | https://en.wikipedia.org/wiki/Archery | CC BY-SA 4.0 | Referenz: neutraler und offener Stand, Beschreibung der modernen Form | Gelesen, nicht für Training genutzt |
| 1.5 | Archery in slow motion S01E05 | Videoserie über Bogenschießen in Zeitlupe, YouTube-Kanal | https://www.youtube.com/watch?v=Vea873hZ82A | Standardlizenz YouTube; lokale Nutzung für die Forschung | Trainingskandidat: 421 Bilder, davon 43 (jedes zehnte) mit automatischem Label | Bilder ausgewählt und automatisch gelabelt (Pseudolabel); manuelle Prüfung nicht durchgeführt |
| 1.6 | Arrow (Artikel) | Wikipedia (Englisch) | https://en.wikipedia.org/wiki/Arrow | CC BY-SA 4.0 | Referenz: typische Pfeillänge 75–96 cm; historische Spanne 45–152 cm; Hinweis, dass stärkere Bögen steifere Pfeile (mehr Spine) brauchen | Gelesen; Pfeilangaben als Startwerte und Prüfung, keine Trainingsdaten |
| 1.7 | The physics of archery: bow, arrow and shooting (arXiv 1511.02250) | Wissenschaftliche Vorabveröffentlichung, arXiv | https://arxiv.org/abs/1511.02250 | arXiv-Lizenz laut Eintrag (offen zugänglich) | Referenz: Mechanik von Bogen und Pfeil, Flug des Pfeils | Nur Zusammenfassung gelesen; Volltext und Zahlen nicht ausgewertet |

## 2. Bilder zur Prüfung und als Referenz

Alle Bilder stammen aus dem offenen Bildkatalog Openverse und liegen beim lokalen Speicher.
Sie sind nicht im Repository enthalten.

| Nr. | Beschreibung | Quelle | Lizenz | Rolle im Projekt |
|---|---|---|---|---|
| 2.1 | Bogenschütze bei den Olympischen Spielen London 2012, Recurvebogen, volle Auszugslinie | Flickr, Kennung 7791797448 | CC BY-NC-ND | Referenzbild für Prüfung von Pose und Metriken (Ellbogenwinkel des Bogenarms 151.4°) |
| 2.2 | Bogenschütze in voller Körpergröße, traditioneller Bogen, Seitenansicht | Flickr, Kennung 2284364148 | CC BY-NC-SA | Prüfung der Pose |
| 2.3 | Bogenschützen im Park, zwei Bilder (eines von hinten, eines mit Kind im Bild) | Flickr, Kennungen 4753078608, 4753078598 | CC BY-SA | Prüfung der Robustheit |
| 2.4 | Bogenschützin mit Recurvebogen, Foto von 2018 (hält im Bild ein Bündel Pfeile, nicht im Schuss) | Wikimedia Commons | CC BY-SA | Nur Prüfung der Erkennung; Metriken für dieses Bild werden nicht interpretiert |

Genaue Kennungen und Ladedaten werden im lokalen Register geführt und entsprechen dieser Liste.

## 3. Gewichte der Posenmodelle

| Nr. | Modell | Herkunft | Lizenz (laut Ursprung) | Rolle im Projekt |
|---|---|---|---|---|
| 3.1 | MediaPipe Pose Landmarker (`pose_landmarker_full`, `pose_landmarker_lite`) | Google, Paket `mediapipe` 0.10.30 | Apache-2.0 | Vergleichsbasis der Posenschätzung, 33 Punkte |
| 3.2 | RTMPose-M, ONNX, COCO-17 | Repository `bukuroo/RTMPose-ONNX` auf Hugging Face, ursprüngliches Modell von MMPose | Apache-2.0 (MMPose) | RTMPose-Backend in `src/archery_trainer/rtmpose.py`, Prüfung am Referenzbild; lokale Datei `models/rtmpose-m.onnx` (nicht im Repository) |
| 3.3 | RTMW-x-L Whole-Body (COCO-WholeBody, 133 Punkte) | OpenMMLab über das Paket `rtmlib` | Apache-2.0 (MMPose) | Automatische Annotation von Körper, Gesicht und Händen für Trainingskandidaten |
| 3.4 | YOLOX-M (Personendetektor) | OpenMMLab über das Paket `rtmlib` | Apache-2.0 | Erkennung der Person im Bild für die Annotation |

Die Lizenzen sind laut Ursprung angegeben und müssen vor der Veröffentlichung eines
trainierten Modells erneut geprüft werden.

## 4. Softwareabhängigkeiten

| Paket | Zweck | Lizenz |
|---|---|---|
| OpenCV (`opencv-python`) | Lesen von Videos, Zeichnen | Apache-2.0 |
| NumPy | Berechnungen | BSD-3-Clause |
| ONNX Runtime | Inferenz von RTMPose | MIT |
| yt-dlp | Herunterladen von Videos für die Forschung | Unlicense |
| rtmlib | Wrapper für die Gewichte von OpenMMLab | Apache-2.0 |
| pytest | Tests | MIT |

## 5. Gesichtete, aber nicht genutzte Quellen

Hersteller von Bögen und Pfeilen (Katalogseiten, Einstellanleitungen, Videokanäle). Sie wurden
gesichtet, aber nicht genutzt, weil sie überwiegend Ausrüstung beschreiben und keine
Schussphasen darstellen.

## 6. Regeln für die Pflege der Liste

- Jede neue Quelle wird vor dem Herunterladen oder Nutzen eingetragen.
- Eine Quelle ohne geklärte Nutzungsbedingungen wird nicht für das Training verwendet.
- Videos und Bilder mit Verbot kommerzieller oder abgeleiteter Nutzung dienen nur der
  Prüfung und werden nicht für das Training eines veröffentlichten Modells verwendet.

## 7. Wissenschaftliche Artikel (Recurvebogen, Haltung, Posenanalyse)

Recherche in offenen Datenbanken (OpenAlex, arXiv) am 2026-12-20. Geprüft wurden Titel und
Zusammenfassung; die Volltexte sind noch nicht ausgewertet. Autorennamen werden nicht genannt.

| Nr. | Titel | Erscheinung | DOI / Link | Lizenz | Rolle im Projekt |
|---|---|---|---|---|---|
| 7.1 | AI-Based Analysis of Archery Shooting Time from Anchoring to Release Using Pose Estimation and Computer Vision | Applied Sciences, 2024 | https://doi.org/10.3390/app142411838 | CC BY | Methode für Dauer Anker bis Lösen aus Pose; Vergleich mit manueller Messung (MAE 0,34 s). Volltext gelesen, siehe [`ANCHOR.md`](ANCHOR.md) |
| 7.2 | Postural adjustments preceding string release in trained archers | arXiv, 2024 | https://arxiv.org/abs/2402.12389 | arXiv (laut Eintrag) | Haltungsanpassungen vor dem Lösen, Kraftmessplatten |
| 7.3 | Accuracy Evaluation of 2D MediaPipe-Based Pose Estimation for Archery Posture Detection | JTI, 2026 | https://doi.org/10.15408/jti.v19i1.49778 | offen (Lizenz nicht geprüft) | Genauigkeit von MediaPipe 2D bei Schießhaltung |
| 7.4 | STRAIGHT: Toward Consistent Archery Form via Video Pose Analysis and Language-Model-Based Feedback | ACM, 2026 | https://doi.org/10.1145/3830397.3841796 | nicht geprüft | Videoanalyse und Rückmeldung; nur Titel gelesen |
| 7.5 | Identification of temporal factors related to shot performance for indoor recurve archery | 2016 | https://doi.org/10.1080/02640414.2016.1211730 | offen (Lizenz nicht geprüft) | Zeitfaktoren im Recurve-Hallenschießen (18 m) |
| 7.6 | Technical performance differences in elite Olympic recurve archers | 2024 | https://doi.org/10.1080/24748668.2024.2416739 | offen (Lizenz nicht geprüft) | Technische Unterschiede bei olympischen Recurve-Schützen |
| 7.7 | Bow oscillation and its association with shooting accuracy in junior elite recurve archers | 2026 | https://doi.org/10.47197/retos.v83.119720 | offen (Lizenz nicht geprüft) | Bogenschwingung und Trefferpräzision |
| 7.8 | The Biomechanical Construction of Kinetic Chain Synergy in Competitive Recurve Archery | 2025 | https://doi.org/10.70767/jmetp.v2i3.594 | offen (Lizenz nicht geprüft) | Kinetische Kette im Wettkampf-Recurve |
| 7.9 | The Uncontrolled Manifold Concept Reveals That the Structure of Postural Control in Recurve Archers | Journal of Functional Morphology and Kinesiology, 2018 | https://doi.org/10.3390/jfmk3030048 | offen (Lizenz nicht geprüft) | Haltungskontrolle beim Recurve-Schießen |
| 7.10 | Anticipatory postural adjustments during an archery performance | European Journal of Sport Science, 2024 | https://doi.org/10.1002/ejsc.12099 | nicht geprüft | Antizipatorische Haltungsanpassung |
| 7.11 | Effect of exercise devised to reduce arm tremor in the sighting phase of archery | PLOS ONE, 2023 | https://doi.org/10.1371/journal.pone.0285223 | offen (Lizenz nicht geprüft) | Armzittern in der Zielphase |
| 7.12 | Can a Robot Shoot an Olympic Recurve Bow? A preliminary study | arXiv, 2022 | https://arxiv.org/abs/2212.11071 | arXiv (laut Eintrag) | Vorstudie, Bewegungsmodell des Recurvebogens |

Die Lizenzangaben „offen (nicht geprüft)“ stammen aus OpenAlex. Vor einer Verwendung über
Zitate und Zahlen hinaus ist die Lizenz am Verlagsportal zu prüfen. Aus Artikeln wird nur
zitiert, nicht kopiert.

## 8. Methodische Quellen zu Ausrüstung und Biomechanik (Russisch, Ukrainisch)

Recherche am 2026-12-20; Volltext geprüft, Zahlen mit Quellenangabe übernommen. Autorennamen werden nicht genannt.

| Nr. | Titel | Erscheinung | Link | Lizenz | Inhalt für das Projekt |
|---|---|---|---|---|---|
| 8.1 | Моделювання вібраційних процесів у системі «стрілець—лук—стріла» (Modellierung der Schwingungen im System Schütze–Bogen–Pfeil) | Теорія та методика фізичного виховання, 2008, Nr. 6 | https://www.tmfv.com.ua/journal/article/download/431/425 | offen (Lizenz nicht geprüft) | Zugkraft moderner Bögen; Pfeilmasse und Länge (Beispielwerte, keine Norm) |
| 8.2 | Вплив людського фактора на функціювання системи «лучник—лук» (Einfluss des Menschen auf das System Schütze–Bogen) | Теорія та методика фізичного виховання, 2008, Nr. 6 | https://www.tmfv.com.ua/journal/article/download/427/422 | offen (Lizenz nicht geprüft) | Zugkraft nach Geschlecht: Männer 20–23 kgf, Frauen 17–19 kgf; Muskelreaktion im Schultergürtel |
| 8.3 | Электромиографический анализ технических фаз выстрела из лука | Russische Fachzeitschrift, 2025 | https://cyberleninka.ru/article/n/elektromiograficheskiy-analiz-tehnicheskih-faz-vystrela-iz-luka | offen (Lizenz nicht geprüft) | Vier Phasen des Schusses (Zug, Auszug, Lösen, Nachhalten), Bestimmung der Grenzen per Hochgeschwindigkeitsvideo; fünf Spitzensportler |

Ergänzende Werte aus 8.1 (Beispielmodell, kein Normwert): Pfeillänge zum Durchmesser etwa 100:1;
maximale Biegeschwingung bis 3 % der Pfeillänge; Beispielmasse Pfeilspitze 4,5 g.
Nicht gefunden: Zusammenhang von Auszugslänge mit Körpergröße oder Armspannweite in offenen Quellen.
Der Standard der Moskauer Sportbehörde (СМКС-01-023-09) enthält keine Angaben zu Bogen oder Pfeil.

## 9. Offene Datensätze und Übersichtsarbeiten (Stand 2026-12-21)

Recherche über offene Repositorien (Zenodo, Hugging Face). Autorennamen und Nutzernamen werden nicht genannt.

| Nr. | Titel | Erscheinung | Link | Lizenz | Inhalt für das Projekt |
|---|---|---|---|---|---|
| 9.1 | Literature Review: Kinematic Analysis of the Drawing and Release Phases in Archery Using TIASPORTS | Zenodo, 2026 (DOI 10.5281/zenodo.18607737) | https://doi.org/10.5281/zenodo.18607737 | CC BY 4.0 | Kinematik der Auszugs- und Lösephase; Übersicht über Messverfahren |
| 9.2 | Biomechanical Analysis of Archery Technique Movements based on Android Studio | Zenodo, 2025 (DOI 10.5281/zenodo.17076964) | https://doi.org/10.5281/zenodo.17076964 | CC BY 4.0 | Beschreibende Studie zur Lösetechnik bei 14 männlichen Clubschützen; Zahlen mit Quellenangabe |
| 9.3 | Hugging-Face-Datensatz „Archery Front/Lateral View“ (COCO-Keypoints, 17 Punkte) | Hugging Face, ohne Angabe | https://huggingface.co/datasets/agomezj/ArcheryFrontLateralView-COCOKeypoints | **nicht angegeben** | **Nicht verwendet.** Die Beschreibung nennt aus dem Netz kopierte Videos; Herkunft und Lizenz sind ungeklärt. Auch die Annotationen werden nicht übernommen. |

Für 9.1 und 9.2 gilt CC BY 4.0: Nennung der Quelle (Titel und DOI) ist Pflicht, Nutzung auch kommerziell erlaubt.
Eintrag 9.3 bleibt bis zur Klärung der Lizenz beim Betreiber des Datensatzes ausgeschlossen.
