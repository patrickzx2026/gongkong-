# Release checklist / Подготовка выпуска

1. **Review the diff.** Check provenance and authorship. Confirm the tested versions, tag and known limitations. / Проверьте происхождение материалов, авторство, версии и ограничения.
2. **Verify the source.** Run `python -B tools/check.py`, `python -B tools/icons.py` and `python -B dev.py core`. Run `python -B dev.py pair --test --export` locally with approved inputs. Keep its private outputs outside version control. / Выполните открытые проверки и локальную полную сборку. Не публикуйте её образы.
3. **Check the print set.** Render both guides and the four sticker pages plus both pocket cards. Confirm 100% dimensions. / Проверьте все восемь PDF и масштаб печати.
4. **Package.** Run `python -B tools/package.py`. Inspect the ZIP inventory and verify SHA256SUMS. Extract the source into a clean directory and repeat the public checks. / Сверьте состав архивов и контрольные суммы. Повторите проверки в чистом каталоге.
5. **Publish only after review.** Push the same reviewed commit and tag to both forges. Attach the source ZIP, print ZIP and SHA256SUMS. Do not attach local firmware. / После проверки отправьте один коммит и тег на обе площадки, приложите два архива и суммы.

### Suggested release title / Заголовок

LPM-10A AAP · TX 012 + RX 003 · Smart Scan, Link Quality and PoE Scope

### Description / Описание

Independent extensions for the FNIRSI LPM-10A. Trace cables without IDs, inspect gigabit errors and review PoE startup. Includes an offline test that runs without a device and English/Russian printable guides. Experimental. See [release notes](../CHANGELOG.md).

Независимые доработки FNIRSI LPM-10A. Поиск кабеля без ID, график ошибок гигабитной линии и наблюдение за запуском PoE. В комплекте автономные тесты и печатные инструкции на двух языках. Экспериментальная версия. См. [ограничения](../CHANGELOG.md).
