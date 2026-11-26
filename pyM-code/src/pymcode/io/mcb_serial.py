# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
NRAO Monitor and Control Bus (MCB) serial link protocol
=======================================================
===============================================================================
 Title          : MCB serial link
 Filename       : mcb_serial.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial >= 3.5; optional FTDI ftd2xx library (0.0.2)
 Attribution    : AI-assisted (Claude). Port of MCBCOMM.C / MCB.H
                  (J. Downs, 1992; W. Grammer, 1998).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
The PC talks to the MCB through an RS-232 port and an RS-232/RS-422
converter at 57 600 baud, 8 data bits, 1 stop bit.  Every transaction is a
five-byte frame whose first byte is sent with EVEN parity and the rest with
ODD parity - the parity flip is how the SIB recognises the start of a
frame::

    byte   parity   control (McbSendCtrl)      monitor (McbReqMon)
    ----   ------   -------------------------  -------------------------
     0     EVEN     SYN  0x16                  SYN  0x16
     1     ODD      addr high | 0x80           addr high (bit 7 clear)
     2     ODD      addr low                   addr low
     3     ODD      data high                  don't care (0x00 sent)
     4     ODD      data low                   don't care (0x00 sent)

    reply           ACK 0x06, then DC1 0x11    ACK 0x06, data high, low

The SIB sends ACK and DC1 with EVEN parity while the PC port is still set
to ODD, so the legacy code *expected* a parity error on them and ignored
it; monitor data arrives with ODD parity and a parity error there was a
real failure.  pyserial does not report per-byte parity errors, so this
implementation accepts the bytes as received (the Windows drivers and the
FTDI/Prolific chips pass them through) and relies on the ACK/DC1 framing
plus optional read-back verification (:meth:`McbLink.command`) to catch
corrupted transfers.

Differences from the DOS original, all deliberate:

* Timeouts are in seconds and configurable.  The legacy code waited
  10 x 1 ms per byte; USB adapters add 1-16 ms of latency (FTDI's default
  latency timer is 16 ms), so the default here is 50 ms.
* RS-422 / RS-485 line side (0.0.4).  The MCB itself is RS-422, so an
  FTDI RS-422 adapter can replace the old RS-232 port plus converter.  A
  4-wire (full-duplex) link behaves exactly like RS-232.  A 2-wire
  (half-duplex RS-485) link returns every byte the PC sends; with
  ``LinkSettings.echo = "auto"`` the first echoed frame is recognised (a
  reply can never start with SYN) and echoes are stripped from then on.
* The port is opened through a selectable back end (:data:`BACKENDS`).
  Parity changes dominate transaction time on USB adapters; measured on
  an FT232R under Windows 10: plain pyserial 14 ms, single SetCommState
  11 ms, FTDI D2XX 2 ms per change.  ``"auto"`` uses D2XX for FTDI
  adapters (and sets the latency timer to 2 ms), the fast Win32 switch for
  other adapters on Windows, and plain pyserial elsewhere.
* After the SYN byte the transmit buffer is drained (``flush``) and a
  short settle delay elapses before the parity is changed, so a USB
  adapter cannot re-frame SYN with the new parity.
* No PIC interrupt masking (``DisableInts``): every transaction instead
  holds a re-entrant lock, so GUI, poll and logger threads can share one
  link safely.
* Errors raise exceptions (:class:`McbError` subclasses) and every
  transaction is reported to an optional listener for logging.

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  RS-422/RS-485 adapters: echo handling (auto/strip/off,
                   McbEchoError) with a clear message when the PC hears
                   its own SYN.
0.0.2  2026-11-26  Serial back ends auto/d2xx/win32/pyserial via
                   choose_backend() and open_port(); LinkSettings gains
                   backend and ftdi_latency_ms.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import IntEnum, IntFlag
from typing import Protocol

import serial

