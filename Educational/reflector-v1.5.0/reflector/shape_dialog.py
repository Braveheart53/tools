#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
shape_dialog.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Review a matched spline study before applying the selected design.
"""

# %% [1] Scenario, settings and controls
from concurrent.futures import CancelledError
from pathlib import Path
from threading import Event
import json
import numpy as np
import pyqtgraph as pg
from Qt import QtCore, QtWidgets as W
from . import optimizer as opt, shape_search as solve, shaping

HELP = """Compare the current secondary's parent conic with a 4 × 4 clamped cubic spline. The edge stays fixed in height and slope. The search scores captured fraction × (1 − w + wU) / (1 + 0.30 × (exit RMS / limit)²), less a bending and displacement penalty.

The array lock holds M, N, physical pitch, taper percentages and roll. The XYZ lock is independent of manual steering. Leave both locked for shape alone. Refit changes the parent conic within the normal search bounds. The GBT cut keeps its cone and varies only axis orientation. All cases retain the primary, center frequency and EIRP.

A proposal must improve the score at q=4, 8 and 12 against the matched control and its own unshaped twin. Angular constraints are optional. Check convergence, absolute watts and gain before applying. See the shape appendix for assumptions and limits."""


class ShapeDialog(W.QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.window = win
        self.start = opt.seed(win, True)
        self.stop = Event()
        self.future = self.outcome = None
        self.latest = ""
        self.defaults = solve.Settings()
        self.fields = {}
        self.setWindowTitle("Secondary shape study")
        self.resize(1180, 790)
        self.setMinimumSize(850, 595)
        self.setStyleSheet(
            "QPushButton {padding:5px 10px} QTabBar::tab {padding:7px} QFormLayout {spacing:5px}"
        )
        layout = W.QVBoxLayout(self)
        title = W.QLabel(
            "<h2>Shape the secondary</h2>"
            + self.start["sub_type"]
            + "  •  "
            + ("GBT cone" if self.start["cone"] else "Circular cut")
            + "  •  "
            + str(self.start["M"])
            + " × "
            + str(self.start["N"])
            + " array   |   Changes stay in preview until applied."
        )
        layout.addWidget(title)
        body = W.QHBoxLayout()
        layout.addLayout(body, 1)
        self.tabs = W.QTabWidget()
        self.tabs.setMinimumWidth(355)
        body.addWidget(self.tabs, 4)

        def page(title):
            area = W.QScrollArea()
            area.setWidgetResizable(True)
            widget = W.QWidget()
            area.setWidget(widget)
            form = W.QFormLayout(widget)
            form.setVerticalSpacing(8)
            form.setFieldGrowthPolicy(W.QFormLayout.AllNonFixedFieldsGrow)
            self.tabs.addTab(area, title)
            return form

        search = page("Search")
        limits = page("Limits")
        trials = page("Checks")

        def row(form, key, title, tip, widget):
            self.fields[key] = widget
            widget.setToolTip(tip)
            widget.setAccessibleName(title)
            bar = W.QHBoxLayout()
            bar.addWidget(widget, 1)
            bar.addWidget(win.help_button(title, tip))
            if isinstance(widget, W.QCheckBox):
                form.addRow(bar)
            else:
                form.addRow(title, bar)

        def flag(form, key, title, tip):
            box = W.QCheckBox(title)
            box.setChecked(getattr(self.defaults, key))
            row(form, key, title, tip, box)
            box.toggled.connect(self.reset)

        def number(form, key, title, lo, hi, decimals, tip):
            box = W.QDoubleSpinBox() if decimals else W.QSpinBox()
            if decimals:
                box.setDecimals(decimals)
            box.setRange(lo, hi)
            box.setValue(getattr(self.defaults, key, 0))
            box.setKeyboardTracking(False)
            box.valueChanged.connect(self.reset)
            row(form, key, title, tip, box)

        def choice(key, title, values, tip):
            box = W.QComboBox()
            box.addItems(values)
            box.setCurrentIndex(0)
            row(search, key, title, tip, box)
            box.currentIndexChanged.connect(self.reset)

        flag(
            search,
            "lock_array",
            "Lock array design",
            "Keep dimensions, pitch, both tapers and roll. Clear to optimize them jointly with the surface. Frequency and EIRP stay fixed.",
        )
        flag(
            search,
            "lock_feed",
            "Lock feed XYZ",
            "Preserve world XYZ while the surface changes. Clearing allows ±5 m per axis. Auto aim follows the target.",
        )
        flag(
            search,
            "steer",
            "Optimize aim angles",
            "Search local θ and φ. This switches auto aim to manual on Apply.",
        )
        flag(
            search,
            "refit",
            "Refit parent conic",
            "Apply normal optics bounds to both cases. Leave clear for the current parent. The GBT reference can only turn its axis.",
        )
        choice(
            "method",
            "Method",
            solve.METHODS,
            "Compare runs every global method separately, with the same budget and seeds. Continuous Powell polishing follows each.",
        )
        choice(
            "budget",
            "Global trials",
            ["72", "144", "288", "576", "1152", "2304"],
            "Nominal evaluations per global stage. Local refinement, repeated seeds and validation are additional.",
        )
        number(
            search,
            "weight",
            "Uniformity weight",
            0,
            1,
            2,
            "w in (1 − w + wU). U is projected aperture uniformity. Raising w can reduce absolute power.",
        )
        number(
            search,
            "seed",
            "Initial seed",
            0,
            1000000,
            0,
            "Each independent repeat adds one to this random seed.",
        )
        number(
            search,
            "repeats",
            "Seeds per method",
            1,
            10,
            0,
            "Repeat each global search with consecutive seeds. Best candidates are checked together.",
        )
        flag(
            search,
            "residual_fit",
            "Regularized least squares",
            "Test an extra local fit to capture, uniformity and exit residuals with coefficient regularization.",
        )
        flag(
            search,
            "refine",
            "Try a 5 × 5 lattice",
            "Only after the coarse surface passes. Insert the central knot exactly before further optimization.",
        )
        explanation = W.QLabel(
            "A fixed parent and locked feed, aim and array isolate the effect of the surface. Unlock the array to compare against a retuned conic."
        )
        explanation.setWordWrap(True)
        search.addRow(explanation)
        number(
            limits,
            "stroke",
            "Departure (mm)",
            0.001,
            1000,
            3,
            "Bound each axial coefficient and check maximum sag change, |Δz|. The rim stays fixed.",
        )
        number(
            limits,
            "slope",
            "Slope change (°)",
            0.001,
            80,
            3,
            "Limit atan |∇Δz| relative to the conic.",
        )
        number(
            limits,
            "curvature",
            "Curvature (1/m)",
            0.001,
            1000,
            3,
            "Bound both absolute principal curvatures of the complete surface. Sampling cannot certify a physical tool path.",
        )
        number(
            limits,
            "min_power",
            "Min main (mW)",
            0,
            1e12,
            6,
            "Require this much intercepted main power at every validation grid. Use zero for no floor.",
        )
        number(
            limits,
            "rms",
            "Exit RMS (°)",
            0.001,
            180,
            3,
            "Power-weighted RMS departure from global +Z.",
        )
        number(
            limits,
            "sector",
            "Sector (λ/D)",
            0.001,
            1.24,
            3,
            "Half-angle about +Z in units of main-dish λ/D radians. Ripple uses two principal cuts.",
        )
        number(
            limits,
            "gain",
            "Min gain (dBi)",
            -120,
            150,
            2,
            "Minimum +Z gain at all three validation grids. −120 is the permissive default.",
        )
        number(
            limits,
            "ripple",
            "Max ripple (dB)",
            0,
            160,
            2,
            "Peak minus minimum across the sector in both cuts. 160 is the permissive default.",
        )
        number(
            limits,
            "mask",
            "Max side level (dBc)",
            -150,
            160,
            2,
            "Maximum sampled gain from 1.25 to 4 λ/D relative to +Z. Set a negative value to require suppression.",
        )
        limits.addRow(W.QLabel("<b>Spherical keep-out · world metres</b>"))
        for key in "XYZR":
            number(
                limits,
                key,
                "Radius" if key == "R" else "Center " + key,
                0 if key == "R" else -1e5,
                1e5,
                3,
                "Reject surface samples within the sphere. Radius zero disables this check.",
            )
        flag(
            trials,
            "sensitivity",
            "Run sensitivity sweep",
            "Evaluate six paired perturbations using q=4. Results appear in JSON and the Checks table.",
        )
        number(
            trials,
            "band",
            "Frequency ± (%)",
            0.01,
            90,
            2,
            "Perturb f by this percentage at fixed physical pitch.",
        )
        number(
            trials,
            "tolerance",
            "Figure error (mm)",
            0.001,
            100,
            3,
            "Add ± tolerance × cos(i) to the indexed surface coefficients.",
        )
        details = W.QLabel(
            "Also tests ±1% pitch, ±10% aluminum conductivity, ±1 mm feed X and ±0.01° axis tilt. Each is varied separately.\n\nThe report includes all validation grids, the non-dominated q=4 trials, coefficients, frame, seeds, settings and elapsed time."
        )
        details.setWordWrap(True)
        trials.addRow(details)
        self.views = W.QTabWidget()
        body.addWidget(self.views, 7)
        self.report = W.QTextBrowser()
        self.views.addTab(self.report, "Comparison")
        self.sag = pg.PlotWidget(background="#101923")
        self.views.addTab(self.sag, "Sag change")
        self.plot = pg.PlotWidget(background="#101923")
        self.views.addTab(self.plot, "Far field")
        self.checks = W.QTextBrowser()
        self.views.addTab(self.checks, "Sensitivity")
        self.status = W.QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.progress = W.QProgressBar()
        layout.addWidget(self.progress)
        buttons = W.QHBoxLayout()
        layout.addLayout(buttons)

        def button(label, action):
            b = W.QPushButton(label)
            b.setAutoDefault(False)
            b.clicked.connect(action)
            buttons.addWidget(b)
            return b

        self.run = button("Run study", self.launch)
        self.cancel = button("Stop", self.request_stop)
        button(
            "Equations  ?",
            lambda: W.QMessageBox.information(self, "How shaping works", HELP),
        )
        buttons.addStretch()
        self.export = button("Save JSON…", self.save)
        self.apply = button("Apply shape", self.accept)
        button("Close", self.reject)
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.collect)
        self.reset()

    # %% [2] Worker lifecycle and preview
    def reset(self, *args):
        self.outcome = None
        self.apply.setEnabled(False)
        self.export.setEnabled(False)
        self.cancel.setEnabled(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.status.setText("Ready · search and validation run in the background.")
        self.report.setHtml(
            "<h2>Conic versus shaped</h2><p>Run a study to compare the current parent, matched control and proposed shape. The scene stays unchanged until you apply.</p><p>Review watts, spill and exit error together. With fixed EIRP, an array can capture a larger fraction while delivering fewer watts.</p><p>The angular checks use two principal cuts and all current patches. A warning appears when the two finest grids differ by more than 0.5 dB.</p>"
        )
        for i in range(1, 4):
            self.views.setTabEnabled(i, False)
        self.views.setCurrentIndex(0)

    def settings(self):
        values = {}
        for key, b in self.fields.items():
            if isinstance(b, W.QCheckBox):
                values[key] = b.isChecked()
            elif isinstance(b, W.QComboBox):
                values[key] = b.currentText()
            else:
                values[key] = b.value()
        values["budget"] = int(values["budget"])
        values["keepout"] = tuple(values.pop(k) for k in "XYZR")
        return solve.Settings(**values)

    def launch(self):
        if self.future:
            return
        self.reset()
        self.tabs.setEnabled(False)
        self.run.setEnabled(False)
        self.cancel.setEnabled(True)
        self.stop.clear()
        self.latest = "Checking control geometry…"
        self.progress.setRange(0, 0)
        self.future = self.window.pool.submit(
            solve.search,
            self.window.engine,
            self.start,
            self.settings(),
            self.stop,
            lambda message: setattr(self, "latest", message),
        )
        self.timer.start(75)

    def request_stop(self):
        self.stop.set()
        self.cancel.setEnabled(False)
        self.status.setText("Stopping after the current sample block…")

    def reject(self):
        if self.future:
            self.request_stop()
        else:
            super().reject()

    def collect(self):
        if not self.future.done():
            if not self.stop.is_set():
                self.status.setText(self.latest)
            return
        self.timer.stop()
        future, self.future = self.future, None
        self.tabs.setEnabled(True)
        self.run.setEnabled(True)
        self.reset()
        try:
            if self.stop.is_set():
                raise CancelledError()
            self.outcome = future.result()
            self.present(self.outcome.record)
        except CancelledError:
            self.status.setText("Stopped · scene unchanged.")
        except Exception as exc:
            self.status.setText("Study failed · " + str(exc))

    def present(self, r):
        self.progress.setValue(100)
        self.export.setEnabled(True)
        self.apply.setEnabled(r["accepted"])
        self.status.setText(
            f"{sum(x['evaluations'] for x in r['history'])} trials · {r['seconds']:.1f} s · "
            + (
                "Confirmed score improvement. Review the tradeoffs before applying."
                if r["accepted"]
                else "No confirmed shape improvement. The live design is unchanged."
            )
        )
        if not r["candidate_grids"]:
            self.report.setHtml(
                "<h2>No feasible spline finalist</h2>Check departure, angular limits, clearance and exit error. A wider search can test additional designs."
            )
            return
        for i in (1, 2):
            self.views.setTabEnabled(i, True)
        cols = [
            r[key][-1]
            for key in (
                "original_conic",
                "control_grids",
                "paired_conic",
                "candidate_grids",
            )
            if r[key]
        ]
        rows = [
            "<h3>Full grid · q = 12</h3><table width='100%' cellspacing='4'><tr><th>Metric</th><th>Start</th><th>Control</th><th>Twin</th><th>Shape</th></tr>"
        ]
        for k, title, scale in [
            ("main_W", "Main (mW)", 1000),
            ("radiated_W", "Radiated (mW)", 1000),
            ("spill", "Geometric spill (%)", 100),
            ("secondary_loss_W", "Secondary loss (µW)", 1e6),
            ("uniformity", "Uniformity (%)", 100),
            ("exit_deg", "Exit RMS (°)", 1),
            ("gain_dbi", "On axis (dBi)", 1),
            ("ripple_db", "Ripple (dB)", 1),
            ("side_dbc", "Side (dBc)", 1),
            ("primary_A_m", "Main RMS K (A/m)", 1),
            ("stroke_mm", "Departure (mm)", 1),
            ("slope_deg", "Slope (°)", 1),
            ("curvature_per_m", "Curvature (1/m)", 1),
            ("score", "Score", 1),
        ]:
            rows.append(
                "<tr><td>"
                + title
                + "</td>"
                + "".join(f"<td align='right'>{a[k] * scale:.5g}</td>" for a in cols)
                + "</tr>"
            )
        rows.append(
            "</table><p>Control uses the same locks. Twin uses the candidate’s exact parameters with the spline set to zero.</p>"
        )
        p = r["candidate"]
        rows.append(
            f"<b>Array</b> {p['M']} × {p['N']} · pitch {p['pitch']:.5g} mm · tapers {p['taper_m']:.4g}% / {p['taper_n']:.4g}% · roll {p['roll']:.4g}°"
        )
        if cols[-1]["main_W"] < cols[1]["main_W"]:
            rows.append(
                "<p><b>Tradeoff</b> · Main power falls relative to the control.</p>"
            )
        if not r["field_stable"]:
            rows.insert(
                0,
                "<b style='color:#efa74d'>Angular estimates vary by over 0.5 dB between grids. Treat the cuts as provisional.</b>",
            )
        self.report.setHtml("".join(rows))
        sub = opt.geometry(self.window.engine, p)[3]
        frame = sub[3:]
        x, y = shaping.sample(frame, np.ones(257), np.linspace(0, 2 * np.pi, 257))
        lo, hi = x.min(), x.max()
        bot, top = y.min(), y.max()
        u, v = np.meshgrid(np.linspace(lo, hi, 151), np.linspace(bot, top, 151))
        h = 1000 * shaping.delta(u, v, frame, p["shape"])[0]
        h[~shaping.inside(u, v, frame)] = np.nan
        self.sag.clear()
        mx = max(1e-7, float(np.nanmax(abs(h))))
        image = pg.ImageItem(h, axisOrder="row-major", levels=(-mx, mx))
        image.setLookupTable(
            pg.ColorMap([0, 0.5, 1], ["#358ce8", "#e5f1ed", "#e35c31"]).getLookupTable()
        )
        self.sag.addItem(image)
        image.setRect(QtCore.QRectF(lo, bot, hi - lo, top - bot))
        self.sag.plot(x, y, pen=pg.mkPen("#b6c9da"))
        self.sag.setTitle(f"Local sag · blue −{mx:.4g} / white 0 / red +{mx:.4g} mm")
        self.sag.setLabel("bottom", "Local x (m)")
        self.sag.setLabel("left", "Local y (m)")
        self.sag.setAspectLocked(True)
        self.sag.autoRange()
        self.plot.clear()
        if self.plot.getPlotItem().legend is None:
            self.plot.addLegend()
        self.plot.setLabel("bottom", "Angle from +Z (°)")
        self.plot.setLabel("left", "Gain (dBi)")
        self.plot.setTitle("Two principal cuts · sampled sector and side bands")
        for label, grid, colors in [
            ("Control", cols[1], ("#91aabf", "#7280cc")),
            ("Shape", cols[-1], ("#47e6c9", "#ffc660")),
        ]:
            for i, color in enumerate(colors):
                self.plot.plot(
                    grid["angles_deg"],
                    grid["cuts_dbi"][i],
                    symbol="o",
                    symbolSize=5,
                    pen=None,
                    symbolBrush=color,
                    name=label + (" YZ" if i else " XZ"),
                )
        self.views.setTabEnabled(3, bool(r["sensitivity_q4"]))
        table = [
            "<h3>Single perturbations · q = 4</h3><table cellspacing='6'><tr><th>Change</th><th>Main mW</th><th>RMS °</th><th>Gain dBi</th></tr>"
        ]
        for k, a in r["sensitivity_q4"].items():
            cell = (
                f"<td>{a['main_W'] * 1000:.5g}</td><td>{a['exit_deg']:.4g}</td><td>{a['gain_dbi']:.4g}</td>"
                if a
                else "<td>Infeasible</td>"
            )
            table.append("<tr><td>" + k + "</td>" + cell + "</tr>")
        self.checks.setHtml("".join(table) + "</table>")

    def save(self):
        path, _ = W.QFileDialog.getSaveFileName(
            self, "Save shape study", "secondary-study.json", "JSON (*.json)"
        )
        if path:
            try:
                Path(path).write_text(
                    json.dumps(self.outcome.record, allow_nan=False, indent=2),
                    encoding="utf-8",
                )
                self.status.setText("Saved " + path)
            except (OSError, ValueError) as exc:
                self.status.setText(str(exc))
