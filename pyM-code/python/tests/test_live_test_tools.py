# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Tests for the live SIB test tooling and the start-up choice (0.0.5)
===================================================================
===============================================================================
 Title          : Live-test tooling tests
 Filename       : test_live_test_tools.py
 Version        : 0.0.5 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Modified       : 2026-12-20
 Attribution    : AI-assisted (Claude).
===============================================================================

Covers the ``sib_test.py`` safety gate (answers file, C1-C4 permissions,
protected registers), the new simulator steps (T1 loopback, T8 sweep, T9
error check, T10 soak) and the GUI start-up modes ("exactly like M.EXE"
and "manual").  Nothing here opens a real serial port: gate refusals
happen before the port is touched.
"""

from __future__ import annotations

# %% IMPORTS
import json
import os

import pytest

import sib_test

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_API", "pyside6")

#: A complete set of answers for SIB 57h (ANALOGRACK), as the owner would
#: fill it in.
GOOD = {
    "answered_by": "test", "answered_on": "2026-12-20",
    "A1_line_standard": "rs422", "A2_wiring": "4-wire",
    "A3_adapter_pinout": "DB9: 1 TX-, 2 TX+, 3 RX+, 4 RX-, 5 GND",
    "B1_sib_id": "57", "B2_live_hardware": "none",
    "B3_sib_pinout": "per schematic",
    "C1_allow_setup": True, "C2_allow_poll": False,
    "C3_safe_reads": "0-7", "C4_safe_write": "02=0001",
}


# %% HELPERS
def _answers(tmp_path, **changes) -> str:
    """Write an answers file with ``changes`` applied; return its path."""
    data = dict(GOOD, **changes)
    p = tmp_path / "answers.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


def _run(tmp_path, monkeypatch, *argv) -> int:
    """Run ``sib_test.main`` with an isolated configuration folder."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return sib_test.main(list(argv))


# %% SAFETY GATE
def test_blank_template_refuses(tmp_path, monkeypatch, capsys):
    """The shipped template is blank: a real port must be refused."""
    rc = _run(tmp_path, monkeypatch, "--port", "COM99", "--id", "57")
    out = capsys.readouterr().out
    assert rc == sib_test.EXIT_REFUSED
    assert "SAFETY GATE" in out and "A1 line standard" in out


def test_good_answers_pass_check(tmp_path, monkeypatch, capsys):
    rc = _run(tmp_path, monkeypatch, "--check", "--id", "57",
              "--answers", _answers(tmp_path), "--allow-setup",
              "--read", "0-3", "--write", "02=0001")
    assert rc == 0
    assert "SAFETY GATE: OK" in capsys.readouterr().out


@pytest.mark.parametrize("extra,change,expect", [
    ((), {"A1_line_standard": "rs232"}, "A1 line standard"),
    ((), {"A2_wiring": ""}, "A2 wiring"),
    ((), {"B1_sib_id": "50"}, "does not match B1"),
    ((), {"C1_allow_setup": None}, "C1 (set-up"),
    (("--allow-setup",), {"C1_allow_setup": False}, "needs C1 = true"),
    (("--allow-poll",), {}, "need C2 = true"),
    (("--error-checks",), {}, "need C2 = true"),
    (("--read", "0-9"), {}, "not in C3 safe list: 08, 09"),
    (("--write", "03=0001"), {}, "not the C4 register"),
    (("--soak", "1"), {}, "--soak needs --read"),
])
def test_gate_rules(tmp_path, monkeypatch, capsys, extra, change, expect):
    rc = _run(tmp_path, monkeypatch, "--check", "--id", "57",
              "--answers", _answers(tmp_path, **change), *extra)
    assert rc == sib_test.EXIT_REFUSED
    assert expect in capsys.readouterr().out