# %% PROTOCOL CONSTANTS (ASCII control characters, MCBCOMM.C / COMM.H)
SYN = 0x16   #: frame start, sent with EVEN parity
ACK = 0x06   #: SIB acknowledge
DC1 = 0x11   #: SIB "command executed" after a control write
CTRL_FLAG = 0x80  #: set in address-high byte for a control (write) frame

#: Legacy default baud rate (``DEF_BAUD``).
DEFAULT_BAUD = 57600

#: Serial back ends, fastest parity switch first (FT232R, Windows 10:
#: d2xx 2.0 ms, win32 11.3 ms, pyserial 14.0 ms per change).
BACKENDS = ("auto", "d2xx", "win32", "pyserial")

# Data masks (MCB.H).
MASK_2BIT = 0x0003
MASK_3BIT = 0x0007
MASK_4BIT = 0x000F
MASK_5BIT = 0x001F
MASK_6BIT = 0x003F
MASK_8BIT = 0x00FF
MASK_12BIT = 0x0FFF
MASK_16BIT = 0xFFFF


class CommandType(IntEnum):
    """MCB command types (``_CONTROL`` / ``_DATA_REQ`` in MCB.H)."""

    CONTROL = 1
    DATA_REQ = 2


class CommandFlags(IntFlag):
    """Command flags (MCB.H).  READBACK implies IS_MASKED."""

    NONE = 0
    READBACK = 0x1
    IS_MASKED = 0x2


class CommandStatus(IntFlag):
    """Command status bits (MCB.H)."""

    NONE = 0
    CMD_OK = 0x01
    CMD_FAIL = 0x02
    READBACK_OK = 0x04
    READBACK_FAIL = 0x08


# %% EXCEPTIONS
class McbError(Exception):
    """Base class for MCB link failures."""


class McbTimeout(McbError):
    """No (or incomplete) reply from the SIB within the timeout."""


class McbProtocolError(McbError):
    """The SIB replied with an unexpected byte."""


class McbReadbackError(McbError):
    """A control write did not read back as written (``READBACK_FAIL``)."""


class McbEchoError(McbProtocolError):
    """The PC received its own frame back (2-wire RS-485 or loopback).

    Raised when echo handling is ``"off"`` and SYN comes back instead of
    ACK, or when an expected echo does not match what was sent.  (0.0.4)
    """


#: Echo handling modes (:attr:`LinkSettings.echo`).  (0.0.4)
ECHO_MODES = ("auto", "strip", "off")


# %% SERIAL INTERFACE
class SerialLike(Protocol):
    """The subset of :class:`serial.Serial` used by :class:`McbLink`.

    :class:`pymcode.io.simulator.SimulatedSerial` implements the same
    interface, so all protocol code can be tested without hardware.
    """

    parity: str
    timeout: float | None

    def write(self, data: bytes) -> int | None: ...
    def read(self, size: int = 1) -> bytes: ...
    def flush(self) -> None: ...
    def reset_input_buffer(self) -> None: ...
    def close(self) -> None: ...


# %% SETTINGS AND RECORDS
@dataclass
class LinkSettings:
    """Tunable link parameters.

    Attributes
    ----------
    baudrate : int
        Line rate; the SIB is fixed at 57 600.
    response_timeout : float
        Seconds to wait for each reply byte (legacy: 10 x 1 ms).
    parity_settle : float
        Seconds between draining SYN and switching to ODD parity
        (legacy ``short_delay()`` = 1 ms).
    backend : str
        Serial back end (see :data:`BACKENDS`): ``"auto"`` picks FTDI D2XX
        for FTDI adapters when the driver library is present, otherwise
        ``"win32"`` on Windows and ``"pyserial"`` elsewhere.
    ftdi_latency_ms : int
        FTDI latency timer applied by the D2XX back end (chip default 16).
    echo : str
        Handling of a link that returns the PC's own bytes (0.0.4):
        ``"auto"`` - recognise an echoed frame on the first transaction and
        strip echoes from then on (RS-232 and 4-wire RS-422 links never
        echo, so this costs nothing there); ``"strip"`` - always expect and
        strip the 5-byte echo (2-wire RS-485); ``"off"`` - never expect
        one, and report an echo as :class:`McbEchoError`.
    """

    baudrate: int = DEFAULT_BAUD
    response_timeout: float = 0.050
    parity_settle: float = 0.002
    backend: str = "auto"
    ftdi_latency_ms: int = 2
    echo: str = "auto"


