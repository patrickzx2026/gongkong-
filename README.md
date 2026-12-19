# LPM-10A AAP

[Русский](README.ru.md) · [Field guide](docs/pdf/en/01_LPM-10A_AAP_012_003_EN.pdf) · [Build and test](docs/DEVELOPMENT.md) · [Contribute](CONTRIBUTING.md) · [![Emulator checks](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml/badge.svg?branch=main)](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/actions/workflows/core.yml)

**FNIRSI LPM-10A · AAP firmware by [A.A. Penkovskiy](https://t.me/tlk888).** Cable tracing, intermittent contact testing, PoE startup capture and gigabit link monitoring.

## Download firmware

| Device | Ready-to-install ZIP | File to copy over USB |
|---|---|---|
| TX · Transmitter | [**Download TX 012**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-TX-012.zip) | `LPM-10A_TX_V2.0.9_260907.bin` |
| RX · Receiver | [**Download RX 003**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-RX-003.zip) | `UPDATE.bin` |

[**Download all eight PDFs**](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/AAP-LPM-10A-Manuals.zip) · [SHA256SUMS](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/download/tx012-rx003/SHA256SUMS) · [Release TX 012 + RX 003](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx012-rx003)

Extract the ZIP, read **INSTALL.txt** and copy the matching BIN with its original name. If your probe already runs RX 003, update TX only.

## Three emulator examples

| Wiggle RX | PoE Scope · Dips | Link Quality |
|:---:|:---:|:---:|
| ![Pin 3 with one fault in three cycles](docs/screens/wiggle.png) | ![PoE dip log and recovery time](docs/screens/live_dips.png) | ![IDLE counts over 301 seconds](docs/screens/quality301.png) |
| Pin 3 is back in contact. `ERR 1` across three cycles. | 48.34 → 41.89 V. Recovery in 15 ms. | 13 IDLE errors in 301 s. Zero link drops. |

[Measurement details](docs/ENGINEERING.md) · [Pocket card](docs/pdf/en/02_Case_90x160mm.pdf) · [TX label](docs/pdf/en/03_TX_47x118mm.pdf) · [RX label](docs/pdf/en/04_RX_120x20mm.pdf)

## Stock firmware vs. AAP

**FNIRSI** — TX 2.0.9 and RX 3.0.1. **AAP** — TX 012 and RX 003 with R3 changes by shtaba09.

### Cable tracing and probe controls

| Task | FNIRSI | AAP |
|---|---|---|
| Trace a run | Normal and anti-interference modes | Set TX to **Smart Scan** and RX to **Digital**. One code, checked over three repeats. Optional auto search alternates between Digital and Analog. |
| Pick one cable in a bundle | Sensitivity knob | **Locate** traces the route. **Isolate** tracks the peak to pick one cable. Ten signal levels control beep rate and SCAN flash duration. |
| Select a tracing tone | Standard analog tone | TX **Analog** offers 400, 817, 825, 1000, 2000 and 3000 Hz. On RX, use **Analog** for 817 or 825 Hz and **WideScan** for the other four. |
| Listen to the line | Audible signal indication | **Direct** plays live ADC audio with soft peak limiting. Six volume levels. Five alert tones, set separately for Digital and Analog. |
| Set up the probe | SCAN, NCV and light buttons | **Eight-item audio menu**. Saved settings, auto power-off, quiet startup. Four NCV profiles, three flashlight modes, battery check on `[Power]`. |

### Wire map, termination and length

| Tool | FNIRSI | AAP |
|---|---|---|
| **Cable Test** | Continuity check | Colour-coded T568A/B map. Local and remote pin numbers, shield, median of 11 ADC samples per conductor. |
| **Repeat RX · Wiggle RX** | Current wire map | Repeat checks straight-through wiring continuously. Wiggle also checks against the first map. Per-pin counters retain intermittent faults. |
| **Length** | Pair lengths in metres, yards and inches | Metres by default, centimetres or inches. Median and range per pair over the last five tests. |
| **Cable Diag** | Single length test | Four readings per set, automatic repeat, min and max. **Pair spread** highlights deviations from the pair median exceeding both 2 m and 10%. |
| **TDR calibration** | Factory length conversion | Set **NVP** from a known cable length. Use **ZERO** to subtract 0–2 m of adapter lead. |

### Switch ports, gigabit links and PoE

| Tool | FNIRSI | AAP |
|---|---|---|
| **Flash** | Blink the switch port LED | Five patterns — Normal, Double, Triple, Slow and Custom. Adjustable 1–9 s pause in Custom. The green dot tracks the local link. |
| **Speed** | Speed, duplex, auto-negotiation | Negotiated rate alongside modes advertised by the switch. MDI/MDIX, downshift and IDLE errors. |
| **Link Monitor** | Negotiation result | Six pages. PHY polling every 500 ms. Last 16 events — UP, DOWN and speed changes. Downtime, recovery time and 100/1000 Mbps alert thresholds. |
| **YT8521SC PHY** | Active link parameters | Advertised modes and EEE capabilities at both ends, Pause, Master/Slave, receiver status, RX ER increments and MII registers 11/0A. |
| **Link Quality** | Gigabit link status | At 1 Gbps, a five-minute IDLE error chart in 5 s intervals. Rolling 60 s count, peak per poll, longest clean interval. Separate link drop counter. |
| **PoE** | Voltage, pairs, standard and class | Polarity by pin. First and current class, confirmation after eight identical samples, class change history. |
| **PoE Scope** | Live voltage | Startup trace, zoom, A/B cursors for Δt and ΔV. Min, mean and max. Last six dips of 3 V or more with recovery times. |

### TX menu and power

- **Navigation** — twelve tiles on three pages, grouped by jack. A green bar marks the jack as you move the selection. **XT** marks extended factory tools, **AAP** marks new tools.
- **Saved on shutdown** — the AAP language (EN/RU), T568A/B, NVP, ZERO, Analog frequency, audible alerts and speed threshold.
- **Battery** — ten steps, red at 20% or less. **System Info** shows up to 64 voltage samples, min and max, uptime and PHY ID.
- **Low battery** — stock TX starts a 30 s countdown after one reading below 3150 mV. AAP requires three consecutive readings. Recovery to 3250 mV or connecting a charger cancels the countdown.

## For developers

[TX interface](src/tx/tools012.c) · [RX signal processing](src/rx003/aap.c) · [Paired tests](src/rx003/paired.py) · [Build guide](docs/DEVELOPMENT.md)

Python 3.11 · Zig 0.13.0 · ARM Cortex-M4 · Unicorn. Run these commands in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -B dev.py core
```

`core` builds both extensions and checks 1,600 Digital and Smart Scan signal phases, six Direct gain settings and memory budgets. [Test record](docs/validation.json) · [Documentation](docs/INDEX.md)

## Contributions and custom work

[Research roadmap](docs/ROADMAP.md) · [Share a field report](.github/ISSUE_TEMPLATE/report.md) · [Submit a change](CONTRIBUTING.md)

Used AAP in the field? Give the project a ★ on GitHub.

**Custom firmware development** — [A.A. Penkovskiy · @tlk888](https://t.me/tlk888). Include the model, hardware revision, intended behaviour and acceptance test.
