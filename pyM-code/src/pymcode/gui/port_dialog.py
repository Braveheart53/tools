# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Options > Serial port dialog
============================
===============================================================================
 Title          : Serial port dialog
 Filename       : port_dialog.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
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
0.0.2  2026-11-26  Back-end and FTDI latency controls.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
from qtpy.QtWidgets import (QAbstractItemView, QDialog, QDialogButtonBox,
                            QDoubleSpinBox, QFormLayout, QHBoxLayout,
                            QPushButton, QTableWidget, QTableWidgetItem,
                            QVBoxLayout, QCheckBox, QHeaderView, QComboBox,
                            QSpinBox)

from pymcode.config import AppConfig
from pymcode.io.ports import PortInfo, list_serial_ports

SIM_ROW_TEXT = "SIMULATOR"

#: Back-end choices shown in the dialog (config key, label).
BACKEND_LABELS = (
    ("auto", "Automatic (FTDI D2XX when possible)"),
    ("d2xx", "FTDI D2XX driver (FTDI adapters only)"),
    ("win32", "Windows COM port, fast parity switch"),
    ("pyserial", "Plain pyserial (0.0.1 behaviour)"),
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
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Device", "VID:PID", "Adapter", "Description", "Serial no."])
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)
        lay.addWidget(self.table)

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
        form.addRow("FTDI latency timer", self.latency)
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
        self.ports = list_serial_ports(self.cfg.extra_adapter_ids())
        self.table.setRowCount(len(self.ports))
        pick = 0
        for r, p in enumerate(self.ports):
            for c, text in enumerate((p.device, p.vid_pid, p.adapter,
                                      p.description, p.serial_number)):
                self.table.setItem(r, c, QTableWidgetItem(text))
            if p.device.upper() == self.cfg.port.upper():
                pick = r
        if self.ports:
            self.table.selectRow(pick)

    def _accept(self) -> None:
        """Store the selection and timing in the config."""
        self.simulate = self.sim_chk.isChecked()
        rows = self.table.selectionModel().selectedRows()
        self.chosen = self.ports[rows[0].row()] if rows else None
        if self.chosen is not None:
            self.cfg.port = self.chosen.device
            self.cfg.port_serial = self.chosen.serial_number
        self.cfg.response_timeout = self.timeout.value() / 1000
        self.cfg.parity_settle = self.settle.value() / 1000
        self.cfg.backend = self.backend.currentData()
        self.cfg.ftdi_latency_ms = self.latency.value()
        self.accept()
