# Development and reproduction

[Русский](DEVELOPMENT.ru.md) · [Architecture](ENGINEERING.md) · [Test record](validation.json)

## 1. Start without a device

Run from the repository root. The reference host is Windows x64, CPython 3.11 and Zig 0.13.0. Use the pinned packages. The scripts do not mount, inspect or write USB drives. Never pass `-O`. Some checks are assertions. The example uses PowerShell and keeps scratch files in the tree.

```powershell
New-Item -ItemType Directory -Force .cache | Out-Null
$env:TEMP = (Resolve-Path .cache).Path
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
$env:PIP_CACHE_DIR = $env:TEMP
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-docs.txt
.\.venv\Scripts\python.exe -B dev.py core
```

For firmware only, install `requirements.txt`. In the following examples `python` means that same virtual environment. If you have Zig 0.13.0 locally, `AAP_ZIG` may point to the executable. Otherwise the driver finds the ziglang wheel.

`core` compiles the AAP code and uses blank emulated RAM, mock GPIO and a stub for switching the carrier off. It checks the generated 0xB6B6 and 0x8B74 patterns, the receiver decoder at 800 phase offsets per pattern, Direct gain and size budgets. It cannot cover the vendor UI, USB or real clocks.

## 2. Bring your own archives

Obtain authorized copies separately. Put unchanged ZIPs in `inputs/` or supply their directory via `--inputs PATH`. The TX target uses only the first entry. RX uses the other two. The 2.0.10 archive supplies RX only. Preserve the spelling of the R3 archive filename. If it is unavailable you can still run core and TX.

| Input ZIP | Required member | SHA-256 of member |
|---|---|---|
| `LPM-10A_Firmware_V2.0.9.zip` | `LPM-10A_TX_V2.0.9_260907.bin` | `4093fdb067257f6d5b58c209ee72ef71519e1202862643cd11b23222215814e6` |
| `LPM-10A_Firmware_V2.0.10.zip` | `LPM-10RX_V3.0.1_260807.bin` | `3a712aaffce97ab33c6b80e68438252ac6def1dbf379d224adb5b79b74ff9a86` |
| `Fnisi+LPM-10RX+by+shtaba09.zip` | ends with `normal/UPDATE.bin` | `e73f895e0261fd0017d0107db2fa2451d9b1dafe41965c848d7807222b2fb089` |

```sh
python -B dev.py tx --test
python -B dev.py rx --test
python -B dev.py pair --test --export
python -B dev.py pair --experimental --test
```

Every invocation creates a separate `.build/<UTC>/` tree. Use the final report path printed after a successful run. Inspect `tx/2.0.9-aap-012/` for screens, logs, symbols, tests and `audit12.json`. Inspect `rx003/` for layout, results and extra tests. The pair target also builds RX 002 as a test fixture and adds `paired.json` and `bench.json`. Errors leave the failed run available for investigation.

Reference mode checks the expected digest before testing and again after the suite. Only `--test --export` produces verified reference copies under `dist/tx` and `dist/rx` inside that run. Other build files are intermediate images. Keep the build directory out of version control. Use only verified exports when preparing release packages. A digest identifies bytes, not a signature or a guarantee of safe installation.

## 3. Change one thing

Edit `src/tx/tools012.c` and the relevant header or `src/rx003/aap.c`. Add a failing case first. Run core, then the relevant target with `--experimental --test`. Experimental mode allows a changed output digest but refuses export. Hook and memory assertions remain active. For a new release update display versions, golden fixtures, paths and documentation in a separate reviewed change. Do not silently replace a reference hash.

## 4. Artwork and documentation

Replace RUN_ID with the directory name printed by a successful reference pair run. Use the actual path to the archive directory instead of inputs when necessary. The screens and record commands require the complete pair run. You can rebuild the PDFs independently.

```sh
python -B tools/icons.py
python -B tools/screens.py .build/RUN_ID inputs
python -B tools/record.py .build/RUN_ID
python -B tools/print/en.py
python -B tools/print/ru.py
python -B tools/check.py
```

The optional tools use the documentation requirements. `tools/icons.py` verifies the generated header. Use `--write` only to intentionally replace it after editing `src/tx/icons010.py`. The print scripts need locally installed Windows Segoe UI and Arial Narrow families. They overwrite the corresponding language set. The QC Test icon comes from the original application at runtime. The other fourteen icons are procedural AAP artwork.

Run `python -B tools/package.py` after validation to prepare a source ZIP and bilingual PDF ZIP under `dist/`. The maintainer packages TX and RX separately for [Releases](RELEASE.md). Use `python -B tools/check.py` and `python -B dev.py core` for a local review on either forge. The optional GitHub workflow runs only public checks.
