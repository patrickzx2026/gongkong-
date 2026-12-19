# LPM-10A AAP

[Русский](README.ru.md) · [Field guide](docs/pdf/en/01_LPM-10A_AAP_012_003_EN.pdf) · [Build and test](docs/DEVELOPMENT.md) · [Contribute](CONTRIBUTING.md) · [![Emulator checks](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml/badge.svg?branch=main)](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml)

**Custom firmware for the FNIRSI LPM-10A by [A.A. Penkovskiy](https://t.me/tlk888).** Trace cables with Smart Scan, listen to the line in Direct mode and capture PoE startup.

## Download firmware

| Device | Ready-to-install ZIP | File to copy over USB |
|---|---|---|
| TX · Transmitter | [**Download TX 012**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-TX-012.zip) | `LPM-10A_TX_V2.0.9_260907.bin` |
| RX · Receiver | [**Download RX 003**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-RX-003.zip) | `UPDATE.bin` |

[**Download all eight PDFs**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-Manuals.zip) · [SHA256SUMS](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/SHA256SUMS) · [Release TX 012 + RX 003](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx012-rx003)

Extract the ZIP for your device on your computer. Follow **INSTALL.txt** and copy only the BIN listed for that device. Keep its original name. If your probe already runs RX 003, update just the transmitter.

## In the field

| Cable Test · Wiggle | PoE Scope | Link Quality |
|:---:|:---:|:---:|
| ![Wiggle contact history](docs/screens/wiggle.png) | ![PoE voltage trace](docs/screens/live_scope.png) | ![Five-minute IDLE chart](docs/screens/quality301.png) |
| Track each conductor while flexing the cable. | Use two cursors to measure voltage and duration. | Follow IDLE counts and link events over five minutes. |

[How to read these emulator examples](docs/ENGINEERING.md) · [Pocket card](docs/pdf/en/02_Case_90x160mm.pdf) · [TX label](docs/pdf/en/03_TX_47x118mm.pdf) · [RX label](docs/pdf/en/04_RX_120x20mm.pdf)

## What’s included

| Device | Base | Features |
|---|---|---|
| TX 012 | 2.0.9 | Twelve tiles, port hints, key sounds, repeat wire tests, TDR pair spread, five Flash patterns, six link pages, PoE Scope and saved settings |
| RX 003 | 3.0.1 with R3 | Smart Scan with a single code, Locate and Isolate, WideScan, live Direct audio, ten signal levels and eight menu items |

## Run the emulator

Use Python 3.11 in a virtual environment. The core tests run offline after setup.

```sh
python -m pip install -r requirements.txt
python -B dev.py core
```

The test builds both Cortex-M4 extensions, exercises 1,600 signal phases and checks six Direct gain settings. [Test record](docs/validation.json) · [Full build](docs/DEVELOPMENT.md) · [Documentation](docs/INDEX.md)

## Work with the maintainer

[Choose a research task](docs/ROADMAP.md) or [share a field report](.github/ISSUE_TEMPLATE/report.md). Include the device revision, cable type, switch model and steps. If AAP helped you on a job, a GitHub star helps others find it.

For **custom firmware development** contact [A.A. Penkovskiy · @tlk888](https://t.me/tlk888) with your device model, hardware revision, desired behaviour and a way to verify it.
