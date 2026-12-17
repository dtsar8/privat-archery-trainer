# Projektkontext: archery-form-trainer (the project repository)

> Spezifikation zur Erstellung von Dokumenten (TEAM.md, IDEA.md, DECOMPOSITION.md, PLAN.md, README.md).
> Alle freien Agenten (Helpers) müssen diese Datei lesen und befolgen.

---

## 1. Idee (Quelle: Repository-README)

**Status:** Idee/Konzept (2026-12-14). Kein Code, keine Benchmarks, alle Schwellenwerte nicht kalibriert.

**Ziel:** Ein Programm, das einen Schützen mit einem Smartphone aufnimmt (Seitenansicht, Telefon auf einem Stativ),
die Körperhaltung schätzt (MediaPipe Pose / RTMPose) und typische Formfehler anhand messbarer
Größen ausgibt: Stand und Schulterorientierung, Höhe des Bogenarm-Ellenbogens, Zug-Ellenbogen relativ
zur Bogenarm-Linie, Anker-Konsistenz (Wiederholbarkeit über Schüsse),
Kopfposition und Verhalten beim Release/Follow-through.
Für jeden Schuss liefert das Programm ein annotiertes Overlay (Video/Skelett) und eine kurze Liste
von Problemen (Ist vs. Zielbereich); es gibt einen Verlauf (Historie) über Schüsse.
Die Verarbeitung ist lokal, ohne Cloud.

**Funktionalität:**
- Aufnahme: der Schuss wird von vorne/seitlich mit der Kamera aufgenommen (Seitenansicht); das Telefon steht auf einem Stativ;
- Schätzung der Körperhaltung (MediaPipe Pose / RTMPose);
- Diagnose: Ausgabe typischer Formfehler anhand messbarer Größen;
- Ausgabe pro Schuss: für jeden Schuss — annotiertes Overlay (Video/Skelett) + kurze Problemliste (Ist vs. Zielbereich);
- Verlauf: Historie der Ergebnisse über Schüsse.

**Geplanter Stack:**
- MVP auf PC: MediaPipe Pose Tasks (33 Keypoints, Handgelenk statt Finger) auf vorhandenen Aufnahmen,
  Schüsse manuell markiert/getrimmt (keine automatische Schuss-Segmentierung).
- MVP-Metriken: Bogenarm-Winkel und Zug-Ellenbogen-Proxy (Proxy relativ zur Bogenarm-Linie).
- RTMPose via ONNX Runtime auf Android ist ein späteres Benchmark-Ziel (Variante/FPS/Thermik unverifiziert).

**Einschränkungen / Limits:**
- 2D-Pose aus einer Ansicht: Tiefenfehler (z. B. exakte Pfeil-Linie) nur Näherung.
- Kamera muss fest stehen (Stativ, Seitenansicht); Beleuchtung und Hintergrund beeinflussen die Erkennung.
- Kein Ersatz für Trainerurteil; Zielbereiche sind Startwerte und müssen mit eigenem Video/Coach kalibriert werden.
- Kein medizinischer Rat; bei Schmerz Training abbrechen.

**Zu untersuchende 2D-Proxies (unkalibriert):**

| Bereich | Metrik | Typischer Fehler |
|---|---|---|
| Stand | Sichtbarer Fuß / Schulterlinie in der Bildebene (Näherung) | Eingeengte/verdrehte Haltung nur grob abschätzbar (Fuß-Orientierung aus COCO-Pose nicht zuverlässig) |
| Bogenarm | Schulterhöhe, Ellenbogen-Winkel | Hochgezogene Schulter (Shrug), gebeugter Bogenarm |
| Zugarm | Ellenbogen-Höhe relativ zur Schulter-Anker-Linie in der Bildebene (Näherung) | Abfallender oder überhöhter Zug-Ellenbogen |
| Anker | Handgelenk-Position nahe Kinn/Wange als Proxy; Streuung über Schüsse | Inkonsistenter Anker unter Wange/Kinn |
| Kopf | Neigung/Stabilität des Kopfes im Bild | Kopf zur Sehne geneigt (Blickrichtung ist aus Pose nicht messbar) |
| Release / Follow-through | Grobe Zug-Ellenbogen-Bewegung nach dem Lösen (kein Finger-Release messbar) | Ellenbogen fällt nach unten/vorn statt nach hinten |

**Lizenz:** MIT.

---

## 2. Team (Gruppenrollen)

| Rolle | Verantwortung |
|---|---|
| HR | Prozess, SDLC, Maßnahmen, Koordination |
| Tehlid | Design, Architektur, Umsetzungsansätze, ADR |
| Timlid | Zeitplanung, Aufwandsschätzung, Zeitplan |
| direktor | Scope, Risiken, finale Freigabe |
| kontrolq | Kontrollpunkte (KTP), Coverage-Schwellenwerte, Tests, Abnahme |
| soderlimo zapolneniq | Inhaltsprüfung (README, Anforderungen, Plan gegenüber der Idee) |

---

