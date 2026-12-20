# archery-form-trainer

English version: [README.en.md](README.en.md)

## Zweck

Das Projekt entwickelt ein spezialisiertes lokales Modell, das Schützen hilft, Fehler in der eigenen Technik beim klassischen olympischen Recurvebogen zu erkennen. Das Modell wird auf Daten trainiert, die während des Schießens mit Kameras aufgenommen werden. Es ersetzt keinen Trainer und vergibt keine sportlichen Wertungen: Es zeigt, in welcher Schussphase und um wie viel die Körperhaltung von der in Lehrmaterialien beschriebenen Referenz abweicht.

## Was das System leistet

- Zeichnet das Schießen mit einer oder mehreren Kameras auf (mindestens eine, Seitenansicht, feststehendes Stativ). Jeder Schuss wird als eigener Abschnitt geschnitten.
- Schätzt die Pose: Oberkörper, Kopf, Gesichtskontur (Kinn und Lippen für den Anker), Hände, Knie und Füße.
- Berechnet messbare Größen je Schussphase: Stand, Vorbereitung, Auszug, Anker, Öffnung, Lösen, Nachhalten.
- Vergleicht die Größen mit Referenzbereichen und meldet, welcher Parameter in welcher Phase abweicht.
- Erzeugt eine Zeitlupenwiederholung des Schusses: tatsächliche Haltung und Referenz als Konturen, mit Textbeschreibung des Sollzustands.
- Speichert die Schusshistorie lokal.

## Was das System nicht leistet

- Keine Bewertung von Ergebnissen (Ringe).
- Keine medizinischen Empfehlungen.
- Keine Übertragung von Videos oder Daten in die Cloud; die Verarbeitung ist lokal.
- Keine Identifizierung von Personen.

## Modell und Training

- Grundlage: fertige Posengewichte RTMPose und RTMW (COCO-17 und Whole-Body) mit offenen Lizenzen; MediaPipe Pose dient als Vergleichsbasis.
- Feinabstimmung: Ein spezialisiertes lokales Modell wird auf einem gelabelten Satz von Schussbildern feinabgestimmt. Der Satz stammt aus offenen Quellen (siehe `docs/SOURCES.md`) und aus eigenen Aufnahmen mit schriftlicher Einwilligung der Beteiligten.
- Trainingshardware: Einplatinenrechner NVIDIA Jetson Orin Nano (CUDA, 8 GB Speicher). Die Inferenz läuft auf einem PC und auf dem Jetson.
- Referenzbereiche sind Startwerte und nicht kalibriert. Eine Kalibrierung erfordert einen geprüften Aufnahmesatz und Expertenlabel.

**Aktueller Trainingsstand:** Die Feinabstimmung wurde nicht durchgeführt. Es gibt automatische Pseudolabels für neun Fotografien und rund vierzig Bilder eines Videos. Sie dienen nur der Prüfung der Verarbeitungskette.

## Quellen

Alle Quellen für Training, Validierung und Referenz (Titel, Links, Nutzungsbedingungen) sind in [`docs/SOURCES.md`](docs/SOURCES.md) aufgeführt. Video- und Bilddateien Dritter sind nicht im Repository enthalten. Das Repository enthält nur Code, Tests, Konfigurationen, Modellgewichte und Dokumente.

## Kameradaten und Datenschutz

- Videos werden nur lokal gespeichert und nicht veröffentlicht.
- Berichte und Ausgaben zeigen Skelett und Konturen; Gesichter werden nicht gespeichert.
- Aufnahmen von Dritten erfolgen nur mit deren Einwilligung.

## Einschränkungen

- Zweidimensionale Projektion: Tiefenfehler und die Pfeillinie werden näherungsweise bewertet. Dreidimensionale Größen erfordern kalibrierte Mehrkameraaufnahmen.
- Hintergrund, Licht und Kleidung beeinflussen die Qualität der Posenschätzung.
- Schwellenwerte ersetzen nicht die Einschätzung eines Trainers und müssen kalibriert werden.
- Bei Schmerzen ist das Training abzubrechen.

## Status (2026-12-20)

- Umgesetzt: Module für Metriken, Bewertungsregeln, Verarbeitungskette, Bildüberlagerung, Schusshistorie, Kommandozeilenschnittstelle, RTMPose-Backend (ONNX). 86 Tests bestehen, 2 übersprungen.
- An offenen Fotografien geprüft: Posen-Metriken wie Bogenarmwinkel, Stand, Beckenposition relativ zu den Füßen.
- Nicht umgesetzt: Training und Feinabstimmung des Modells, eigener Aufnahmesatz, Mehrkameraaufnahme, Erkennung der Schussphasen, Zeitlupenwiederholung mit Referenz.

## Dokumente

- [`IDEA.md`](IDEA.md) — Konzept.
- [`docs/SOURCES.md`](docs/SOURCES.md) — Quellen.
- [`docs/STANCE.md`](docs/STANCE.md) — Standmetriken.
- [`docs/LIMITS.de.md`](docs/LIMITS.de.md) — Einschränkungen.
- [`docs/adr/`](docs/adr/) — Architekturentscheidungen.
- [`PLAN.md`](PLAN.md), [`DECOMPOSITION.md`](DECOMPOSITION.md), [`TEAM.md`](TEAM.md) — Plan, Zerlegung, Rollen.

## Lizenz

MIT (siehe `LICENSE`). Die Lizenzen der verwendeten Gewichte und Daten sind in `docs/SOURCES.md` angegeben.
