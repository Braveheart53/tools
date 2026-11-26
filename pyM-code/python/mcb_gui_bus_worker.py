# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Bus worker: runs all MCB I/O on its own thread
==============================================
===============================================================================
 Title          : Bus worker
 Filename       : mcb_gui_bus_worker.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : qtpy with PySide6, mcb_serial, mcb_simulator
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
M.EXE ran a single cooperative loop: ``GetEvents()``, menu processing,
``RunCurrentTask()`` - so a slow bus transaction froze the screen.  Here
the GUI thread never touches the serial port.  :class:`BusWorker` lives on
a ``QThread``; the GUI calls its slots through queued signal connections
and receives results back as signals.  Command looping (the Manual panel's
"Loop" mode) is driven by a ``QTimer`` owned by the worker thread.

Transaction records for the on-screen log are pushed into a bounded deque
(:attr:`BusWorker.recent`) that the GUI drains on a timer, so a fast loop
cannot flood the event queue with one signal per transaction.

REVISION HISTORY (newest first)
-------------------------------
0.0.2  2026-11-26  open_link takes LinkSettings; shows the back end in use.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import os

os.environ.setdefault("QT_API", "pyside6")   # qtpy -> PySide6

from collections import deque
from dataclasses import dataclass

from qtpy.QtCore import QObject, QTimer, Signal, Slot

from mcb_datalog import TransactionLogger
from mcb_serial import LinkSettings, McbError, McbLink, Transaction
from mcb_simulator import default_simulator


# %% COMMAND ROW
@dataclass
class ManualCmd:
    """One row of the Manual panel command matrix ("matrix B" in MAN.C).

    Attributes
    ----------
    row : int
        0-based row index.
    write : bool
        True = WRITE (``McbSendCtrl``), False = READ (``McbReqMon``).
    reladdr : int
        Address relative to the device block.
    data : int
        Data to write.
    mask : int
        Mask applied to read data (``datamaskB``).
    next_row : int
        1-based row to run next when looping (``nextB``); 0 = this row.
    """

    row: int
    write: bool
    reladdr: int
    data: int
    mask: int
    next_row: int


# %% WORKER
class BusWorker(QObject):
    """Owns the :class:`McbLink`; every slot runs on the worker thread."""

    # Signals to the GUI.
    opened = Signal(str)            # human-readable link description
    open_failed = Signal(str)       # error text
    closed = Signal()
    init_done = Signal(int, bool)   # (id, success)
    poll_progress = Signal(int)     # ID being tried
    poll_done = Signal(list)        # responding IDs
    cmd_done = Signal(int, bool, int, str)  # (row, ok, data, error)
    loop_stopped = Signal()

    def __init__(self, recent_size: int = 2000):
        super().__init__()
        self.link: McbLink | None = None
        self.logger: TransactionLogger | None = None
        # Bounded buffer of recent transactions for the GUI log view.
        self.recent: deque[Transaction] = deque(maxlen=recent_size)
        self._rows: dict[int, ManualCmd] = {}
        self._cur = 0
        self._blkaddr = 0
        self._timer: QTimer | None = None

    # %%% listener fan-out
    def _listen(self, t: Transaction) -> None:
        """Called by the link after every transaction (worker thread)."""
        self.recent.append(t)
        if self.logger is not None:
            self.logger(t)

    # %%% connection
    @Slot(str, bool, object, object)
    def open_link(self, device: str, simulate: bool, settings: object,
                  logger: object) -> None:
        """Open the real port ``device`` or the simulator.

        ``settings`` is a :class:`LinkSettings` (its ``backend`` chooses
        FTDI D2XX / Win32 / pyserial); ``logger`` a TransactionLogger or
        None.
        """
        self.close_link(emit=False)
        self.logger = logger if isinstance(logger, TransactionLogger) else None
        if not isinstance(settings, LinkSettings):
            settings = LinkSettings()
        try:
            if simulate:
                self.link = McbLink(default_simulator(), settings,
                                    self._listen)
                self.opened.emit("Simulator (all MCB_ID.TXT devices)")
            else:
                self.link = McbLink.open(device, settings, self._listen)
                self.opened.emit(f"{device} @ {settings.baudrate} baud, "
                                 f"back end {self.link.backend}")
        except Exception as e:          # noqa: BLE001 - report any failure
            self.link = None
            self.open_failed.emit(str(e))

    @Slot()
    def close_link(self, emit: bool = True) -> None:
        """Stop any loop and close the link."""
        self.stop_loop()
        if self.link is not None:
            try:
                self.link.close()
            finally:
                self.link = None
        if emit:
            self.closed.emit()

    # %%% device addressing
    @Slot(int, int, int)
    def init_device(self, dev_id: int, blkaddr: int, blklen: int) -> None:
        """``ManInitAddress``: program a SIB's block address/length."""
        ok = bool(self.link and
                  self.link.set_device_address(dev_id, blkaddr, blklen))
        self.init_done.emit(dev_id, ok)

    @Slot()
    def poll(self) -> None:
        """``PollforMCBDevices``: try every ID 0x00..0x7F."""
        if self.link is None:
            self.poll_done.emit([])
            return
        found = self.link.poll_devices(progress=self.poll_progress.emit)
        self.poll_done.emit(found)

    # %%% manual commands
    def _execute(self, cmd: ManualCmd) -> bool:
        """``DoManCmd``: run one command row, emit its result."""
        if self.link is None:
            self.cmd_done.emit(cmd.row, False, 0, "not connected")
            return False
        addr = self._blkaddr + cmd.reladdr
        try:
            if cmd.write:
                self.link.send_control(addr, cmd.data)
                self.cmd_done.emit(cmd.row, True, cmd.data, "")
            else:
                data = self.link.request_monitor(addr) & cmd.mask
                self.cmd_done.emit(cmd.row, True, data, "")
            return True
        except McbError as e:
            self.cmd_done.emit(cmd.row, False, 0, str(e))
            return False

    @Slot(object, int)
    def run_once(self, cmd: ManualCmd, blkaddr: int) -> None:
        """Execute a single command."""
        self._blkaddr = blkaddr
        self._execute(cmd)

    @Slot(object, int, int, int)
    def start_loop(self, rows: dict, start_row: int, blkaddr: int,
                   delay_ms: int) -> None:
        """Run commands repeatedly, following each row's ``next_row``."""
        self.stop_loop(emit=False)
        self._rows = dict(rows)
        self._cur = start_row
        self._blkaddr = blkaddr
        self._timer = QTimer(self)
        self._timer.setInterval(max(0, delay_ms))
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def _tick(self) -> None:
        """One loop step: run current row, advance, stop on failure."""
        cmd = self._rows.get(self._cur)
        if cmd is None or not self._execute(cmd):
            self.stop_loop()
            return
        nxt = cmd.next_row - 1 if cmd.next_row > 0 else cmd.row
        self._cur = nxt if nxt in self._rows else cmd.row

    @Slot()
    def stop_loop(self, emit: bool = True) -> None:
        """Stop command looping."""
        if self._timer is not None:
            self._timer.stop()
            self._timer.deleteLater()
            self._timer = None
            if emit:
                self.loop_stopped.emit()

    @Slot()
    def shutdown(self) -> None:
        """Close everything before the thread quits."""
        self.close_link(emit=False)
        if self.logger is not None:
            self.logger.close()
            self.logger = None
