#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
search_dialog.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Review a bounded Cassegrain search before applying it to the active scene.
"""

# %% [1] Design limits and status
import json
from concurrent.futures import CancelledError
from pathlib import Path
from threading import Event
from Qt import QtCore, QtWidgets as W
from . import optimizer as opt
from .controls import SPEC

HELP = """The main dish, frequency and EIRP stay fixed. Array design includes M, N, pitch, tapers and roll. Searching pitch releases half-wave tracking. M and N are rounded to integers.
Depth sets a nominal budget of (depth+1) × max(16, 3 × variables). Differential evolution mixes candidates. Particle swarm follows personal and global bests. Powell searches directions. Dual annealing makes temperature-dependent jumps. See the manual appendices.
Feed advice independently tests small XYZ and aim changes. It never overrides a lock. Uniformity refers to the projected aperture. The search changes checked parameters only.
X, Y and Z are global feed coordinates. Clear all three to hold the source at its starting point. Aim is measured in the conic frame. Clearing both angles preserves the original auto/manual mode.

Capture C = main power / modeled radiated power. Total spill = 1 − C.
Return spill = 1 − main power / secondary power.
Uniformity U = (Σ √(area fraction × power fraction))² across 192 projected aperture cells.
Score = C × (1 − w + w U). More U weight favors evenly illuminated area.
The exit limit constrains power-weighted RMS angle from +Z. It is not a beamwidth.

