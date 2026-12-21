#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
pyM-code: Python 3.12 re-implementation of the GBT M.EXE M&C diagnostic tool
===========================================================================
===============================================================================
 Title          : pyM-code main program
 Filename       : pymcode.py
 Version        : 0.0.6 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-12-20
 Language       : Python 3.12
 Requires       : pyserial; qtpy + PySide6 for the GUI (see environment.yml)
 Licence        : Not declared by the owner; no grant inferred.
 Attribution    : AI-assisted (Claude). Port of the NRAO M.EXE program
                  (J. Downs 1992-94, K. Finn 1997, W. Grammer 1997-2000).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
M.EXE was a DOS program used to exercise Green Bank Telescope RF hardware
over the NRAO Monitor and Control Bus (MCB): Gregorian and Prime Focus
receivers, LO/IF routers, the Converter Rack and the Analog Filter Rack.
pyM-code re-implements it as plain Python scripts (no compiled .exe), all
in the project's python/ folder.  This file is the program to run; the
other modules mirror the layers of the original design (legacy
INFO/SYSTEM.TXT):

==================  =================================  =====================
Legacy level        Legacy files                       pyM-code module(s)
==================  =================================  =====================
ID / address data   M.H, MCB_ID.TXT, SetAddress()      mcb_device_ids,
                                                       mcb_addresses,
                                                       mcb_legacy_addresses
I/O routines        MCBCOMM.C, C Comms Toolkit         mcb_serial, mcb_ports,
                                                       mcb_ftdi_d2xx,
                                                       mcb_win32_fast,
                                                       mcb_simulator
Device control      DEVCTRL.*, *CTRL.*                 mcb_devctrl
Configuration       M.CFG                              mcb_config
(new) logging       -                                  mcb_datalog
User interface      M.CPP, *PANEL.*, GMEN, *.SCH       mcb_gui_main_window,
                                                       mcb_gui_manual_panel,
                                                       mcb_gui_port_dialog,
                                                       mcb_gui_bus_worker,
                                                       mcb_gui_theme
==================  =================================  =====================

