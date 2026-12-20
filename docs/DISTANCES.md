# Schießdistanzen und Einstellungen

English version: [DISTANCES.en.md](DISTANCES.en.md)

Dieses Dokument listet die Schießdistanzen, die in Deutschland und Europa üblich sind, und
beschreibt, welche Einstellungen je Distanz und je Schütze erfasst werden. Im Code steht die
Liste in `src/archery_trainer/distances.py`.

Eine Distanz gilt als **geprüft**, wenn mindestens eine der unten genannten Quellen sie mit
Scheibengröße angibt. Die Einstellungen (Visier, Neigung, Stand, Anker) sind öffentlich nicht
veröffentlicht. Sie werden vom Trainer für jeden Schützen, jeden Bogen und jede Distanz
festgelegt.

> **Aktueller Umfang:** Recurvebogen, Halle, 18 m (Schlüssel `indoor-18` und `indoor-18-60`).
> Der Umfang ist der einfachste Fall: ohne Wind, ohne Wetter, mit wenigen äußeren Einflüssen.
> Verschoben, aber vorgesehen: Compound-Bogen, Freiluft, Feld/3D, Wind am Schützen und am Ziel.

## 1. Quellen

- **S1** — Wikipedia (Englisch), Artikel „Target archery“, Lizenz CC BY-SA 4.0,
  https://en.wikipedia.org/wiki/Target_archery (abgerufen 2026-12-20).
- **S2** — Wikipedia (Deutsch), Artikel „Bogenschießen“, Lizenz CC BY-SA 4.0,
  https://de.wikipedia.org/wiki/Bogenschie%C3%9Fen (abgerufen 2026-12-20).
- **S3** — Wikipedia (Englisch), Artikel „Arrow“, Lizenz CC BY-SA 4.0,
  https://en.wikipedia.org/wiki/Arrow (abgerufen 2026-12-20).
- **S4** — arXiv 1511.02250, „The physics of archery: bow, arrow and shooting“ (nur Zusammenfassung gelesen),
  https://arxiv.org/abs/1511.02250 (abgerufen 2026-12-20).
- **S5** — Wikibooks (Deutsch), Lehrbuch „Bogenschießen“, Lizenz CC BY-SA, https://de.wikibooks.org/wiki/Bogenschie%C3%9Fen (abgerufen 2026-12-20).
  Methode: Länge des Auszugs (Maßpfeil) zuerst messen, dann Pfeile danach wählen; Zuggewicht wird auf 28 Zoll bezogen. Keine Zahlentabelle für Pfeilmasse oder Spine.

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

**Ausrüstung je Schütze und Distanz** (zusätzlich in `SETUP_FIELDS`):
- `bow_mass_kg`: Masse des Bogens mit Visier, Stabilisatoren und Zubehör. Öffentliche Quellen
  nennen dafür keinen Wert (S1, S2, S3). Der Trainer erfasst ihn.
- `arrow_length_cm`: typische Länge laut S3 75–96 cm, historisch 45–152 cm. Die Länge richtet sich
  nach dem Schützen und der Auszuglänge. Eine Formel aus den Quellen gibt es nicht; der Trainer legt
  sie fest.
- `arrow_mass_gr` und `arrow_spine`: Pfeilmasse und Spine stammen vom Hersteller oder vom
  Trainer. Die Pfeilwahl beginnt laut S5 mit der gemessenen Auszugslänge. Laut S3 brauchen stärkere Bögen steifere Pfeile. Eine Zahlentabelle dazu ist in den
  genutzten Quellen nicht enthalten.
- Prüfbereiche in `validate_setup`: Pfeillänge 45 bis 152 cm (historische Spanne aus S3),
  Bogenmasse 0,2 bis 15 kg (nur Plausibilitätsprüfung, keine Quelle).

## 5. Umgebung (outdoor)

Wind wird später erfasst, nachdem das Modell validiert ist. Die Felder sind vorhanden und leer:

| Feld | Bedeutung |
|---|---|
| `wind_archer_mps` | Wind am Schützen in Metern pro Sekunde |
| `wind_target_mps` | Wind am Ziel in Metern pro Sekunde |