Apply is available only after two finer integration grids confirm an improvement. This is a bounded numerical search. Check structural clearance and the far-field cut before drawing physical conclusions."""


class SearchDialog(W.QDialog):
    def __init__(self, window, current=False):
        super().__init__(window)
        self.window = window
        self.current = current
        self.start = opt.seed(window, current)
        self.outcome = self.future = None
        self.stop = Event()
        self.setWindowTitle(
            "Optimize weights and placement" if current else "Optimize Cassegrain"
        )
        self.resize(1120, 775)
        self.setMinimumSize(830, 540)
        self.setStyleSheet(
            "QTableWidget {gridline-color:#526371} QHeaderView::section {padding:5px} QPushButton {padding:5px 12px}"
        )
        layout = W.QVBoxLayout(self)
        title = W.QLabel(
            "<h2>Array weighting and secondary placement</h2>"
            if current
            else "<h2>Cassegrain illumination</h2>"
        )
        layout.addWidget(title)
        origin = (
            "Current " + self.start["sub_type"]
            if current or window.params["sub_type"] == "Cassegrain"
            else "Inner-rim Cassegrain preview using your main dish and array"
        )
        intro = W.QLabel(
            origin + "  •  The scene stays unchanged until you apply a result."
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)
        body = W.QHBoxLayout()
        layout.addLayout(body, 1)
        left = W.QVBoxLayout()
        right = W.QVBoxLayout()
        body.addLayout(left, 6)
        body.addLayout(right, 5)
        actions = W.QHBoxLayout()
        self.lock = W.QCheckBox("Lock feed position")
        self.lock.setToolTip(
            "Hold all three world coordinates fixed while changing the reflector."
        )
        self.lock.toggled.connect(self.lock_xyz)
        actions.addWidget(self.lock)
        self.array_lock = W.QCheckBox("Lock array design")
        self.array_lock.toggled.connect(
            lambda checked: self.lock_xyz(checked, opt.ARRAY)
        )
        actions.addWidget(self.array_lock)
        actions.addStretch()
        self.reset = W.QPushButton("Reset bounds")
        self.reset.clicked.connect(self.populate)
        actions.addWidget(self.reset)
        left.addLayout(actions)

        self.table = W.QTableWidget(len(opt.VARIABLES), 5)
        self.table.setHorizontalHeaderLabels(
            ["Search", "Start", "Lower", "Upper", "Proposed"]
        )
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(31)
        header = self.table.horizontalHeader()
        header.setMinimumSectionSize(58)
        header.setSectionResizeMode(W.QHeaderView.Stretch)
        header.setSectionResizeMode(0, W.QHeaderView.ResizeToContents)
        left.addWidget(self.table)
        self.table.itemChanged.connect(self.edited)
        self.table.cellDoubleClicked.connect(self.explain)
        note = W.QLabel(
            "Check a row to vary it. Double-click a bound to edit it or a name for its equation."
        )
        note.setWordWrap(True)
        left.addWidget(note)
        form = W.QFormLayout()
        self.method = W.QComboBox()
        self.method.addItems(opt.METHODS)
        self.method.currentIndexChanged.connect(self.invalidate)
        self.depth = W.QComboBox()
        for label, g in [
            ("Preview · 4", 4),
            ("Quick · 8", 8),
            ("Standard · 24", 24),
            ("Extended · 60", 60),
            ("Deep · 120", 120),
            ("Maximum · 200", 200),
        ]:
            self.depth.addItem(label, g)
        self.depth.setCurrentIndex(2)
        self.depth.currentIndexChanged.connect(self.invalidate)
        self.angle = W.QDoubleSpinBox()
        self.angle.setRange(0.001, 180.0)
        self.angle.setDecimals(3)
        self.angle.setMinimum(0.001)
        self.angle.setSingleStep(0.1)
        self.angle.setValue(1.0)
        self.angle.setSuffix(" °")
        self.angle.valueChanged.connect(self.invalidate)
        self.weight = W.QSpinBox()
        self.weight.setRange(0, 100)
        self.weight.setSuffix(" %")
        self.weight.setValue(85 if current else 30)
        self.weight.valueChanged.connect(self.invalidate)
        for name, widget in (
            ("Technique", self.method),
            ("Search depth", self.depth),
            ("Max exit RMS", self.angle),
            ("Uniformity weight", self.weight),
        ):
            form.addRow(name, widget)
        right.addLayout(form)
        self.help = W.QPushButton("Scoring and constraints  ?")
        self.help.clicked.connect(
            lambda: W.QMessageBox.information(self, "How the search works", HELP)
        )
        right.addWidget(self.help)
        self.report = W.QTextBrowser()
        self.report.setReadOnly(True)
        self.report.setMinimumWidth(335)
        right.addWidget(self.report, 1)
        self.progress = W.QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.status = W.QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons = W.QHBoxLayout()
        layout.addLayout(buttons)
        self.run = W.QPushButton("Run search")
        self.run.setDefault(True)
        self.run.clicked.connect(self.launch)
        self.cancel = W.QPushButton("Stop")
        self.cancel.clicked.connect(self.request_stop)
        self.export = W.QPushButton("Save JSON…")
        self.export.clicked.connect(self.save)
        self.apply = W.QPushButton("Apply result")
        self.apply.clicked.connect(self.accept)
        self.dismiss = W.QPushButton("Close")
        self.dismiss.clicked.connect(self.reject)
        for button in (self.run, self.cancel, self.export, self.apply, self.dismiss):
            if button is self.export:
                buttons.addStretch()
            buttons.addWidget(button)
            button.setAutoDefault(False)
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.collect)
        self.populate()
        self.running(False)

    def populate(self):
        self.table.blockSignals(True)
        defaults = opt.bounds_for(self.start)
        for row, (key, label, *_) in enumerate(opt.VARIABLES):
            tip = (
                SPEC[key][-1]
                if key in SPEC
                else f"{key} = global coordinate of the feed in metres relative to the parent vertex."
            )
            for col, value in enumerate([label, self.start[key], *defaults[key], "—"]):
                entry = W.QTableWidgetItem(
                    value if isinstance(value, str) else f"{value:.8g}"
                )
                entry.setToolTip(tip)
                if col not in (2, 3):
                    entry.setFlags(entry.flags() & ~QtCore.Qt.ItemIsEditable)
                if col == 0:
                    entry.setCheckState(QtCore.Qt.Checked)
                else:
                    entry.setTextAlignment(
                        QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter
                    )
                self.table.setItem(row, col, entry)
        self.table.blockSignals(False)
        self.lock.setChecked(self.current)
        self.array_lock.setChecked(not self.current)
        self.table.blockSignals(True)
        for row, (key, *_) in enumerate(opt.VARIABLES):
            allowed = {"taper_m", "taper_n", "sub_tilt_deg", "sub_az_deg"}
            if not self.start["cone"]:
                allowed.update(("slice_r", "slice_az_deg", "interfocal"))
            enabled = key in allowed if self.current else key not in opt.ARRAY
            item = self.table.item(row, 0)
            item.setCheckState(QtCore.Qt.Checked if enabled else QtCore.Qt.Unchecked)
            if self.current and (
                key in ("D_sub", "eccentricity")
                or (
                    self.start["cone"]
                    and key in ("slice_r", "slice_az_deg", "interfocal")
                )
            ):
                for col in range(5):
                    self.table.item(row, col).setFlags(QtCore.Qt.NoItemFlags)
        self.table.blockSignals(False)
        self.invalidate()

    def explain(self, row, col):
        if col == 0:
            item = self.table.item(row, 0)
            W.QMessageBox.information(self, item.text(), item.toolTip())

    def lock_xyz(self, locked, group=opt.COORDS):
        self.table.blockSignals(True)
        for row, (key, *_) in enumerate(opt.VARIABLES):
            if key in group:
                self.table.item(row, 0).setCheckState(
                    QtCore.Qt.Unchecked if locked else QtCore.Qt.Checked
                )
        self.table.blockSignals(False)
        self.invalidate()

    def edited(self, item):
        if item.column() == 0:
            locked = all(
                self.table.item(i, 0).checkState() == QtCore.Qt.Unchecked
                for i, (key, *_) in enumerate(opt.VARIABLES)
                if key in opt.COORDS
            )
            self.lock.blockSignals(True)
            self.lock.setChecked(locked)
            self.lock.blockSignals(False)
            self.array_lock.blockSignals(True)
            self.array_lock.setChecked(
                all(
                    self.table.item(i, 0).checkState() == QtCore.Qt.Unchecked
                    for i, (k, *_) in enumerate(opt.VARIABLES)
                    if k in opt.ARRAY
                )
            )
            self.array_lock.blockSignals(False)
        self.invalidate()

    def invalidate(self, *_):
        self.outcome = None
        self.export.setEnabled(False)
        self.apply.setEnabled(False)
        self.progress.setValue(0)
        self.status.setText(
            "Ready. The optimizer uses integrated power, independent of the visible ray count."
        )
        self.report.setHtml(
            "<h3>Before and after</h3>Run a search to compare main power, RF spillover, uniformity and exit error.<p>For a rim-mounted source, lock the feed before starting. Leave it unlocked to explore nearby placements.</p>Applying a result enables fine integration."
        )
        self.table.blockSignals(True)
        for i in range(self.table.rowCount()):
            self.table.item(i, 4).setText("—")
        self.table.blockSignals(False)

    # %% [2] Worker lifecycle and result review
    def running(self, active):
        for widget in (
            self.depth,
            self.weight,
            self.angle,
            self.run,
            self.lock,
            self.reset,
            self.array_lock,
            self.method,
            self.table,
        ):
            widget.setEnabled(not active)
        self.cancel.setEnabled(active)

    def launch(self):
        if self.future:
            return
        self.invalidate()
        bounds = {}
        for i, (key, label, _, lo, hi) in enumerate(opt.VARIABLES):
            if self.table.item(i, 0).checkState() == QtCore.Qt.Checked:
                try:
                    low, high = (float(self.table.item(i, j).text()) for j in (2, 3))
                    if not lo <= low < high <= hi:
                        raise ValueError
                    bounds[key] = (low, high)
                except ValueError:
                    self.status.setText(
                        f"{label} needs {lo:g} ≤ lower < upper ≤ {hi:g}."
                    )
                    return
        if not bounds:
            self.status.setText("Check at least one variable to search.")
            return
        self.stop.clear()
        self.running(True)
        self.latest = (0, "Checking starting geometry…")
        self.report.setHtml(
            "<h3>Search in progress</h3>Testing bounded designs. The original scene is unchanged."
        )
        self.future = self.window.pool.submit(
            opt.optimize,
            self.window.engine,
            self.start,
            bounds,
            self.depth.currentData(),
            self.angle.value(),
            self.weight.value() / 100,
            self.stop,
            self.progress_update,
            self.method.currentText(),
            True,
        )
        self.timer.start(75)

    def progress_update(self, index, size, stage):
        # This callback runs on the worker. No Qt object access here.
        value = 80 * index / size if stage == "Searching" else 80 + 20 * index / size
        if stage == "Testing feed suggestions":
            value = 98
        self.latest = (int(value), f"{stage} · {index} of {size}")

    def request_stop(self):
        self.stop.set()
        self.cancel.setEnabled(False)
        self.status.setText("Stopping…")

    def reject(self):
        if self.future:
            self.request_stop()
            return
        super().reject()

    def collect(self):
        if not self.future.done():
            if not self.stop.is_set():
                self.progress.setValue(self.latest[0])
                self.status.setText(self.latest[1])
            return
        self.timer.stop()
        future, self.future = self.future, None
        self.running(False)
        try:
            if self.stop.is_set():
                raise CancelledError()
            self.outcome = future.result()
        except CancelledError:
            self.invalidate()
            self.status.setText("Stopped. No scene changes.")
            return
        except Exception as exc:
            self.invalidate()
            self.status.setText(f"Search failed. {exc}")
            return
        r = self.outcome
        self.progress.setValue(100)
        self.export.setEnabled(True)
        self.apply.setEnabled(r.proposal is not None)
        self.table.blockSignals(True)
        if r.proposal:
            for i, (key, *_) in enumerate(opt.VARIABLES):
                self.table.item(i, 4).setText(f"{r.proposal[key]:.7g}")
        self.table.blockSignals(False)
        lines = [
            '<table width="100%" cellspacing="5"><tr><th align="left">Fine grid</th><th>Start</th><th>Proposed</th></tr>'
        ]
        for label, key, factor in (
            ("Radiated (mW)", "emitted_W", 1000),
            ("Main (mW)", "main_W", 1000),
            ("Secondary (mW)", "secondary_W", 1000),
            ("Total spill (%)", "spill", 100),
            ("Return spill (%)", "return_spill", 100),
            ("Uniformity (%)", "uniformity", 100),
            ("Exit RMS (°)", "rms_deg", 1),
            ("Score", "score", 1),
        ):
            cells = [getattr(m, key) if m else None for m in (r.before, r.after)]
            lines.append(
                "<tr><td>"
                + label
                + "</td>"
                + "".join(
                    '<td align="right">'
                    + ("—" if v is None else f"{factor * v:.5g}")
                    + "</td>"
                    for v in cells
                )
                + "</tr>"
            )
        lines.append("</table>")
        if r.after:
            lines.append(
                f"Main gain {1000 * (r.after.main_W - r.before.main_W):+.5g} mW · q=4 check {1000 * r.coarse_check.main_W:.5g} mW"
            )
            message = "Review exit RMS and uniformity before applying. Undo is available under Optics."
        else:
            message = "No confirmed improvement within the selected bounds and RMS limit. Scene unchanged."
        lines.append(
            "<p><b>Optional feed change · "
            + ("proposed" if r.after else "starting")
            + " design</b></p>"
        )
        if r.advice:
            a = r.advice
            label = {"feed_aim_theta": "Aim tilt", "feed_aim_phi": "Aim azimuth"}.get(
                a["parameter"], a["parameter"]
            )
            units = "°" if a["parameter"] in opt.AIM else " m"
            lines.append(
                f"{label} {a['delta']:+.3g}{units} → {a['value']:.6g}{units}. "
                f"Aperture uniformity {a['uniformity'] * 100:.4f}%, main {a['main_W'] * 1000:.5g} mW, exit RMS {a['rms_deg']:.4f}°. Separate trial only."
            )
            if a["parameter"] in opt.AIM:
                lines.append(f" Manual aim θ {a['theta']:.6g}°, φ {a['phi']:.6g}°.")
        else:
            lines.append(
                "No local feed adjustment confirmed better uniformity within the exit limit and 5% power allowance."
            )
        lines.append("<p><b>Flatter main beam · separate aim trial</b></p>")
        if r.flatness:
            b = r.flatness
            lines.append(
                f"Manual θ {b['theta']:.6g}°, φ {b['phi']:.6g}°. Ripple {b['before']:.4f} → {b['ripple']:.4f} dB across ±0.25 λ/D about +Z. Center {b['center_dbi']:.3f} dBi."
            )
        else:
            lines.append(
                "No aim step confirmed lower ripple in both cuts combined within the power, gain and exit limits."
            )
        if r.start["metal_sub"] != "PEC":
            lines.append("<p>Spill includes secondary absorption.</p>")
        self.report.setHtml("".join(lines))
        self.status.setText(f"{r.evaluations} trials. {message}")

    def save(self):
        path, _ = W.QFileDialog.getSaveFileName(
            self, "Save optimization", "cassegrain.json", "JSON (*.json)"
        )
        if path:
            try:
                Path(path).write_text(
                    json.dumps(self.outcome.record(), indent=2, allow_nan=False),
                    encoding="utf8",
                )
                self.status.setText("Saved " + path)
            except OSError as exc:
                self.status.setText(str(exc))
