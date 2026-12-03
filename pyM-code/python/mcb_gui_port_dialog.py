# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Options > Serial port dialog
============================
===============================================================================
 Title          : Serial port dialog
 Filename       : mcb_gui_port_dialog.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : qtpy with PySide6, pyserial
 Attribution    : AI-assisted (Claude). Replaces OPTIONS/MOPT.CPP.
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
Lists every serial port with its USB VID:PID and recognised adapter
(best candidates first), lets the user pick one or the simulator, and
edit the link timing.  The legacy Options task only offered COM1-COM4.

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  Link column (RS-232/422/485), line-type override per
                   adapter, echo handling choice.
0.0.2  2026-11-26  Back-end and FTDI latency controls.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import os

os.environ.setdefault("QT_API", "pyside6")   # qtpy -> PySide6

from qtpy.QtWidgets import (QAbstractItemView, QDialog, QDialogButtonBox,
                            QDoubleSpinBox, QFormLayout, QHBoxLayout,
                            QPushButton, QTableWidget, QTableWidgetItem,
                            QVBoxLayout, QCheckBox, QHeaderView, QComboBox,
                            QSpinBox)

from mcb_config import AppConfig
from mcb_ports import PortInfo, list_serial_ports

SIM_ROW_TEXT = "SIMULATOR"

#: Back-end choices shown in the dialog (config key, label).
BACKEND_LABELS = (
    ("auto", "Automatic (FTDI D2XX when possible)"),
    ("d2xx", "FTDI D2XX driver (FTDI adapters only)"),
    ("win32", "Windows COM port, fast parity switch"),
    ("pyserial", "Plain pyserial (0.0.1 behaviour)"),
)

#: Line-type choices (config ``port_media`` value, label).  (0.0.4)
MEDIUM_LABELS = (
    ("?", "As reported by the adapter"),
    ("rs232", "RS-232 (needs an RS-232/RS-422 converter to the MCB)"),
    ("rs422", "RS-422, 4-wire full duplex (direct to the MCB)"),
    ("rs485", "RS-485, 2-wire half duplex (echo is stripped)"),
)

#: Echo handling choices (config ``echo`` value, label).  (0.0.4)
ECHO_LABELS = (
    ("auto", "Automatic (detect and strip an echo)"),
    ("strip", "Always strip a 5-byte echo (2-wire RS-485)"),
    ("off", "Never expect an echo (report it as an error)"),
)


