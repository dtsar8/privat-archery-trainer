# Контекст проекта: archery-form-trainer (the project repository)

> Спецификация для генерации документов (TEAM.md, IDEA.md, DECOMPOSITION.md, PLAN.md, README.md).
> Все свободные исполнители (helpers) должны прочитать этот файл и следовать ему.

---

## 1. Идея (источник: README репозитория)

**Статус:** Idee/Konzept (2026-12-14). Кода нет, бенчмарков нет, все пороги не калиброваны.

**Цель:** Программа, которая снимает стрелок через смартфильм (вид со стороны, телефон на стативе),
оценивает позу тела (MediaPipe Pose / RTMPose) и выводит типичные ошибки формы из измеримых
величин: стойка и ориентация плеч, высота локтя брони (Bogenarm), локоть брони относительно
линии брони (Zug-Ellenbogen), консистентность анкера (повторяемость по стрелкам),
положение головы и поведение при release-/follow-through.
Для каждой стрелки программа даёт аннотированный overlay (видео/скелет) и короткий список
ошибок (Ist vs. Zielbereich); есть Verlauf (история) по стрелкам.
Обработка локальная, без облака.

**Функциональность:**
- захват: стрелка снимается с фронта/стороны камеры (сторона); телефон стоит на стативе;
- оценка позы тела (MediaPipe Pose / RTMPose);
- диагностика: вывод типичных ошибок формы по измеримым величинам;
- per-shot вывод: для каждой стрелки — аннотированный overlay (видео/скелет) + короткий список issue (Ist vs. Zielbereich);
- Verlauf: история результатов по стрелкам.

**Плановый стек:**
- MVP auf PC: MediaPipe Pose Tasks (33 keypoints, Handgelenk statt Finger) auf vorhandenen Aufnahmen,
  стрелки manuell markiert/getrimmt (keine automatische Schuss-Segmentierung).
- MVP-Metriken: Bogenarm-Winkel (угол локтя брони) und Zug-Ellenbogen-Proxy (Proxy lokalto der Bogenarm-Linie).
- RTMPose via ONNX Runtime auf Android ist ein spaeteres Benchmark-Ziel (Variante/FPS/Thermik unverifiziert).

**Ограничения / Limits:**
- 2D-Pose aus einer Ansicht: Tiefenfehler (z. B. exakte Pfeil-Linie) nur Näherung.
- Kamera muss fest stehen (Stativ, Seitenansicht); Beleuchtung und Hintergrund beeinflussen die Erkennung.
- Kein Ersatz für Trainerurteil; Zielbereiche sind Startwerte und müssen mit eigenem Video/Coach kalibriert werden.
- Kein medizinischer Rat; bei Schmerz Training abbrechen.

**Zu untersuchende 2D-Proxies (unkalibriert):**

| Bereich | Metrik | Typischer Fehler |
|---|---|---|
| Stand | Sichtbarer Fuß / Schulterlinie in der Bildebene (Näherung) | Eingeengte/verdrehte Haltung nur grob abschätzbar (Fuß-Orientierung aus COCO-Pose nicht zuverlässig) |
| Bogenarm | Schulterhöhe, Ellenbogen-Winkel | Hochgezogene Schulter (shrug), gebeugter Bogenarm |
| Zugarm | Ellenbogen-Höhe relativ zur Schulter-Anker-Linie in der Bildebene (Näherung) | Abfallender oder überhöhter Zug-Ellenbogen |
| Anker | Handgelenk-Position nahe Kinn/Wange als Proxy; Streuung über Schüsse | Inkonsistenter Anker unter Wange/Kinn |
| Kopf | Neigung/Stabilität des Kopfes im Bild | Kopf zur Sehne geneigt (Blickrichtung ist aus Pose nicht messbar) |
| Release / Follow-through | Grobe Zug-Ellenbogen-Bewegung nach dem Lösen (kein Finger-Release messbar) | Ellenbogen fällt nach unten/vorn statt nach hinten |

**Lizenz:** MIT.

---

## 2. Команда (роли группы)

| Роль | Ответственность |
|---|---|
| HR | процесс, SDLC, митигейы, координация |
| Tehlid | дизайн, архитектура, способы реализации, ADR |
| Timlid | тайминг, оценка объёмов, расписание |
| direktor | scope, риски, финальное утверждение |
| kontrolq | контрольные токи (KTP), пороги покрытия, тесты, приёмка |
| soderlimo zapolneniq | проверка контента (README, требования, план относительно идеи) |

