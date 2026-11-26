# pyM-code 0.0.3

Python 3.12 re-implementation of **M.EXE**, the NRAO/GBO DOS diagnostic
program for Green Bank Telescope RF hardware on the Monitor and Control
Bus (MCB).

Author: William W. Wallace, NRAO/GBO (wwallace@nrao.edu). AI-assisted (Claude).
Original M.EXE: J. Downs, K. Finn, W. Grammer (NRAO, 1992-2000).

Full documentation: `docs/pymcode_manual.pdf` (source `docs/latex/pymcode_manual.tex`).

## Environment (mamba, project-local)

The environment lives inside the project folder (`.env`), nothing is
installed system-wide.

**Easiest:** double-click `setup_env.bat`. It finds the installed mamba
(Miniforge), creates `.env` from `environment.yml` (or updates it if it
exists) and installs pyM-code into it. Then use:

| Batch file | Does |
|------------|------|
| `run_pymcode.bat` | start the GUI (`run_pymcode.bat --sim` for the simulator) |
| `list_ports.bat` | list serial adapters, save `ports_report.txt` (sends nothing) |
| `run_tests.bat` | run the tests |

Manual equivalent:

```powershell
cd C:\Users\wwallace\Claude\Projects\pyM-code
C:\Users\wwallace\miniforge3\condabin\mamba.bat env create -p .\.env -f environment.yml
C:\Users\wwallace\miniforge3\condabin\mamba.bat activate .\.env
pip install -e . --no-deps
```

## Run

```powershell
python -m pymcode               # GUI, auto-detects the USB-serial adapter
python -m pymcode --sim         # GUI on the built-in MCB simulator
python -m pymcode --list-ports  # ports with VID:PID, adapter rank, D2XX devices
python -m pymcode --backend d2xx  # force the FTDI D2XX back end
pytest                          # tests (no hardware needed)
```

In Spyder, set the interpreter to `.env\python.exe` and run
`src/pymcode/__main__.py`.

## Fast FTDI (0.0.2)

FTDI adapters are driven through FTDI's D2XX driver (`ftd2xx.dll`, installed
with the FTDI CDM driver) when it is present: each MCB frame's two parity
changes take about 2 ms each instead of 14 ms. Choose the back end with
`--backend auto|d2xx|win32|pyserial` or in Options > Serial port.
`python tools\bench_parity_switch.py COM1` times each back end without
transmitting anything.

## What 0.0.1 contains

| Area | Status |
|------|--------|
| MCB_ID.TXT device table + M.H `McbId[]` | ported (`pymcode.tables.device_ids`) |
| 478 legacy `SetAddress()` entries | extracted verbatim with file/line (`tables/legacy_addresses.py`) |
| MCB serial protocol (MCBCOMM.C) | ported (`pymcode.io.mcb_serial`) |
| USB adapter detection (FTDI incl. XS880, Prolific, CP210x, CH340) | `pymcode.io.ports` |
| SIB/MCB simulator | `pymcode.io.simulator` |
| DevCtrl base class | `pymcode.devices.base` |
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

```powershell
python tools\extract_address_tables.py "C:\Users\wwallace\Downloads\M-Code\Msource\MgwattsCopy"
```
