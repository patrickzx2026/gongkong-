# LPM-10A AAP

[English](README.md) · [Руководство](docs/pdf/ru/01_LPM-10A_AAP_012_003_RU.pdf) · [Сборка](docs/DEVELOPMENT.ru.md) · [Участие](CONTRIBUTING.ru.md) · [![Проверка на эмуляторе](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml/badge.svg?branch=main)](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml)

**Прошивка для FNIRSI LPM-10A от [A.A. Penkovskiy](https://t.me/tlk888).** Находите кабель в пучке с помощью Smart Scan, слушайте линию в режиме Direct и записывайте запуск PoE.

## Скачать прошивку

| Устройство | Готовый ZIP | Файл для копирования по USB |
|---|---|---|
| TX · Передатчик | [**Скачать TX 012**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-TX-012.zip) | `LPM-10A_TX_V2.0.9_260907.bin` |
| RX · Щуп | [**Скачать RX 003**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-RX-003.zip) | `UPDATE.bin` |

[**Скачать все восемь PDF**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-Manuals.zip) · [SHA256SUMS](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/SHA256SUMS) · [Выпуск TX 012 + RX 003](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx012-rx003)

Распакуйте ZIP для своего устройства на компьютере. Следуйте инструкции **INSTALL.txt** и скопируйте только указанный для этого устройства BIN с исходным именем. Если на щупе уже стоит RX 003, обновите только передатчик.

## В работе

| Cable Test · Wiggle | PoE Scope | Link Quality |
|:---:|:---:|:---:|
| ![История контактов](docs/screens/wiggle.png) | ![График напряжения](docs/screens/live_scope.png) | ![График IDLE за пять минут](docs/screens/quality301.png) |
| Следите за каждой жилой при изгибе кабеля. | Измеряйте напряжение и длительность двумя курсорами. | Смотрите счётчики IDLE и события линии за пять минут. |

[Разбор примеров из эмулятора](docs/ENGINEERING.ru.md) · [Вкладыш](docs/pdf/ru/02_Case_90x160mm.pdf) · [Наклейка TX](docs/pdf/ru/03_TX_47x118mm.pdf) · [Наклейка RX](docs/pdf/ru/04_RX_120x20mm.pdf)

## Возможности

| Устройство | Основа | Функции |
|---|---|---|
| TX 012 | 2.0.9 | 12 плиток, указатели портов, звук кнопок, циклическая проверка жил, разброс длин пар, пять ритмов Flash, шесть страниц мониторинга, PoE Scope и сохранение настроек |
| RX 003 | 3.0.1 с доработками R3 | Smart Scan с единым кодом, Locate и Isolate, WideScan, живой звук Direct, десять уровней сигнала и восемь пунктов меню |

## Запуск эмулятора

Используйте Python 3.11 в виртуальном окружении. После установки зависимостей тесты работают автономно.

```sh
python -m pip install -r requirements.txt
python -B dev.py core
```

Тест собирает расширения Cortex-M4, проверяет 1 600 сдвигов сигнала и шесть уровней громкости Direct. [Протокол испытаний](docs/validation.json) · [Полная сборка](docs/DEVELOPMENT.ru.md) · [Документация](docs/INDEX.md)

## Участие в проекте и заказ доработок

[Выберите задачу для исследования](docs/ROADMAP.md) или [расскажите об опыте работы с прибором](.github/ISSUE_TEMPLATE/report.md). Укажите ревизию, тип кабеля, модель коммутатора и последовательность действий. Если AAP пригодился на объекте, звезда на GitHub поможет другим монтажникам найти проект.

По вопросам **индивидуальной разработки прошивок** пишите [A.A. Penkovskiy · @tlk888](https://t.me/tlk888). Укажите модель, ревизию, желаемое поведение и способ проверки результата.
