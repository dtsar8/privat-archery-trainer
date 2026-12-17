# README — archery-form-trainer

Projekt: archery-form-trainer (the project repository).

## Projektübersicht

**Ziel:** Ein Programm, das einen Schützen von vorne/seitlich mit einer Kamera aufnimmt (Seitenansicht), das Telefon auf einem Stativ, die Körperpose schätzt (MediaPipe Pose / RTMPose) und typische Formfehler anhand messbarer Größen ausgibt: Stand und Schulterausrichtung, Höhe des Bogen-Schultergelenks, Bogenarm-Winkel (Ellbogenwinkel), Zugellenbogen-Proxy, Anker-Konsistenz (Wiederholbarkeit über Schüsse hinweg), Kopfposition sowie Verhalten bei Release/Follow-through.

**Funktionalität:**
- Aufnahme des Schützen: der Schütze wird von vorne/seitlich mit einer Kamera aufgenommen (Seitenansicht), das Telefon auf einem Stativ;
- Schätzung der Körperpose (MediaPipe Pose / RTMPose);
- Ausgabe typischer Formfehler aus messbaren Größen;
- Ausgabe pro Schuss: annotiertes Overlay (Video/Skelett) + kurze Fehlerliste (Ist vs. Zielbereich);
- Verlauf der Schüsse.

**Geplanter Stack (PC-MVP):** MediaPipe Pose Tasks (33 Keypoints, Handgelenk statt Finger) auf bestehenden Aufnahmen; Schüsse werden manuell markiert/zugeschnitten (keine Auto-Segmentierung); MVP-Metriken: Bogenarm-Winkel (Ellbogenwinkel) und Zugellenbogen-Proxy; später — RTMPose über ONNX Runtime auf Android (Benchmark; Variante/FPS/Thermikverhalten noch nicht verifiziert).

**Einschränkungen / Limits:**
- 2D-Pose aus einer einzigen Seitenansicht: Tiefenfehler (z. B. die exakte Pfeillinie) ist nur eine Näherung;
- die Kamera muss unbeweglich sein (Stativ, Seitenansicht);
- Hintergrund und Beleuchtung beeinflussen die Pose-Erkennung;
- das Ziel ersetzt keine Trainerbewertung; Zielbereiche sind Anfangswerte und erfordern eine Kalibrierung mit eigenem Video/Trainer;
- keine medizinische Empfehlung: bei Schmerzen das Training beenden.

## Team

| Rolle | Verantwortung |
|---|---|
| HR | Prozess, SDLC, Mitigationen, Koordination |
| Tehlid | Design, Architektur, Umsetzungsansätze, ADR |
| Timlid | Timing, Aufwandsschätzung, Zeitplan |
| direktor | Scope, Risiken, finale Freigabe |
| kontrolq | Kontrollpunkte (KTP), Abdeckungsschwellen, Tests, Abnahme |
| soderlimo zapolneniq | Inhaltsprüfung (README, Anforderungen, Plan gegenüber der Idee) |

## Erste Schritte

Lesen Sie zuerst die ursprüngliche Projektspezifikation:

- [CONTEXT.de.md](CONTEXT.de.md) — ursprüngliche Projektspezifikation.
- [IDEA.de.md](IDEA.de.md) — Ideenanalyse (Repository-README, Einschränkungen, 2D-Proxys, geplanter Stack).
- [TEAM.de.md](TEAM.de.md) — Team (Rollen und Verantwortlichkeiten).
- [DECOMPOSITION.de.md](DECOMPOSITION.de.md) — Teile, Unteraufgaben, Umsetzungsansätze.
- [PLAN.de.md](PLAN.de.md) — SDLC-Plan mit Kontrollpunkten (KTP) und Abdeckungstests.

## Status

Idee/Konzept (2026-12-14). Kein Code, keine Benchmarks, alle Schwellen unkalibriert.
