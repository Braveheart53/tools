# pyM-code 0.0.6

Python re-implementation (3.12 reference; also 3.8, 3.14, 3.15) of **M.EXE**, the NRAO/GBO DOS diagnostic
program for Green Bank Telescope RF hardware on the Monitor and Control
Bus (MCB).

Author: William W. Wallace, NRAO/GBO. AI-assisted (Claude).
Original M.EXE: J. Downs, K. Finn, W. Grammer (NRAO, 1992-2000).

Full documentation: `docs/pymcode_manual.pdf` (source `docs/latex/pymcode_manual.tex`).
Install guide with Miniforge (mamba) links: `docs/INSTALL.md`.
Full plan: `PLAN.md`. Resume notes: `PROGRESS.md`. Changes: `CHANGELOG.md`.

## Environment (mamba, project-local)

The environment lives inside the project folder (`.env`), nothing is
installed system-wide.

**Easiest:** double-click `setup_env.bat`. It finds the installed mamba
(Miniforge), creates `.env` from `environment.yml` (or updates it if it
exists). `setup_env.bat 3.8` / `3.14` / `3.15` uses another Python
version (`envs\environment_py*.yml`). Release archives contain no
environment. Then use:

| Batch file | Does |
|------------|------|
| `run_pymcode.bat` | start the GUI (`run_pymcode.bat --sim` for the simulator) |
| `list_ports.bat` | list serial adapters, save `ports_report.txt` (sends nothing) |
| `run_tests.bat` | run the tests |
| `run_sib_test.bat` | live SIB test runner (safety-gated, see below) |
| `sync_project.bat push/pull` | keep both computers in step via `G:\My Drive\Claude\Projects\pyM-code` |

Manual equivalent (Command Prompt):

```bat
cd %USERPROFILE%\Claude\Projects\pyM-code
%USERPROFILE%\miniforge3\condabin\mamba.bat env create -p .\.env -f environment.yml
%USERPROFILE%\miniforge3\condabin\mamba.bat activate .\.env
```

## Run

```powershell
python python\pymcode.py               # GUI, auto-detects the USB-serial adapter
python python\pymcode.py --sim         # GUI on the built-in MCB simulator
python python\pymcode.py --list-ports  # ports with VID:PID, adapter rank, D2XX devices
python python\pymcode.py --backend d2xx  # force the FTDI D2XX back end
python python\pymcode.py --startup legacy  # start exactly like M.EXE (or manual / ask / auto)
pytest                          # tests (no hardware needed)
```

