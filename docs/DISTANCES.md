# Schießdistanzen und Einstellungen

English version: [DISTANCES.en.md](DISTANCES.en.md)

Dieses Dokument listet die Schießdistanzen, die in Deutschland und Europa üblich sind, und
beschreibt, welche Einstellungen je Distanz und je Schütze erfasst werden. Im Code steht die
Liste in `src/archery_trainer/distances.py`.

Eine Distanz gilt als **geprüft**, wenn mindestens eine der unten genannten Quellen sie mit
Scheibengröße angibt. Die Einstellungen (Visier, Neigung, Stand, Anker) sind öffentlich nicht
veröffentlicht. Sie werden vom Trainer für jeden Schützen, jeden Bogen und jede Distanz
festgelegt.

## 1. Quellen

- **S1** — Wikipedia (Englisch), Artikel „Target archery“, Lizenz CC BY-SA 4.0,
  https://en.wikipedia.org/wiki/Target_archery (abgerufen 2026-12-20).
- **S2** — Wikipedia (Deutsch), Artikel „Bogenschießen“, Lizenz CC BY-SA 4.0,
  https://de.wikipedia.org/wiki/Bogenschie%C3%9Fen (abgerufen 2026-12-20).

Beide Artikel verweisen auf die Regelwerke von World Archery (WA) und des Deutschen
Schützenbundes (DSB). Die Regelwerke selbst wurden für diese Liste nicht geöffnet. Vor einer
offiziellen Nutzung ist das aktuelle Regelwerk des Verbandes zu prüfen.

## 2. Distanzen

| Schlüssel | Distanz | Ort | Scheibe (cm) | Quelle | geprüft | Hinweis |
|---|---|---|---|---|---|---|
| `outdoor-90` | 90 m | Freien | 122 | S1, S2 | ja | Herren, WA-Metrik-Runde |
| `outdoor-70` | 70 m | Freien | 122 | S1, S2 | ja | WA-Standard im Freien; Liga im Freien (DBSV) |
| `outdoor-60` | 60 m | Freien | 122 | S2 | ja | Damen, WA-Metrik-Runde |
| `outdoor-50` | 50 m | Freien | 80 | S1, S2 | ja | Bundesliga im Freien (DSB): 3 Pfeile je Schütze |
| `outdoor-40` | 40 m | Freien | 122 | S2 | nein | nur in der Beschreibung einer Runde genannt; gegen das aktuelle Regelwerk prüfen |
| `outdoor-30` | 30 m | Freien | 80 | S1, S2 | ja | 40-cm-„Spot“ als Alternative in manchen Runden |
| `indoor-18` | 18 m | Halle | 40 / 60 / 3er-Spot | S1, S2 | ja | Standard in der Halle; 3er-Spot verhindert Beschädigung eigener Pfeile |
| `indoor-18-60` | 18 m | Halle | 60 | S1, S2 | ja | 60-cm-Scheibe bei 18 m |
| `indoor-25` | 25 m | Halle | — | — | nein | in den genutzten Quellen nicht belegt; vor Verwendung prüfen |
| `field-variable` | variabel | Gelände (Feld, 3D) | — | S2 | nein | Entfernungen wechseln je Parcours; bei etwa der Hälfte der Ziele unbekannt |
| `clout` | über 100 m | Freien | — | S2 | nein | Zielflagge im Boden, Entfernung je Regelwerk |

Anmerkungen:
- Freiluft-Distanzen zwischen 30 und 90 m verwenden 80-cm- oder 122-cm-Scheiben.
- In der Halle hat der Recurvebogen einen 10er-Bereich von 4 cm, der Compoundbogen von 2 cm (laut S2).
- Die WA-Freiluftrunde für Einzelpersonen wird in der Regel auf 70 m geschossen (S2).

## 3. Zuggewicht

Das Zuggewicht wird in englischen Pfund (lb) angegeben; 1 lb = 0,453 kg. Laut S2 liegt es bei
Kinderbögen bei wenigen Pfund und bei trainierten Schützen bei über 60 lb. Für WA-Zielwettbewerbe
gilt laut S2 eine Grenze von 60 lb.

Das Zuggewicht wird in der Schützen-Einstellung in Kilogramm erfasst (`draw_weight_kg`). Die
Prüfung im Code lässt Werte von 0 bis 120 kg zu.

## 4. Einstellungen je Schütze und Distanz

Jede Distanz erhält einen eigenen Datensatz mit diesen Feldern. Alle Felder sind bei der Anlage leer.

| Feld | Bedeutung | Wer füllt aus |
|---|---|---|
| `sight_mark` | Position des Visierpunktes (Einheit des Visiers) | Trainer, je Bogen und Distanz |
| `bow_tilt_deg` | Neigung des Bogens in Grad | Trainer |
| `stance_width_ratio` | Zielbreite des Standes (Fußabstand / Rumpflänge), siehe `docs/STANCE.md` | Trainer |
| `anchor_id` | Referenz auf den Ankerpunkt | Trainer |
| `draw_weight_kg` | Zuggewicht, mit dem auf dieser Distanz geschossen wird | Schütze, bestätigt vom Trainer |
| `notes` | freier Text | Trainer |

Die Einstellungen werden nicht aus Quellen übernommen. Sie entstehen aus der Schießpraxis und
werden je Schütze kalibriert.

## 5. Umgebung (outdoor)

Wind wird später erfasst, nachdem das Modell validiert ist. Die Felder sind vorhanden und leer:

| Feld | Bedeutung |
|---|---|
| `wind_archer_mps` | Wind am Schützen in Metern pro Sekunde |
| `wind_target_mps` | Wind am Ziel in Metern pro Sekunde |

## 6. Schützenprofil

Das Profil enthält die körperlichen Voraussetzungen des Schützen. Die Einteilung in Stufen
ist ein Startwert ohne Kalibrierung:

- körperliche Vorbereitung: Anfänger, Fortgeschritten, Leistungssportler;
- Zuggewicht des Bogens (kg), körperliche Masse (kg).

## 7. Grenzen

- Die Liste ist keine Regelauskunft. Verbindlich sind die Regelwerke des Verbandes.
- Vier Distanzen sind nicht geprüft (`outdoor-40`, `indoor-25`, Gelände, Clout). Sie stehen in
  der Liste, damit sie sichtbar bleiben, und werden nicht für Auswertungen verwendet.
- Die Einstellungen sind keine Empfehlung. Sie werden vom Trainer festgelegt.