## 3. Aufteilung der Idee in Teile, Teilaufgaben und Umsetzungsansätze

### 3.1 Teile

| Nr. | Teil | Teilaufgaben | Umsetzungsansätze |
|---|---|---|---|
| 1 | Vertrag und Anforderungen | 1.1 Anforderungen aus README erfassen/festhalten; 1.2 MVP-Scope definieren (PC, MediaPipe Pose Tasks, manuelle Schüsse); 1.3 Einschränkungen festhalten (2D-Proxies, ohne Cloud, MIT) | Dokumente (requirements.md, LIMITS.md), ADR; Freigabe durch direktor |
| 2 | Kamera und Aufnahme | 2.1 Aufnahme: Seitenansicht, Smartphone auf Stativ; 2.2 Manuelle Schuss-Markierung/Trimmen (keine Auto-Segmentierung); 2.3 Lokale Speicherung, ohne Cloud | OpenCV/ffmpeg, Markierungs-UI, lokale Dateien |
| 3 | Pose-Schätzung | 3.1 MediaPipe Pose Tasks (33 Keypoints, Handgelenk statt Finger); 3.2 Extraktion der Keypoints (Schulter, Ellenbogen, Handgelenk, Kopf); 3.3 MVP-Metriken: Bogenarm-Winkel, Zug-Ellenbogen-Proxy | Python mediapipe, numpy, Stubs in Tests |
| 4 | Metriken und Diagnose | 4.1 Stand und Schulterorientierung; 4.2 Bogenarm-Schulterhöhe, Ellenbogen-Winkel (Shrug, gebeugter Arm); 4.3 Zug-Ellenbogen relativ zur Bogenarm-Linie; 4.4 Anker-Konsistenz (Handgelenk/Kinn, Streuung über Schüsse); 4.5 Kopfposition; 4.6 Release/Follow-through | Geometrie über Keypoints, 2D-Proxies |
| 5 | Fehlerdiagnose | 5.1 Regel zur Problemgenerierung (Ist vs. Zielbereich); 5.2 Problemliste pro Schuss | Ziel-Konfiguration (initial, nicht kalibriert) |
| 6 | Visualisierung | 6.1 Annotiertes Overlay (Video/Skelett) pro Schuss | MediaPipe-Overlay, cv2/ffmpeg |
| 7 | Verlauf | 7.1 Historie über Schüsse (Speicherung der Ergebnisse) | JSON/CSV |
| 8 | Plattform und Betrieb | 8.1 Lokale Verarbeitung ohne Netzwerk; 8.2 Später: RTMPose via ONNX Runtime auf Android (Benchmark); 8.3 Datenschutz/Einwilligung, Stativ außerhalb der Schusslinie | Später |

### 3.2 SDLC und Kontrollpunkte (KTP)

SDLC-Phasen: 1 Initiierung, 2 Analyse, 3 Entwurf, 4 Implementierung, 5 Testen, 6 Bereitstellung, 7 Wartung.

Kontrollpunkte:
- KTP-0 (Initiierung): Anforderungen festgehalten, Scope abgestimmt (direktor, soderlimo).
- KTP-1 (Analyse): Risiken, nicht kalibrierte Schwellenwerte, 2D-Proxies dokumentiert (kontrolq).
- KTP-2 (Entwurf): ADR freigegeben (Stack, PC-MVP, MediaPipe Pose Tasks, manuelle Schüsse, ohne Cloud).
- KTP-P1 … KTP-P8 (Implementierung): Umsetzung des Teils + Unit-Tests, Coverage ≥ Schwellenwerte.
- KTP-TEST (Testen): Unit/Integration/E2E grün; kontrolq Sign-off.
- KTP-DEPLOY (Bereitstellung): MVP auf PC.
- KTP-ANDROID (Wartung): später RTMPose-Benchmark auf Android.

### 3.3 Tests für die Abdeckung

Ebenen:
- Unit (pytest, synthetische Keypoints): Metrik-Geometrie (4.x), Problemliste (5.x), Overlay (6.x).
- Integration (Stub MediaPipe): Pipeline Aufnahme → Pose → Metriken.
- E2E (synthetisches Video/Frames): kompletter Zyklus bei einem Schuss → annotierte Ausgabe + Problemliste.

Ziel-Coverage-Schwellenwerte: Core-Logik (Metriken, Problemregeln) ≥ 80%; Glue/Pipeline ≥ 60%.

---

## 4. Anforderungen an Dateien

- `TEAM.md` — Team (Rollen und Verantwortlichkeiten).
- `IDEA.md` — Analyse der Idee (aus README, Einschränkungen, 2D-Proxies, geplanter Stack).
- `DECOMPOSITION.md` — Teile, Teilaufgaben, Umsetzungsansätze.
- `PLAN.md` — SDLC-Plan mit Kontrollpunkten (KTP) und Tests für die Abdeckung.
- `README.md` — Projektübersicht und Einstieg.
- Diese Datei (`CONTEXT.md`) — Ausgangsspezifikation, kein finales Projektdokument.
