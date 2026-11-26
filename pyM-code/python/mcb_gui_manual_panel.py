# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Manual panel: direct read/write of any MCB address
==================================================
===============================================================================
 Title          : Manual panel
 Filename       : mcb_gui_manual_panel.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : qtpy with PySide6
 Attribution    : AI-assisted (Claude). Port of MANUAL/MAN.C (J. Downs 1992,
                  K. Finn 1997).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
The legacy Manual panel ("Man~Ual" on the root menu) let a technician
exercise any SIB without a dedicated panel.  This port keeps its parts:

Device block ("matrix A")
    ID byte, block address (automatically ``ID * 0x100`` when the ID
    changes, as in ``ChangeManBlkStat``), block length and an **Init**
    button with status NOT INIT / INIT OK / INIT FAILED.  Changing any of
    them resets the status to NOT INIT.

Poll / Select device
    **Poll bus** tries every ID 0x00..0x7F (``PollforMCBDevices``) and
    lists responders by their MCB_ID.TXT names; choosing one fills in the
    block and initialises it (``SelectMCBDevice``).

Command matrix ("matrix B")
    Eight rows, each READ or WRITE, relative address, data, mask and a
    *next* row.  **Run** executes a row once; with **Loop** enabled the
    commands chain through their *next* rows with a delay between them
    until **Stop** or an error (legacy ``loopen`` / ``nextB`` / ``ldelay``).
    Read results are shown in hex, binary and as SIB A/D volts.

REVISION HISTORY (newest first)
-------------------------------
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import os

os.environ.setdefault("QT_API", "pyside6")   # qtpy -> PySide6

from qtpy.QtCore import QRegularExpression, Qt, Signal
from qtpy.QtGui import QRegularExpressionValidator
from qtpy.QtWidgets import (QCheckBox, QComboBox, QGridLayout, QGroupBox,
                            QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                            QProgressDialog, QPushButton, QSpinBox,
                            QVBoxLayout, QWidget)

from mcb_devctrl import counts_to_volts
from mcb_gui_bus_worker import ManualCmd
from mcb_gui_theme import STATUS_COLOURS
from mcb_device_ids import McbId, describe_id

# %% CONSTANTS
N_ROWS = 8                      #: command rows in the matrix
NOT_INIT, INIT_OK, INIT_FAILED = "NOT INIT", "INIT OK", "INIT FAILED"
_HEX4 = QRegularExpression(r"[0-9A-Fa-f]{1,4}")
_HEX2 = QRegularExpression(r"[0-9A-Fa-f]{1,2}")


# %% HELPERS
def hex_edit(width_chars: int, text: str, two: bool = False) -> QLineEdit:
    """Return a monospace hex entry box."""
    e = QLineEdit(text)
    e.setValidator(QRegularExpressionValidator(_HEX2 if two else _HEX4, e))
    e.setMaxLength(2 if two else 4)
    e.setFixedWidth(10 * width_chars + 16)
    e.setAlignment(Qt.AlignmentFlag.AlignRight)
    f = e.font()
    f.setFamily("Consolas")
    e.setFont(f)
    return e


def hex_value(e: QLineEdit) -> int:
    """Read a hex entry box (empty = 0)."""
    t = e.text().strip()
    return int(t, 16) if t else 0


