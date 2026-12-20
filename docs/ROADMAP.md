# Research backlog / План исследований

| Priority | English | Русский | Acceptance / Критерий |
|---|---|---|---|
| P1 | Check TX 013 wire colors on the display | Проверить цвета жил TX 013 на экране | Cable Test, Repeat RX, Wiggle RX · T568A / T568B · 1, 3, 5, 7 |
| P1 | Confirm key sounds on a physical TX 012 | Проверить звук на приборе с TX 012 | Volume on/off in Settings → System → home. / Проверить со звуком и без него. |
| P1 | Measure adjacent cable rejection | Оценить отбор в пучке | Fixed knob and distance. Compare Locate and Isolate on the same bundle. / Одинаковые расстояние и положение ручки. |
| P1 | Validate MDI/X and IDLE semantics | Уточнить значения регистров PHY | Log switch model, negotiated rate, elapsed time and control cable. / Записать порт, скорость, время и контрольный кабель. |
| P1 | Verify RX settings persistence | Проверить сохранение настроек RX | Separate results by PCB revision and cold boot. / Указывать ревизию и холодный запуск. |
| P2 | Improve field guides | Проверить русскую и английскую печать | Photograph a paper proof next to a ruler, with identifiers removed. / Проверить пробную печать по линейке. |

Start with a trace or test case. Hardware experiments are optional. Do not infer universal compatibility from one working unit.

Начинать можно с воспроизводимого сценария в эмуляторе. Участие не требует экспериментов на устройстве. Один удачный запуск не подтверждает совместимость всей серии.