Tools (also in python/): sib_test.py, bench_parity_switch.py,
extract_address_tables.py, make_doc_tables.py.  Data (project folder):
data/MCB_ID.TXT and data/schematics/*.SCH (verbatim legacy copies).
Tests: python/tests/.  Run from the project folder (or use the batch
files there):

USAGE
-----
::

    python python/pymcode.py                 # GUI, auto-detect adapter
    python python/pymcode.py --sim           # GUI on the simulator
    python python/pymcode.py --list-ports    # ports, line type, D2XX
    python python/pymcode.py --backend d2xx  # force FTDI D2XX back end
    python python/pymcode.py --echo strip    # 2-wire RS-485 echo
    python python/pymcode.py --startup legacy  # start exactly like M.EXE
    python python/pymcode.py --startup manual  # open nothing, step by hand
    python python/pymcode.py --version

``run_pymcode.bat`` does the same with the project environment.  In
Spyder, open this file and run it (F5) or run the "%% RUN" cell; an
existing QApplication (Spyder's Qt console) is reused.

REVISION HISTORY (newest first)
-------------------------------
0.0.6  2026-12-20  Patch: sync_project.bat check/manifest work when
                   started from PowerShell 7 (no false 'all match').
0.0.5  2026-12-20  Start-up choice (--startup legacy|manual|ask): start
                   exactly like M.EXE or step through by hand; live SIB
                   test tooling (safety gate, T1/T8/T9/T10); Python 3.8,
                   3.12, 3.14 and 3.15 environments.
0.0.4  2026-11-26  Simpler layout: this pymcode.py (was src/pymcode/
                   __init__.py + __main__.py) and every module and tool
                   in the python/ folder; batch files in the project
                   folder point at it.  FTDI RS-422/RS-485 adapters:
                   line type, echo handling, sib_test.py runner.
0.0.3  2026-11-26  XS880 identified as FTDI FT232R (0403:6001); docs.
0.0.2  2026-11-26  Fast FTDI: D2XX back end (about 7x faster parity
                   switch), fast Win32 switch, back-end selection.
0.0.1  2026-11-26  First version: tables, MCB serial layer, simulator,
                   device base class, Manual panel GUI, documentation.
===============================================================================
"""

from __future__ import annotations

# %% VERSION
#: Program version (Semantic Versioning 2.0.0); bumped on every update.
__version__ = "0.0.6"

# %% IMPORTS
import argparse
import os
import sys


# %% CLI
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options."""
    ap = argparse.ArgumentParser(prog="pymcode",
                                 description="GBT MCB diagnostic tool")
    ap.add_argument("--sim", action="store_true",
                    help="use the built-in MCB simulator (no hardware)")
    ap.add_argument("--list-ports", action="store_true",
                    help="list serial ports with VID:PID and exit")
    ap.add_argument("--theme", choices=("light", "dark", "system"),
                    help="override the saved theme")
    ap.add_argument("--backend", choices=("auto", "d2xx", "win32",
                                          "pyserial"),
                    help="serial back end (default: saved, else auto)")
    ap.add_argument("--echo", choices=("auto", "strip", "off"),
                    help="echo handling for 2-wire RS-485 links")
    ap.add_argument("--startup", choices=("ask", "legacy", "manual", "auto"),
                    help="start-up: ask, legacy (exactly like M.EXE), "
                    "manual (open nothing) or auto (best adapter, as in "
                    "0.0.1-0.0.4); default: saved choice (ask)")
    ap.add_argument("--version", action="version",
                    version=f"pyM-code {__version__}")
    return ap.parse_args(argv)


def list_ports_report(cfg) -> None:
    """Print the port table and the FTDI D2XX device list."""
    import mcb_ftdi_d2xx as ftdi_d2xx
    from mcb_ports import format_port_table, list_serial_ports

    print(format_port_table(list_serial_ports(cfg.extra_adapter_ids(),
                                              cfg.port_media)))
    if ftdi_d2xx.d2xx_available():
        print("\nFTDI D2XX devices (fast back end):")
        devs = ftdi_d2xx.list_d2xx_devices()
        for d in devs:
            state = "in use" if d["opened"] else "free"
            print(f"  {d['com'] or '-':6s} serial {d['serial']:10s} "
                  f"{d['description']} ({state})")
        if not devs:
            print("  (none)")
    else:
        print("\nFTDI D2XX library not found: FTDI adapters will use "
              "the COM-port driver.")


# %% MAIN
def main(argv: list[str] | None = None) -> int:
    """Run the program; returns the process exit code."""
    # Make the sibling modules importable however this file is started
    # (double-click, Spyder, another working folder).
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    from mcb_config import AppConfig

    args = parse_args(argv)
    cfg = AppConfig.load()

    if args.list_ports:
        list_ports_report(cfg)
        return 0

    if args.theme:
        cfg.theme = args.theme
    if args.backend:
        cfg.backend = args.backend
    if args.echo:
        cfg.echo = args.echo
    # A --startup given on the command line applies to this run only.
    startup = args.startup or cfg.startup_mode

    # Import Qt only for the GUI so --list-ports works without a display.
    os.environ.setdefault("QT_API", "pyside6")
    from qtpy.QtWidgets import QApplication

    from mcb_gui_main_window import MainWindow

    app = QApplication.instance()
    owns_app = app is None
    if owns_app:
        app = QApplication(sys.argv[:1])
        app.setStyle("Fusion")          # consistent look for both themes
    win = MainWindow(cfg, simulate=args.sim, startup=startup)
    win.show()
    if owns_app:
        return app.exec()
    return 0


# %% RUN
if __name__ == "__main__":
    # In Spyder, sys.argv may hold IPython arguments; ignore unknown ones.
    sys.exit(main(sys.argv[1:] if "spyder" not in sys.modules else []))
