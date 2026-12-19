# Publishing a TX and RX pair / Выпуск пары TX и RX

Use one tag for the pair, even when only one device changes. Keep the tag on the tested commit. / Фиксируйте пару одним тегом, даже если изменился только один прибор. Тег остаётся на проверенном коммите.

## Files / Состав выпуска

| File / Файл | Contents / Содержимое |
|---|---|
| `AAP-LPM-10A-TX-012.zip` | TX · `LPM-10A_TX_V2.0.9_260907.bin` · 393216 bytes |
| `AAP-LPM-10A-RX-003.zip` | RX · `UPDATE.bin` · 36864 bytes |
| `AAP-LPM-10A-Manuals.zip` | Eight English and Russian PDFs / Восемь PDF на английском и русском |
| `LPM-10A-AAP-TX012-RX003-source.zip` | Tagged source and documentation / Исходники и документация по тегу |
| `SHA256SUMS` | SHA-256 of the four ZIPs / Суммы четырёх архивов |

## English

1. Check authorship, [provenance](PROVENANCE.md), distribution terms and device revisions. Confirm the release tag and version strings.
2. Run `python -B tools/check.py`, `python -B tools/icons.py` and `python -B dev.py core`. With local inputs, run `python -B dev.py pair --test --export`. Compare both exported files with the [reference hashes](../CHANGELOG.md). Keep images outside Git.
3. Build the source and print archives from the tagged checkout with `python -B tools/package.py`. Use the release file name above for the print pack. Check page dimensions and print scale.
4. Package each verified BIN separately at the root of its ZIP with INSTALL.txt in both languages, SHA256SUMS for that BIN, NOTICE and LICENSE. Record the four archive hashes in the release SHA256SUMS.
5. Check every download without signing in. Compare the extracted binaries with the reference hashes. Update both READMEs and verify the download links. Distinguish emulator checks from hardware reports.

## Русский

1. Сверьте авторство, [происхождение материалов](PROVENANCE.md), условия распространения и ревизии приборов. Проверьте тег и строки версий.
2. Запустите `python -B tools/check.py`, `python -B tools/icons.py` и `python -B dev.py core`. С локальными входными файлами выполните `python -B dev.py pair --test --export`. Сверьте оба образа с [эталонными суммами](../CHANGELOG.md). Храните образы вне Git.
3. Выполните `python -B tools/package.py` на коммите выпуска. Присвойте архиву PDF имя из таблицы. Проверьте размеры страниц и масштаб печати.
4. Для каждого устройства положите в корень отдельного ZIP проверенный BIN, двуязычную инструкцию INSTALL.txt, SHA256SUMS для этого BIN, NOTICE и LICENSE. Запишите суммы четырёх ZIP в общий SHA256SUMS.
5. Скачайте вложения без авторизации и сверьте распакованные BIN с эталонными суммами. Обновите оба README, проверьте ссылки и отдельно укажите результаты эмуляции и испытаний на приборе в журнале изменений.
