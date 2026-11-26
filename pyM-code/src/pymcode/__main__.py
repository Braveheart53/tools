#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
pyM-code command-line entry point
=================================
===============================================================================
 Title          : pyM-code launcher
 Filename       : __main__.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial; qtpy + PySide6 for the GUI
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

USAGE
-----
::

    python -m pymcode                 # GUI, auto-detect the USB adapter
    python -m pymcode --sim           # GUI on the built-in simulator
    python -m pymcode --list-ports    # print ports with VID:PID and exit
    python -m pymcode --backend d2xx  # force the FTDI D2XX back end
    python -m pymcode --version

In Spyder, run the "%% RUN" cell below; an existing QApplication (Spyder's
Qt console) is reused instead of creating a second one.

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  --echo option; port table shows link type.
0.0.2  2026-11-26  --backend option; --list-ports shows D2XX devices.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import argparse
import sys

from pymcode import __version__
from pymcode.config import AppConfig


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
    ap.add_argument("--version", action="version",
                    version=f"pyM-code {__version__}")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the program; returns the process exit code."""
    args = parse_args(argv)
    cfg = AppConfig.load()

    if args.list_ports:
        from pymcode.io.ports import format_port_table, list_serial_ports
        print(format_port_table(list_serial_ports(cfg.extra_adapter_ids(),
                                                  cfg.port_media)))
        from pymcode.io import ftdi_d2xx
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
        return 0

    if args.theme:
        cfg.theme = args.theme
    if args.backend:
        cfg.backend = args.backend
    if args.echo:
        cfg.echo = args.echo

    # Import Qt only for the GUI so --list-ports works headless.
    import pymcode.gui  # noqa: F401  (sets QT_API=pyside6)
    from qtpy.QtWidgets import QApplication

    from pymcode.gui.main_window import MainWindow

    app = QApplication.instance()
    owns_app = app is None
    if owns_app:
        app = QApplication(sys.argv[:1])
        app.setStyle("Fusion")          # consistent look for both themes
    win = MainWindow(cfg, simulate=args.sim)
    win.show()
    if owns_app:
        return app.exec()
    return 0


# %% RUN
if __name__ == "__main__":
    sys.exit(main())