@dataclass(frozen=True)
class Transaction:
    """One completed bus transaction, passed to the listener for logging."""

    t: float              # time.time() at start
    kind: str             # "W" control write, "R" monitor read
    address: int          # absolute MCB address
    data: int | None      # data written, or data read (None if failed)
    ok: bool              # transaction succeeded
    error: str            # error text ("" on success)
    duration: float       # seconds


@dataclass
class McbCommand:
    """An MCB command (``struct mcbCmd`` in MCB.H).

    Attributes
    ----------
    type : CommandType
        CONTROL (write) or DATA_REQ (read).
    reladdr : int
        Address relative to the device block.
    data : int
        Data to write, or data read back.
    mask : int
        Data mask (read: applied to returned data if IS_MASKED; write:
        applied to the read-back comparison).
    flags : CommandFlags
        READBACK / IS_MASKED.
    rbaddr : int | None
        Read-back address, default ``reladdr``.
    status : CommandStatus
        Filled in by :meth:`McbLink.command`.
    """

    type: CommandType
    reladdr: int
    data: int = 0
    mask: int = MASK_16BIT
    flags: CommandFlags = CommandFlags.NONE
    rbaddr: int | None = None
    status: CommandStatus = field(default=CommandStatus.NONE)


# %% LINK
class McbLink:
    """An MCB connection over one serial port.

    Parameters
    ----------
    port : SerialLike
        An open :class:`serial.Serial` (or the simulator).
    settings : LinkSettings | None
        Link parameters; defaults if ``None``.
    listener : Callable[[Transaction], None] | None
        Called after every transaction (for the logger).  It must be fast
        and must not raise; :class:`pymcode.datalog.TransactionLogger`
        only enqueues the record.

    Notes
    -----
    All public methods are thread-safe: each transaction holds
    :attr:`lock`.  Hold the lock yourself (``with link.lock:``) to make a
    multi-transaction sequence atomic.
    """

    # %%% construction
    def __init__(self, port: SerialLike, settings: LinkSettings | None = None,
                 listener: Callable[[Transaction], None] | None = None):
        self.port = port
        self.settings = settings or LinkSettings()
        self.listener = listener
        #: Back end actually in use ("d2xx", "win32", "pyserial", "sim").
        self.backend = getattr(port, "backend_name", "custom")
        self.lock = threading.RLock()
        # Simple counters shown in the status bar / diagnostics.
        self.n_ok = 0
        self.n_fail = 0
        #: True once the link has been seen to echo our frames (0.0.4).
        self.echo_detected = self.settings.echo == "strip"
        self._frame = b""          # last frame sent (for echo comparison)
        self._pending = b""        # reply bytes read early by echo check

    @classmethod
    def open(cls, device: str, settings: LinkSettings | None = None,
             listener: Callable[[Transaction], None] | None = None
             ) -> McbLink:
        """Open a real serial port and return a link on it.

        Parameters
        ----------
        device : str
            Port name, e.g. ``"COM5"``.

        Raises
        ------
        serial.SerialException
            If the port cannot be opened (or a forced back end is
            unavailable).
        """
        s = settings or LinkSettings()
        port = open_port(device, s)
        link = cls(port, s, listener)
        return link

    def close(self) -> None:
        """Close the underlying port."""
        with self.lock:
            self.port.close()

    # %%% framing helpers
    def _send_frame(self, addr_hi: int, addr_lo: int,
                    d_hi: int, d_lo: int) -> None:
        """Send SYN (EVEN parity) then four bytes (ODD parity)."""
        p = self.port
        p.reset_input_buffer()               # ClearCommInput()
        p.parity = serial.PARITY_EVEN
        p.write(bytes((SYN,)))
        p.flush()                            # SYN fully handed to the UART
        time.sleep(self.settings.parity_settle)   # short_delay()
        p.parity = serial.PARITY_ODD
        body = bytes((addr_hi & 0xFF, addr_lo & 0xFF,
                      d_hi & 0xFF, d_lo & 0xFF))
        p.write(body)
        p.flush()
        self._frame = bytes((SYN,)) + body
        self._pending = b""
        self._consume_echo()

    def _consume_echo(self) -> None:
        """Remove our own echoed frame from the input (0.0.4).

        On a 2-wire RS-485 link every byte the PC sends is also received.
        The echo arrives before the SIB's reply, so it is read and compared
        with :attr:`_frame` here.  In ``"auto"`` mode the first byte decides:
        SYN (16h) can never be a SIB reply (replies start with ACK, 06h), so
        SYN means "echo"; anything else is kept as the start of the reply.
        """
        mode = self.settings.echo
        if mode == "off":
            return
        if self.echo_detected:
            got = self._receive(len(self._frame), "echo of our frame")
            if got != self._frame:
                raise McbEchoError(f"echo mismatch: sent {self._frame.hex()}"
                                   f", got {got.hex()}")
            return
        first = self._receive(1, "ACK")
        if first[0] != SYN:
            self._pending = first           # normal reply, no echo
            return
        rest = self._receive(len(self._frame) - 1, "echo of our frame")
        if first + rest != self._frame:
            raise McbEchoError(f"echo mismatch: sent {self._frame.hex()}, "
                               f"got {(first + rest).hex()}")
        self.echo_detected = True           # strip from now on

    def _receive(self, n: int, what: str) -> bytes:
        """Read exactly ``n`` reply bytes or raise :class:`McbTimeout`.

        Bytes already read by the echo check are returned first.
        """
        self.port.timeout = self.settings.response_timeout
        buf = self._pending[:n]
        self._pending = self._pending[n:]
        while len(buf) < n:
            chunk = self.port.read(n - len(buf))
            if not chunk:
                raise McbTimeout(f"timeout waiting for {what} "
                                 f"({len(buf)}/{n} bytes)")
            buf += chunk
        return buf

    def _expect_ack(self) -> None:
        """Read the ACK byte; explain an echoed SYN if one arrives instead."""
        ack = self._receive(1, "ACK")[0]
        if ack == ACK:
            return
        if ack == SYN:
            raise McbEchoError(
                "expected ACK, got 0x16 (our own SYN): the link echoes the "
                "PC's bytes - 2-wire RS-485 or a loopback. Use 4-wire RS-422 "
                "or set echo handling to 'auto'/'strip'.")
        raise McbProtocolError(f"expected ACK, got 0x{ack:02X}")

    def _report(self, t0: float, kind: str, addr: int, data: int | None,
                err: Exception | None) -> None:
        """Update counters and notify the listener."""
        if err is None:
            self.n_ok += 1
        else:
            self.n_fail += 1
        if self.listener is not None:
            self.listener(Transaction(t0, kind, addr, data, err is None,
                                      "" if err is None else str(err),
                                      time.time() - t0))

    # %%% primitive transactions
    def send_control(self, addr: int, data: int) -> None:
        """Write a 16-bit control word (``McbSendCtrl``).

        Parameters
        ----------
        addr : int
            Absolute MCB address (0x0000..0x7FFF).
        data : int
            16-bit data word.

        Raises
        ------
        McbTimeout, McbProtocolError
            If ACK/DC1 do not arrive as expected.
        """
        t0 = time.time()
        err: Exception | None = None
        with self.lock:
            try:
                self._send_frame((addr >> 8) | CTRL_FLAG, addr,
                                 data >> 8, data)
                self._expect_ack()
                dc1 = self._receive(1, "DC1")[0]
                if dc1 != DC1:
                    raise McbProtocolError(f"expected DC1, got 0x{dc1:02X}")
            except (McbError, serial.SerialException) as e:
                err = e
            finally:
                self._report(t0, "W", addr, data & 0xFFFF, err)
        if err is not None:
            raise err if isinstance(err, McbError) else McbError(str(err))

    def request_monitor(self, addr: int) -> int:
        """Read a 16-bit monitor word (``McbReqMon``).

        Parameters
        ----------
        addr : int
            Absolute MCB address (0x0000..0x7FFF).

        Returns
        -------
        int
            The 16-bit word, high byte first on the wire.
        """
        t0 = time.time()
        err: Exception | None = None
        value: int | None = None
        with self.lock:
            try:
                self._send_frame((addr >> 8) & 0x7F, addr, 0, 0)
                self._expect_ack()
                hi, lo = self._receive(2, "monitor data")
                value = (hi << 8) | lo
            except (McbError, serial.SerialException) as e:
                err = e
            finally:
                self._report(t0, "R", addr, value, err)
        if err is not None:
            raise err if isinstance(err, McbError) else McbError(str(err))
        return value  # type: ignore[return-value]

    # %%% device addressing
    def set_device_address(self, dev_id: int, blkaddr: int,
                           blklen: int = 0x100) -> bool:
        """Program a SIB's block address and length (``McbSetDeviceAddr``).

        The SIB with ID byte ``dev_id`` owns two set-up registers at
        absolute addresses ``2*id`` (block length) and ``2*id + 1`` (block
        start).  Both are written and read back.

        Returns
        -------
        bool
            True if both registers read back correctly (device present).
        """
        reg = (dev_id & 0xFF) * 2
        with self.lock:
            try:
                # The legacy code ignored the write results and relied on
                # the read-back; do the same so a missing ACK reads False.
                for addr, val in ((reg + 1, blkaddr), (reg, blklen)):
                    try:
                        self.send_control(addr, val)
                    except McbError:
                        pass
                return (self.request_monitor(reg + 1) == blkaddr
                        and self.request_monitor(reg) == blklen)
            except McbError:
                return False

    def poll_devices(self, ids: range = range(0x80),
                     progress: Callable[[int], None] | None = None
                     ) -> list[int]:
        """Find responding SIBs (``PollforMCBDevices`` in MAN.C).

        Each ID is initialised with block ``id * 0x100``, length 0x100.

        Parameters
        ----------
        ids : range
            IDs to try (legacy: 0x00..0x7F).
        progress : Callable[[int], None] | None
            Called with each ID before it is tried.

        Returns
        -------
        list[int]
            IDs that responded.
        """
        found: list[int] = []
        for i in ids:
            if progress is not None:
                progress(i)
            if self.set_device_address(i, i * 0x100, 0x100):
                found.append(i)
        return found

    # %%% structured command
    def command(self, cmd: McbCommand, blkaddr: int) -> CommandStatus:
        """Execute an :class:`McbCommand` relative to a block (``McbCommand``).

        CONTROL: write ``cmd.data``; if READBACK, read ``rbaddr`` back and
        compare under ``cmd.mask``.  DATA_REQ: read into ``cmd.data`` and
        apply ``cmd.mask`` if IS_MASKED.

        Returns
        -------
        CommandStatus
            Also stored in ``cmd.status``.

        Raises
        ------
        McbError
            On any failure (``cmd.status`` says which kind).
        """
        if cmd.type == CommandType.CONTROL:
            try:
                self.send_control(blkaddr + cmd.reladdr, cmd.data)
            except McbError:
                cmd.status = CommandStatus.CMD_FAIL
                raise
            cmd.status = CommandStatus.CMD_OK
            if cmd.flags & CommandFlags.READBACK:
                rb = cmd.reladdr if cmd.rbaddr is None else cmd.rbaddr
                try:
                    rdata = self.request_monitor(blkaddr + rb) & cmd.mask
                except McbError:
                    cmd.status = CommandStatus.READBACK_FAIL
                    raise
                if rdata != (cmd.data & cmd.mask):
                    cmd.status = CommandStatus.READBACK_FAIL
                    raise McbReadbackError(
                        f"read back 0x{rdata:04X}, wrote "
                        f"0x{cmd.data & cmd.mask:04X} (mask 0x{cmd.mask:04X})")
                cmd.status |= CommandStatus.READBACK_OK
        elif cmd.type == CommandType.DATA_REQ:
            try:
                cmd.data = self.request_monitor(blkaddr + cmd.reladdr)
            except McbError:
                cmd.status = CommandStatus.CMD_FAIL
                raise
            if cmd.flags & CommandFlags.IS_MASKED:
                cmd.data &= cmd.mask
            cmd.status = CommandStatus.CMD_OK
        else:
            cmd.status = CommandStatus.CMD_FAIL
            raise McbError(f"unknown command type {cmd.type!r}")
        return cmd.status


