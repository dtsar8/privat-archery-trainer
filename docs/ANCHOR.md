# ANCHOR — Ankerbeginn aus der Zugarm-Winkelmessung

English version: [ANCHOR.en.md](ANCHOR.en.md)

> Status: umgesetzt als reine Funktion (`src/archery_trainer/anchor.py`), mit Tests.
> Die Schwellenwerte stammen aus einer veröffentlichten Arbeit und sind **nicht** für die
> Seitenansicht dieses Projekts kalibriert.

## 1. Quelle und Methode

Quelle 7.1 in [`SOURCES.md`](SOURCES.md) (Applied Sciences, 2024, CC BY). Vollständig gelesen:

- Daten: 58 Clips aus öffentlichen Übertragungen (Olympische Spiele Paris 2024, eine Nationalmannschaft),
  1080p, **Ansicht von vorn**, rechter Arm im Bild, Dartfish-Handmessung als Referenz (Bild 25 fps
  bzw. 30 fps je Clip).
- Pose: MediaPipe (33 Punkte), Winkel an Schulter, Ellenbogen und Handgelenk des **rechten** Arms.
- Ankerbeginn: mittlere Winkeländerung über die letzten 10 Bilder unter **1°** und Winkel unter **25°**.
- Schussdauer: (Bild Lösen − Bild Ankerbeginn) / 30 fps.
- Ergebnis: MAE 0,34 s, R² 0,95 (58 Clips). Nur Pfeilhaltung in der Gesichtsregion (Saite): MAE 1,4 s.
- Laufzeit: über 30 Bilder/s auf einem Desktop-Prozessor (kein Jetson).

## 2. Was umgesetzt ist

| Funktion | Zweck |
|---|---|
| `elbow_angle_deg(shoulder, elbow, wrist)` | Ellenbogenwinkel in Grad (180 = gestreckt) |
| `anchoring_start_index(angles, max_angle_deg=25, max_change_deg=1, window=10)` | erster Bildindex mit Ankerbedingung |
| `shooting_time_seconds(angles, release_index, fps=30)` | Dauer Anker bis Lösen |

Auslegung der Quelle: Die Winkeländerung ist der absolute Unterschied zwischen aufeinanderfolgenden
Bildern; die Bedingung gilt für das Bild `t`, wenn der Mittelwert der letzten 10 Änderungen unter 1°
liegt **und** der Winkel bei `t` unter 25° liegt. Fehlende Winkel unterbrechen das Fenster.

## 3. Vergleich mit unseren Metriken

| Aspekt | Quelle (frontal, Übertragung) | Projekt (seitlich, Stativ) |
|---|---|---|
| Ansicht | von vorn | von der Seite (Ausgangsanforderung) |
| Arm | rechter Arm (Zugarm) | Zugarm und Bogenarm; Zugarm über `draw_elbow_proxy`, Bogenarm über `bow_arm_angle` |
| Schwellen | 25° und 1° | nicht kalibriert |
| Referenz | Handmessung (Dartfish) | keine Referenz vorhanden |
| Frequenz | 25/30 fps | 30 bis 240 fps (Zeitlupe um den Schuss) |

Folgerung: Der Winkel an Schulter-Ellenbogen-Handgelenk ist ein sinnvoller Zugarm-Winkel, auch in
der Seitenansicht. Die Schwellen dürfen nicht übernommen werden, bevor Referenzmessungen aus unseren
Aufnahmen vorliegen.

## 4. Grenzen

- Die Gesichtsregion (Saite) ist aus der Seitenansicht schwerer zu erkennen; nur der Winkel ist
  umgesetzt.
- Die Methode misst die Dauer. Eine Bewertung der Technik folgt daraus nicht.
- Für das Training mit kurzen Clips und 240 fps ist die Abtastung zu klären (30 Bilder wären
  zu grob für Zeiten unter 0,1 s).