---

## 3. Деление идеи на части, подзадачи и способы реализации

### 3.1 Части

| № | Часть | Подзадачи | Способы реализации |
|---|---|---|---|
| 1 | Контракт и требования | 1.1 Сбор/фиксация требований из README; 1.2 Определение MVP scope (ПК, MediaPipe Pose Tasks, стрелки вручную); 1.3 Фиксация ограничений (2D-прокси, без облака, MIT) | Документы (requirements.md, LIMITS.md), ADR; direktor утверждает |
| 2 | Камера и захват | 2.1 Capture: сторона, смартфон на стативе; 2.2 Ручная маркировка/обрезка стрелок (без авто-сегментации); 2.3 Хранение локально, без облака | OpenCV/ffmpeg, UI меток, локальные файлы |
| 3 | Pose estimation | 3.1 MediaPipe Pose Tasks (33 keypoints, Handgelenк вместо пальцев); 3.2 Извлечение keypoints (плечо, локоть, запястье, голова); 3.3 MVP-метрики: Bogenarm-Winkel, Zug-Ellenbogen-Proxy | Python mediapipe, numpy, стабы в тестах |
| 4 | Метрики и диагностика | 4.1 Стойка и ориентация плеч; 4.2 Высота плеча брони, угол локтя (shrug, gebeugter arm); 4.3 Локоть брони относительно линии брони; 4.4 Консистентность анкера (запястье/колено, разброс по стрелкам); 4.5 Позиция головы; 4.6 Release/follow-through | Геометрия по keypoints, 2D-прокси |
| 5 | Диагностика ошибок | 5.1 Правило генерации issue (Ist vs Zielbereich); 5.2 Per-shot issue list | Конфиг целей (начальные, не калиброваны) |
| 6 | Визуализация | 6.1 Аннотированный overlay (видео/скелет) на стрелке | MediaPipe overlay, cv2/ffmpeg |
| 7 | Verlauf | 7.1 История по стрелкам (хранение результатов) | JSON/CSV |
| 8 | Платформа и эксплуатация | 8.1 Локальная обработка без сети; 8.2 Позже: RTMPose через ONNX Runtime на Android (benchmark); 8.3 Приватность/согласие, статив вне линии стрелок | Позже |

### 3.2 SDLC и контрольные токи (KTP)

Фазы SDLC: 1 Инициация, 2 Анализ, 3 Проектирование, 4 Реализация, 5 Тестирование, 6 Развертывание, 7 Поддержка.

Контрольные токи:
- KTP-0 (Инициация): требования зафиксированы, scope согласован (direktor, soderlimo).
- KTP-1 (Анализ): риски, некалиброванные пороги, 2D-прокси задокументированы (kontrolq).
- KTP-2 (Проектирование): ADR утверждён (стек, MVP на ПК, MediaPipe Pose Tasks, ручные стрелки, без облака).
- KTP-P1 … KTP-P8 (Реализация): реализация части + unit-тесты, покрытие ≥ пороги.
- KTP-TEST (Тестирование): unit/integration/e2e зелёные; kontrolq sign-off.
- KTP-DEPLOY (Развертывание): MVP на ПК.
- KTP-ANDROID (Поддержка): позже RTMPose benchmark на Android.

### 3.3 Тесты для покрытия

Уровни:
- Unit (pytest, синтетические keypoints): геометрия метрик (4.x), issue list (5.x), overlay (6.x).
- Integration (stub MediaPipe): pipeline захват → pose → метрики.
- E2E (синтетический видео/кадры): полный цикл на стрелке → аннотированный вывод + issue list.

Целевые пороги покрытия: core logic (метрики, issue rules) ≥ 80%; glue/pipeline ≥ 60%.

---

## 4. Требования к файлам

- `TEAM.md` — команда (роли и ответственности).
- `IDEA.md` — анализ идеи (из README, ограничения, 2D-прокси, planned stack).
- `DECOMPOSITION.md` — части, подзадачи, способы реализации.
- `PLAN.md` — SDLC-план с контрольными токами (KTP) и тестами для покрытия.
- `README.md` — обзор проекта и как начать.
- Этот файл (`CONTEXT.md`) — исходная спецификация, не является итоговым документом проекта.
