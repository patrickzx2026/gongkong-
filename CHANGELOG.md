# TX 013 + RX 003

[Current validation record / Протокол проверки](docs/validation.json)

| Image / Образ | Bytes | SHA-256 |
|---|---:|---|
| TX 2.0.9-aap-013 | 393216 | `190b29b5c87b1af52b76ecfceccfcb1b04febfeac6fea4c0aff07f81c91d0402` |
| RX 3.0.1-aap-003 | 36864 | `6bccd77c29c26f6ae4dc47f2805b774959ed22331a34ff291fd63a7987831cec` |

## English

- **TX 013** fixes wire colors in Repeat RX and Wiggle RX. Pins 1, 3, 5 and 7 alternate white and the pair color every seven pixels, matching Cable Test for T568A and T568B. The emulator checked every bar in all six views. Hardware verification is pending. RX 003 is unchanged.

- **TX 012** restores short key sounds on custom routes when Volume is enabled. Holds, auto-repeat and background activity do not request the extra click.
- **TX 011 / RX 003** use a single Smart Scan code equivalent to TX 010 ID 1. With an older RX 002 select any ID or 1. RX 003 ignores the old ID field, keeps other settings and adds adaptive Isolate and softer limiting in Direct. RX menu item 7 reports three beeps.
- **TX 010** moved tools into twelve tiles, added the System submenu and a five-minute Link Quality chart.
- **TX 009** added settings persistence, Repeat and Wiggle, pair spread, link events, selectable port flashing and PoE dip history.
- **TX 008 / RX 002** introduced Smart Scan with selectable IDs. Their menu numbering is obsolete.

**TX-011-01 · Fixed in TX 012.** The owner reported silent keys after leaving Settings in TX 011. The emulator reproduced the missing call and verified 25 button events on TX 012. The test tracks requests to the factory buzzer routine. It does not record physical audio.

**Hardware coverage.** The maintainer reports successful operation of TX 012 and RX 003 on the project kit. This report covers one kit. USB recovery has not been verified. [Download the TX and RX ZIPs](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx013-rx003).

## Русский

- **TX 013** исправляет цвета жил в Repeat RX и Wiggle RX. На жилах 1, 3, 5 и 7 белый и цвет пары чередуются через 7 пикселей, как в Cable Test для T568A и T568B. В эмуляторе попиксельно проверены все шесть экранов. Проверка на приборе впереди. RX 003 без изменений.

- **TX 012** возвращает звук коротких нажатий на страницах AAP при включённом Volume. Удержание, автоповтор и фоновые задачи не добавляют щелчков.
- **TX 011 / RX 003** работают с одним кодом Smart Scan, соответствующим ID 1 в TX 010. На старом RX 002 выберите любой ID или 1. RX 003 игнорирует старый номер и сохраняет остальные настройки. Изменены Isolate и ограничение пиков Direct. В пункте 7 щуп сообщает номер сборки тремя сигналами.
- **TX 010** перенесла инструменты в 12 плиток, добавила System и пятиминутный график Link Quality.
- **TX 009** добавила сохранение настроек, Repeat и Wiggle, разброс пар, события линка, ритмы Flash и журнал просадок PoE.
- **TX 008 / RX 002** впервые получили Smart Scan с выбором ID. Старая нумерация меню больше не применяется.

**TX-011-01 · Исправлено в TX 012.** На TX 011 владелец обнаружил пропуск звука после выхода из Settings. В эмуляторе воспроизвели пропущенный вызов и проверили 25 событий на TX 012. Тест регистрирует обращения к штатной функции звука. Реальную громкость он не измеряет.

**Проверка на приборе.** Автор проекта подтвердил работу TX 012 и RX 003 на своём комплекте. Отчёт относится к одному комплекту. Восстановление по USB не подтверждено. [Скачать архивы TX и RX](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx013-rx003).
