# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
GUI smoke test: Manual panel over the simulator (off-screen)
===========================================================
===============================================================================
 Title          : GUI smoke test
 Filename       : test_gui_smoke.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Modified       : 2026-11-26
 Attribution    : AI-assisted (Claude).
===============================================================================

Opens the main window on the simulator with the Qt "offscreen" platform,
initialises the LO Router block, writes and reads back a register through
the worker thread, and checks both themes apply.  Set ``PYMCODE_SHOT`` to a
file path to also save a screenshot.
"""

from __future__ import annotations

# %% IMPORTS
import os
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_API", "pyside6")

QtWidgets = pytest.importorskip("qtpy.QtWidgets")


# %% HELPERS
def _wait(app, cond, timeout=5.0):
    """Process events until ``cond()`` is true or the timeout expires."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        app.processEvents()
        if cond():
            return True
        time.sleep(0.01)
    return False


# %% TEST
def test_manual_panel_on_simulator(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))        # isolate config/logs
    from pymcode.config import AppConfig
    from pymcode.gui.main_window import MainWindow

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    app.setStyle("Fusion")
    cfg = AppConfig(log_dir=str(tmp_path / "logs"), response_timeout=0.005,
                    parity_settle=0.0)
    win = MainWindow(cfg, simulate=True)
    win.show()
    m = win.manual
    assert _wait(app, lambda: m.connected)

    # Initialise the LO Router block (ID 50h, block 5000h).
    m._init()
    assert _wait(app, lambda: m._status == "INIT OK")

    # Row 1: WRITE 0x1234 to rel 40h; row 2: READ rel 40h.
    r1, r2 = m.rows[0], m.rows[1]
    r1["type"].setCurrentIndex(1)
    r1["addr"].setText("40")
    r1["data"].setText("1234")
    r2["addr"].setText("40")
    m._run_row(0)
    assert _wait(app, lambda: "OK" in r1["res"].text())
    m._run_row(1)
    assert _wait(app, lambda: r2["data"].text() == "1234")

    # Themes apply without error.
    win._set_theme("dark")
    assert win.property("pymcodeTheme") == "dark"
    win._set_theme("light")

    shot = os.environ.get("PYMCODE_SHOT")
    if shot:
        win._set_theme(os.environ.get("PYMCODE_SHOT_THEME", "light"))
        _wait(app, lambda: False, 0.5)
        win.grab().save(shot)

    win.close()
    assert (tmp_path / "logs" / "mcb_log.csv").exists()
