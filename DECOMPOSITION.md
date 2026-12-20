# DECOMPOSITION — Aufteilung der Idee in Teile

Aufteilung der Idee in 8 Teile, deren Teilaufgaben und Umsetzungsansätze (Daten aus Abschnitt 3.1 CONTEXT).

| Nr. | Teil | Teilaufgaben | Umsetzungsansätze |
|---|---|---|---|
| 1 | Vertrag und Anforderungen | 1.1 Anforderungen aus dem README sammeln/festhalten; 1.2 MVP-Scope definieren (PC, MediaPipe Pose Tasks, Schüsse manuell); 1.3 Einschränkungen festhalten (2D-Proxys, ohne Cloud, MIT) | Dokumente (requirements.md, LIMITS.md), ADR; Direktor gibt frei |
| 2 | Kamera und Aufnahme | 2.1 Aufnahme: Seitenansicht, Smartphone auf Stativ; 2.2 Manuelle Markierung/Zuschneiden der Schüsse (keine Auto-Segmentierung); 2.3 Lokale Speicherung, ohne Cloud | OpenCV/ffmpeg, Markierungs-UI, lokale Dateien |
| 3 | Pose-Schätzung | 3.1 MediaPipe Pose Tasks (33 Keypoints, Handgelenk statt Finger); 3.2 Keypoint-Extraktion (Schulter, Ellenbogen, Handgelenk, Kopf); 3.3 MVP-Metriken: Bogenarm-Winkel, Zug-Ellenbogen-Proxy | Python mediapipe, numpy, Stubs in Tests |
| 4 | Metriken und Diagnose | 4.1 Stand und Schulterausrichtung; 4.2 Höhe der Bogen-Schulter, Ellenbogenwinkel (Shrug, gebeugter Arm); 4.3 Zug-Ellenbogen relativ zur Bogenarm-Linie; 4.4 Anker-Konsistenz (Handgelenk/Hand, Streuung über die Schüsse); 4.5 Kopfposition; 4.6 Release/Follow-through | Geometrie über Keypoints, 2D-Proxys |
| 5 | Fehlerdiagnose | 5.1 Regel zur Erzeugung von Problemen (Ist vs. Zielbereich); 5.2 Problemliste pro Schuss | Ziel-Konfiguration (initial, nicht kalibriert) |
| 6 | Visualisierung | 6.1 Annotiertes Overlay (Video/Skelett) pro Schuss | MediaPipe-Overlay, cv2/ffmpeg |
| 7 | Verlauf | 7.1 Verlauf über die Schüsse (Ergebnisspeicherung) | JSON/CSV |
| 8 | Plattform und Betrieb | 8.1 Lokale Verarbeitung ohne Netzwerk; 8.2 Später: RTMPose über ONNX Runtime auf Android (Benchmark); 8.3 Datenschutz/Einwilligung, Stativ außerhalb der Schusslinie | Später |
