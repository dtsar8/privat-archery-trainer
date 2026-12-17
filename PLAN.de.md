# PLAN — Umsetzungsplan (SDLC)

> Projektspezifikation für archery-form-trainer. Anforderungsquelle: `/DATA/ARCHERY/CONTEXT.de.md`.

## SDLC-Phasen

1. **Initiierung** — Anforderungen festhalten, Scope abstimmen (MVP: Desktop-PC, MediaPipe Pose Tasks, manuelle Pfeile, keine Cloud, MIT).
2. **Analyse** — Risiken, unkalibrierte Zielschwellen, Einschränkungen der 2D-Proxys, Liste der 2D-Proxys (Stand, Bogenarm, Zugarm, Anker, Kopf, Release/Follow-through).
3. **Entwurf** — ADR (Stack, PC-MVP, MediaPipe Pose Tasks, manuelle Pfeile, keine Cloud), Pipeline-Architektur: Aufnahme → Pose → Metriken → Diagnose → Visualisierung → Verifikation pro Pfeil.
4. **Implementierung** — Umsetzung der Teile (Vertrag, Kamera/Aufnahme, Pose-Schätzung, Metriken/Diagnose, Fehlerliste, Overlay, Verifikation pro Pfeil, Plattform), mit Unit-Tests und Schwellenabdeckung.
5. **Test** — Unit / Integration / E2E grün; Sign-off durch die kontrollierende Seite.
6. **Bereitstellung** — PC-MVP (lokale Verarbeitung, kein Netzwerk).
7. **Betrieb/Support** — später: RTMPose-Benchmark über ONNX Runtime auf Android; Anpassung der Zielschwellen/Regeln nach Kalibrierung mit Video/Coach.

## Kontrollpunkte (KTP)

- **KTP-0 (Initiierung):** Anforderungen festgehalten, Scope abgestimmt (direktor, soderlimo).
- **KTP-1 (Analyse):** Risiken, unkalibrierte Schwellen, 2D-Proxys dokumentiert (kontrolq).
- **KTP-2 (Entwurf):** ADR genehmigt (Stack, PC-MVP, MediaPipe Pose Tasks, manuelle Pfeile, keine Cloud).
- **KTP-P1 … KTP-P8 (Implementierung):** Teil umgesetzt + Unit-Tests, Abdeckung ≥ Schwellen.
  - KTP-P1 — Teil 1: Vertrag und Anforderungen (Anforderungen, MVP-Scope).
  - KTP-P2 — Teil 2: Kamera und Aufnahme (Seitenansicht, Stativ, manuelle Markierung/Zuschnitt, lokale Speicherung).
  - KTP-P3 — Teil 3: Pose-Schätzung (MediaPipe Pose Tasks, 33 Keypoints, Handgelenk statt Finger).
  - KTP-P4 — Teil 4: Metriken und Diagnose (Geometrie aus Keypoints, 2D-Proxys: Stand, Bogenarm, Zugarm, Anker, Kopf, Release/Follow-through).
  - KTP-P5 — Teil 5: Fehlerdiagnose (Fehlerliste, Regeln Ist vs. Ziel).
  - KTP-P6 — Teil 6: Visualisierung (annotiertes Overlay auf dem Schuss).
  - KTP-P7 — Teil 7: Verifikation pro Pfeil (Ergebnisverlauf, JSON/CSV-Speicherung).
  - KTP-P8 — Teil 8: Plattform und Betrieb (lokale Verarbeitung, kein Netzwerk).
- **KTP-TEST (Test):** Unit/Integration/E2E grün; Sign-off durch kontrolq (Abdeckungsschwellen).
- **KTP-DEPLOY (Bereitstellung):** PC-MVP.
- **KTP-ANDROID (Support):** später — RTMPose-Benchmark auf Android (ONNX Runtime, FPS, Thermik; keine Verifikation in der aktuellen Phase).

## Tests für die Abdeckung

### Ebenen

- **Unit (pytest, synthetische Keypoints):**
  - Metrik-Geometrie (Teil 4.x): Bogenarm-Winkel, Zugellenbogen-Proxy sowie Prüfung der übrigen Proxys (Stand, Anker, Kopf, Release/Follow-through);
  - Fehlerliste (Teil 5.x): Regeln zur Fehlererzeugung, Ist vs. Ziel.
  - Overlay (Teil 6.x): Rendering des annotierten Skeletts/Videos auf dem Schuss.
- **Integration (Stub MediaPipe):** Pipeline Aufnahme → Pose → Metriken auf synthetischen Keypoints, ohne echtes MediaPipe.
- **E2E (synthetisches Video/Frames):** vollständiger Zyklus an einem Schuss → annotierte Ausgabe + Fehlerliste.

### Ziel-Abdeckungsschwellen

- Kernlogik (Metriken, Fehlerregeln): ≥ 80 %;
- Glue/Pipeline (Pipeline, Aufnahme, Integration): ≥ 60 %.