def test_loopback_needs_only_adapter_answers(tmp_path, monkeypatch):
    """T1 has no SIB attached: the B and C answers are not needed."""
    path = _answers(tmp_path, B1_sib_id="", B2_live_hardware="",
                    B3_sib_pinout="", C1_allow_setup=None)
    assert _run(tmp_path, monkeypatch, "--check", "--id", "57",
                "--loopback", "--answers", path) == 0


def test_protected_register_refused(tmp_path, monkeypatch, capsys):
    """41h on the Analog Filter Rack is a protected control (rule 3)."""
    assert sib_test.protected_components(0x57, 0x41)
    path = _answers(tmp_path, C4_safe_write="41=0001")
    rc = _run(tmp_path, monkeypatch, "--check", "--id", "57",
              "--answers", path, "--write", "41=0001")
    assert rc == sib_test.EXIT_REFUSED
    assert "protected" in capsys.readouterr().out
    assert _run(tmp_path, monkeypatch, "--check", "--id", "57",
                "--answers", path, "--write", "41=0001",
                "--allow-protected") == 0


def test_shipped_template_is_blank():
    """The answers file in data/ must never ship pre-filled."""
    ans = sib_test.load_answers(sib_test.DEFAULT_ANSWERS)
    assert ans and ans["A1_line_standard"] == ""
    assert ans["C1_allow_setup"] is None


# %% SIMULATOR STEPS
def test_loopback_on_simulator(tmp_path, monkeypatch, capsys):
    rc = _run(tmp_path, monkeypatch, "--sim", "--id", "57", "--loopback",
              "--echo", "off")
    assert rc == 0
    assert "T1    PASS" in capsys.readouterr().out


def test_all_scripted_steps_on_simulator(tmp_path, monkeypatch, capsys):
    rc = _run(tmp_path, monkeypatch, "--sim", "--id", "57", "--allow-setup",
              "--read", "0-3", "--write", "02=0001", "--allow-poll",
              "--timing", "5", "--sweep", "--sweep-latency", "2",
              "--sweep-timeout", "10,20", "--error-checks",
              "--soak", "0.001")
    out = capsys.readouterr().out
    assert rc == 0, out
    for t in ("T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10"):
        assert f"{t:<5} PASS" in out
    # Transactions were logged (test plan rule 6).
    assert (tmp_path / "pymcode" / "logs" / "mcb_log.csv").exists()


def test_parse_helpers():
    assert sib_test.parse_list("0,1,4-6") == [0, 1, 4, 5, 6]
    assert sib_test.parse_write("4A=00ff") == (0x4A, 0xFF)
    assert sib_test.parse_dec_list("1, 2,16") == [1, 2, 16]


# %% START-UP MODES (GUI)
def _window(tmp_path, monkeypatch, startup, port=""):
    QtWidgets = pytest.importorskip("qtpy.QtWidgets")
    monkeypatch.setenv("APPDATA", str(tmp_path))
    import mcb_gui_main_window as mw
    from mcb_config import AppConfig

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    cfg = AppConfig(log_dir=str(tmp_path / "logs"), port=port)
    calls: list[str] = []
    monkeypatch.setattr(mw.QMessageBox, "warning",
                        lambda *a, **k: calls.append(a[2]))
    monkeypatch.setattr(mw.MainWindow, "_port_dialog",
                        lambda self: calls.append("port dialog"))
    win = mw.MainWindow(cfg, startup=startup)
    app.processEvents()                 # runs the queued _start()
    return win, calls, mw


def test_legacy_start_without_saved_port(tmp_path, monkeypatch):
    """Like M.EXE: no saved COM port -> M.EXE's own message, nothing sent."""
    win, calls, mw = _window(tmp_path, monkeypatch, "legacy")
    assert calls == [mw.LEGACY_COM_ERROR]
    assert not win.manual.connected
    win.close()


def test_manual_start_opens_nothing(tmp_path, monkeypatch):
    win, calls, _ = _window(tmp_path, monkeypatch, "manual", port="COM99")
    assert calls == ["port dialog"]
    assert "Manual start" in win.link_lbl.text()
    win.close()
