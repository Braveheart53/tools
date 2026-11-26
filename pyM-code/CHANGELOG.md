# Changelog

All notable changes. Versions follow Semantic Versioning 2.0.0.

## 0.0.4 - reserved

Reserved for the first live test against an SIB card (bus poll, read/write,
timing of the D2XX back end on real frames).

## 0.0.3 - 2026-11-26

### Changed
- XS880 RS-232 adapter identified as an **FTDI FT232R** (VID:PID `0403:6001`, FTDI serial `A101OB6Z` on the bench PC), from the user's `ports_report.txt`. Adapter label now reads "FTDI FT232R/BM (incl. XS880)"; it is rank 0 and uses the fast D2XX back end with no configuration.
- README and manual: XS880 section corrected (previously "IDs unknown"); version table notes 0.0.4 reserved for SIB testing.

### Added
- Test `test_xs880_is_ftdi_ft232r`.

## 0.0.2 - 2026-11-26

### Added
- `io.ftdi_d2xx`: FTDI D2XX back end through ctypes (uses the installed `ftd2xx.dll`; no new Python package). One USB control request per parity change; sets the FTDI latency timer (default 2 ms, run-time only, no EEPROM write). Opens the adapter by its FTDI serial number, matched to the COM port with `FT_GetComPortNumber`.
- `io.win32_fast`: pyserial port whose parity change is a single `SetCommState` and is skipped when unchanged (for Prolific, CP210x, CH340 and others).
- Back-end selection `auto | d2xx | win32 | pyserial`: `LinkSettings.backend`, config keys `backend` and `ftdi_latency_ms`, `--backend` option, controls in Options > Serial port.
- `--list-ports` also lists D2XX devices with their COM port and FTDI serial number.
- `tools/bench_parity_switch.py`: per-back-end parity-switch timing (never transmits).
- `tests/test_d2xx.py`: full protocol over D2XX with a fake library; optional live no-transmit test (`PYMCODE_HW_PORT=COM1`).
- Batch files: `setup_env.bat` (finds the installed mamba, creates or updates `.env`, installs pyM-code), `run_pymcode.bat`, `list_ports.bat` (writes `ports_report.txt`, transmits nothing), `run_tests.bat`.

### Measured (FT232R, Windows 10, no transmission)
| Back end | ms per parity change |
|----------|---------------------|
| pyserial (0.0.1) | 14.0 |
| win32 (single SetCommState) | 11.3 |
| FTDI D2XX | 2.0 |

### Notes
- Windows reports the FT232R's pyserial "serial number" as `6`; the real FTDI serial (e.g. `A101OB6Z`) comes from D2XX.

## 0.0.1 - 2026-11-26

### Added
- Project-local mamba environment (`environment.yml`, Python 3.12, pyserial, qtpy, PySide6, pytest).
- `tables.device_ids`: MCB_ID.TXT parser with the legacy LoadIdFile rules; the twelve M.EXE devices (`McbId[]`).
- `tables.legacy_addresses` (generated) and `tables.addresses`: all 478 active `SetAddress()` calls from RXCTRL, RX1826, PFRXCTRL, IFCTRL, CONVCTRL and AFCTRL, with source file/line.
- `tools/extract_address_tables.py`: reproducible extractor with count cross-check.
- `io.mcb_serial`: MCB link (SYN/ACK/DC1 framing, EVEN/ODD parity switch, read-back verify, device addressing, bus poll), thread-safe.
- `io.ports`: VID/PID adapter recognition and auto-selection.
- `io.simulator`: byte-level SIB simulator.
- `devices.base.DevCtrl` and A/D, D/A conversions.
- `config` (JSON, replaces M.CFG) and `datalog` (bounded, rotating CSV transaction log).
- Qt GUI: Manual panel, serial-port dialog, Light/Dark/System theme, transaction log dock; bus I/O on a worker thread.
- Tests (15) and LuaLaTeX manual with bookmarked PDF.

### Known
- Parity switching on FTDI under Windows costs about 12 ms per change (two per frame).
