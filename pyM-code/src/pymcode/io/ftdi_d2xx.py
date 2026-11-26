# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
FTDI D2XX serial back end (fast parity switching for FTDI adapters)
==================================================================
===============================================================================
 Title          : FTDI D2XX back end
 Filename       : ftdi_d2xx.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : FTDI D2XX driver library (ftd2xx.dll on Windows, installed
                  with FTDI's CDM driver package; libftd2xx.so / .dylib
                  elsewhere).  Accessed with ctypes: no Python package needed.
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
The MCB protocol switches parity twice in every frame.  Through the
Windows COM-port (VCP) driver each switch is a full port reconfiguration,
measured at about 12 ms on an FT232R.  FTDI's own D2XX API changes the
line format with one USB control request (``FT_SetDataCharacteristics``),
and also lets the program shorten the chip's **latency timer** (default
16 ms) so replies reach the PC sooner.

:class:`D2xxSerial` exposes the same small interface as
:class:`serial.Serial` that :class:`~pymcode.io.mcb_serial.McbLink` uses
(``parity``, ``timeout``, ``write``, ``read``, ``flush``,
``reset_input_buffer``, ``close``), so the protocol code is unchanged.

Notes
-----
* The device is opened by USB serial number (as shown by
  ``python -m pymcode --list-ports``), so the COM number does not matter.
  The COM port must not be open in another program at the same time.
* The latency-timer change is a run-time setting held by the chip until it
  is unplugged; nothing is written to the adapter's EEPROM.
* ``dll`` may be injected for testing (see ``tests/test_d2xx.py``).

REVISION HISTORY (newest first)
-------------------------------
0.0.2  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import ctypes
import sys
import time
from ctypes import (byref, c_char_p, c_ubyte, c_ulong, c_void_p,
                    create_string_buffer)

import serial

# %% D2XX CONSTANTS (ftd2xx.h)
FT_OK = 0
FT_OPEN_BY_SERIAL_NUMBER = 1
FT_OPEN_BY_DESCRIPTION = 2
FT_BITS_8 = 8
FT_STOP_BITS_1 = 0
FT_PARITY = {
    serial.PARITY_NONE: 0,
    serial.PARITY_ODD: 1,
    serial.PARITY_EVEN: 2,
    serial.PARITY_MARK: 3,
    serial.PARITY_SPACE: 4,
}
FT_FLOW_NONE = 0x0000
FT_PURGE_RX = 1
FT_PURGE_TX = 2

#: ``FT_STATUS`` codes worth naming in error messages.
FT_STATUS_TEXT = {
    1: "FT_INVALID_HANDLE", 2: "FT_DEVICE_NOT_FOUND",
    3: "FT_DEVICE_NOT_OPENED", 4: "FT_IO_ERROR",
    5: "FT_INSUFFICIENT_RESOURCES", 6: "FT_INVALID_PARAMETER",
    7: "FT_INVALID_BAUD_RATE",
}

#: Default latency timer for MCB use (ms).  1-2 ms suits short replies.
DEFAULT_LATENCY_MS = 2


# %% LIBRARY LOADING
_dll_cache: object | None = None


def load_d2xx():
    """Load and return the D2XX library (cached).

    Raises
    ------
    OSError
        If the library is not installed.
    """
    global _dll_cache
    if _dll_cache is None:
        if sys.platform == "win32":
            _dll_cache = ctypes.WinDLL("ftd2xx.dll")      # stdcall
        elif sys.platform == "darwin":
            _dll_cache = ctypes.CDLL("libftd2xx.dylib")
        else:
            _dll_cache = ctypes.CDLL("libftd2xx.so")
    return _dll_cache


def d2xx_available() -> bool:
    """True if the D2XX library can be loaded."""
    try:
        load_d2xx()
        return True
    except OSError:
        return False


class D2xxError(serial.SerialException):
    """A D2XX call returned an error status."""


