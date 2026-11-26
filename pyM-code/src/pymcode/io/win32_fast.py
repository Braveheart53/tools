# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
pyserial port with a lightweight parity switch (Windows SetCommState only)
=========================================================================
===============================================================================
 Title          : Fast-parity Win32 serial port
 Filename       : win32_fast.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial >= 3.5 (Windows back end)
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
Setting ``serial.Serial.parity`` makes pyserial rebuild the whole port
configuration: SetCommTimeouts, SetCommMask, GetCommState, SetCommState.
:class:`FastWin32Serial` caches the device control block after opening and
changes parity with a single ``SetCommState`` call, skipping the call
entirely when the parity is already right.  It works with any USB-serial
driver (Prolific, CP210x, CH340, FTDI VCP) and is the fallback when the
FTDI D2XX path (:mod:`pymcode.io.ftdi_d2xx`) is not available.

On other operating systems the class is simply :class:`serial.Serial`.

REVISION HISTORY (newest first)
-------------------------------
0.0.2  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import ctypes
import sys

import serial

# %% IMPLEMENTATION
if sys.platform == "win32":
    from serial import win32

    _PARITY_CODE = {
        serial.PARITY_NONE: win32.NOPARITY,
        serial.PARITY_EVEN: win32.EVENPARITY,
        serial.PARITY_ODD: win32.ODDPARITY,
        serial.PARITY_MARK: win32.MARKPARITY,
        serial.PARITY_SPACE: win32.SPACEPARITY,
    }

    class FastWin32Serial(serial.Serial):
        """:class:`serial.Serial` whose parity change is one SetCommState."""

        _fast_dcb = None

        def open(self) -> None:
            """Open as usual, then cache the device control block."""
            super().open()
            dcb = win32.DCB()
            win32.GetCommState(self._port_handle, ctypes.byref(dcb))
            self._fast_dcb = dcb

        @property
        def parity(self) -> str:
            """Current parity setting (``serial.PARITY_*``)."""
            return self._parity

        @parity.setter
        def parity(self, value: str) -> None:
            if value not in _PARITY_CODE:
                raise ValueError(f"Not a valid parity: {value!r}")
            if not self.is_open or self._fast_dcb is None:
                self._parity = value          # applied when opened
                return
            if value == self._parity:
                return                        # nothing to do
            dcb = self._fast_dcb
            dcb.Parity = _PARITY_CODE[value]
            dcb.fParity = 0 if value == serial.PARITY_NONE else 1
            if not win32.SetCommState(self._port_handle, ctypes.byref(dcb)):
                raise serial.SerialException(
                    f"SetCommState failed: {ctypes.WinError()!r}")
            self._parity = value

else:  # pragma: no cover - non-Windows
    FastWin32Serial = serial.Serial  # type: ignore[misc,assignment]
