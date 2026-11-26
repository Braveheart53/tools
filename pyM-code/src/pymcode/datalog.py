# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Bounded, background CSV logger for MCB transactions
===================================================
===============================================================================
 Title          : Transaction logger
 Filename       : datalog.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : Standard library only
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
The legacy NEWMODS.TXT asked for "some kind of data logging facility for
all screens".  :class:`TransactionLogger` is attached to
:class:`~pymcode.io.mcb_serial.McbLink` as its listener and writes every
transaction to a CSV file, without ever slowing or blocking the bus:

* The listener only puts the record on a **bounded** queue.  If the disk
  stalls and the queue fills, new records are dropped and counted
  (``dropped``) instead of growing memory without limit during long polls.
* A single daemon thread drains the queue in batches and writes them.
* Files rotate at ``max_bytes`` with ``backups`` old files kept, so disk
  use is bounded too.

CSV columns: ``iso_time, kind, address_hex, data_hex, ok, duration_ms,
error``.

REVISION HISTORY (newest first)
-------------------------------
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import csv
import queue
import threading
from datetime import datetime
from pathlib import Path

from pymcode.io.mcb_serial import Transaction

# %% CONSTANTS
HEADER = ("iso_time", "kind", "address_hex", "data_hex", "ok",
          "duration_ms", "error")


# %% LOGGER
class TransactionLogger:
    """Asynchronous rotating CSV writer.

    Parameters
    ----------
    folder : Path
        Output folder (created if needed).
    max_bytes : int
        Rotate when the current file exceeds this size.
    backups : int
        Rotated files to keep (``mcb_log.1.csv`` ... ``mcb_log.N.csv``).
    queue_size : int
        Maximum records held in memory awaiting the writer.
    """

    def __init__(self, folder: Path, max_bytes: int = 5_000_000,
                 backups: int = 5, queue_size: int = 10_000):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.path = self.folder / "mcb_log.csv"
        self.max_bytes = max_bytes
        self.backups = backups
        self.dropped = 0
        self._q: queue.Queue[Transaction | None] = queue.Queue(queue_size)
        self._thread = threading.Thread(target=self._run, name="mcb-logger",
                                        daemon=True)
        self._thread.start()

    # %%% producer side (called from the bus thread)
    def __call__(self, t: Transaction) -> None:
        """Enqueue a transaction; never blocks."""
        try:
            self._q.put_nowait(t)
        except queue.Full:
            self.dropped += 1

    # %%% consumer side
    def _rotate(self) -> None:
        """Shift ``mcb_log.N.csv`` files and start a new current file."""
        for i in range(self.backups - 1, 0, -1):
            src = self.folder / f"mcb_log.{i}.csv"
            if src.exists():
                src.replace(self.folder / f"mcb_log.{i + 1}.csv")
        if self.path.exists():
            self.path.replace(self.folder / "mcb_log.1.csv")

    def _run(self) -> None:
        """Writer thread: drain the queue in batches until ``None``."""
        while True:
            item = self._q.get()
            batch = [item]
            # Grab whatever else is waiting, up to a modest batch.
            while len(batch) < 500:
                try:
                    batch.append(self._q.get_nowait())
                except queue.Empty:
                    break
            stop = None in batch
            rows = [b for b in batch if b is not None]
            if rows:
                if self.path.exists() and \
                        self.path.stat().st_size > self.max_bytes:
                    self._rotate()
                new = not self.path.exists()
                with self.path.open("a", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    if new:
                        w.writerow(HEADER)
                    for t in rows:
                        w.writerow((
                            datetime.fromtimestamp(t.t).isoformat(
                                timespec="milliseconds"),
                            t.kind,
                            f"{t.address:04X}",
                            "" if t.data is None else f"{t.data:04X}",
                            int(t.ok),
                            f"{t.duration * 1000:.2f}",
                            t.error,
                        ))
            if stop:
                return

    def close(self, timeout: float = 2.0) -> None:
        """Flush pending records and stop the writer thread."""
        try:
            self._q.put(None, timeout=timeout)
        except queue.Full:
            return
        self._thread.join(timeout)
