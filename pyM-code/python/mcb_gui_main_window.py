# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
pyM-code main window (menus, status bar, transaction log)
=========================================================
===============================================================================
 Title          : Main window
 Filename       : mcb_gui_main_window.py
 Version        : 0.0.5 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-12-20
 Language       : Python 3.12
 Requires       : qtpy with PySide6
 Attribution    : AI-assisted (Claude). Replaces M.CPP / TSKLST.* menus.
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
The legacy root menu was ``Options | Panels | Adios | ManUal | RxCal |
Exit``, with the Panels sub-menu built from ``panelTitles[]`` in TSKLST.H.
The same structure is kept:

* **Options** - Serial port..., Simulator, Transaction logging,
  Start-up mode (0.0.5).
* **Panels** - the eleven legacy device panels (listed, enabled as they
  are ported in later versions).
* **Tools** - Manual (0.0.1), ADIOS and RxCal (later).
* **View** - Theme: Light / Dark / System; Transaction log dock.
* **Help** - Detected serial ports, About.

All bus I/O runs on a :class:`~mcb_gui_bus_worker.BusWorker` thread.

REVISION HISTORY (newest first)
-------------------------------
0.0.5  2026-12-20  Start-up choice: exactly like M.EXE (InitSystem in
                   M.CPP: saved port, ID file, no bus traffic) or manual
                   (open nothing, port dialog); asked at start unless
                   remembered; Options > Start-up mode.
0.0.4  2026-11-26  Status bar shows when a 2-wire echo is being stripped;
                   port lists use the line-type overrides.
0.0.2  2026-11-26  Passes LinkSettings to the worker.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import os

os.environ.setdefault("QT_API", "pyside6")   # qtpy -> PySide6

from datetime import datetime

from qtpy.QtCore import QThread, QTimer, Qt, Signal
from qtpy.QtGui import QAction, QActionGroup, QFont
from qtpy.QtWidgets import (QCheckBox, QDockWidget, QLabel, QMainWindow,
                            QMessageBox, QPlainTextEdit)

from pymcode import __version__
from mcb_config import AppConfig
from mcb_datalog import TransactionLogger
from mcb_gui_bus_worker import BusWorker
from mcb_gui_manual_panel import ManualPanel
from mcb_gui_port_dialog import PortDialog
from mcb_gui_theme import apply_theme
from mcb_ports import auto_select, format_port_table, list_serial_ports
from mcb_device_ids import load_id_file

# %% CONSTANTS
#: Legacy ``panelTitles[]`` (TSKLST.H) with the '~' hot-key markers removed.
PANEL_TITLES: tuple[str, ...] = (
    "LO Router",
    "K Band (18-26.5 GHz)",
    "Ku Band (12-18 GHz)",
    "X Band (8-10 GHz)",
    "IF Router",
    "Prime Focus",
    "C Band (3.95-5.85 GHz)",
    "L Band (1.15-1.75 GHz)",
    "S Band (1.73-2.60 GHz)",
    "Converter Rack",
    "Analog Filter Rack",
)
#: Start-up modes (0.0.5): configuration value -> menu text.
STARTUP_MODES: dict[str, str] = {
    "ask": "Ask at start",
    "legacy": "Exactly like M.EXE",
    "manual": "Manual (open nothing)",
    "auto": "Auto-detect adapter (0.0.1-0.0.4 behaviour)",
}

#: M.EXE's message when the saved COM port cannot be opened (InitSystem).
LEGACY_COM_ERROR = ("Cannot initialize default COM...\n"
                    "Select new COM from Options menu.\n"
                    "ALSO: Do not select same port as Serial Mouse !")

#: Lines kept in the on-screen transaction log (memory bound).
LOG_VIEW_LINES = 1000


