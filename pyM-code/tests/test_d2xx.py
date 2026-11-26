# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Tests for the FTDI D2XX and fast Win32 back ends
================================================
===============================================================================
 Title          : Back-end tests
 Filename       : test_d2xx.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Modified       : 2026-11-26
 Attribution    : AI-assisted (Claude).
===============================================================================

A fake ``ftd2xx`` library (:class:`FakeD2xx`) records every call and routes
written bytes, with the parity in force when they were written, into the
SIB simulator.  The full MCB protocol therefore runs end to end through
:class:`~pymcode.io.ftdi_d2xx.D2xxSerial` without hardware.

The optional hardware test opens a real FTDI adapter through D2XX and
switches parity; it **never transmits**.  Enable it with::

    set PYMCODE_HW_PORT=COM1
"""

from __future__ import annotations

# %% IMPORTS
import os
import sys
import time

import pytest
import serial

from pymcode.io import ftdi_d2xx, mcb_serial
from pymcode.io.ftdi_d2xx import FT_PARITY, D2xxSerial
from pymcode.io.mcb_serial import LinkSettings, McbLink, choose_backend
from pymcode.io.simulator import SimulatedBus, SimulatedSerial

_PARITY_NAME = {v: k for k, v in FT_PARITY.items()}


# %% FAKE LIBRARY
class FakeD2xx:
    """Minimal stand-in for ftd2xx.dll, wired to a simulated bus."""

    def __init__(self, bus: SimulatedBus):
        self.sim = SimulatedSerial(bus)
        self.calls: list[str] = []
        self.parity = serial.PARITY_NONE
        self.latency = None

    @staticmethod
    def _set(ref, value):
        """Write through a ctypes byref() argument."""
        ref._obj.value = value

    def FT_OpenEx(self, sn, flags, h):  # noqa: N802 - D2XX names
        self.calls.append("OpenEx")
        return 0

    def FT_Open(self, i, h):  # noqa: N802
        self.calls.append("Open")
        return 0

    def FT_ResetDevice(self, h):  # noqa: N802
        return 0

    def FT_SetBaudRate(self, h, b):  # noqa: N802
        self.baud = b.value
        return 0

    def FT_SetDataCharacteristics(self, h, bits, stop, par):  # noqa: N802
        self.calls.append("SetData")
        self.parity = _PARITY_NAME[par.value]
        return 0

    def FT_SetFlowControl(self, h, f, xon, xoff):  # noqa: N802
        self.flow = f
        return 0

    def FT_SetLatencyTimer(self, h, ms):  # noqa: N802
        self.latency = ms.value
        return 0

    def FT_SetTimeouts(self, h, rd, wr):  # noqa: N802
        return 0

    def FT_Purge(self, h, mask):  # noqa: N802
        if mask.value & 1:
            self.sim.reset_input_buffer()
        return 0

    def FT_Write(self, h, buf, n, written):  # noqa: N802
        data = buf.raw[:n.value]
        for b in data:
            self.sim._byte(b, self.parity)
        self._set(written, len(data))
        return 0

    def FT_Read(self, h, buf, n, got):  # noqa: N802
        data = self.sim.read(n.value)
        buf.raw = data + bytes(len(buf.raw) - len(data))
        self._set(got, len(data))
        return 0

    def FT_GetStatus(self, h, rx, tx, ev):  # noqa: N802
        self._set(tx, 0)
        return 0

    def FT_GetQueueStatus(self, h, n):  # noqa: N802
        self._set(n, len(self.sim._rx))
        return 0

    def FT_Close(self, h):  # noqa: N802
        self.calls.append("Close")
        return 0


# %% TESTS
def test_d2xx_open_applies_mcb_line_settings():
    fake = FakeD2xx(SimulatedBus([]))
    port = D2xxSerial("A101OB6Z", dll=fake, latency_ms=2)
    assert fake.calls[0] == "OpenEx"
    assert fake.baud == 57600 and fake.flow == 0 and fake.latency == 2
    assert fake.parity == serial.PARITY_EVEN
    port.close()
    port.close()                              # idempotent
    assert fake.calls.count("Close") == 1


def test_d2xx_parity_switch_is_one_call_and_skips_repeats():
    fake = FakeD2xx(SimulatedBus([]))
    port = D2xxSerial("X", dll=fake)
    n0 = fake.calls.count("SetData")
    port.parity = serial.PARITY_ODD
    port.parity = serial.PARITY_ODD           # no-op
    port.parity = serial.PARITY_EVEN
    assert fake.calls.count("SetData") - n0 == 2


def test_full_protocol_over_d2xx_backend():
    bus = SimulatedBus([0x40])
    fake = FakeD2xx(bus)
    port = D2xxSerial("X", dll=fake)
    link = McbLink(port, LinkSettings(response_timeout=0.001,
                                      parity_settle=0.0))
    assert link.set_device_address(0x40, 0x4000, 0x100)
    link.send_control(0x4048, 0x00A5)
    assert link.request_monitor(0x4048) == 0x00A5
    assert link.poll_devices(range(0x3E, 0x42)) == [0x40]


def test_choose_backend_rules(monkeypatch):
    class P:                                  # fake list_ports entry
        device, vid = "COM9", 0x0403

    monkeypatch.setattr("serial.tools.list_ports.comports", lambda: [P()])
    monkeypatch.setattr(ftdi_d2xx, "d2xx_available", lambda: True)
    monkeypatch.setattr(ftdi_d2xx, "serial_for_com_port", lambda c: "SN1")
    assert choose_backend("COM9", "auto") == ("d2xx", "SN1")
    assert choose_backend("COM9", "pyserial") == ("pyserial", "")

    P.vid = 0x067B                            # Prolific: no D2XX
    expect = "win32" if sys.platform == "win32" else "pyserial"
    assert choose_backend("COM9", "auto")[0] == expect
    with pytest.raises(serial.SerialException):
        choose_backend("COM9", "d2xx")


def test_backends_listed():
    assert mcb_serial.BACKENDS[0] == "auto"


# %% OPTIONAL HARDWARE TEST (never transmits)
@pytest.mark.skipif(not os.environ.get("PYMCODE_HW_PORT"),
                    reason="set PYMCODE_HW_PORT=COMn to run")
def test_real_ftdi_parity_switch_speed():
    com = os.environ["PYMCODE_HW_PORT"]
    sn = ftdi_d2xx.serial_for_com_port(com)
    if not sn:
        pytest.skip(f"{com} is not a free FTDI device")
    p = D2xxSerial(sn)
    t0 = time.perf_counter()
    for i in range(50):
        p.parity = serial.PARITY_ODD if i % 2 else serial.PARITY_EVEN
    ms = (time.perf_counter() - t0) * 1000 / 50
    p.close()
    assert ms < 6.0, f"{ms:.2f} ms per parity switch"
