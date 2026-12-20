# TX 015 + RX 003

[Current validation record / Протокол проверки](docs/validation.json)

| Image / Образ | Bytes | SHA-256 |
|---|---:|---|
| TX 2.0.9-aap-015 | 393216 | `b8336c7983b941ce8e20cc04839e8558dcf649aaef3322e427bfa73f38966ff7` |
| RX 3.0.1-aap-003 | 36864 | `6bccd77c29c26f6ae4dc47f2805b774959ed22331a34ff291fd63a7987831cec` |

## English

- **TX 015** splits Link Monitor and Link Quality into two four-page tools. Adds 1/5/15 min IDLE charts, a burst log and adjustable alerts. Updates the status LED, English and Russian bitmap fonts, page headers and the GitHub link in About. RX 003 is unchanged.

- **TX 014** updates the home menu. The frame has 12-pixel corners cut at 45°. All three green port markers have gray bezels. The side markers have a two-pixel black outline against the tile. RX 003 is unchanged.

- **TX 013** fixes wire colors in Repeat RX and Wiggle RX. Pins 1, 3, 5 and 7 alternate white and the pair color every seven pixels, matching Cable Test for T568A and T568B. The emulator checked every bar in all six views. RX 003 is unchanged.

- **TX 012** restores short key sounds on custom routes when Volume is enabled. Holds, auto-repeat and background activity do not request the extra click.
- **TX 011 / RX 003** use a single Smart Scan code equivalent to TX 010 ID 1. With an older RX 002 select any ID or 1. RX 003 ignores the old ID field, keeps other settings and adds adaptive Isolate and softer limiting in Direct. RX menu item 7 reports three beeps.
- **TX 010** moved tools into twelve tiles, added the System submenu and a five-minute Link Quality chart.
- **TX 009** added settings persistence, Repeat and Wiggle, pair spread, link events, selectable port flashing and PoE dip history.
- **TX 008 / RX 002** introduced Smart Scan with selectable IDs. Their menu numbering is obsolete.

**TX-011-01 · Fixed in TX 012.** The owner reported silent keys after leaving Settings in TX 011. The emulator reproduced the missing call and verified 25 button events on TX 012. The test tracks requests to the factory buzzer routine. It does not record physical audio.

**Hardware coverage.** The maintainer reports successful operation of TX 012 and RX 003 on the project kit. The owner confirmed key sounds on TX 013. TX 014 has passed emulator checks and awaits device testing. USB recovery has not been verified. [Download the TX and RX ZIPs](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx014-rx003).

## Русский

- **TX 015** разделяет Link Monitor и Link Quality на две утилиты по четыре страницы. Добавлены графики IDLE за 1/5/15 мин, журнал всплесков и выбор порога. Обновлены индикация под экраном, шрифты EN/RU и заголовки страниц. В About добавлена ссылка на GitHub. RX 003 без изменений.

- **TX 014** обновляет главное меню. Углы рамки срезаны под 45° на 12 пикселей. У всех трёх зелёных индикаторов разъёмов появилась серая рамка. Боковые индикаторы отделены от плитки чёрной линией толщиной 2 пикселя. RX 003 без изменений.

- **TX 013** исправляет цвета жил в Repeat RX и Wiggle RX. На жилах 1, 3, 5 и 7 белый и цвет пары чередуются через 7 пикселей, как в Cable Test для T568A и T568B. В эмуляторе попиксельно проверены все шесть экранов. RX 003 без изменений.

- **TX 012** возвращает звук коротких нажатий на страницах AAP при включённом Volume. Удержание, автоповтор и фоновые задачи не добавляют щелчков.
- **TX 011 / RX 003** работают с одним кодом Smart Scan, соответствующим ID 1 в TX 010. На старом RX 002 выберите любой ID или 1. RX 003 игнорирует старый номер и сохраняет остальные настройки. Изменены Isolate и ограничение пиков Direct. В пункте 7 щуп сообщает номер сборки тремя сигналами.
- **TX 010** перенесла инструменты в 12 плиток, добавила System и пятиминутный график Link Quality.
- **TX 009** добавила сохранение настроек, Repeat и Wiggle, разброс пар, события линка, ритмы Flash и журнал просадок PoE.
- **TX 008 / RX 002** впервые получили Smart Scan с выбором ID. Старая нумерация меню больше не применяется.

**TX-011-01 · Исправлено в TX 012.** На TX 011 владелец обнаружил пропуск звука после выхода из Settings. В эмуляторе воспроизвели пропущенный вызов и проверили 25 событий на TX 012. Тест регистрирует обращения к штатной функции звука. Реальную громкость он не измеряет.

**Проверка на приборе.** Автор проекта подтвердил работу TX 012 и RX 003 на своём комплекте. Владелец подтвердил работу звука на TX 013. TX 014 прошла проверку в эмуляторе и ждёт проверки на приборе. Восстановление по USB не подтверждено. [Скачать архивы TX и RX](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx014-rx003).