pyM-code is plain Python scripts - nothing is compiled and nothing is
installed. All of them are in the `python\` folder: `python\pymcode.py`
is the program, the `mcb_*.py` modules and the tools sit next to it, and
the tests are in `python\tests\`. The batch files in the project folder
run them. In Spyder, set the interpreter to `.env\python.exe`, open
`python\pymcode.py` and run it (F5).

## Start-up: like M.EXE, or manual (0.0.5)

At start pyM-code asks how to start (tick *Remember my choice*; change it
in Options > Start-up mode or with `--startup`):

- **Like M.EXE**: exactly the legacy start - open the saved COM port
  (M.EXE's own error message if that fails), load MCB_ID.TXT. Nothing is
  sent on the bus until you press INIT or Poll.
- **Manual**: nothing is opened; choose the adapter in the port dialog and
  do each step by hand.

## Fast FTDI (0.0.2)

FTDI adapters are driven through FTDI's D2XX driver (`ftd2xx.dll`, installed
with the FTDI CDM driver) when it is present: each MCB frame's two parity
changes take about 2 ms each instead of 14 ms. Choose the back end with
`--backend auto|d2xx|win32|pyserial` or in Options > Serial port.
`python python\bench_parity_switch.py COM1` times each back end without
transmitting anything.

## FTDI RS-422 adapters (0.0.4)

The MCB is RS-422, so an FTDI-based USB to RS-422 adapter can connect
straight to an SIB (no RS-232/RS-422 converter). pyM-code reads the
adapter's FTDI product description (e.g. "USB-RS422 Cable") and shows the
line type in the *Link* column (`rs232`, `rs422`, `rs485`, `?`); set it per
adapter in Options > Serial port > *Line type* if the adapter does not say.

**RS-232 or RS-422, whichever is available.** Either kind of FTDI adapter
works. With one adapter plugged in, pyM-code uses it. With both plugged in,
the adapter last chosen in Options > Serial port wins; otherwise RS-422 is
preferred (it reaches the MCB without a converter), and if the line types
cannot be told apart pyM-code asks. An RS-232 adapter (e.g. the XS880)
still needs the RS-232/RS-422 converter to reach the MCB. The status bar
shows the adapter and line type in use.

- **4-wire RS-422** (full duplex): use this; behaves exactly like RS-232.
- **2-wire RS-485** (half duplex): the PC hears its own frames. With echo
  handling `auto` (default) pyM-code detects and strips the echo; the
  status bar shows "echo stripped (2-wire)". `--echo strip|off` overrides.

### Live SIB test runner

`python\sib_test.py` (or `run_sib_test.bat`) runs tests T1-T10 of the test
plan (`docs\xs880_sib_test_plan.pdf`) and writes a report with a results
record to the log folder. **Safety gate (0.0.5):** on a real port it sends
nothing until the plan's Section 3 answers are filled in
(`data\sib_test_answers.json`, ships blank) and allow the requested steps;
`--check` shows what is missing without opening the port. It only reads
unless you add a flag:

```bat
.env\python.exe python\sib_test.py --sim --id 57 --allow-setup --read 0-7
.env\python.exe python\sib_test.py --port COM1 --id 57
.env\python.exe python\sib_test.py --port COM1 --id 57 --allow-setup --read 0-7 --timing 200 --compare-backends
```

| Flag | Writes to the bus? |
|------|--------------------|
| *(none)* | no - reads the SIB's set-up registers only |
| `--allow-setup` | yes - block start/length (as M.EXE did) |
| `--write REL=VAL` | yes - one register, read back, old value restored |
| `--allow-poll` | yes - set-up registers of every responding ID 00-7F |
| `--error-checks` | yes - set-up registers of an absent ID (T9) |
| `--loopback`, `--sweep`, `--soak MIN`, `--timing N` | no (T1, T8, T10, T7) |

The XS880 is RS-232: it needs the RS-232/RS-422 converter, as M.EXE did.
FTDI USB-RS485 adapters are on order; see `PLAN.md` section 2 for the
2-wire / 4-wire question to settle first.

## What 0.0.1 contains

| Area | Status |
|------|--------|
| MCB_ID.TXT device table + M.H `McbId[]` | ported (`mcb_device_ids.py`) |
| 478 legacy `SetAddress()` entries | extracted verbatim with file/line (`mcb_legacy_addresses.py`) |
| MCB serial protocol (MCBCOMM.C) | ported (`mcb_serial.py`) |
| USB adapter detection (FTDI incl. XS880 and RS-422/485 types, Prolific, CP210x, CH340) | `mcb_ports.py` |
| SIB/MCB simulator | `mcb_simulator.py` |
| DevCtrl base class | `mcb_devctrl.py` |
| Manual panel, Options, Light/Dark/System theme, CSV transaction log | GUI |
| Receiver / router / rack panels, ADIOS, RxCal, GPIB | later versions |

## XS880 adapter

The XS880 RS-232 adapter is an **FTDI FT232R** (VID:PID `0403:6001`),
confirmed with `list_ports.bat` on 2026-11-26. It is selected automatically
and uses the fast FTDI D2XX back end; no configuration is needed.

Any other adapter that is not recognised: run `list_ports.bat`, then add
its VID:PID to `extra_adapters` in `%APPDATA%\pymcode\config.json`:

```json
"extra_adapters": {"VVVV:PPPP": "My RS-232 adapter"}
```

## Regenerating the address tables

```bat
python python\extract_address_tables.py "%USERPROFILE%\Downloads\M-Code\Msource\MgwattsCopy"
```