# %% DEVICE DISCOVERY
def list_d2xx_devices(dll=None) -> list[dict]:
    """List FTDI devices known to D2XX.

    Each entry has ``index``, ``serial`` (the FTDI EEPROM serial number,
    e.g. ``"A101OB6Z"``), ``description``, ``id`` (VID<<16 | PID),
    ``opened`` (already in use) and ``com`` (``"COMn"`` or ``""``).

    Windows note: pyserial may report a different "serial number" for the
    same adapter (the Windows device-instance suffix), so devices are
    matched to COM ports with ``FT_GetComPortNumber`` instead.
    """
    d = dll if dll is not None else load_d2xx()
    n = c_ulong()
    if d.FT_CreateDeviceInfoList(byref(n)) != FT_OK:
        return []
    out: list[dict] = []
    for i in range(n.value):
        flags, typ, dev_id, loc = c_ulong(), c_ulong(), c_ulong(), c_ulong()
        sn, desc, h = create_string_buffer(16), create_string_buffer(64), \
            c_void_p()
        if d.FT_GetDeviceInfoDetail(i, byref(flags), byref(typ),
                                    byref(dev_id), byref(loc), sn, desc,
                                    byref(h)) != FT_OK:
            continue
        entry = {"index": i, "serial": sn.value.decode(errors="replace"),
                 "description": desc.value.decode(errors="replace"),
                 "id": dev_id.value, "opened": bool(flags.value & 1),
                 "com": ""}
        # Ask the driver which COM port this device is (only if not busy).
        if not entry["opened"] and hasattr(d, "FT_GetComPortNumber"):
            hh = c_void_p()
            if d.FT_Open(i, byref(hh)) == FT_OK:
                num = ctypes.c_long(-1)
                if d.FT_GetComPortNumber(hh, byref(num)) == FT_OK \
                        and num.value > 0:
                    entry["com"] = f"COM{num.value}"
                d.FT_Close(hh)
        out.append(entry)
    return out


def serial_for_com_port(com: str, dll=None) -> str | None:
    """Return the D2XX serial number of the FTDI device behind ``com``."""
    for e in list_d2xx_devices(dll):
        if e["com"].upper() == com.upper():
            return e["serial"]
    return None


