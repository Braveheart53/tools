# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Core tests: tables, MCB protocol framing, simulator, DevCtrl
============================================================
===============================================================================
 Title          : Core unit tests
 Filename       : test_core.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Modified       : 2026-11-26
 Attribution    : AI-assisted (Claude).
===============================================================================

Run with ``pytest`` from the project root.  No hardware is needed: every
bus test runs over :class:`pymcode.io.simulator.SimulatedSerial`.
"""

from __future__ import annotations

# %% IMPORTS
import serial
import pytest

from pymcode.devices.base import DevCtrl, counts_to_volts, volts_to_counts
from pymcode.io.mcb_serial import (ACK, DC1, SYN, McbLink, McbReadbackError,
                                   McbTimeout, LinkSettings)
from pymcode.io.ports import auto_select, classify, PortInfo
from pymcode.io.simulator import SimulatedBus, SimulatedSerial
from pymcode.tables import addresses
from pymcode.tables.device_ids import (DeviceIndex, load_id_file,
                                       parse_hex_id, resolve_program_devices)

FAST = LinkSettings(response_timeout=0.001, parity_settle=0.0)


# %% DEVICE ID TABLE
def test_id_file_values_match_legacy_file():
    """Spot-check IDs against MCB_ID.TXT (27 Apr 2000)."""
    entries, issues = load_id_file()
    ids = {e.idstring: e.id for e in entries}
    assert not issues
    assert ids["18-26.5RX"] == 0x01
    assert ids["PF_RX_1"] == 0x40
    assert ids["ANALOGRACK"] == 0x57
    assert ids["WEATHER_2"] == 0x62
    assert len(entries) == 24          # 7 Gregorian + 1 PF + 16 other


def test_program_devices_resolve_with_block_rule():
    devs = resolve_program_devices(load_id_file()[0])
    assert devs[DeviceIndex.LO].id == 0x50
    assert devs[DeviceIndex.CONVRACK_A].blkaddr == 0x5500
    assert all(d.blklen == 0x100 for d in devs.values())
    assert all(d.is_loaded for d in devs.values())


def test_parse_hex_like_sscanf():
    assert parse_hex_id("4Ah") == 0x4A
    assert parse_hex_id("h") is None


# %% ADDRESS TABLES
def test_address_tables():
    rx = addresses.address_map("RxCtrl")
    k = addresses.address_map("Rx1826")
    assert rx["CRYO_CONTROL"] == 0x48
    assert k["CRYO_CONTROL"] == 0x38           # K-band override
    assert addresses.lookup("DnCtrl", "GIGATRONICS_1_FREQ") == 8
    total = sum(len(addresses.entries(t)) for t in
                ("RxCtrl", "Rx1826Override", "PfRxCtrl", "IfCtrl",
                 "DnCtrl", "AfCtrl"))
    assert total == 478


# %% PROTOCOL FRAMING
class Recorder(SimulatedSerial):
    """Simulator that records (byte, parity) pairs written."""

    def __init__(self, bus):
        super().__init__(bus)
        self.sent: list[tuple[int, str]] = []

    def write(self, data):
        self.sent.extend((b, self.parity) for b in data)
        return super().write(data)


def test_control_frame_bytes_and_parity():
    port = Recorder(SimulatedBus([0x01]))
    link = McbLink(port, FAST)
    assert link.set_device_address(0x01, 0x0100, 0x0100)
    port.sent.clear()
    link.send_control(0x0148, 0xBEEF)
    E, O = serial.PARITY_EVEN, serial.PARITY_ODD
    assert port.sent == [(SYN, E), (0x81, O), (0x48, O), (0xBE, O),
                         (0xEF, O)]


def test_monitor_frame_clears_control_bit():
    port = Recorder(SimulatedBus([0x01]))
    link = McbLink(port, FAST)
    link.set_device_address(0x01, 0x0100, 0x0100)
    port.sent.clear()
    link.request_monitor(0x0150)
    assert [b for b, _ in port.sent][:3] == [SYN, 0x01, 0x50]


def test_write_read_roundtrip_and_readback():
    link = McbLink(SimulatedSerial(SimulatedBus([0x57])), FAST)
    assert link.set_device_address(0x57, 0x5700, 0x100)
    link.send_control(0x5740, 0x1234)
    assert link.request_monitor(0x5740) == 0x1234


def test_absent_device_times_out():
    link = McbLink(SimulatedSerial(SimulatedBus([])), FAST)
    with pytest.raises(McbTimeout):
        link.request_monitor(0x0102)
    assert not link.set_device_address(0x05, 0x500, 0x100)


def test_poll_finds_present_ids():
    link = McbLink(SimulatedSerial(SimulatedBus([0x01, 0x40, 0x57])), FAST)
    assert link.poll_devices() == [0x01, 0x40, 0x57]


def test_ack_dc1_constants():
    assert (SYN, ACK, DC1) == (0x16, 0x06, 0x11)


# %% DEVCTRL
def test_devctrl_readback_failure_sets_status():
    bus = SimulatedBus([0x03])
    link = McbLink(SimulatedSerial(bus), FAST)
    devs = resolve_program_devices(load_id_file()[0])
    dev = DevCtrl(link, devs[DeviceIndex.RX810], "RxCtrl")
    assert dev.mcb_init()
    dev.mcb_write(dev.address_of("CRYO_CONTROL"), 0x0003, mask=0x7,
                  readback=True)
    assert not dev.command_error()
    # Corrupt the register so read-back disagrees.
    orig = bus.control
    bus.control = lambda a, d: orig(a, d ^ 0x1)
    with pytest.raises(McbReadbackError):
        dev.mcb_write(0x48, 0x0002, mask=0x7, readback=True)
    assert dev.command_error()


def test_volt_conversions():
    assert volts_to_counts(-10) == 0
    assert volts_to_counts(0) == 2048
    assert volts_to_counts(99) == 4096
    assert counts_to_volts(2047 << 4) == pytest.approx(10.0, abs=1e-3)
    assert counts_to_volts(0xFFF0) == pytest.approx(-4.885e-3, abs=1e-5)


# %% PORT SELECTION
def _p(dev, vid, pid, desc="USB Serial Port", sn=""):
    r, a = classify(vid, pid, desc)
    return PortInfo(dev, desc, vid, pid, sn, "", a, r)


def test_ftdi_preferred_and_ambiguity():
    ftdi = _p("COM7", 0x0403, 0x6001)
    pl = _p("COM4", 0x067B, 0x2303)
    com1 = _p("COM1", None, None, "Communications Port")
    ports = sorted([pl, com1, ftdi], key=lambda p: p.rank)
    assert auto_select(ports) is ftdi
    two = [ftdi, _p("COM8", 0x0403, 0x6015)]
    assert auto_select(two) is None               # ambiguous: ask user
    assert auto_select(two, preferred="com8").device == "COM8"


def test_xs880_is_ftdi_ft232r():
    """XS880 = FTDI FT232R 0403:6001 (ports_report.txt, 2026-11-26)."""
    rank, label = classify(0x0403, 0x6001, "USB Serial Port (COM1)")
    assert rank == 0 and "XS880" in label


def test_xs880_name_hint_and_extra_vidpid():
    assert classify(None, None, "XS880 RS-232")[0] < 8
    assert classify(0x1234, 0x5678, "x", {(0x1234, 0x5678): "XS880"}) == \
        (0, "XS880")