## 6. Schützenprofil

Das Profil erfasst Alter, Geschlecht, Körpergröße, Körpermasse, Auszuglänge, Zuggewicht und
körperliche Vorbereitung. Ein Profil gehört zu genau einem Schützen. Die Werte werden gemessen
oder vom Trainer erfasst; sie werden nicht aus anderen Größen berechnet.

**Altersklassen** (laut S1; Grenzen gelten für das Alter zum Wettkampfjahr):

| Klasse | Alter | Regel im Modell |
|---|---|---|
| `under_15` | unter 15 | Jugendregeln; Distanzen und Scheiben aus dem Regelwerk |
| `under_18` | 15 bis 17 | Jugendregeln; Distanzen und Scheiben aus dem Regelwerk |
| `under_21` | 18 bis 20 | Jugendregeln; Distanzen und Scheiben aus dem Regelwerk |
| `senior` | 21 bis 49 | Liste aus `distances.py`, Status „geprüft“ wie angegeben |
| `fifty_plus` | 50 und älter | Liste aus `distances.py`, Status „geprüft“ wie angegeben |

Laut S2 gelten für Schüler- und Jugendklassen teilweise abweichende Regeln bei Distanzen und
Scheibengrößen. S1 nennt die Klassen. Die konkreten Jugenddistanzen stehen im Regelwerk des
Verbandes (World Archery, Buch 3), das für diese Liste nicht geöffnet wurde.

**Regelstatus je Distanz** (`distance_rule_status`):
- `age_unknown`: Alter nicht erfasst; keiner Distanz kann eine Regel zugeordnet werden.
- `junior_rulebook`: unter 18; Distanzen und Scheiben nur aus dem Regelwerk. Erwachsenenwerte
  werden nicht verwendet.
- `adult_list`: 18 und älter; die Liste aus Abschnitt 2 gilt, mit Angabe, ob die Distanz geprüft ist.

**Ergonomische Prüfhinweise** (`ergonomic_flags`):
- `chest_clearance_review`: bei weiblichen Schützen kann die Brust den Freiraum für die Sehne
  und die Ankerposition einschränken. Brustbezogene Messwerte werden nur nach Prüfung durch
  den Trainer verglichen. Laut Lehrvideo (Quelle 1.1 in `docs/SOURCES.md`) ist ein Brustschutz
  die übliche Lösung.
- `minor_no_adult_targets`: unter 18 oder Alter unbekannt; Erwachsenen-Richtwerte werden nicht
  angewendet.
- `draw_weight_coach_confirmation`: Zuggewicht für einen Minderjährigen oder bei unbekanntem
  Alter erfasst; Bestätigung durch den Trainer erforderlich.

**Körperdaten** (Wertebereiche laut `validate_profile`):
- Körpergröße 80 bis 230 cm, Körpermasse 20 bis 200 kg, Auszuglänge 30 bis 100 cm,
  Zuggewicht 0 bis 120 kg.
- Die Auszuglänge wird gemessen und nicht aus der Körpergröße berechnet.
- Das Zuggewicht wird mit dem Schützen festgelegt. Für Jugendliche gibt es keine Voreinstellung.

**Körperliche Vorbereitung** (`fitness_level`): Anfänger, Fortgeschritten, Leistungssport.
Die Einteilung ist ein Startwert ohne Kalibrierung.

**Zielwerte** werden je Altersklasse und Distanz getrennt geführt. Ein Richtwert für Erwachsene
wird nicht auf Jugendliche oder Schützen unbekannten Alters übertragen.

## 7. Grenzen

- Die Liste ist keine Regelauskunft. Verbindlich sind die Regelwerke des Verbandes.
- Vier Distanzen sind nicht geprüft (`outdoor-40`, `indoor-25`, Gelände, Clout). Sie stehen in
  der Liste, damit sie sichtbar bleiben, und werden nicht für Auswertungen verwendet.
- Die Einstellungen sind keine Empfehlung. Sie werden vom Trainer festgelegt.
