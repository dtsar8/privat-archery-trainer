# LIMITS — Bekannte Einschränkungen

English version: [LIMITS.en.md](LIMITS.en.md)

> Status: Idee/MVP-Umfang. Alle Schwellwerte und Zielbereiche sind
> unkalibrierte Startwerte, bis sie mit eigenem Video und Trainer-Feedback
> validiert wurden.

## Messung und Geometrie

- **2D-Proxys, unkalibriert.** Alle Metriken sind 2D-Proxys in der Bildebene,
  abgeleitet aus Pose-Keypoints. Es sind keine kalibrierten Messungen.
  Tiefenabhängige Größen (z. B. die exakte Pfeillinie, echte 3D-Gelenkwinkel,
  Rotation aus der Bildebene) sind nur grobe Näherungen oder aus einer
  Einzelansicht nicht messbar.
- **Nur eine Seitenansicht.** Der MVP geht von einer einzelnen Kamera aus, die
  den Schützen von der Seite filmt. Fehler von vorne/hinten, Rumpfrotation und
  Fußausrichtung lassen sich aus dieser Ansicht nicht zuverlässig beurteilen.
- **Kamera muss stabil stehen (Stativ).** Smartphone/Kamera müssen seitlich auf
  einem Stativ fixiert sein. Kamerabewegung, wechselnder Zoom oder instabiler
  Aufbau verschlechtern die Keypoint-Qualität und machen Vergleiche zwischen
  Schüssen ungültig.
- **Beleuchtung und Hintergrund sind wichtig.** Schlechte Beleuchtung,
  Verdeckung, unruhiger Hintergrund oder weite Kleidung können die
  Pose-Erkennung verschlechtern.

## Kein Trainerersatz, keine medizinische Beratung

- **Kein Ersatz für Trainerurteil.** Das Werkzeug hebt messbare Signale hervor,
  ersetzt aber keinen qualifizierten Bogentrainer. Zielbereiche sind
  Startpunkte und müssen mit eigenem Video und Coach kalibriert werden.
- **Kein medizinischer Rat.** Das Werkzeug liefert keine medizinische,
  physiotherapeutische oder diagnostische Einschätzung. Bei Schmerzen Training
  abbrechen und professionelle Hilfe suchen.

## Datenschutz und Einwilligung

- **Nur lokale Verarbeitung.** Video- und Pose-Daten werden lokal verarbeitet
  und gespeichert. Im MVP gibt es keinen Cloud-Upload und keine
  Netzabhängigkeit.
- **Einwilligung und verantwortungsvolle Nutzung.** Nur Personen aufnehmen, die
  informiert eingewilligt haben. Aufnahmen sicher speichern, geltendes
  Datenschutzrecht beachten und das Werkzeug nicht zur Überwachung oder
  Bewertung ohne Wissen der betroffenen Person einsetzen.
- **Stativ außerhalb der Schusslinie.** Ausrüstung so aufstellen, dass keine
  Gefahr auf dem Schießplatz entsteht.
