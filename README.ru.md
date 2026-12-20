# LPM-10A AAP

[English](README.md) · [Полное руководство · 20 стр.](docs/pdf/ru/01_LPM-10A_AAP_015_003_RU.pdf) · [Сборка](docs/DEVELOPMENT.ru.md) · [Участие](CONTRIBUTING.ru.md) · [![Проверка на эмуляторе](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml/badge.svg?branch=main)](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml)

**FNIRSI LPM-10A · прошивка AAP от [A.A. Penkovskiy](https://t.me/tlk888).** Поиск кабеля, контроль контактов при изгибе, запись запуска PoE и мониторинг гигабитной линии.

## Скачать прошивку

| Устройство | Готовый ZIP | Файл для копирования по USB |
|---|---|---|
| TX · Передатчик | [**Скачать TX 015**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx015-rx003/AAP-LPM-10A-TX-015.zip) | `LPM-10A_TX_V2.0.9_260907.bin` |
| RX · Щуп | [**Скачать RX 003**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx015-rx003/AAP-LPM-10A-RX-003.zip) | `UPDATE.bin` |

[**Скачать все восемь PDF**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx015-rx003/AAP-LPM-10A-Manuals.zip) · [SHA256SUMS](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx015-rx003/SHA256SUMS) · [Выпуск TX 015 + RX 003](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx015-rx003)

Распакуйте ZIP, откройте **INSTALL.txt** и скопируйте BIN под исходным именем. Если на щупе уже стоит RX 003, обновите только TX.

## Сравнение экранов

Кадры эмулятора, 240 × 320. В каждой паре слева заводская TX 2.0.9, справа AAP TX 015.

| FNIRSI 2.0.9 | AAP TX 015 | FNIRSI 2.0.9 | AAP TX 015 |
|:---:|:---:|:---:|:---:|
| **Распиновка**<br>![FNIRSI 2.0.9 · Распиновка](docs/screens/fnirsi_wire.png) | **Распиновка**<br>![AAP TX 015 · Распиновка](docs/screens/en_rx.png) | **Главное меню**<br>![FNIRSI 2.0.9 · Главное меню](docs/screens/fnirsi_menu.png) | **Главное меню**<br>![AAP TX 015 · Главное меню](docs/screens/tile01.png) |
| **Поиск кабеля**<br>![FNIRSI 2.0.9 · Поиск кабеля](docs/screens/fnirsi_scan.png) | **Smart Scan**<br>![AAP TX 015 · Smart Scan](docs/screens/smart_auto.png) | **Поиск порта**<br>![FNIRSI 2.0.9 · Поиск порта](docs/screens/fnirsi_flash.png) | **Flash · Custom**<br>![AAP TX 015 · Flash · Custom](docs/screens/pulse.png) |
| **Длина пар**<br>![FNIRSI 2.0.9 · Длина пар](docs/screens/fnirsi_length.png) | **Длина пар**<br>![AAP TX 015 · Длина пар](docs/screens/aap_length.png) | **Скорость**<br>![FNIRSI 2.0.9 · Скорость](docs/screens/fnirsi_speed.png) | **Скорость**<br>![AAP TX 015 · Скорость](docs/screens/en_stock_speed.png) |
| **PoE**<br>![FNIRSI 2.0.9 · PoE](docs/screens/fnirsi_poe.png) | **PoE**<br>![AAP TX 015 · PoE](docs/screens/en_stock_poe.png) | **Настройки**<br>![FNIRSI 2.0.9 · Настройки](docs/screens/fnirsi_settings.png) | **Система**<br>![AAP TX 015 · Система](docs/screens/open11.png) |

**Length** · Одинаковые входные данные. На паре 1–2 заводской экран показывает 13 м, AAP — 12,5 м.

### Дополнительные экраны AAP

**TX 015** · Две независимые утилиты по четыре страницы. **Link Monitor** фиксирует обрывы и смену скорости. **Link Quality** показывает ошибки IDLE на гигабите.

| Scan · торцевой | Cable Test · верхний боковой | PoE · нижний боковой |
|:---:|:---:|:---:|
| ![Scan](docs/screens/tile00.png) | ![Cable Test](docs/screens/tile01.png) | ![PoE](docs/screens/tile06.png) |

**Repeat RX и Wiggle RX** · Белый и цвет пары чередуются на жилах 1, 3, 5 и 7, как в Cable Test.

| Repeat RX · T568A | Wiggle RX · T568B |
|:---:|:---:|
| ![Repeat RX · T568A](docs/screens/repeatA.png) | ![Wiggle RX · T568B](docs/screens/wiggle.png) |

| Cable Diag | Link Monitor | Link Quality |
|:---:|:---:|:---:|
| ![AAP · Cable Diag](docs/screens/tdr.png) | ![AAP · Link Monitor](docs/screens/link9_1.png) | ![AAP · Link Quality](docs/screens/quality301.png) |
| Пара 4–5 короче медианы на 11,50 м. | 1000 → 100 Мбит/с, обрыв, восстановление за 1 с. | 3 ошибки IDLE за последнюю минуту. |

| PoE Scope | PoE Scope · Dips | System Info · Battery |
|:---:|:---:|:---:|
| ![AAP · PoE Scope](docs/screens/live_scope.png) | ![AAP · PoE Scope · Dips](docs/screens/live_dips.png) | ![AAP · System Info · Battery](docs/screens/battery9.png) |
| Курсоры A/B. Интервал 280 мс. | 48,34 → 41,89 В. Восстановление за 15 мс. | 64 замера. Размах 240 мВ. |

[Разбор измерений](docs/ENGINEERING.ru.md) · [Вкладыш](docs/pdf/ru/02_Case_90x160mm.pdf) · [Наклейка TX](docs/pdf/ru/03_TX_47x118mm.pdf) · [Наклейка RX](docs/pdf/ru/04_RX_120x20mm.pdf)

## Заводская прошивка и AAP

**База FNIRSI** — TX 2.0.9 и RX 3.0.1. **AAP** — TX 015 и RX 003 с доработками R3 от shtaba09.

### Поиск кабеля и работа со щупом

| Инструмент | FNIRSI | AAP |
|---|---|---|
| **Scan** | Обычный и помехозащищённый поиск | Digital и Analog. Автопоиск на щупе чередует оба режима. |
| **Smart Scan** | — | Smart Scan на TX → Digital на RX. Один код, проверка трёх повторов. |
| **Locate · Isolate** | — | Locate — поиск трассы. Isolate — выбор кабеля по адаптивному порогу. 10 уровней сигнала по частоте гудков и длительности вспышек SCAN. |
| **WideScan** | — | В режиме Analog на TX доступны 6 частот. На щупе WideScan для 400, 1000, 2000 и 3000 Гц, Analog для 817 и 825 Гц. |
| **Direct** | — | Живой звук с АЦП, мягкое ограничение пиков. 6 уровней громкости. |
| **Звуковое меню RX** | — | 8 пунктов, память настроек, таймер отключения, тихий старт. |

**Кнопки RX** — 5 тонов с раздельной настройкой для Digital и Analog, 4 профиля NCV, 3 режима фонарика. Проверка заряда по кнопке `[Power]`.

### Распиновка, обжим и длина

| Инструмент | FNIRSI | AAP |
|---|---|---|
| **Cable Test** | Прозвонка жил | Цветная карта T568A/B. Контакты обоих концов, экран кабеля, медиана 11 отсчётов АЦП на жилу. |
| **Repeat RX · Wiggle RX** | — | Repeat — циклическая проверка прямой распиновки. Wiggle — дополнительная сверка с первой картой. Счётчик сбоев по каждой жиле. |
| **Length** | Метры, ярды, дюймы | Метры по умолчанию, сантиметры, дюймы. Медиана и разброс последних 5 тестов по каждой паре. |
| **Cable Diag** | — | Серии по 4 замера, автоповтор, минимум и максимум. **Pair spread** подсвечивает отклонение от медианы пар свыше 2 м и 10% одновременно. |
| **Калибровка TDR** | — | **NVP** по кабелю известной длины. **ZERO** вычитает длину переходника от 0 до 2 м. |

### Коммутатор, гигабитный линк и PoE

| Инструмент | FNIRSI | AAP |
|---|---|---|
| **Flash** | Мигание порта коммутатора | 5 ритмов — Normal, Double, Triple, Slow и Custom. Пауза в Custom от 1 до 9 с. Зелёная точка показывает локальный линк. |
| **Speed** | Скорость, дуплекс, автосогласование | Фактическая скорость линка и режимы, заявленные портом. MDI/MDIX, Downshift, счётчик IDLE. |
| **Link Monitor** | — | Опрос каждые 500 мс. Последние 16 событий, простой, время восстановления, режимы обоих портов. Порог скорости Auto / 100 / 1000 Мбит/с. |
| **Диагностика PHY · YT8521SC** | — | Режимы обеих сторон, объявления EEE, Pause, Master/Slave, состояние приёмников, прирост RX ER, регистры MII 11/0A. |
| **Link Quality** | — | Ошибки IDLE на 1 Гбит/с. График за 1, 5 или 15 мин. Интервалы без ошибок, журнал всплесков, регистры PHY. Порог 1, 5 или 20 ошибок за опрос. |
| **PoE** | Напряжение, пары, стандарт и класс | Полярность по контактам. Начальный и текущий класс, подтверждение по 8 одинаковым отсчётам, история смен класса. |
| **PoE Scope** | — | График запуска, масштаб, курсоры A/B для Δt и ΔV. Минимум, среднее, максимум. Последние 6 просадок от 3 В со временем восстановления. |

### Меню и питание TX

- **Навигация** — 12 плиток, 3 страницы, группировка по разъёмам. Зелёная метка порта уже при выборе. **XT** — расширенный штатный тест, **AAP** — новый инструмент.
- **Экран** — единый выбор RU/EN в Settings и AAP Settings. Новые растровые шрифты в меню и заводских утилитах. В About — QR-код репозитория.
- **Светодиод под экраном** — синий в меню и при ожидании, зелёный при успешном результате, красный при сбое. В Flash повторяет фазу индикатора на экране.
- **При выключении сохраняются** язык (RU/EN), T568A/B, NVP, ZERO, частота Analog, звук оповещений и порог скорости.
- **Аккумулятор** — 10 ступеней заряда, красная шкала при ≤ 20%. В **System Info** — график до 64 замеров, напряжение, минимум и максимум, время работы и PHY ID.
- **Отключение TX** — порог 3150 мВ, отсчёт 30 с. Заводская версия запускает таймер после одного низкого замера, AAP — после трёх подряд. Отмена при 3250 мВ или подключении зарядки.

## Разработчикам

[Интерфейс TX](src/tx/tools012.c) · [Обработка сигнала RX](src/rx003/aap.c) · [Совместные тесты](src/rx003/paired.py) · [Сборка](docs/DEVELOPMENT.ru.md)

Python 3.11 · Zig 0.13.0 · ARM Cortex-M4 · Unicorn. Команды для виртуального окружения.

```sh
python -m pip install -r requirements.txt
python -B dev.py core
```

`core` собирает оба расширения. Проверяет 1 600 фазовых сдвигов Digital и Smart Scan, 6 уровней Direct и расход памяти. [Протокол испытаний](docs/validation.json) · [Документация](docs/INDEX.md)

## Участие и доработки

[План исследований](docs/ROADMAP.md) · [Отчёт с объекта](.github/ISSUE_TEMPLATE/report.md) · [Как предложить изменения](CONTRIBUTING.ru.md)

Пригодилось на объекте? Поставьте ★ на GitHub.

**Разработка прошивок на заказ** — [A.A. Penkovskiy · @tlk888](https://t.me/tlk888). Укажите модель, ревизию, задачу и способ проверки.