# %% PORT
class D2xxSerial:
    """FTDI adapter driven through D2XX, with a pyserial-like interface.

    Parameters
    ----------
    serial_number : str
        USB serial number of the adapter (``""`` opens the first device).
    baudrate : int
        Line rate (57 600 for the MCB).
    parity : str
        Initial parity (``serial.PARITY_*``).
    timeout : float | None
        Read timeout in seconds.
    latency_ms : int | None
        Latency timer to set (1-255 ms); ``None`` leaves the chip's value.
    dll : object | None
        Library object to use instead of :func:`load_d2xx` (tests).
    """

    # %%% construction
    def __init__(self, serial_number: str = "", baudrate: int = 57600,
                 parity: str = serial.PARITY_EVEN,
                 timeout: float | None = 0.05,
                 latency_ms: int | None = DEFAULT_LATENCY_MS,
                 dll=None):
        self._d = dll if dll is not None else load_d2xx()
        self._h = c_void_p()
        self.port = f"D2XX:{serial_number or 'first'}"
        self.baudrate = baudrate
        self._parity = parity
        self._timeout = timeout
        self.latency_ms = latency_ms
        self.is_open = False
        self._open(serial_number)

    def _check(self, status: int, what: str) -> None:
        """Raise :class:`D2xxError` unless ``status`` is FT_OK."""
        if status != FT_OK:
            name = FT_STATUS_TEXT.get(status, f"status {status}")
            raise D2xxError(f"{what} failed: {name}")

    def _open(self, serial_number: str) -> None:
        """Open the device and apply MCB line settings."""
        d = self._d
        if serial_number:
            self._check(d.FT_OpenEx(c_char_p(serial_number.encode()),
                                    c_ulong(FT_OPEN_BY_SERIAL_NUMBER),
                                    byref(self._h)), "FT_OpenEx")
        else:
            self._check(d.FT_Open(0, byref(self._h)), "FT_Open")
        self.is_open = True
        try:
            self._check(d.FT_ResetDevice(self._h), "FT_ResetDevice")
            self._check(d.FT_SetBaudRate(self._h, c_ulong(self.baudrate)),
                        "FT_SetBaudRate")
            self._set_line(self._parity)
            # No hardware or XON/XOFF flow control: DC1 (XON) is data here.
            self._check(d.FT_SetFlowControl(self._h, FT_FLOW_NONE, c_ubyte(0),
                                            c_ubyte(0)), "FT_SetFlowControl")
            if self.latency_ms is not None:
                self._check(d.FT_SetLatencyTimer(
                    self._h, c_ubyte(max(1, min(255, self.latency_ms)))),
                    "FT_SetLatencyTimer")
            self._apply_timeouts()
            self._check(d.FT_Purge(self._h, c_ulong(FT_PURGE_RX
                                                    | FT_PURGE_TX)),
                        "FT_Purge")
        except D2xxError:
            self.close()
            raise

    # %%% settings
    def _set_line(self, parity: str) -> None:
        """One USB control request: 8 data bits, 1 stop bit, ``parity``."""
        self._check(self._d.FT_SetDataCharacteristics(
            self._h, c_ubyte(FT_BITS_8), c_ubyte(FT_STOP_BITS_1),
            c_ubyte(FT_PARITY[parity])), "FT_SetDataCharacteristics")

    def _apply_timeouts(self) -> None:
        """Push read/write timeouts (ms) to the driver."""
        rd = 0 if self._timeout is None else max(1, int(self._timeout * 1000))
        self._check(self._d.FT_SetTimeouts(self._h, c_ulong(rd),
                                           c_ulong(1000)), "FT_SetTimeouts")

    @property
    def parity(self) -> str:
        """Current parity; setting it is a single fast D2XX call."""
        return self._parity

    @parity.setter
    def parity(self, value: str) -> None:
        if value not in FT_PARITY:
            raise ValueError(f"Not a valid parity: {value!r}")
        if value != self._parity and self.is_open:
            self._set_line(value)
        self._parity = value

    @property
    def timeout(self) -> float | None:
        """Read timeout in seconds."""
        return self._timeout

    @timeout.setter
    def timeout(self, value: float | None) -> None:
        if value != self._timeout:
            self._timeout = value
            if self.is_open:
                self._apply_timeouts()

    # %%% I/O
    def write(self, data: bytes) -> int:
        """Queue bytes for transmission; returns the count written."""
        buf = create_string_buffer(bytes(data), len(data))
        n = c_ulong()
        self._check(self._d.FT_Write(self._h, buf, c_ulong(len(data)),
                                     byref(n)), "FT_Write")
        return n.value

    def read(self, size: int = 1) -> bytes:
        """Read up to ``size`` bytes, waiting at most :attr:`timeout`."""
        buf = create_string_buffer(size)
        n = c_ulong()
        self._check(self._d.FT_Read(self._h, buf, c_ulong(size), byref(n)),
                    "FT_Read")
        return buf.raw[:n.value]

    def flush(self) -> None:
        """Wait (up to 100 ms) until the driver's transmit queue is empty."""
        rx, tx, ev = c_ulong(), c_ulong(), c_ulong()
        end = time.perf_counter() + 0.1
        while time.perf_counter() < end:
            self._check(self._d.FT_GetStatus(self._h, byref(rx), byref(tx),
                                             byref(ev)), "FT_GetStatus")
            if tx.value == 0:
                return

    def reset_input_buffer(self) -> None:
        """Discard received bytes."""
        self._check(self._d.FT_Purge(self._h, c_ulong(FT_PURGE_RX)),
                    "FT_Purge")

    @property
    def in_waiting(self) -> int:
        """Bytes waiting in the receive queue."""
        n = c_ulong()
        self._check(self._d.FT_GetQueueStatus(self._h, byref(n)),
                    "FT_GetQueueStatus")
        return n.value

    def close(self) -> None:
        """Close the device (safe to call twice)."""
        if self.is_open:
            self._d.FT_Close(self._h)
            self.is_open = False
