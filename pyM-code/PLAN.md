# pyM-code plan

Full plan for porting the DOS program M.EXE (GBT MCB / GPIB diagnostics,
1992-2000) to Python, from the current state to feature parity.
Kept with the project; update it when the plan changes. Day-to-day status
and resume notes are in `PROGRESS.md`; what each release contains is in
`CHANGELOG.md`.

Last updated: 2026-12-20 (0.0.6).

---

## 1. Where the project stands

| Version | Date | Content |
|---------|------|---------|
| 0.0.1 | 2026-11-26 | Device/address tables, MCB serial protocol, simulator, Manual panel GUI, manual (PDF) |
| 0.0.2 | 2026-11-26 | Fast serial back ends: FTDI D2XX (2 ms parity switch), Win32, pyserial |
| 0.0.3 | 2026-11-26 | XS880 identified as FTDI FT232R (0403:6001) |
| 0.0.4 | 2026-11-26 | RS-422/RS-485 adapters, echo handling, `sib_test.py`, `python\` layout |
| 0.0.5 | 2026-12-20 | Live-test tooling and safety gate, start-up choice, Python 3.8-3.15 environments, PC-to-PC sync |
| 0.0.6 | 2026-12-20 | Patch: sync check works from PowerShell 7 (no false "all match") |

Nothing has been transmitted to a real SIB yet. All protocol code is
tested against the built-in simulator only.

## 2. Hardware path to the first live test

### 2.1 What M.EXE used

PC COM port (RS-232) -> **RS-232/RS-422 converter** -> MCB (legacy
`INFO\SYSTEM.TXT`), 57 600 baud, 8 data bits, 1 stop bit, parity switched
EVEN/ODD inside every frame.

### 2.2 Adapters

| Adapter | Line side | Can drive the SIB directly? | pyM-code support |
|---------|-----------|-----------------------------|------------------|
| XS880 (FTDI FT232R) | RS-232 | **No** - needs the RS-232/RS-422 converter, exactly as M.EXE | D2XX back end, rank 0 |
| FTDI USB-RS485 (on order, models to follow) | RS-485 | Yes **if** the SIB's MCB port and the adapter wiring match (see 2.3) | Line type from FTDI EEPROM; 2-wire echo stripped automatically |
| FTDI USB-RS422 (e.g. FTDI USB-RS422 cable series) | RS-422 4-wire | Yes, if pin-out matches | Preferred: behaves like RS-232, no echo |

### 2.3 Point to settle before using a USB-RS485 adapter

The MCB is an RS-422 bus in the legacy documentation, i.e. separate
transmit and receive pairs (4-wire, full duplex). Many USB-RS485 adapters
are **2-wire, half duplex**: transmit and receive share one pair. Such an
adapter only works if the SIB side is also wired 2-wire (its TX and RX
pairs joined), or if the adapter has a 4-wire / RS-422 mode. To check
when the models are known:

1. Adapter datasheet: 2-wire only, or 4-wire capable? Termination?
2. SIB MCB connector: pin-out of its TX+/TX-/RX+/RX- (schematic or label).
3. If 2-wire: pyM-code strips the echo of its own bytes (`echo auto`,
   already tested on the simulator). Timing then also includes the
   adapter's transmit-enable turnaround.

### 2.4 Live-test sequence (test plan `docs\xs880_sib_test_plan.pdf`)

T0 software check -> T1 adapter loopback -> T2 read-only probe -> T3 block
set-up -> T4 reads -> T5 poll -> T6 one write -> T7 timing -> T8 latency
sweep -> T9 error handling -> T10 soak. All of T1-T10 except T9.2/T9.3 are
scripted in `sib_test.py` (0.0.5) and gated by the answers file.

**Blocked on:** the owner's answers to test plan Section 3, recorded in
`data\sib_test_answers.json` (A1-A3 adapter, B1-B3 SIB, C1 permission).
With the XS880 the answer to A1 is `rs232-converter` (converter in line);
with a USB-RS485 adapter it is `rs485` plus A2 `2-wire` or `4-wire`.

## 3. Start-up behaviour (owner request 2026-12-20)

At start the program asks how to start (with "remember my choice"; also
`--startup legacy|manual|ask` and in Options):

| Mode | What happens |
|------|--------------|
| **Like M.EXE** | Exactly the legacy sequence (`InitSystem` in M.CPP): load the configuration, open the saved serial port (error text as M.EXE: "Cannot initialize default COM... Select new COM from Options menu."), load MCB_ID.TXT and report its errors. No bus traffic at start. Devices are initialised only when the user presses INIT on the Manual panel, picks a device after a poll, or opens a device panel (each panel's `McbInit` = `McbSetDeviceAddr`), as in M.EXE. |
| **Manual** | Nothing is opened. The port dialog opens so the user picks the adapter and line type; every bus step (open port, INIT, poll, read, write) is then done by hand. |

## 4. Release roadmap

Each release: bump the semantic version in every changed file header,
run the tests on every supported Python, rebuild the PDFs, scrub the
user name, pack `dist\pyM-code_<ver>.7z` (no environment), push to the
sync folder.

| Version | Content | Depends on |
|---------|---------|------------|
| 0.0.5 (done) | Safety gate + answers file; T1/T8/T9/T10 in `sib_test.py`; `run_sib_test.bat`; start-up choice; environment files for Python 3.8, 3.12, 3.14, 3.15 and `docs\INSTALL.md`; `sync_project.bat`; this plan | - |
| 0.0.6 (done) | Patch: `sync_project.bat` check/manifest with .NET hashing, works from PowerShell 7 | - |
| 0.0.7 | First live run (T0-T10) with the XS880 + converter or a USB-RS485/422 adapter; fix any protocol issue; tune timeout / latency / parity-settle defaults from T7/T8; document the working pin-out; adapter models added to the recognition table | Section 3 answers, adapter models, bench time |
| 0.0.8 | Device-panel framework: `DevCtrl` subclasses for receivers (`RxCtrl`, K-band overrides), panel widgets drawn from the `.SCH` schematics, monitor polling and read-back writes | 0.0.7 |
| 0.0.9 | Receiver panels: L, S, C, X, Ku, K bands, Prime Focus | 0.0.8 |
| 0.0.10 | Rack and router panels: LO Router, IF Router, Converter Rack, Analog Filter Rack | 0.0.8 |
| 0.0.11 | ADIOS panel | 0.0.8 |
| 0.0.12 | GPIB through pyvisa (Gigatronics synthesizers used by the Converter Rack) | instrument access |
| 0.0.13 | RxCal (receiver calibration) | 0.0.9, 0.0.12 |
| 0.1.0 | Feature parity with M.EXE; full manual; acceptance on hardware | all above |

Panel ports are safe to build on the simulator before hardware time;
writes to cryo, noise-cal, LO, attenuator and switch registers stay
blocked in test tooling until the owner approves them per register.

## 5. Python versions

| Python | Environment file | Notes |
|--------|------------------|-------|
| 3.8 | `envs\environment_py38.yml` | End-of-life; PySide6 6.6 is the last for it |
| 3.12 | `envs\environment_py312.yml` (= `environment.yml`) | Reference version |
| 3.14 | `envs\environment_py314.yml` | |
| 3.15 | `envs\environment_py315.yml` | Newest release (3.15.0, 2026-10-09) |

`setup_env.bat [3.8|3.12|3.14|3.15]` builds `.env` from the chosen file.
The code must stay 3.8-compatible (no `match`, no 3.9+ library calls)
while 3.8 is on the list. Install steps and Miniforge download links:
`docs\INSTALL.md`.

## 6. Two computers

Laptop (WALLYMOBILETHIN) and desktop (TheGym) both keep the project at
`%USERPROFILE%\Claude\Projects\pyM-code`, and stay on the same
release. They exchange it through Google Drive:
`G:\My Drive\Claude\Projects\pyM-code` (the only Drive location used).
`sync_project.bat push` copies the project there (no environments,
caches or LaTeX by-products) and writes `SYNC_MANIFEST.txt`;
`sync_project.bat pull` copies it back and checks the manifest. Neither
direction deletes files. Push after every release; pull before starting
work on the other computer.

## 7. Open questions for the owner

1. Test plan Section 3 answers (blocks any transmission).
2. USB-RS485 adapter models, and whether they are 2-wire or 4-wire.
3. Is the RS-232/RS-422 converter used with M.EXE still available, for a
   first test with the XS880 before the new adapters arrive?
4. Which panel to port first after the live test (suggested: the panel of
   the SIB used for the live test).