# %% PANEL
class ManualPanel(QWidget):
    """The Manual panel widget.

    Signals are connected by the main window to :class:`BusWorker` slots,
    so all bus I/O runs off the GUI thread.

    Parameters
    ----------
    devices : list[McbId]
        Every valid line of MCB_ID.TXT (for names in poll results).
    """

    req_init = Signal(int, int, int)          # id, blkaddr, blklen
    req_poll = Signal()
    req_run = Signal(object, int)             # ManualCmd, blkaddr
    req_loop = Signal(object, int, int, int)  # rows, start, blkaddr, delay
    req_stop = Signal()

    def __init__(self, devices: list[McbId], parent: QWidget | None = None):
        super().__init__(parent)
        self.devices = {d.id: d for d in devices}
        self.connected = False
        self._progress: QProgressDialog | None = None
        self._build()
        self._set_status(NOT_INIT)

    # %%% layout
    def _build(self) -> None:
        """Create the widgets."""
        root = QVBoxLayout(self)

        # ---- device block (matrix A) -----------------------------------
        gb = QGroupBox("Device block")
        g = QGridLayout(gb)
        self.id_edit = hex_edit(2, "50", two=True)
        self.blk_edit = hex_edit(4, "5000")
        self.len_edit = hex_edit(4, "100")
        self.init_btn = QPushButton("Init")
        self.status_lbl = QLabel()
        self.name_lbl = QLabel()
        for col, (lab, w) in enumerate((("ID (hex)", self.id_edit),
                                        ("Block addr", self.blk_edit),
                                        ("Block len", self.len_edit))):
            g.addWidget(QLabel(lab), 0, col)
            g.addWidget(w, 1, col)
        self.init_btn.setFixedWidth(90)
        g.addWidget(self.init_btn, 1, 3)
        g.addWidget(self.status_lbl, 1, 4)
        g.setColumnStretch(5, 1)            # keep the controls compact
        g.addWidget(self.name_lbl, 2, 0, 1, 5)

        self.poll_btn = QPushButton("Poll bus")
        self.select_box = QComboBox()
        self.select_box.setEnabled(False)
        self.select_box.setMinimumWidth(320)
        self.select_box.setPlaceholderText("Select device...")
        g.addWidget(self.poll_btn, 3, 0)
        g.addWidget(self.select_box, 3, 1, 1, 5)
        root.addWidget(gb)

        # ---- command matrix (matrix B) ---------------------------------
        gc = QGroupBox("Commands")
        m = QGridLayout(gc)
        heads = ("#", "Type", "Rel addr", "Data", "Mask", "Next", "",
                 "Binary", "Volts", "Result")
        for c, h in enumerate(heads):
            m.addWidget(QLabel(f"<b>{h}</b>"), 0, c)
        self.rows: list[dict] = []
        for r in range(N_ROWS):
            w = {
                "type": QComboBox(),
                "addr": hex_edit(4, f"{r:X}"),
                "data": hex_edit(4, "0"),
                "mask": hex_edit(4, "FFFF"),
                "next": QSpinBox(),
                "run": QPushButton("Run"),
                "bin": QLabel("-"),
                "volts": QLabel("-"),
                "res": QLabel(""),
            }
            w["type"].addItems(["READ", "WRITE"])
            w["next"].setRange(0, N_ROWS)
            w["next"].setValue(r + 1)
            w["next"].setFixedWidth(56)
            w["run"].setFixedWidth(70)
            w["bin"].setFont(self.id_edit.font())
            w["run"].clicked.connect(lambda _=False, i=r: self._run_row(i))
            m.addWidget(QLabel(str(r + 1)), r + 1, 0)
            for c, k in enumerate(("type", "addr", "data", "mask", "next",
                                   "run", "bin", "volts", "res"), start=1):
                m.addWidget(w[k], r + 1, c)
            self.rows.append(w)

        lp = QHBoxLayout()
        self.loop_chk = QCheckBox("Loop (follow Next)")
        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(0, 60000)
        self.delay_spin.setValue(100)
        self.delay_spin.setSuffix(" ms")
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setEnabled(False)
        lp.addWidget(self.loop_chk)
        lp.addWidget(QLabel("Delay"))
        lp.addWidget(self.delay_spin)
        lp.addWidget(self.stop_btn)
        lp.addStretch(1)
        m.addLayout(lp, N_ROWS + 1, 0, 1, len(heads))
        m.setColumnStretch(len(heads) - 1, 1)   # Result column takes slack
        root.addWidget(gc)
        root.addStretch(1)

        # ---- wiring ----------------------------------------------------
        self.id_edit.textEdited.connect(self._id_changed)
        self.blk_edit.textEdited.connect(lambda _: self._set_status(NOT_INIT))
        self.len_edit.textEdited.connect(lambda _: self._set_status(NOT_INIT))
        self.init_btn.clicked.connect(self._init)
        self.poll_btn.clicked.connect(self._poll)
        self.select_box.activated.connect(self._select)
        self.stop_btn.clicked.connect(self.req_stop.emit)
        self._update_name()

    # %%% device block
    def _id_changed(self, _text: str) -> None:
        """``ChangeManBlkStat``: block address follows ID * 0x100."""
        self.blk_edit.setText(f"{hex_value(self.id_edit) * 0x100:04X}")
        self._set_status(NOT_INIT)
        self._update_name()

    def _update_name(self) -> None:
        """Show the MCB_ID.TXT name of the current ID."""
        dev_id = hex_value(self.id_edit)
        d = self.devices.get(dev_id)
        self.name_lbl.setText(
            f"{d.idstring} - {d.description}" if d
            else f"(not in MCB_ID.TXT; range: {describe_id(dev_id)})")

    def _set_status(self, stat: str) -> None:
        """``SetManInitStatus``: show NOT INIT / INIT OK / INIT FAILED."""
        mode = self.window().property("pymcodeTheme") or "light"
        key = {INIT_OK: "ok", INIT_FAILED: "fail"}.get(stat, "idle")
        colour = STATUS_COLOURS[mode][key]
        self.status_lbl.setText(f"<b style='color:{colour}'>{stat}</b>")
        self._status = stat

    def _init(self) -> None:
        """Request ``ManInitAddress``."""
        if not self._require_link():
            return
        self.req_init.emit(hex_value(self.id_edit), hex_value(self.blk_edit),
                           hex_value(self.len_edit))

    def on_init_done(self, dev_id: int, ok: bool) -> None:
        """Slot for :attr:`BusWorker.init_done`."""
        if dev_id == hex_value(self.id_edit):
            self._set_status(INIT_OK if ok else INIT_FAILED)

    # %%% poll / select
    def _poll(self) -> None:
        """Request a bus poll with a progress dialog."""
        if not self._require_link():
            return
        self._progress = QProgressDialog("Polling MCB IDs 00-7F...", None,
                                         0, 0x80, self)
        self._progress.setWindowModality(Qt.WindowModality.WindowModal)
        self._progress.setMinimumDuration(0)
        self.req_poll.emit()

    def on_poll_progress(self, dev_id: int) -> None:
        """Slot for :attr:`BusWorker.poll_progress`."""
        if self._progress is not None:
            self._progress.setValue(dev_id)

    def on_poll_done(self, ids: list) -> None:
        """Slot for :attr:`BusWorker.poll_done`: fill the select box."""
        if self._progress is not None:
            self._progress.close()
            self._progress = None
        self.select_box.clear()
        for i in ids:
            d = self.devices.get(i)
            name = f"{d.idstring} - {d.description}" if d else "(unknown)"
            self.select_box.addItem(f"{i:02X}h  {name}", i)
        self.select_box.setEnabled(bool(ids))
        n = len(ids)
        msg = (f"{n} interface{'s' if n != 1 else ''} responded."
               + ("\nUse 'Select device...' to initialise one." if n else
                  "\nCheck your serial port and connections."))
        if not n:
            self._set_status(NOT_INIT)
        QMessageBox.information(self, "MCB Polling Results", msg)

    def _select(self, index: int) -> None:
        """``SelectMCBDevice``: fill in and initialise the chosen ID."""
        dev_id = self.select_box.itemData(index)
        if dev_id is None:
            return
        self.id_edit.setText(f"{dev_id:02X}")
        self.blk_edit.setText(f"{dev_id * 0x100:04X}")
        self.len_edit.setText("100")
        self._update_name()
        self._init()

    # %%% commands
    def _row_cmd(self, r: int) -> ManualCmd:
        """Build a :class:`ManualCmd` from row ``r``'s widgets."""
        w = self.rows[r]
        return ManualCmd(row=r, write=w["type"].currentIndex() == 1,
                         reladdr=hex_value(w["addr"]),
                         data=hex_value(w["data"]),
                         mask=hex_value(w["mask"]),
                         next_row=w["next"].value())

    def _run_row(self, r: int) -> None:
        """Run row ``r`` once, or start looping from it."""
        if not self._require_link():
            return
        blk = hex_value(self.blk_edit)
        if self.loop_chk.isChecked():
            rows = {i: self._row_cmd(i) for i in range(N_ROWS)}
            self.stop_btn.setEnabled(True)
            self.req_loop.emit(rows, r, blk, self.delay_spin.value())
        else:
            self.req_run.emit(self._row_cmd(r), blk)

    def on_cmd_done(self, row: int, ok: bool, data: int, err: str) -> None:
        """Slot for :attr:`BusWorker.cmd_done`: show the result."""
        w = self.rows[row]
        mode = self.window().property("pymcodeTheme") or "light"
        c = STATUS_COLOURS[mode]["ok" if ok else "fail"]
        if not ok:
            w["res"].setText(f"<span style='color:{c}'>FAIL: {err}</span>")
            return
        if w["type"].currentIndex() == 0:        # READ: show the data
            w["data"].setText(f"{data:04X}")
            w["bin"].setText(f"{data >> 8:08b} {data & 0xFF:08b}")
            w["volts"].setText(f"{counts_to_volts(data):+.3f}")
        w["res"].setText(f"<span style='color:{c}'>OK</span>")

    def on_loop_stopped(self) -> None:
        """Slot for :attr:`BusWorker.loop_stopped`."""
        self.stop_btn.setEnabled(False)

    def _require_link(self) -> bool:
        """Warn and return False when no link is open."""
        if not self.connected:
            QMessageBox.warning(self, "Not connected",
                                "Open a serial port (Options > Serial "
                                "port...) or start the simulator first.")
        return self.connected
