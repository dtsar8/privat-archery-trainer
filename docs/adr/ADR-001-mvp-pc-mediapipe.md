# ADR-001: MVP auf dem PC mit MediaPipe Pose Tasks

English version: [ADR-001-mvp-pc-mediapipe.en.md](ADR-001-mvp-pc-mediapipe.en.md)

- **Status:** Akzeptiert (KTP-2)
- **Datum:** 2026-12-18
- **Entscheidungsträger:** Architektur (Rolle „tehlid“), Umfang/Freigabe (Rolle „direktor“)

## Kontext

Das Projekt braucht eine erste funktionierende Pipeline zur Formanalyse von Schüssen.
Randbedingungen: kein vorhandener Code und keine Benchmarks, unkalibrierte Schwellenwerte,
einseitige 2D-Ansicht und eine starke Datenschutzanforderung (keine Cloud). Ein mobiler
Gerätepfad (RTMPose über ONNX Runtime auf Android) ist ein möglicher späterer Zielpfad,
Variante, FPS und Wärmeverhalten sind aber nicht geprüft.

## Entscheidung

Der MVP wird als **lokale PC-Pipeline** umgesetzt:

- **Posenschätzung:** MediaPipe Pose Tasks (33 Schlüsselpunkte). Handgelenkpunkte dienen als
  Handproxy (keine Fingerpunkte).
- **Eingabe:** vorhandene Aufnahmen (Seitenansicht, Kamera auf Stativ). Schüsse werden
  **manuell markiert bzw. zugeschnitten**; keine automatische Schusssegmentierung.
- **MVP-Metriken:** Ellbogenwinkel des Bogenarms (`Bogenarm-Winkel`) und ein Proxy für den
  Zugellbogen relativ zur Linie Bogenarm/Schulter (`Zug-Ellenbogen-Proxy`). Weitere 2D-Proxies
  (Stand, Ankerkonstanz, Kopf, Lösen/Nachhalten) sind definiert, bleiben aber unkalibrierte
  Startwerte.
- **Ausgabe:** pro Schuss ein annotiertes Overlay (Video/Skelett), eine kurze Fehlerliste
  (Ist- gegen Zielbereich) und eine Schusshistorie.
- **Speicherung und Verarbeitung:** vollständig lokal, keine Cloud, keine Netzabhängigkeit.
  Dateien verbleiben auf dem Gerät des Nutzers.

## Folgen

- **Positiv:** schnell umsetzbar und mit synthetischen Schlüsselpunkten testbar; reproduzierbar;
  wahrt die Privatsphäre; kein gerätespezifisches Laufzeitrisiko für den MVP.
- **Negativ / Grenzen:** 2D-Proxies aus einer Ansicht sind näherungsweise (Tiefenfehler,
  z. B. die genaue Pfeillinie, sind nicht messbar); manuelle Schussmarkierung erfordert Aufwand
  des Nutzers; Schwellenwerte sind Startwerte und müssen mit eigenen Aufnahmen und einem
  Trainer kalibriert werden.
- **Folgeschritt:** Benchmark von RTMPose (ONNX Runtime) auf Android als eigene Entscheidung
  nach der MVP-Validierung (KTP-ANDROID).
