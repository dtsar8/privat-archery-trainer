# STANCE — Stand (stance) im MVP

English version: [STANCE.en.md](STANCE.en.md)

> Status: MVP, unkalibrierte Startbereiche. Alle Schwellenwerte unten sind
> Startwerte vor der Kalibrierung mit eigenen Aufnahmen und einem Trainer.

## Quellen

- ***Recurve Form Series*, Episode 4 (öffentliches Coaching-Video) „Set Position: Stance and
  Posture“** (Kapitel zum Stand):
  - offener Stand (open stance): Füße etwa 10–15° zur Ziellinie geöffnet;
  - Füße etwas breiter als die Schultern;
  - Becken über den Füßen („hips over feet“): das Becken nicht zum Ziel drehen;
  - Gewicht: etwa 60 % auf den Fußballen / 40 % auf den Fersen — wird durch die
    Haltung erreicht (Brust nach unten, Becken leicht eingerollt), nicht durch Neigen des Körpers;
  - Druckmittelpunkt zwischen den Füßen links–rechts gleichmäßig verteilt (50/50).
- **Wikipedia, „Modern form“**: neutraler Stand, Füße etwa schulterbreit.

## Was gemessen wird

Nur 2D-Proxies auf Basis der Schlüsselpunkte der Pose (MediaPipe, Vollbild). Die Punkte
für Knöchel, Fersen und Fußspitzen sind in `REQUIRED_KEYPOINTS` aufgenommen
(`left_ankle`/`right_ankle`, `left_heel`/`right_heel`,
`left_foot_index`/`right_foot_index`); derzeit verwenden die Metriken die Knöchel.

Rumpflänge (torso length) = Abstand zwischen den Schultermitten und den Hüftmitten.

- **`stance_width_ratio`** = Abstand zwischen den Knöcheln / Rumpflänge.
  Dimensionsloser 2D-Proxy der Standbreite („Füße etwas breiter als die Schultern“ /
  „etwa schulterbreit“ — aber in der Seitenprojektion und mit Normierung über die
  Rumpflänge, nicht direkt über die Schulterbreite).
- **`com_offset_ratio`** = `(hip_mid_x − ankle_mid_x) / torso_length`, wobei `hip_mid`
  die Mitte der Hüften und `ankle_mid` die Mitte der Knöchel ist. Proxy für die
  Position des Beckens über den Füßen in Bildkoordinaten (+x — rechts im Bild). Die
  Richtung zum Ziel ist im Bild nicht festgelegt (abhängig von der Kameraseite bzw.
  Spiegelung), daher ist das Vorzeichen ein Vorzeichen in Bildachsen und keine
  verlässliche Aussage „zum Ziel / vom Ziel weg“.
- **`support_position_ratio`** = `(hip_mid_x − min(ankleL_x, ankleR_x)) /
  (max(ankleL_x, ankleR_x) − min(ankleL_x, ankleR_x))` — Lage der Beckenmitte innerhalb
  der Spanne zwischen den Knöcheln in x (0,5 — genau mittig, 0/1 — über einem der
  Knöchel). Unkalibrierter Zielbereich 0,25…0,75 (`issues.DEFAULT_TARGETS`); Messung
  an einem Referenzfoto der Olympischen Spiele (London 2012) ≈ 0,59
  (hip_mid_x 0,333, Knöchel 0,246…0,394: (0,333−0,246)/0,148 ≈ 0,588).

Auf dem Overlay (`overlay.draw_overlay`) werden jetzt die Beine vollständig gezeichnet
(Hüfte→Knie→Knöchel, Knie — `left_knee`/`right_knee` aus MediaPipe 25/26) und die
Füße (Ferse→Fußspitze, Knöchel→Fußspitze), die Stützlinie zwischen den Knöcheln
(purpur/magenta), die Lotlinie von hip_mid nach unten bis zur Höhe der Knöchel (orange)
und ein roter Punkt für den Schwerpunkt (hip_mid). Punkte mit `visibility < 0.5`
werden nicht gezeichnet und nicht verbunden; fehlen Punkte, entfallen Stützlinie und
Schwerpunkt.

## Zielbereiche und ihre Herkunft

Bereiche in `issues.DEFAULT_TARGETS` (unkalibrierte Startwerte):

| Metrik | Bereich | Herkunft |
| --- | --- | --- |
| `stance_width_ratio` | 0,55 … 0,95 | Messungen an Vollbildern (`pose_landmarker_full`): ≈0,74–0,75 |
| `com_offset_ratio` | −0,20 … +0,20 | Messungen: hip_mid_x − ankle_mid_x ≈ −0,07..+0,06 Rumpflängen |

Tatsächliche Messungen (Aufnahmen „kibo“ und „english“, Vollbilder):

- kibo: `stance_width_ratio ≈ 0,74`, `com_offset_ratio ≈ +0,06`;
- english: `stance_width_ratio ≈ 0,75`, `com_offset_ratio ≈ −0,07`.

Die Bereiche sind bewusst weiter als die Messungen und nicht kalibriert: Sie sind
Richtwerte, keine Norm.

## Einschränkungen (was im MVP fehlt)

- **Der Öffnungswinkel von 10–15° um die vertikale Achse wird nicht gemessen.**
  Die Drehung von Füßen/Becken zur Ziellinie ist eine Drehung um die Vertikale; in der
  2D-Seitenprojektion ist sie nicht sichtbar (Verkürzung, Füße/Becken sehen anders aus
  als in 3D). Aufgeschoben bis 3D oder zweite Kamera.
- **Die Gewichtsverteilung 60/40 (Fußballen/Fersen) wird über die Haltung nicht gemessen.**
  Dafür werden Punkte für Fersen und Fußspitzen benötigt (`left_heel`/`right_heel`,
  `left_foot_index`/`right_foot_index` — werden bereits erfasst), zusätzlich die bekannte
  Zielrichtung im Bild und die Fähigkeit, den Druckmittelpunkt vom Projektionspunkt des
  Beckens zu trennen. Bis dahin dient nur der Proxy `com_offset_ratio`
  (Becken über den Füßen in x im Bild).
- **Der Druckmittelpunkt 50/50 zwischen den Füßen links–rechts** wird in der
  Seitenprojektion ebenfalls nicht gemessen (links/rechts der Füße ist Bildtiefe).
- **Alle Schwellenwerte sind unkalibriert.** Eine Seitenkamera, 2D-Proxies, Abhängigkeit
  vom Blickwinkel, der Kameraposition und der Qualität der Schlüsselpunkte (niedrige
  `visibility` der Knöchel → Metriken werden in `compute_metrics` übersprungen).
