#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Benchmark parity-switch cost per serial back end (transmits nothing)
===================================================================
===============================================================================
 Title          : Parity-switch benchmark
 Filename       : bench_parity_switch.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial; FTDI ftd2xx.dll for the D2XX case
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
Every MCB frame needs two parity changes (EVEN for SYN, ODD for the rest),
so the cost of one change dominates transaction time on USB adapters.
This tool opens a port, flips parity N times with each available method
and prints the mean time per change.  **No byte is ever written**, so it is
safe with live hardware attached.

Methods:

pyserial   ``Serial.parity = ...`` (full port reconfiguration).
win32      ``SetCommState`` only, on the same handle (Windows).
d2xx       ``FT_SetDataCharacteristics`` through FTDI's D2XX driver.

USAGE
-----
::

    python tools/bench_parity_switch.py COM1 [N]

REVISION HISTORY (newest first)
-------------------------------
0.0.2  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import sys
import time

import serial
from serial.tools import list_ports

from pymcode.io.ftdi_d2xx import (D2xxSerial, d2xx_available,
                                  serial_for_com_port)
from pymcode.io.win32_fast import FastWin32Serial


# %% BENCH
def per_switch(fn, n: int) -> float:
    """Return mean milliseconds per call of ``fn(parity)``."""
    t0 = time.perf_counter()
    for i in range(n):
        fn(serial.PARITY_ODD if i % 2 else serial.PARITY_EVEN)
    return (time.perf_counter() - t0) * 1000 / n


def main() -> None:
    """Run all available methods on the given port."""
    dev = sys.argv[1] if len(sys.argv) > 1 else "COM1"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    info = next((p for p in list_ports.comports() if p.device == dev), None)

    p = serial.Serial(dev, 57600, parity="E", timeout=0.05)
    print(f"pyserial : {per_switch(lambda x: setattr(p, 'parity', x), n):7.3f}"
          " ms/switch")
    p.close()

    f = FastWin32Serial(dev, 57600)
    print(f"win32    : {per_switch(lambda x: setattr(f, 'parity', x), n):7.3f}"
          " ms/switch")
    f.close()

    if info is not None and info.vid == 0x0403 and d2xx_available():
        sn = serial_for_com_port(dev)
        d = D2xxSerial(serial_number=sn or "", baudrate=57600)
        print(f"           (D2XX serial {sn}, latency timer "
              f"{d.latency_ms} ms)")
        ms = per_switch(lambda x: setattr(d, "parity", x), n)
        print(f"d2xx     : {ms:7.3f} ms/switch")
        d.close()
    else:
        print("d2xx     : not applicable (not an FTDI port or no ftd2xx.dll)")


if __name__ == "__main__":
    main()
