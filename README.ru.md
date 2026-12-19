# LPM-10A AAP

[![Проверка на эмуляторе](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml/badge.svg?branch=main)](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml) · [Предварительный выпуск TX 012 + RX 003](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx012-rx003) · [Скачать все восемь PDF](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/LPM-10A-AAP-TX012-RX003-print.zip)

**Поиск кабеля, диагностика гигабитной линии и запись запуска PoE для FNIRSI LPM-10A.** Независимый проект [A.A. Penkovskiy](https://t.me/tlk888).

[English](README.md) · [Руководство](docs/pdf/ru/01_LPM-10A_AAP_012_003_RU.pdf) · [Сборка](docs/DEVELOPMENT.ru.md) · [Участие](CONTRIBUTING.ru.md) · [Apache-2.0](LICENSE)

| Пропадающий контакт | Просадка PoE | Ошибки гигабитной линии |
|:---:|:---:|:---:|
| ![Контакт 3 восстановился](docs/screens/wiggle.png) | ![Провал напряжения](docs/screens/live_scope.png) | ![График ошибок IDLE](docs/screens/quality301.png) |
| Жила снова на месте, но счётчик сохранил ошибку. | Два курсора и журнал показывают глубину и длительность. | Всплески IDLE и обрывы видны отдельно. |

На экранах примеры из эмулятора. В [инженерном разборе](docs/ENGINEERING.ru.md) показаны алгоритмы и ограничения измерений.

## С чего начать

- **Монтажнику** пригодятся [двусторонний вкладыш](docs/pdf/ru/02_Case_90x160mm.pdf), [наклейка TX](docs/pdf/ru/03_TX_47x118mm.pdf) и [наклейка RX](docs/pdf/ru/04_RX_120x20mm.pdf). Доступны [все восемь PDF](docs/PRINT.md).
- **Разработчику** для первого теста хватит Python 3.11 и виртуального окружения. Заводские файлы и прибор для этой команды не требуются.

```sh
python -m pip install -r requirements.txt
python -B dev.py core
```

Тест собирает расширения Cortex-M4, проверяет 1 600 сдвигов сигнала и шесть уровней громкости Direct. USB-файл при этом не создаётся. [Полная локальная сборка](docs/DEVELOPMENT.ru.md) использует отдельные архивы прошивок с проверкой хешей.

## Контрольная пара

| Устройство | Основа | Возможности |
|---|---|---|
| TX 012 | 2.0.9 | 12 плиток, указатели портов, звук кнопок, циклическая проверка жил, разброс длин, пять ритмов Flash, шесть страниц мониторинга, PoE Scope и сохранение настроек |
| RX 003 | 3.0.1 с материалами R3 | Smart Scan без ID, Locate и Isolate, WideScan, живой звук Direct, десять уровней сигнала и восемь пунктов меню |

[История и контрольные суммы](CHANGELOG.md) · [Протокол испытаний](docs/validation.json) · [Требования к сборке](docs/DEVELOPMENT.ru.md)

## Как помочь и как заказать доработку

Полезнее всего отчёты с ревизией прибора, типом кабеля, моделью коммутатора и последовательностью действий. Выберите [задачу для исследования](docs/ROADMAP.md) или [опишите наблюдение](.github/ISSUE_TEMPLATE/report.md). Если проект помог на объекте, звезда и короткий отчёт помогут другим монтажникам его найти.

По вопросам **индивидуальной разработки прошивок** пишите [A.A. Penkovskiy · @tlk888](https://t.me/tlk888). Укажите модель, ревизию, желаемое поведение и способ проверки результата. Перед отправкой закрытых материалов согласуйте передачу.

[Права и благодарности](docs/PROVENANCE.md) · [Безопасность](SECURITY.md) · [Документация](docs/INDEX.md)
