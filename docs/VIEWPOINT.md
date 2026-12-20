# VIEWPOINT — Kameraposition und Körperpunkte

English version: [VIEWPOINT.en.md](VIEWPOINT.en.md)

> Status: Schema festgelegt. Keine Daten erfasst. Videodateien werden nicht gespeichert.

## 1. Was erfasst wird

Nicht das Video, sondern die Geometrie der Aufnahme und die Positionen der Körperpunkte:

| Feld | Bedeutung | Werte |
|---|---|---|
| `viewpoint_class` | grobe Kameraposition zum Schützen | `front`, `three_quarter`, `side`, `back` |
| `camera_height` | Kamerahöhe über dem Boden | `low`, `shoulder`, `high` (Schätzung aus dem Bild) |
| `camera_distance` | Abstand zum Schützen | `near`, `medium`, `far` |
| `shooter_side` | Schütze schießt von links oder rechts | `left`, `right` |
| `full_body_in_frame` | ganzer Körper, Füße und Bogen sichtbar | `yes`, `partial`, `no` |
| `shot_phases_visible` | Phasen, die im Clip vollständig sind | Liste aus Stand, Vorbereitung, Auszug, Anker, Öffnung, Lösen, Nachhalten |
| `keypoints_file` | Koordinaten der Punkte je Bild (Parquet, siehe `multidim-storage`) | Dateiname |

## 2. Warum das für die Kalibrierung zählt

Die Kamerarichtung entscheidet, welche Winkel überhaupt messbar sind. Aus der Frontansicht sind
Winkel in der Schussebene verdeckt; aus der Seitenansicht sind Tiefenwinkel nicht sichtbar.
Ein Vergleich von Werten ist nur zwischen Clips mit derselben `viewpoint_class` sinnvoll.

## 3. Rechtliches

- Videos werden nicht heruntergeladen, wenn die Plattform oder der Rechteinhaber das untersagt.
- Gespeichert werden nur Zahlen (Koordinaten, Zeitpunkte, Kameraklassen) mit Quellenangabe.
- Für Bilder mit erkennbaren Personen gilt: nur Koordinaten, keine Gesichtsmerkmale.
- Vor einer Auswertung wird für jede Quelle die Lizenz geprüft (siehe `docs/SOURCES.md`).

## 4. Eigene Aufnahmen

Für die Kalibrierung sind eigene Seitenaufnahmen mit Trainerzeiten nötig. Fremde Clips
ergänzen nur die Blickwinkel-Abdeckung.
