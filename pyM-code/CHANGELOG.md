# Changelog

All notable changes. Versions follow Semantic Versioning 2.0.0.

## Next version (0.0.7) - first live SIB test

Runs T0-T10 of `docs/xs880_sib_test_plan.pdf` on real hardware once the
plan's Section 3 answers are in `data/sib_test_answers.json`, with the XS880
plus the RS-232/RS-422 converter or one of the FTDI USB-RS485 adapters on
order. Defaults tuned from T7/T8; working pin-out documented. See `PLAN.md`.

## 0.0.6 - 2026-12-20 (patch)

### Fixed
- `sync_project.bat check` (and `pull`, which ends with a check) could report "All files match the manifest" without checking anything when started from PowerShell 7: the inner Windows PowerShell 5.1 inherited pwsh's `PSModulePath`, `Get-FileHash` was not found, and the error was not counted. Found when the desktop pulled 0.0.5. Now the check and the manifest writer clear the inherited `PSModulePath`, hash with .NET (`SHA256`) only, count every missing, different or unreadable file as a failure, fail on an empty or unreadable manifest, and report "All N files match". Manifest format unchanged.

## 0.0.5 - 2026-12-20

### Added
- **Start-up choice**: at start pyM-code asks whether to start **exactly like M.EXE** (legacy `InitSystem()` in M.CPP: open the saved COM port with M.EXE's own error message if it fails, load MCB_ID.TXT; no bus traffic until INIT / Poll) or **manually** (open nothing, port dialog). "Remember my choice", Options > Start-up mode, `--startup ask|legacy|manual|auto` (`auto` = the 0.0.1-0.0.4 behaviour); config key `startup_mode`.
- **Live-test safety gate** in `sib_test.py`: the test plan's Section 3 answers live in `data/sib_test_answers.json` (ships blank). On a real port nothing is transmitted until the answers the requested steps need are recorded (A1-A3 before any byte; B1-B3 and C1 before talking to a SIB; C1 for `--allow-setup`, C2 for `--allow-poll`/`--error-checks`, C3 list for `--read`, exactly C4 for `--write`). Writes to registers the legacy tables name as cryo, noise-cal, LO, attenuator, switch, bias, laser or power controls on that device are refused unless `--allow-protected`. `--check` shows the gate result without opening the port; refusal exits with code 3. `--answers FILE` for another file.
- `sib_test.py` steps **T1 `--loopback`**, **T8 `--sweep`** (FTDI latency x reply timeout grid, picks the fastest error-free pair), **T9 `--error-checks`** (init an absent ID, `--absent-id`), **T10 `--soak MIN`**; every report ends with a **results record** in the layout of the test plan's Appendix A; all transactions go to the CSV transaction log.
- `run_sib_test.bat` (pass-through; with no arguments shows the options and the gate result).
- **Python 3.8, 3.12, 3.14 and 3.15** environment files in `envs\`; `setup_env.bat [3.8|3.12|3.14|3.15]`. Test suite passes on all four.
- `docs\INSTALL.md`: installing Miniforge (mamba) with download links, creating the environment per Python version, FTDI D2XX driver link.
- `sync_project.bat push|pull|check`: keeps the laptop and the desktop at the same release through `G:\My Drive\Claude\Projects\pyM-code` (newer files win, nothing deleted, `SYNC_MANIFEST.txt` with SHA-256 of every file).
- `PLAN.md` (full plan to M.EXE parity) and `PROGRESS.md` (resume notes).
- `python\tests\test_live_test_tools.py` (20 tests). Suite: 58 passed, 1 skipped (live FTDI test, opt-in).

### Changed
- Python 3.8 compatibility: `functools.lru_cache` instead of `functools.cache`; the generated `mcb_legacy_addresses.py` imports `annotations` from `__future__`.
- Test plan updated: the XS880 is RS-232 and needs the converter (or a USB-RS485 adapter instead); answers file and gate; T1/T8/T9/T10 commands.
- Manual: start-up modes, Python versions, Miniforge install, safety gate, two-computer sync.

## 0.0.4 - 2026-11-26

Version 0.0.4 was previously reserved for the live SIB test; at the owner's
request it is now used for FTDI RS-422 adapter support, and the live test
moves to the next version.

### Added
- **FTDI RS-422 / RS-485 adapters.** Port listing reads the FTDI EEPROM product description and serial through D2XX (e.g. "USB-RS422 Cable") and derives the line type: `rs232`, `rs422`, `rs485` or `?`. New *Link* column in `--list-ports`, `list_ports.bat` and Options > Serial port. Dual/quad FTDI chips (FT2232, FT4232) used in multi-port RS-422 boxes are labelled as such; each channel is its own port.
- **RS-232 or RS-422 adapter, whichever is available.** With one adapter plugged in it is used; with several equally ranked adapters the saved choice wins, then RS-422 is preferred over RS-485 and RS-232 (`ports.PREFERRED_MEDIA`); if line types are unknown the program asks. The status bar shows the adapter and line type, and warns that RS-232 needs an RS-232/RS-422 converter.
- Line-type override per adapter (`port_media` in the configuration, keyed by FTDI serial or COM name; also *Line type* in Options > Serial port).
- **Echo handling** for 2-wire RS-485 links (`LinkSettings.echo` / config `echo` / `--echo`): `auto` (default) recognises the first echoed frame — a SIB reply can never start with SYN — and strips echoes from then on; `strip` always strips; `off` reports `McbEchoError` with an explanation. 4-wire RS-422 and RS-232 links are unaffected. Status bar shows "echo stripped (2-wire)".
- Simulator option `SimulatedSerial(echo=True)` modelling a 2-wire link.
- **`python\sib_test.py`**: scripted runner for tests T2–T8 of the test plan. Read-only by default (reads the SIB's two set-up registers); writes only with `--allow-setup`, `--write REL=VAL` (restores the old value) or `--allow-poll`; `--timing N` and `--compare-backends` for back-end timing; `--sim` / `--sim-echo` rehearsal. Writes a `.txt` and `.json` report to the log folder.
- `tests/test_rs422.py` (17 tests). Suite: 38 passed, 1 skipped (live FTDI test, opt-in).

### Changed
- **Simpler layout: every Python script is in the `python\` folder** (no `src\` package). `python\pymcode.py` is the program (it replaces `src/pymcode/__init__.py` and `__main__.py`; run `run_pymcode.bat` or `.env\python.exe python\pymcode.py`). Modules renamed with an `mcb_` prefix (`mcb_serial.py`, `mcb_ports.py`, `mcb_device_ids.py`, `mcb_gui_main_window.py`, ...) and the tools (formerly `tools\`) sit next to it; tests in `python\tests\`; data in `data\`; the batch files stay in the project folder and point at `python\`. Nothing is installed into the environment any more (`setup_env.bat` removes the old 0.0.1-0.0.3 package if present). Not compiled: plain `.py` files.
- Auto-selection also matches the saved adapter by its FTDI serial; the port dialog now saves the FTDI serial.
- Test plan updated for 0.0.4 tooling; it still needs the owner's answers in its Section 3 before any live transmission.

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
