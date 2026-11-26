# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Tests for RS-422 / RS-485 adapter support (0.0.4)
================================================
===============================================================================
 Title          : RS-422/485 tests
 Filename       : test_rs422.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Modified       : 2026-11-26
 Attribution    : AI-assisted (Claude).
===============================================================================

Covers line-type detection from adapter descriptions, the echo handling
used for 2-wire RS-485 links (simulated with ``SimulatedSerial(echo=True)``)
and the scripted SIB test runner in simulator mode.
"""

from __future__ import annotations

# %% IMPORTS
import sys
from pathlib import Path

import pytest

from pymcode.io import ports
from pymcode.io.mcb_serial import LinkSettings, McbEchoError, McbLink
from pymcode.io.simulator import SimulatedBus, SimulatedSerial

FAST = dict(response_timeout=0.001, parity_settle=0.0)


# %% LINE TYPE
@pytest.mark.parametrize("text,expect", [
    ("USB-RS422 Cable", "rs422"),
    ("USB-RS485 Cable", "rs485"),
    ("RS 422 converter", "rs422"),
    ("USB-RS232 Cable", "rs232"),
    ("USB Serial Port", "?"),
])
def test_link_medium(text, expect):
    assert ports.link_medium(text) == expect


def test_eeprom_description_wins_and_override(monkeypatch):
    class P:                                  # fake pyserial entry
        device, vid, pid = "COM7", 0x0403, 0x6001
        description, product = "USB Serial Port (COM7)", ""
        serial_number, manufacturer = "7", "FTDI"

    monkeypatch.setattr(ports.list_ports, "comports", lambda: [P()])
    monkeypatch.setattr(ports, "_d2xx_by_com", lambda: {
        "COM7": {"serial": "FT0001", "description": "USB-RS422 Cable"}})
    p = ports.list_serial_ports()[0]
    assert (p.medium, p.ftdi_serial) == ("rs422", "FT0001")
    p = ports.list_serial_ports(media={"FT0001": "rs485"})[0]
    assert p.medium == "rs485"
    assert ports.auto_select([p], preferred_serial="FT0001") is p
    assert "rs485" in ports.format_port_table([p])


# %% ADAPTER CHOICE: RS-232 OR RS-422, WHICHEVER IS AVAILABLE
def _port(dev, medium, sn):
    return ports.PortInfo(dev, "USB Serial Port", 0x0403, 0x6001, "", "FTDI",
                          "FTDI FT232R/BM (incl. XS880)", 0, medium, sn, "")


def test_only_rs232_adapter_is_used():
    xs880 = _port("COM1", "?", "A101OB6Z")
    assert ports.auto_select([xs880]) is xs880


def test_only_rs422_adapter_is_used_even_if_rs232_was_saved():
    rs422 = _port("COM4", "rs422", "FT422A")
    assert ports.auto_select([rs422], "COM1", "A101OB6Z") is rs422


def test_both_plugged_in_prefers_rs422():
    xs880 = _port("COM1", "rs232", "A101OB6Z")
    rs422 = _port("COM4", "rs422", "FT422A")
    assert ports.auto_select([xs880, rs422]) is rs422


def test_both_unknown_line_type_asks_user():
    a, b = _port("COM1", "?", "S1"), _port("COM4", "?", "S2")
    assert ports.auto_select([a, b]) is None
    # rs232 vs unknown: the unknown one might be RS-422, so ask.
    assert ports.auto_select([_port("COM1", "rs232", "S1"), b]) is None


def test_saved_choice_wins_when_both_present():
    xs880 = _port("COM1", "rs232", "A101OB6Z")
    rs422 = _port("COM4", "rs422", "FT422A")
    assert ports.auto_select([xs880, rs422], "", "A101OB6Z") is xs880


# %% ECHO HANDLING
def _link(echo_line: bool, mode: str) -> McbLink:
    port = SimulatedSerial(SimulatedBus([0x57]), echo=echo_line)
    return McbLink(port, LinkSettings(echo=mode, **FAST))


@pytest.mark.parametrize("mode", ["auto", "strip"])
def test_two_wire_echo_is_stripped(mode):
    link = _link(True, mode)
    assert link.set_device_address(0x57, 0x5700, 0x100)
    link.send_control(0x5740, 0xBEEF)
    assert link.request_monitor(0x5740) == 0xBEEF
    assert link.echo_detected


def test_four_wire_auto_has_no_echo():
    link = _link(False, "auto")
    assert link.set_device_address(0x57, 0x5700, 0x100)
    assert not link.echo_detected


def test_echo_off_gives_clear_error():
    link = _link(True, "off")
    with pytest.raises(McbEchoError, match="echoes"):
        link.request_monitor(0x00AE)


def test_strip_on_four_wire_times_out_cleanly():
    from pymcode.io.mcb_serial import McbTimeout
    link = _link(False, "strip")
    with pytest.raises((McbTimeout, McbEchoError)):
        link.request_monitor(0x00AE)


# %% TEST RUNNER
def test_sib_test_runner_on_simulator(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
    import sib_test
    rc = sib_test.main(["--sim", "--sim-echo", "--id", "57", "--allow-setup",
                        "--read", "0-1", "--write", "40=00A5",
                        "--allow-poll", "--timing", "5"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "echo detected: True" in out and "57h ANALOGRACK" in out
    assert list((tmp_path / "pymcode" / "logs").glob("sib_test_*.json"))
