# archery-form-trainer

**Status: Idee / Konzept (2026-12-14)** — Hobby-Projekt, noch kein Code, kein Prototyp, keine Demo, keine Benchmarks; alle Schwellen unkalibriert und zu messen.

**DE:** Software, die den Schützen per Smartphone-Kamera (Seitenansicht, Stativ) filmt, die Körperpose schätzt (MediaPipe Pose / RTMPose) und typische Formfehler aus messbaren Größen ableitet: Stand und Schulterausrichtung, Höhe des Bogen-Schultergelenks, Zug-Elbogen auf der Pfeil-Linie, Ankerpunkt-Konstanz (Wiederholbarkeit über Schüsse), Kopfhaltung sowie Release-/Follow-through-Bewegung. Ausgabe pro Schuss: annotiertes Video/Skelett-Overlay und eine kurze Fehlerliste (Ist vs. Zielbereich), Verlauf über mehrere Schüsse. Verarbeitung lokal auf dem Telefon, keine Cloud.

**EN:** Hobby project (concept): record the archer from the side with a phone on a tripod, estimate body pose (MediaPipe Pose / RTMPose) and derive typical form issues from measurable quantities — stance/shoulder alignment, bow-shoulder height, draw-elbow alignment, anchor-point consistency across shots, head position, release and follow-through movement. Per-shot output: annotated video/skeleton overlay plus a short issue list (actual vs. target range), history across shots. On-device processing, no cloud.

## Zu untersuchende 2D-Proxies (Einschätzung, unkalibriert) / Candidate 2D proxies to evaluate

| Bereich | Metrik | Typischer Fehler |
|---|---|---|
| Stand | Sichtbarer Fuß / Schulterlinie in der Bildebene (Näherung) | Eingeengte/verdrehte Haltung nur grob abschätzbar (Fuß-Orientierung aus COCO-Pose nicht zuverlässig) |
| Bogenarm | Schulterhöhe, Ellenbogen-Winkel | Hochgezogene Schulter (shrug), gebeugter Bogenarm |
| Zugarm | Ellenbogen-Höhe relativ zur Schulter-Anker-Linie in der Bildebene (Näherung) | Abfallender oder überhöhter Zug-Ellenbogen |
| Anker | Handgelenk-Position nahe Kinn/Wange als Proxy; Streuung über Schüsse | Inkonsistenter Anker unter Wange/Kinn |
| Kopf | Neigung/Stabilität des Kopfes im Bild | Kopf zur Sehne geneigt (Blickrichtung ist aus Pose nicht messbar) |
| Release / Follow-through | Grobe Zug-Ellenbogen-Bewegung nach dem Lösen (kein Finger-Release messbar) | Ellenbogen fällt nach unten/vorn statt nach hinten |

## Grenzen / Limitations

- 2D-Pose aus einer Ansicht: Tiefenfehler (z. B. exakte Pfeil-Linie) nur Näherung; Griff-/Fingerdetails sind mit Pose nicht auflösbar.
- Kamera muss fest stehen (Stativ, Seitenansicht); Beleuchtung und Hintergrund beeinflussen die Erkennung.
- Kein Ersatz für Trainerurteil; Zielbereiche sind Startwerte und müssen mit eigenem Video/Coach kalibriert werden.

## Geplanter Stack / Planned stack

MVP zuerst am PC: MediaPipe Pose Tasks (33 Keypoints, Handgelenk statt Finger) auf vorhandenen Aufnahmen, Schüsse manuell markiert/getrimmt (keine automatische Schuss-Segmentierung); MVP-Metriken: Bogenarm-Winkel und Zug-Ellenbogen-Proxy. RTMPose via ONNX Runtime auf Android ist ein späteres Benchmark-Ziel (Variante/FPS/Thermik unverifiziert). Videos lokal; Ziel: Verarbeitung auf dem Telefon ohne Netzwerk im MVP — für Aufnahmen mit Dritten Einwilligung und Klubregeln beachten, Stativ außerhalb der Schusslinie, keine Ablenkung des Schützen. Experimentell, kein medizinischer Rat — bei Schmerz Training abbrechen.

## Lizenz / License

MIT — siehe `LICENSE`.
