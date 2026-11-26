# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
In-memory MCB / SIB simulator with a pyserial-compatible interface
=================================================================
===============================================================================
 Title          : MCB bus simulator
 Filename       : simulator.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial (constants only)
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
:class:`SimulatedSerial` looks like an open :class:`serial.Serial` to
:class:`pymcode.io.mcb_serial.McbLink`, but behind it sits a model of the
MCB with any number of Standard Interface Boards.  It decodes the real
five-byte frames - including the EVEN/ODD parity rule, so a frame sent
with the wrong parity is ignored exactly as a SIB would ignore it - and
answers with ACK/DC1 or monitor data.  This lets the protocol, device and
GUI layers run and be tested with no hardware attached.

Model of each SIB:

* Set-up registers at absolute ``2*id`` (block length) and ``2*id + 1``
  (block start) for every present ID.
* Once the start and length are programmed, the SIB answers every address
  in ``[start, start + length)``.
* Control writes are stored per absolute address and read back unchanged
  (read-after-write verify works).
* Unwritten addresses with relative offset < 0x40 (the analog monitor
  range used by every legacy device class) return a slowly varying,
  left-justified 12-bit A/D value; others read 0.

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  echo=True models a 2-wire RS-485 link.
0.0.2  2026-11-26  backend_name = 'sim'.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import math
import threading
import time
from collections import deque

import serial

from pymcode.io.mcb_serial import ACK, CTRL_FLAG, DC1, SYN

# %% CONSTANTS
#: Relative addresses below this are treated as analog monitor channels.
ANALOG_LIMIT = 0x40


# %% SIB MODEL
class SimulatedBus:
    """State of a simulated MCB with several SIBs.

    Parameters
    ----------
    present_ids : iterable of int
        ID bytes of the SIBs that exist on the bus.
    """

    def __init__(self, present_ids=()):
        self.present: set[int] = set(int(i) for i in present_ids)
        self.blk_start: dict[int, int] = {}
        self.blk_len: dict[int, int] = {}
        self.regs: dict[int, int] = {}
        self.lock = threading.Lock()
        self.t0 = time.monotonic()

    # %%% decoding
    def _owner(self, addr: int) -> int | None:
        """Return the ID of the SIB answering ``addr`` (None if nobody)."""
        if addr < 0x100:
            dev = addr // 2
            return dev if dev in self.present else None
        for dev in self.present:
            start, length = self.blk_start.get(dev), self.blk_len.get(dev)
            if start is not None and length and start <= addr < start + length:
                return dev
        return None

    def _analog(self, dev: int, rel: int) -> int:
        """Synthesise a left-justified 12-bit A/D reading (about +-5 V)."""
        t = time.monotonic() - self.t0
        volts = 5.0 * math.sin(0.2 * t + 0.7 * rel + dev)
        counts = int(round(volts / 4.885187851e-3)) & 0x0FFF
        return counts << 4

    # %%% transactions
    def control(self, addr: int, data: int) -> bool:
        """Apply a control write; return True if a SIB acknowledged."""
        with self.lock:
            dev = self._owner(addr)
            if dev is None:
                return False
            if addr < 0x100:
                if addr % 2:
                    self.blk_start[dev] = data
                else:
                    self.blk_len[dev] = data
            self.regs[addr] = data & 0xFFFF
            return True

    def monitor(self, addr: int) -> int | None:
        """Return the monitor word at ``addr`` (None if nobody answers)."""
        with self.lock:
            dev = self._owner(addr)
            if dev is None:
                return None
            if addr in self.regs:
                return self.regs[addr]
            start = self.blk_start.get(dev, 0)
            rel = addr - start
            if addr >= 0x100 and rel < ANALOG_LIMIT:
                return self._analog(dev, rel)
            return 0


# %% SERIAL FRONT END
class SimulatedSerial:
    """A pyserial-like port connected to a :class:`SimulatedBus`.

    Only the attributes and methods used by :class:`McbLink` exist.

    Parameters
    ----------
    bus : SimulatedBus
        The bus model to answer from.
    latency : float
        Optional delay (s) before each reply becomes readable, to mimic a
        USB adapter's latency timer.
    echo : bool
        Model a 2-wire RS-485 link: every byte written is also received,
        ahead of the SIB's reply (0.0.4).
    """

    def __init__(self, bus: SimulatedBus, latency: float = 0.0,
                 echo: bool = False):
        self.bus = bus
        self.latency = latency
        self.echo = echo
        self.parity = serial.PARITY_EVEN
        self.timeout: float | None = 0.05
        self.is_open = True
        self.port = "SIM"
        self.backend_name = "sim"
        self._frame: list[int] = []
        self._rx: deque[int] = deque()
        self._ready_at = 0.0

    # %%% pyserial API
    def write(self, data: bytes) -> int:
        """Accept bytes from the PC; each is tagged with current parity."""
        for b in data:
            if self.echo:
                self._rx.append(b)          # half-duplex: we hear ourselves
            self._byte(b, self.parity)
        return len(data)

    def read(self, size: int = 1) -> bytes:
        """Return up to ``size`` reply bytes (b"" if none = timeout)."""
        if self.latency and time.monotonic() < self._ready_at:
            time.sleep(min(self._ready_at - time.monotonic(),
                           self.timeout or 0))
        out = bytearray()
        while self._rx and len(out) < size:
            out.append(self._rx.popleft())
        return bytes(out)

    def flush(self) -> None:
        """Nothing is buffered on the transmit side."""

    def reset_input_buffer(self) -> None:
        """Discard pending reply bytes."""
        self._rx.clear()

    def close(self) -> None:
        """Mark the port closed."""
        self.is_open = False

    # %%% frame decoder
    def _byte(self, b: int, parity: str) -> None:
        """Run one received byte through the SIB frame decoder."""
        if parity == serial.PARITY_EVEN:
            # Only an EVEN-parity SYN starts a frame; anything else resets.
            self._frame = [b] if b == SYN else []
            return
        if not self._frame:
            return                      # ODD byte with no frame: ignore
        self._frame.append(b)
        if len(self._frame) == 5:
            _, ah, al, dh, dl = self._frame
            self._frame = []
            self._execute(ah, al, dh, dl)

    def _execute(self, ah: int, al: int, dh: int, dl: int) -> None:
        """Answer one complete frame."""
        addr = ((ah & 0x7F) << 8) | al
        if ah & CTRL_FLAG:
            if self.bus.control(addr, (dh << 8) | dl):
                self._rx.extend((ACK, DC1))
        else:
            word = self.bus.monitor(addr)
            if word is not None:
                self._rx.extend((ACK, word >> 8, word & 0xFF))
        self._ready_at = time.monotonic() + self.latency


def default_simulator(ids=None) -> SimulatedSerial:
    """Return a simulator populated with the devices M.EXE drives.

    Parameters
    ----------
    ids : iterable of int | None
        Present IDs; default is every ID in the packaged MCB_ID.TXT.
    """
    if ids is None:
        from pymcode.tables.device_ids import load_id_file
        ids = [e.id for e in load_id_file()[0]]
    return SimulatedSerial(SimulatedBus(ids))
