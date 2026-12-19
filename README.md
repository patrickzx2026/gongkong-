# LPM-10A AAP

[![Emulator checks](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml/badge.svg?branch=main)](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml) · [TX 012 + RX 003 preview](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx012-rx003) · [Download all eight PDFs](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/LPM-10A-AAP-TX012-RX003-print.zip)

**Cable tracing, gigabit link diagnostics and PoE capture for the FNIRSI LPM-10A.** An independent firmware project by [A.A. Penkovskiy](https://t.me/tlk888).

[Русский](README.ru.md) · [Field guide](docs/pdf/en/01_LPM-10A_AAP_012_003_EN.pdf) · [Build and test](docs/DEVELOPMENT.md) · [Contribute](CONTRIBUTING.md) · [Apache-2.0](LICENSE)

| Find an intermittent contact | Inspect a PoE dip | Watch gigabit IDLE errors |
|:---:|:---:|:---:|
| ![Wiggle RX shows a recovered pin 3](docs/screens/wiggle.png) | ![PoE Scope shows a voltage dip](docs/screens/live_scope.png) | ![Five-minute IDLE chart](docs/screens/quality301.png) |
| The pin is back. The failure count remains. | Place two cursors, then read the event log. | Distinguish an error burst from a link drop. |

These are emulator screens with synthetic inputs. [Read the three cases](docs/ENGINEERING.md) to see how measurements are collected and where the model stops.

## Start here

- **Field users** can download the [two-sided pocket card](docs/pdf/en/02_Case_90x160mm.pdf), [TX label](docs/pdf/en/03_TX_47x118mm.pdf) and [RX label](docs/pdf/en/04_RX_120x20mm.pdf). [All eight PDFs](docs/PRINT.md) include Russian versions.
- **Developers** can run the AAP code in an emulator without firmware archives or a device. Start with Python 3.11 in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -B dev.py core
```

The test compiles both Cortex-M4 extensions, exercises 1,600 signal phases and checks six live audio gain settings. It never writes a USB image. [Complete local builds](docs/DEVELOPMENT.md) require separately sourced, hash-matched firmware.

## Reference pair

| Target | Base | What changes |
|---|---|---|
| TX 012 | 2.0.9 | Twelve tiles, port hints, key sounds, repeat wire tests, TDR pair spread, five Flash patterns, six link pages, PoE Scope, settings persistence |
| RX 003 | 3.0.1 with the R3 input | Smart Scan without IDs, Locate and Isolate, WideScan, live Direct audio, ten signal levels and eight audible settings |

[Release notes and checksums](CHANGELOG.md) · [Test record](docs/validation.json) · [Hardware and build requirements](docs/DEVELOPMENT.md)

## Work with the maintainer

The most useful reports include the exact revision, cable, switch model and steps. Try a [small research task](docs/ROADMAP.md) or submit a [reproducible report](.github/ISSUE_TEMPLATE/report.md). If this project helped on a job, a star and a short field report help other installers find it.

For a **custom firmware project** contact [A.A. Penkovskiy · @tlk888](https://t.me/tlk888) with the model, hardware revision, desired behaviour and a way to verify it. Please ask before sending proprietary files.

[License scope and credits](docs/PROVENANCE.md) · [Security](SECURITY.md) · [Documentation index](docs/INDEX.md)
