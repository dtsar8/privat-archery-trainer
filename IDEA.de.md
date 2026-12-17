# Projektidee: archery-form-trainer

> Spezifikation des Projekts archery-form-trainer (the project repository).
> Quelle: README des Repositories the project repository.

## Status

Konzept (2026-12-14). Kein Code, keine Benchmarks, alle Schwellenwerte sind nicht kalibriert.

## Ziel

Ein Programm, das einen Bogenschützen per Smartphone-Kamera (Seitenansicht, Stativ) aufnimmt,
die Körperpose schätzt (MediaPipe Pose / RTMPose) und typische Formfehler
anhand messbarer Größen ausgibt: Stand und Schulterausrichtung, Höhe der Bogen-Schulter
(Höhe des Bogenarms), Zug-Ellenbogen relativ zur Pfeillinie, Anker-Konsistenz
(Wiederholbarkeit über die Schüsse hinweg), Kopfposition sowie Verhalten bei Release/Follow-through.
Für jeden Schuss liefert das Programm ein annotiertes Video/Skelett-Overlay
und eine kurze Liste von Problemen (Ist vs. Zielbereich); außerdem gibt es einen Verlauf über die Schüsse.
Die Verarbeitung erfolgt lokal, ohne Cloud.

## Funktionalität

- **Aufnahme:** der Schuss wird von der Seite mit einer Smartphone-Kamera aufgenommen; das Telefon steht auf einem Stativ.
- **Körperpose-Schätzung:** MediaPipe Pose / RTMPose.
- **Diagnose:** Ausgabe typischer Formfehler anhand messbarer Größen.
- **Ausgabe pro Schuss:** für jeden Schuss — ein annotiertes Overlay (Video/Skelett) plus eine kurze Problemliste (Ist vs. Zielbereich).
- **Verlauf:** Ergebnisverlauf über die Schüsse.

## Geplanter Stack

- PC-MVP: MediaPipe Pose Tasks (33 Keypoints, Handgelenk statt Finger) auf bestehenden Aufnahmen;
  Schüsse werden manuell markiert/zugeschnitten (keine automatische Schusssegmentierung).
- MVP-Metriken: Bogenarm-Winkel (Winkel des Bogenarm-Ellenbogens) und Zug-Ellenbogen-Proxy.
- Später: RTMPose über ONNX Runtime auf Android — Benchmark (Variante/FPS/Thermik noch nicht geprüft).

## MVP-Scope

- PC: MediaPipe Pose Tasks, manuelle Schussmarkierung, lokale Verarbeitung ohne Cloud.
- MVP-Metriken: Bogenarm-Winkel (Winkel des Bogenarm-Ellenbogens) und Zug-Ellenbogen-Proxy.

## Einschränkungen

- 2D-Pose aus einer einzigen Ansicht: Tiefe ist fehleranfällig (z. B. die genaue Pfeillinie) — nur eine Annäherung.
- Die Kamera muss ruhig stehen (Stativ, Seitenansicht); Licht und Hintergrund beeinflussen die Erkennung.
- Kein Ersatz für das Urteil eines Trainers; Zielbereiche sind Anfangswerte und müssen mit eigenem Video/Trainer kalibriert werden.
- Keine medizinische Beratung; bei Schmerzen das Training stoppen.

## 2D-Proxys (nicht direkt messbar)

| Bereich | Metrik | Typischer Fehler |
|---|---|---|
| Stand | Sichtbare Fuß-/Schulterlinie in der Bildebene (Annäherung) | Offener/geschlossener Stand nur grob beurteilbar (Fußausrichtung ist mit COCO-Pose nicht messbar) |
| Bogenarm | Schulterhöhe, Ellenbogenwinkel | Schulter hochgezogen (Shrug), gebeugter Bogenarm-Ellenbogen |
| Zugarm | Ellenbogenhöhe relativ zur Schulter-Anker-Linie in der Bildebene (Annäherung) | Zug-Ellenbogen zu niedrig oder zu hoch relativ zur Ankerlinie |
| Anker | Handgelenk-/Handposition nahe Kinn/Gesicht als Proxy; Streuung über die Schüsse | Instabiler Anker unter dem Kinn/am Gesicht |
| Kopf | Kopfneigung/-stabilität im Bild | Kopf zum Visier geneigt; Blickrichtung ist aus der Pose nicht messbar |
| Release / Follow-through | Grobe Bewegung des Zug-Ellenbogens nach dem Lösen (Finger-Release nicht messbar) | Ellenbogen fällt nach unten/vorne statt nach hinten/oben zu gehen |

## Lizenz

MIT.