def choose_backend(device: str, requested: str = "auto") -> tuple[str, str]:
    """Decide which back end opens ``device``.

    Parameters
    ----------
    device : str
        Port name, e.g. ``"COM1"``.
    requested : str
        One of :data:`BACKENDS`.

    Returns
    -------
    tuple[str, str]
        ``(backend, d2xx_serial)``; the serial is ``""`` unless D2XX.
    """
    from pymcode.io import ftdi_d2xx
    from serial.tools import list_ports

    if requested in ("d2xx", "auto"):
        info = next((p for p in list_ports.comports()
                     if p.device.upper() == device.upper()), None)
        is_ftdi = info is not None and info.vid == 0x0403
        if is_ftdi and ftdi_d2xx.d2xx_available():
            sn = ftdi_d2xx.serial_for_com_port(device)
            if sn:
                return "d2xx", sn
        if requested == "d2xx":
            raise serial.SerialException(
                f"{device}: FTDI D2XX back end not available (not an FTDI "
                "adapter, ftd2xx library missing, or port in use)")
    if requested in ("win32", "auto") and sys.platform == "win32":
        return "win32", ""
    return "pyserial", ""


def open_port(device: str, s: LinkSettings) -> SerialLike:
    """Open ``device`` with the back end chosen by :func:`choose_backend`.

    The returned object carries a ``backend_name`` attribute.
    """
    backend, sn = choose_backend(device, s.backend)
    if backend == "d2xx":
        from pymcode.io.ftdi_d2xx import D2xxSerial
        port = D2xxSerial(serial_number=sn, baudrate=s.baudrate,
                          parity=serial.PARITY_EVEN,
                          timeout=s.response_timeout,
                          latency_ms=s.ftdi_latency_ms)
    else:
        if backend == "win32":
            from pymcode.io.win32_fast import FastWin32Serial as cls_
        else:
            cls_ = serial.Serial
        port = cls_(
            port=device,
            baudrate=s.baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_EVEN,
            stopbits=serial.STOPBITS_ONE,
            timeout=s.response_timeout,
            write_timeout=1.0,
            xonxoff=False,      # DC1 is XON: software flow control MUST be off
            rtscts=False,
            dsrdtr=False,
        )
    port.backend_name = backend
    return port


def command_error_text(status: CommandStatus) -> str:
    """Return the legacy error string for a status (``GetMcbCmdErrStr``)."""
    if status & CommandStatus.CMD_FAIL:
        return "MCB Command Fail"
    if status & CommandStatus.READBACK_FAIL:
        return "MCB Readback Fail"
    return ""