# %% WINDOW
class MainWindow(QMainWindow):
    """Top-level window.

    Parameters
    ----------
    cfg : AppConfig
        Loaded configuration (saved again on close).
    simulate : bool
        Start on the simulator instead of a serial port.
    startup : str | None
        Start-up mode for this run (a key of :data:`STARTUP_MODES`);
        ``None`` uses the saved ``cfg.startup_mode``.
    """

    # Requests to the worker (queued across threads).
    _req_open = Signal(str, bool, object, object)
    _req_close = Signal()
    _req_shutdown = Signal()

    def __init__(self, cfg: AppConfig, simulate: bool = False,
                 startup: str | None = None):
        super().__init__()
        self.cfg = cfg
        self.simulate = simulate
        self.startup = startup or cfg.startup_mode
        #: True while the legacy start-up opens the saved port, so a failure
        #: shows M.EXE's own message (0.0.5).
        self._legacy_open = False
        self._link_note = ""             # adapter / line type (0.0.4)
        self.setWindowTitle(f"pyM-code {__version__} - GBT MCB diagnostics")
        devices, self.id_issues = load_id_file(cfg.id_file or None)

        # ---- worker thread -------------------------------------------
        self.thread_ = QThread(self)
        self.worker = BusWorker()
        self.worker.moveToThread(self.thread_)
        self.thread_.start()

        # ---- central Manual panel ------------------------------------
        self.manual = ManualPanel(devices, self)
        self.setCentralWidget(self.manual)
        self._wire()

        # ---- log dock --------------------------------------------------
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(LOG_VIEW_LINES)
        self.log_view.setFont(QFont("Consolas", 9))
        self.dock = QDockWidget("Transactions", self)
        self.dock.setObjectName("transactions")
        self.dock.setWidget(self.log_view)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.dock)
        self._drain = QTimer(self)
        self._drain.setInterval(200)
        self._drain.timeout.connect(self._drain_log)
        self._drain.start()

        # ---- status bar ------------------------------------------------
        self.link_lbl = QLabel("Not connected")
        self.count_lbl = QLabel("")
        self.statusBar().addWidget(self.link_lbl, 1)
        self.statusBar().addPermanentWidget(self.count_lbl)

        self._build_menus()
        self.theme = apply_theme(self, cfg.theme)
        self.resize(1100, 760)
        QTimer.singleShot(0, self._start)

    # %%% signal wiring
    def _wire(self) -> None:
        """Connect panel and window requests to worker slots and back."""
        w, m = self.worker, self.manual
        self._req_open.connect(w.open_link)
        self._req_close.connect(w.close_link)
        self._req_shutdown.connect(w.shutdown)
        m.req_init.connect(w.init_device)
        m.req_poll.connect(w.poll)
        m.req_run.connect(w.run_once)
        m.req_loop.connect(w.start_loop)
        m.req_stop.connect(w.stop_loop)
        w.opened.connect(self._on_opened)
        w.open_failed.connect(self._on_open_failed)
        w.closed.connect(lambda: self._set_connected(False, "Not connected"))
        w.init_done.connect(m.on_init_done)
        w.poll_progress.connect(m.on_poll_progress)
        w.poll_done.connect(m.on_poll_done)
        w.cmd_done.connect(m.on_cmd_done)
        w.loop_stopped.connect(m.on_loop_stopped)

    # %%% menus
    def _build_menus(self) -> None:
        """Create the menu bar."""
        mb = self.menuBar()

        opt = mb.addMenu("&Options")
        opt.addAction("&Serial port...", self._port_dialog)
        self.sim_act = QAction("Use &simulator", self, checkable=True)
        self.sim_act.setChecked(self.simulate)
        self.sim_act.toggled.connect(self._toggle_sim)
        opt.addAction(self.sim_act)
        self.log_act = QAction("&Log transactions to CSV", self,
                               checkable=True)
        self.log_act.setChecked(self.cfg.log_enabled)
        self.log_act.toggled.connect(self._toggle_log)
        opt.addAction(self.log_act)
        # Start-up mode (0.0.5): applies from the next start.
        sm = opt.addMenu("Start-up &mode")
        sgrp = QActionGroup(self)
        for mode, text in STARTUP_MODES.items():
            a = QAction(text, self, checkable=True)
            a.setChecked(self.cfg.startup_mode == mode)
            a.triggered.connect(
                lambda _=False, md=mode: setattr(self.cfg, "startup_mode", md))
            sgrp.addAction(a)
            sm.addAction(a)
        opt.addSeparator()
        opt.addAction("E&xit", self.close)

        pan = mb.addMenu("&Panels")
        for title in PANEL_TITLES:
            a = pan.addAction(title)
            a.setEnabled(False)
            a.setToolTip("Planned for a later version")
        pan.setToolTipsVisible(True)

        tools = mb.addMenu("&Tools")
        tools.addAction("Man&ual").setEnabled(True)
        for name in ("&ADIOS", "Rx&Cal"):
            tools.addAction(name).setEnabled(False)

        view = mb.addMenu("&View")
        tm = view.addMenu("&Theme")
        grp = QActionGroup(self)
        for mode in ("light", "dark", "system"):
            a = QAction(mode.capitalize(), self, checkable=True)
            a.setChecked(self.cfg.theme == mode)
            a.triggered.connect(lambda _=False, md=mode: self._set_theme(md))
            grp.addAction(a)
            tm.addAction(a)
        view.addAction(self.dock.toggleViewAction())

        hlp = mb.addMenu("&Help")
        hlp.addAction("Detected serial &ports", self._show_ports)
        hlp.addAction("&About", self._about)

    # %%% connection management
    def _logger(self) -> TransactionLogger | None:
        """Create the CSV logger if logging is enabled."""
        if not self.cfg.log_enabled:
            return None
        return TransactionLogger(self.cfg.resolved_log_dir(),
                                 self.cfg.log_max_bytes, self.cfg.log_backups)

    def _open(self, device: str) -> None:
        """Ask the worker to open ``device`` (or the simulator)."""
        self._req_open.emit(device, self.simulate, self.cfg.link_settings(),
                            self._logger())

    # %%% start-up (0.0.5)
    def _start(self) -> None:
        """Run the chosen start-up sequence once the window is shown.

        ``legacy`` reproduces ``InitSystem()`` in M.CPP: configuration
        (already loaded), serial port from the configuration, MCB_ID.TXT
        with its error dialog.  M.EXE sent nothing on the bus at start; a
        device was initialised only by INIT on the Manual panel, by picking
        a device after a poll, or by opening a device panel.  ``manual``
        opens nothing and shows the port dialog.  ``auto`` is the 0.0.1 to
        0.0.4 behaviour (best adapter found).  ``ask`` asks which.
        """
        if self.id_issues:
            QMessageBox.warning(self, "ID File Error", "\n".join(
                f"line {i.line}: {i.kind}" for i in self.id_issues))
        if self.simulate:
            self._open("")
            return
        mode = self.startup
        if mode == "ask":
            mode = self._ask_startup()
        if mode == "legacy":
            self._legacy_start()
        elif mode == "manual":
            self.link_lbl.setText("Manual start: nothing opened - choose "
                                  "Options > Serial port...")
            self._port_dialog()
        else:
            self._auto_connect()

    def _ask_startup(self) -> str:
        """Ask how to start; optionally remember the answer."""
        box = QMessageBox(self)
        box.setWindowTitle("pyM-code start-up")
        box.setIcon(QMessageBox.Icon.Question)
        box.setText("How should pyM-code start?")
        box.setInformativeText(
            "Like M.EXE: open the saved serial port and load the device "
            "list, exactly as the DOS program did. Nothing is sent on the "
            "bus until you press INIT or Poll.\n\n"
            "Manual: open nothing; choose the adapter yourself and do each "
            "step by hand.")
        legacy = box.addButton("Like M.EXE", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Manual", QMessageBox.ButtonRole.RejectRole)
        remember = QCheckBox("Remember my choice (Options > Start-up mode)")
        box.setCheckBox(remember)
        box.setDefaultButton(legacy)
        box.exec()
        mode = "legacy" if box.clickedButton() is legacy else "manual"
        if remember.isChecked():
            self.cfg.startup_mode = mode
        return mode

    def _legacy_start(self) -> None:
        """M.EXE start-up: open the configured port only (``InitMcbComm``)."""
        if not self.cfg.port:
            QMessageBox.warning(self, "COM error", LEGACY_COM_ERROR)
            self.link_lbl.setText("Not connected - choose Options > Serial "
                                  "port...")
            return
        self._legacy_open = True
        self._link_note = "started like M.EXE"
        self._open(self.cfg.port)

    def _auto_connect(self) -> None:
        """Auto start-up: configured port, or the unique / best adapter."""
        port = auto_select(list_serial_ports(self.cfg.extra_adapter_ids(),
                                       self.cfg.port_media),
                           self.cfg.port, self.cfg.port_serial)
        if port is None:
            self.link_lbl.setText("Not connected - choose Options > Serial "
                                  "port... (or use the simulator)")
            return
        self.cfg.port = port.device
        self.cfg.port_serial = port.ftdi_serial or port.serial_number
        self._link_note = self._describe(port)
        self._open(port.device)

    def _port_dialog(self) -> None:
        """Options > Serial port..."""
        dlg = PortDialog(self.cfg, self.simulate, self)
        if dlg.exec():
            self.simulate = dlg.simulate
            self.sim_act.blockSignals(True)
            self.sim_act.setChecked(self.simulate)
            self.sim_act.blockSignals(False)
            if self.simulate or dlg.chosen is not None:
                self._link_note = (self._describe(dlg.chosen)
                                   if dlg.chosen and not self.simulate
                                   else "")
                self._open(dlg.chosen.device if dlg.chosen else "")

    def _toggle_sim(self, on: bool) -> None:
        """Options > Use simulator."""
        self.simulate = on
        if on or self.cfg.port:
            self._open(self.cfg.port)
        else:
            self._req_close.emit()

    def _toggle_log(self, on: bool) -> None:
        """Options > Log transactions (takes effect on next connect)."""
        self.cfg.log_enabled = on
        self.statusBar().showMessage(
            "Logging change applies when the port is reopened.", 5000)

    @staticmethod
    def _describe(port) -> str:
        """Short adapter / line-type note for the status bar (0.0.4)."""
        medium = {"rs422": "RS-422", "rs485": "RS-485 (2-wire)",
                  "rs232": "RS-232 - needs RS-232/RS-422 converter",
                  }.get(port.medium, "line type unknown")
        return f"{port.adapter or port.description}, {medium}"

    def _on_opened(self, text: str) -> None:
        self._legacy_open = False
        note = "" if self.simulate or not self._link_note \
            else f"  |  {self._link_note}"
        self._set_connected(True, f"Connected: {text}{note}")

    def _on_open_failed(self, err: str) -> None:
        self._set_connected(False, "Not connected")
        if self._legacy_open:               # M.EXE's own wording
            self._legacy_open = False
            QMessageBox.warning(self, "COM error",
                                f"{LEGACY_COM_ERROR}\n\n({err})")
            return
        QMessageBox.critical(self, "Cannot open port",
                             f"{err}\n\nDo not select the port used by a "
                             "serial mouse or modem.")

    def _set_connected(self, on: bool, text: str) -> None:
        self.manual.connected = on
        self.link_lbl.setText(text)

    # %%% log view
    def _drain_log(self) -> None:
        """Move recent transactions from the worker deque to the view."""
        rec = self.worker.recent
        lines = []
        while rec:
            t = rec.popleft()
            ts = datetime.fromtimestamp(t.t).strftime("%H:%M:%S.%f")[:-3]
            data = "----" if t.data is None else f"{t.data:04X}"
            lines.append(f"{ts}  {t.kind}  {t.address:04X}  {data}  "
                         f"{'ok' if t.ok else 'FAIL ' + t.error}")
        if lines:
            self.log_view.appendPlainText("\n".join(lines))
        link = self.worker.link
        if link is not None:
            lg = self.worker.logger
            drop = f"  log dropped {lg.dropped}" if lg and lg.dropped else ""
            echo = "  echo stripped (2-wire)" if link.echo_detected else ""
            self.count_lbl.setText(f"ok {link.n_ok}  fail {link.n_fail}"
                                   f"{echo}{drop}")

    # %%% view / help
    def _set_theme(self, mode: str) -> None:
        self.cfg.theme = mode
        self.theme = apply_theme(self, mode)

    def _show_ports(self) -> None:
        text = format_port_table(list_serial_ports(
            self.cfg.extra_adapter_ids(), self.cfg.port_media))
        box = QMessageBox(self)
        box.setWindowTitle("Detected serial ports")
        box.setText("<pre>" + text + "</pre>")
        box.exec()

    def _about(self) -> None:
        QMessageBox.about(
            self, "About pyM-code",
            f"<b>pyM-code {__version__}</b><br>"
            "Python re-implementation of the GBT M.EXE MCB diagnostic "
            "program.<br><br>William W. Wallace, NRAO/GBO<br>"
            "<br>Original M.EXE: J. Downs, K. Finn, "
            "W. Grammer (NRAO, 1992-2000).<br>AI-assisted (Claude).")

    # %%% shutdown
    def closeEvent(self, ev) -> None:  # noqa: N802 - Qt override
        """Stop the worker, save the configuration."""
        self._req_shutdown.emit()
        self.thread_.quit()
        self.thread_.wait(3000)
        try:
            self.cfg.save()
        except OSError as e:
            QMessageBox.warning(self, "Config File Error",
                                f"Unable to write config file:\n{e}")
        super().closeEvent(ev)