# %% DIALOG
class PortDialog(QDialog):
    """Choose the MCB serial port and link timing.

    After ``exec()`` returns ``Accepted`` read :attr:`chosen`
    (``PortInfo`` or ``None`` for the simulator) and :attr:`simulate`.
    """

    def __init__(self, cfg: AppConfig, simulate: bool, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Serial port")
        self.cfg = cfg
        self.ports: list[PortInfo] = []
        self.chosen: PortInfo | None = None
        self.simulate = simulate

        lay = QVBoxLayout(self)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Device", "VID:PID", "Link", "Adapter", "Description",
             "Serial no."])
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)
        lay.addWidget(self.table)
        self.table.itemSelectionChanged.connect(self._show_medium)

        row = QHBoxLayout()
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh)
        self.sim_chk = QCheckBox("Use simulator (no hardware)")
        self.sim_chk.setChecked(simulate)
        row.addWidget(refresh)
        row.addWidget(self.sim_chk)
        row.addStretch(1)
        lay.addLayout(row)

        form = QFormLayout()
        self.timeout = QDoubleSpinBox()
        self.timeout.setRange(1, 1000)
        self.timeout.setSuffix(" ms")
        self.timeout.setValue(cfg.response_timeout * 1000)
        self.timeout.setToolTip("Wait per reply byte. Legacy DOS value was "
                                "about 10 ms; USB adapters need more.")
        self.settle = QDoubleSpinBox()
        self.settle.setRange(0, 50)
        self.settle.setDecimals(1)
        self.settle.setSuffix(" ms")
        self.settle.setValue(cfg.parity_settle * 1000)
        self.settle.setToolTip("Delay after SYN before switching to ODD "
                               "parity (legacy short_delay = 1 ms).")
        self.backend = QComboBox()
        for key, text in BACKEND_LABELS:
            self.backend.addItem(text, key)
        self.backend.setCurrentIndex(
            max(0, self.backend.findData(cfg.backend)))
        self.backend.setToolTip("How parity is switched each frame. FTDI "
                                "D2XX is about 7x faster than the COM-port "
                                "driver on FTDI adapters.")
        self.latency = QSpinBox()
        self.latency.setRange(1, 255)
        self.latency.setSuffix(" ms")
        self.latency.setValue(cfg.ftdi_latency_ms)
        self.latency.setToolTip("FTDI latency timer used by the D2XX back "
                                "end (chip default 16 ms). Run-time only; "
                                "nothing is written to the adapter EEPROM.")
        form.addRow("Reply timeout", self.timeout)
        form.addRow("Parity settle", self.settle)
        form.addRow("Serial back end", self.backend)
        self.medium = QComboBox()
        for key, text in MEDIUM_LABELS:
            self.medium.addItem(text, key)
        self.medium.setToolTip("Line type of the selected adapter. Saved "
                               "per adapter; overrides what it reports.")
        self.echo = QComboBox()
        for key, text in ECHO_LABELS:
            self.echo.addItem(text, key)
        self.echo.setCurrentIndex(max(0, self.echo.findData(cfg.echo)))
        form.addRow("FTDI latency timer", self.latency)
        form.addRow("Line type (selected)", self.medium)
        form.addRow("Echo handling", self.echo)
        lay.addLayout(form)

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                              | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self._accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.resize(820, 360)
        self.refresh()

    # %%% behaviour
    def refresh(self) -> None:
        """Re-enumerate ports and select the configured / best one."""
        self.ports = list_serial_ports(self.cfg.extra_adapter_ids(),
                                       self.cfg.port_media)
        self.table.setRowCount(len(self.ports))
        pick = 0
        for r, p in enumerate(self.ports):
            desc = p.description + (f"  [{p.ftdi_description}]"
                                    if p.ftdi_description else "")
            sn = p.ftdi_serial or p.serial_number
            for c, text in enumerate((p.device, p.vid_pid, p.medium,
                                      p.adapter, desc, sn)):
                self.table.setItem(r, c, QTableWidgetItem(text))
            if p.device.upper() == self.cfg.port.upper():
                pick = r
        if self.ports:
            self.table.selectRow(pick)
            self._show_medium()

    def _media_key(self, p: PortInfo) -> str:
        """Key used in ``port_media``: FTDI serial if known, else COM."""
        return p.ftdi_serial or p.device

    def _show_medium(self) -> None:
        """Show the saved line-type override of the selected port."""
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return
        key = self._media_key(self.ports[rows[0].row()])
        val = self.cfg.port_media.get(key, "?")
        self.medium.setCurrentIndex(max(0, self.medium.findData(val)))

    def _accept(self) -> None:
        """Store the selection and timing in the config."""
        self.simulate = self.sim_chk.isChecked()
        rows = self.table.selectionModel().selectedRows()
        self.chosen = self.ports[rows[0].row()] if rows else None
        if self.chosen is not None:
            self.cfg.port = self.chosen.device
            self.cfg.port_serial = (self.chosen.ftdi_serial
                                    or self.chosen.serial_number)
            key = self._media_key(self.chosen)
            if self.medium.currentData() == "?":
                self.cfg.port_media.pop(key, None)
            else:
                self.cfg.port_media[key] = self.medium.currentData()
        self.cfg.response_timeout = self.timeout.value() / 1000
        self.cfg.parity_settle = self.settle.value() / 1000
        self.cfg.backend = self.backend.currentData()
        self.cfg.ftdi_latency_ms = self.latency.value()
        self.cfg.echo = self.echo.currentData()
        self.accept()
