#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
panel.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Build the controls, OpenGL overlays, readouts, menus and beam views.
"""

# %% [1] Panel definitions
from pathlib import Path
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from Qt import QtCore, QtGui, QtWidgets as W
from .controls import Controls, NOTES, SPEC
from . import illumination as rf, planes, beams, optimizer
from .search_dialog import SearchDialog
from .lobes import Overlay
from .scene import Scene, Labels, Anchor
from .positions import PositionEditor, ITEMS

from .surface_views import (
    MAPS,
    ATTR,
    DEPARTURE,
    HELP,
    format_value,
    map_legend,
    color_scale,
    add_overlay,
    paint_mesh,
    render_surface,
    setup_views,
    compare,
    local_grid,
)

for _title in ("Main plot", "Secondary plot"):
    NOTES[_title] += " " + HELP
SPEC.update(
    {
        "cut_span": (
            "Cut half-span (°)",
            0,
            90,
            0.1,
            0.000001,
            180,
            "Cut angle β runs from −span to +span. A narrow window resolves large apertures.",
        ),
        "cut_angle": (
            "Cut rotation (°)",
            0,
            180,
            1,
            -3600,
            3600,
            "Transverse direction = x′ cos φ + y′ sin φ. Use 0° and 90° for orthogonal cuts.",
        ),
    }
)
NOTES.update(
    {
        "GBT reference": "Restores the GBT 100 m aperture, f = 60 m, h = 4 m and 8 m nominal secondary. Focus spacing = 11 m. Rim cone half-angle = 14.99°. Gregorian effective f/D = 190/100. Prime aim = 45.5°. Editing an optical dimension enables a circular experimental cut.",
        "Contour step": "Band i starts at max × 10^(−i Δ/10) for powers and 10^(−i Δ/20) for currents. Use smaller steps for nearly uniform illumination.",
        "Emitter": "Array axis = boresight. Reflector axis = normalized power-weighted mean exit direction. E = Σ Eᵢ exp(ikLᵢ). Estimates from isolated equivalent sources.",
        "Reactive": "R = 0.75 R₁. Ideal electric current elements include the 1/r³ and 1/r² fields. Approximate relative shape only. Mutual coupling is omitted.",
        "Fresnel": "R = √(R₁ R₂). Uses spherical path lengths |R ŝ − xᵢ| and finite-distance dipole terms.",
        "Fraunhofer": "R → ∞. Phase uses Lᵢ − ŝ·xᵢ. This independent cut remains available beyond the visible scene.",
        "Boundaries": "R₁ = 0.62 √(D³/λ), R₂ = 2D²/λ. Orange and cyan rings are spherical-cap sections at physical distances for the selected emitter.",
        "Auto span": "Half-span = min(85°, 4λ/D radians). Turn off to enter an angular half-width.",
        "Fine integration": NOTES["Resolution"],
        "Half-wave spacing": NOTES["Spacing"],
        "Auto aim": NOTES["Aim"],
        "Show rays": NOTES["Rays"],
        "Dense fan": NOTES["Dense"],
    }
)
DEFAULTS = dict(
    shape=(),
    dbi=True,
    metal_main="PEC",
    metal_sub="PEC",
    distance=25.0,
    polar=0.0,
    az=0.0,
    GHz=16.5,
    M=9,
    N=9,
    half=True,
    pitch=0.299792458 / 16.5 * 500,
    taper_m=0.0,
    taper_n=0.0,
    roll=0.0,
    eirp=0.0,
    band=1.0,
    first=False,
    second=False,
    horizontal=False,
    along1=50.0,
    along2=50.0,
    height=-5.0,
    width1=15.0,
    width2=80.0,
    width3=150.0,
    fine=False,
    cut_span=20.0,
    cut_angle=0.0,
    autoscale=True,
)


class Panel(Scene, Controls, Overlay):
    def setup_panels(self, main_layout):
        self.params.update(DEFAULTS)
        self.controls = {}
        self.tabs = W.QTabWidget()
        self.tabs.setMinimumWidth(440)
        self.tabs.setMaximumWidth(520)
        self.tabs.setStyleSheet("""
        QGroupBox {font-weight:600; border:1px solid #788799; border-radius:5px; margin-top:10px; padding-top:7px}
        QGroupBox::title {subcontrol-origin:margin; left:9px; padding:0 4px}
        QLineEdit {padding:3px; border-radius:3px; border:1px solid #768597}
        QToolButton {min-width:20px; min-height:20px; border:1px solid #768597; border-radius:10px}
        QToolButton:hover {background:#137e98; color:white}
        QTabBar::tab {padding:8px 6px} QTabBar::tab:selected {border-bottom:3px solid #1599af}
        """)
        main_layout.addWidget(self.tabs)
        self.scene = W.QVBoxLayout()
        main_layout.addLayout(self.scene, 1)

        def page(name):
            scroll = W.QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(W.QFrame.NoFrame)
            widget = W.QWidget()
            scroll.setWidget(widget)
            self.tabs.addTab(scroll, name)
            layout = W.QVBoxLayout(widget)
            layout.setAlignment(QtCore.Qt.AlignTop)
            return layout

        def group(parent, title, keys=""):
            box = W.QGroupBox(title)
            parent.addWidget(box)
            lay = W.QVBoxLayout(box)
            lay.setSpacing(3)
            for key in keys.split():
                self.field(lay, key)
            return lay

        def note(layout, text):
            label = W.QLabel(text)
            label.setWordWrap(True)
            layout.addWidget(label)
            return label

        def flags(layout, title, key):
            def change(state):
                self.params[key] = state
                self.schedule()

            return self.option(layout, title, None, self.params[key], change)

        optics = page("Optics")
        self.combo_sub = self.option(
            optics,
            "Optics",
            ["Gregorian", "Cassegrain", "Prime Focus Only"],
            "Gregorian",
            self.change_type,
        )
        self.shape_button = W.QPushButton("Optimize secondary shape…")
        self.shape_button.clicked.connect(self.open_shape)
        optics.addWidget(self.shape_button)
        self.gbt = self.option(optics, "GBT reference", None, True, self.select_gbt)
        note(
            optics,
            "Enter a value to recenter its slider. Use ? for equations and units.",
        )
        group(optics, "Main reflector", "D F hc")
        group(
            optics,
            "Secondary • conic",
            "interfocal eccentricity sub_tilt_deg sub_az_deg",
        )
        group(optics, "Secondary • cut", "D_sub slice_r slice_az_deg")

        feed = page("Feed")
        self.position = self.option(
            feed,
            "Position",
            ["Design focus", "Free", "Inner rim", "Outer rim"],
            "Design focus",
            lambda _: self.update_geometry(),
        )
        self.edge = W.QPushButton("Try Cassegrain • inner rim")
        self.edge.clicked.connect(self.rim_example)
        feed.addWidget(self.edge)
        optimize_button = W.QPushButton("Optimize Cassegrain…")
        optimize_button.clicked.connect(self.open_search)
        feed.addWidget(optimize_button)
        self.feed_inputs(group, feed)
        aim = group(feed, "Boresight")
        self.chk_auto_aim = self.option(aim, "Auto aim", None, True, self.auto_aim)
        for key in ("feed_aim_theta", "feed_aim_phi"):
            self.field(aim, key)
        self.aim_fields(False)
        fan = group(
            feed,
            "Diagnostic ray fan",
            "feed_half_angle num_planes plane_span_deg plane_start_deg rays_per_plane",
        )
        self.ray_check = self.option(fan, "Show rays", None, True, self.show_rays)

        source = page("Array")
        group(source, "Source • band-integrated EIRP", "GHz band eirp")
        arr = group(source, "Rectangular array", "M N")
        self.half = self.option(arr, "Half-wave spacing", None, True, self.track)
        self.field(arr, "pitch")
        group(source, "Beam shaping", "taper_m taper_n roll")
        adjust = W.QPushButton("Optimize weights + secondary position…")
        adjust.clicked.connect(lambda: self.open_search(current=True))
        source.addWidget(adjust)
        self.array_note = note(source, "")
        source.addWidget(self.help_button("Array factor", NOTES["Beam"]))

        maps = page("Maps")
        self.units = self.option(
            maps, "Units", ["W", "dBW", "dBm", "Jy"], "W", self.schedule
        )
        self.smap = self.option(
            maps, "Secondary plot", MAPS + [DEPARTURE], "Plain", self.schedule
        )
        self.mmap = self.option(maps, "Main plot", MAPS, "Plain", self.schedule)
        for box in (self.smap, self.mmap):
            box.setItemText(4, "RMS K · surface current (A/m)")
            box.setItemText(5, "Peak K · surface current (A/m)")
        show_views = W.QPushButton("Compare both reflectors")
        show_views.clicked.connect(lambda: compare(self))
        maps.addWidget(show_views)
        self.materials = {}
        for part, k in (("Secondary", "metal_sub"), ("Main", "metal_main")):

            def material(value, key=k):
                self.params[key] = value
                self.schedule()

            self.materials[k] = self.option(
                maps, part + " material", ["PEC", "Aluminum"], "PEC", material
            )
        shortcut = W.QPushButton("Show RMS currents on both reflectors")
        shortcut.clicked.connect(
            lambda: [c.setCurrentIndex(4) for c in (self.smap, self.mmap)]
        )
        maps.addWidget(shortcut)
        self.lines = self.option(maps, "Contour lines", None, False, self.schedule)
        self.line_labels = self.option(
            maps, "Label contours", None, True, self.schedule
        )
        self.pmap = self.option(maps, "Plane plot", MAPS[1:4], "PFD", self.schedule)
        self.step = self.option(
            maps,
            "Contour step",
            ["1 dB", "2 dB", "5 dB", "10 dB"],
            "5 dB",
            self.schedule,
        )

        note(
            maps,
            "Scales show the low threshold, midpoint and maximum in map units. The step sets band spacing. Current stays in A/m. Jy applies to flux densities only. Integrated power in Jy mode stays in W.",
        )
        self.map_report = note(maps, "")
        self.map_report.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)

        probes = page("Planes")
        note(
            probes,
            "Enable any combination of transparent probes. Select the displayed quantity and units under Maps.",
        )
        self.probes = []
        for title, key, fields in [
            ("Feed plane", "first", "along1 width1"),
            ("Return plane", "second", "along2 width2"),
            ("Horizontal plane", "horizontal", "height width3"),
        ]:
            lay = group(probes, title)
            self.probes.append(flags(lay, title, key))
            for field in fields.split():
                self.field(lay, field)
        self.plane_note = note(probes, "")

        beam = page("Fields")
        self.emitter = self.option(
            beam, "Emitter", ["Array", "Secondary", "Main"], "Array", self.schedule
        )

        def far_scale(s):
            self.params["dbi"] = s == "dBi"
            self.schedule()

        self.far_scale = self.option(
            beam, "Far-field scale", ["dBi", "Relative dB"], "dBi", far_scale
        )
        self.regions = [
            self.option(beam, name, None, False, self.schedule)
            for name in ("Reactive", "Fresnel", "Fraunhofer")
        ]
        self.initialize_lobes(beam, group, note)
        self.rings = self.option(beam, "Boundaries", None, True, self.schedule)
        self.automatic = flags(beam, "Auto span", "autoscale")
        group(beam, "Angular cross section", "cut_span cut_angle")
        self.beam_note = note(beam, "")
        note(
            beam,
            "Far-field gain assumes a lossless feed. Near fields always use relative dB. Finite-distance curves use equivalent electric dipoles. Near-field structure and sidelobes are approximate. Check convergence under Sampling → Fine integration.",
        )
        results = page("Data")
        self.lbl_metrics = note(results, "")
        self.lbl_metrics.setStyleSheet("font: 12px Consolas, monospace")
        self.lbl_metrics.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        results.addWidget(self.help_button("Readings", NOTES["Readings"]))
        self.rf_data = note(results, "")
        self.rf_data.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        positions = page("Positions")
        note(
            positions,
            "Each item has its own coordinate mode. Switch to inspect. Enter values and press Move to change geometry. Editing an optical point exits GBT reference mode.",
        )
        self.coordinate_rows = {}
        for key in ITEMS:
            editor = PositionEditor(self, key)
            positions.addWidget(editor)
            self.coordinate_rows[key] = editor
        self.setup_menu()
        self.scene_controls()

    def setup_menu(self):
        menu = self.menuBar()
        pages = menu.addMenu("&Panels")
        for i in range(self.tabs.count()):
            pages.addAction(self.tabs.tabText(i)).triggered.connect(
                lambda _, i=i: self.tabs.setCurrentIndex(i)
            )
        presets = menu.addMenu("&Optics")
        for name in ("Gregorian", "Cassegrain", "Prime Focus Only"):
            presets.addAction(name).triggered.connect(
                lambda _, n=name: self.combo_sub.setCurrentText(n)
            )
        presets.addAction("Restore GBT Gregorian").triggered.connect(
            lambda: self.preset(rf.GBT, True)
        )
        presets.addAction("Cassegrain • inner rim").triggered.connect(self.rim_example)
        presets.addSeparator()
        self.search_action = presets.addAction("Optimize Cassegrain…")
        self.search_action.setShortcut("Ctrl+Shift+O")
        self.search_action.triggered.connect(self.open_search)
        presets.addAction("Optimize weights + secondary position…").triggered.connect(
            lambda: self.open_search(current=True)
        )
        self.shape_action = presets.addAction("Optimize secondary shape…")
        self.shape_action.setShortcut("Ctrl+Shift+S")
        self.shape_action.triggered.connect(self.open_shape)
        presets.addAction("Remove spline correction").triggered.connect(
            self.clear_shape
        )
        self.undo_action = presets.addAction("Undo optimization")
        self.undo_action.setEnabled(False)
        self.undo_action.triggered.connect(self.undo_search)
        self.previous = None
        self.view_menu = menu.addMenu("&View")
        for i, (label, elevation, azimuth) in enumerate(
            [
                ("3D Iso", 25, -60),
                ("XZ Plane", 0, -90),
                ("YZ Plane", 0, 0),
                ("XY Top", 90, -90),
            ]
        ):
            action = self.view_menu.addAction(label)
            action.setShortcut(f"Ctrl+{i + 1}")
            action.triggered.connect(
                lambda _, el=elevation, az=azimuth: self.camera(el, az)
            )
        self.view_menu.addSeparator()
        for title in ("Emitter close-up", "Field limits"):
            self.view_menu.addAction(title).triggered.connect(
                lambda _, title=title: self.zoom_source(title)
            )
        visible = self.view_menu.addAction("Show rays")
        visible.setCheckable(True)
        visible.setChecked(True)
        visible.toggled.connect(self.ray_check.setChecked)
        self.ray_check.toggled.connect(visible.setChecked)
        sampling = menu.addMenu("&Sampling")
        self.dense = sampling.addAction("Dense fan")
        self.fine = sampling.addAction("Fine integration")
        for action in (self.dense, self.fine):
            action.setCheckable(True)
            action.setToolTip(NOTES[action.text()])
        self.dense.toggled.connect(lambda _: self.update_geometry())
        self.fine.toggled.connect(self.change_sampling)
        sampling.addSeparator()
        sampling.addAction("Sampling equations…").triggered.connect(
            lambda: W.QMessageBox.information(
                self,
                "Sampling",
                NOTES["Dense fan"] + "\n\n" + NOTES["Fine integration"],
            )
        )
        field = menu.addMenu("&Fields")
        for box in (
            self.probes
            + self.regions
            + [self.rings]
            + list(self.lobe_checks.values())
            + [self.expand]
        ):
            action = field.addAction(box.text())
            action.setCheckable(True)
            action.setChecked(box.isChecked())
            action.toggled.connect(box.setChecked)
            box.toggled.connect(action.setChecked)
        about = menu.addMenu("&About")
        self.manual = QtCore.QUrl.fromLocalFile(
            str(Path(__file__).resolve().parents[1] / "docs" / "manual.pdf")
        )
        about.addAction("Open local manual").triggered.connect(
            lambda: QtGui.QDesktopServices.openUrl(self.manual)
        )
        about.addAction("About the simulator").triggered.connect(self.about)

    def about(self):
        W.QMessageBox.about(
            self,
            "About Offset Dual Reflector",
            f"<h2>Offset Dual Reflector {self.version}</h2><p>William W. Wallace<br>Author of the original optical simulator</p>"
            f"<p>Python 3.12 • Qt.py • OpenGL</p><a href='{self.manual.toString()}'>Local user manual</a>",
        )

    def preset(self, values, reference):
        self.params["shape"] = ()
        self.params.update(values)
        for key in values:
            if key in self.controls:
                self.sync(key)
        for box, val in (
            (self.combo_sub, self.params["sub_type"]),
            (self.position, "Design focus"),
        ):
            box.blockSignals(True)
            box.setCurrentText(val)
            box.blockSignals(False)
        self.gbt.blockSignals(True)
        self.gbt.setChecked(reference)
        self.gbt.blockSignals(False)
        self.chk_auto_aim.setChecked(True)
        self.update_geometry()

    def select_gbt(self, checked):
        if checked:
            self.preset(rf.GBT, True)
        else:
            self.update_geometry()

    def rim_example(self):
        self.preset(rf.EXPERIMENT, False)
        self.position.setCurrentText("Inner rim")
        self.chk_auto_aim.setChecked(True)
        self.smap.setCurrentText("PFD")
        self.mmap.setCurrentText("PFD")
        self.update_geometry()

    def change_type(self, name):
        self.params["shape"] = ()
        p = self.params
        if name == "Cassegrain":
            self.gbt.setChecked(False)
        p["sub_type"] = name
        if (
            name != "Prime Focus Only"
            and not self.limits("eccentricity")[0]
            <= p["eccentricity"]
            <= self.limits("eccentricity")[1]
        ):
            p["eccentricity"] = 0.65 if name == "Gregorian" else 1.45
            self.sync("eccentricity")
        self.update_geometry()

    def aim_fields(self, enabled):
        for key in ("feed_aim_theta", "feed_aim_phi"):
            for item in self.controls[key]:
                item.setEnabled(enabled)

    def auto_aim(self, checked):
        self.params["auto_aim"] = checked
        self.aim_fields(not checked)
        self.update_geometry()

    def camera(self, elevation, azimuth):
        self.view.setCameraPosition(
            pos=QtGui.QVector3D(45, 0, 35),
            distance=230,
            elevation=elevation,
            azimuth=azimuth,
        )
        self.schedule()

    def change_sampling(self, checked):
        self.params["fine"] = checked
        self.schedule()

    def open_shape(self):
        from .shape_dialog import ShapeDialog

        if self.geometry[3] is None:
            W.QMessageBox.information(
                self, "Secondary required", "Select Gregorian or Cassegrain first."
            )
            return
        dialog = ShapeDialog(self)
        try:
            if (
                dialog.exec() == W.QDialog.Accepted
                and dialog.outcome
                and dialog.outcome.proposal
            ):
                self.apply_search(dialog.outcome)
        finally:
            dialog.deleteLater()

    def clear_shape(self):
        if not self.params["shape"]:
            return
        p = optimizer.seed(self, True)
        p["shape"] = ()
        from types import SimpleNamespace

        self.apply_search(SimpleNamespace(proposal=p))

    def open_search(self, checked=False, current=False):
        if current and self.params["sub_type"] == "Prime Focus Only":
            W.QMessageBox.information(
                self,
                "Secondary required",
                "Select Gregorian or Cassegrain to optimize the secondary.",
            )
            return
        dialog = SearchDialog(self, current=current)
        try:
            if (
                dialog.exec() == W.QDialog.Accepted
                and dialog.outcome
                and dialog.outcome.proposal
            ):
                self.apply_search(dialog.outcome)
        finally:
            dialog.deleteLater()

    def apply_search(self, result):
        if not result.proposal:
            return
        updates = optimizer.gui_values(self.engine, result.proposal)
        updates["fine"] = True
        self.previous = (
            {key: self.params[key] for key in updates},
            self.position.currentText(),
            self.gbt.isChecked(),
        )
        self.set_design(updates, "Free", result.proposal.get("cone", False))
        self.undo_action.setEnabled(True)

    def undo_search(self):
        if self.previous:
            self.set_design(*self.previous)
            self.previous = None
            self.undo_action.setEnabled(False)

    def set_design(self, values, mode, gbt):
        self.params.update(values)
        for box, name in ((self.position, mode), (self.combo_sub, values["sub_type"])):
            box.blockSignals(True)
            box.setCurrentText(name)
            box.blockSignals(False)
        for box, checked in (
            (self.gbt, gbt),
            (self.chk_auto_aim, values["auto_aim"]),
            (self.fine, values["fine"]),
            (self.half, values["half"]),
        ):
            box.blockSignals(True)
            box.setChecked(checked)
            box.blockSignals(False)
        self.aim_fields(not values["auto_aim"])
        for key in values.keys() & self.controls.keys():
            self.sync(key)
        self.update_geometry()
        self.refresh()

    def setup_scene(self):
        setup_views(self)
        self.scene.addWidget(self.view, 3)
        self.labels = Labels(self)
        self.view.installEventFilter(self)
        self.progress_bar = W.QProgressBar()
        self.progress_bar.setFixedHeight(18)
        self.progress_bar.setStyleSheet(
            "QProgressBar {text-align:center;border:0;background:#1c2d3c;color:white} QProgressBar::chunk {background:#087e84}"
        )
        self.scene.addWidget(self.progress_bar)
        self.pending_map = None
        self.revision = 0
        self.monitor = QtCore.QTimer(self)
        self.monitor.timeout.connect(self.monitor_work)
        self.monitor.start(55)
        self.lobe_legend = W.QLabel()
        self.lobe_legend.setWordWrap(True)
        self.lobe_legend.setStyleSheet("background:#152331;color:#ecf5ff;padding:5px;")
        self.lobe_legend.hide()
        self.scene.addWidget(self.lobe_legend)
        self.aux = []
        self.beam_plot = pg.PlotWidget(background="#10141a")
        self.beam_plot.setMinimumHeight(180)
        self.beam_plot.setLabel("bottom", "Angle from reference axis", units="°")
        self.beam_plot.setLabel("left", "Relative field", units="dB")
        self.beam_plot.getAxis("bottom").enableAutoSIPrefix(False)
        self.beam_plot.showGrid(x=True, y=True, alpha=0.22)
        self.beam_plot.addLegend(
            offset=(8, 6), brush=pg.mkBrush(11, 19, 27, 210), labelTextColor="#f4f7ff"
        )
        self.beam_plot.hide()
        self.scene.addWidget(self.beam_plot, 2)
        self.legend = W.QLabel()
        self.legend.setWordWrap(True)
        self.legend.setTextFormat(QtCore.Qt.RichText)
        self.legend.setStyleSheet("background:#102132;color:#e2effb;padding:4px")
        self.scene.addWidget(self.legend)
        self.summary = W.QLabel()
        self.summary.setWordWrap(True)
        self.summary.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.summary.setStyleSheet(
            "padding:7px;background:#142735;color:#d4eef1;border-radius:4px"
        )
        self.scene.addWidget(self.summary)
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(lambda: self.refresh(background=True))
        self.map_key = None
        self.cut_key = None
        self.job_timer = QtCore.QTimer(self)
        self.job_timer.timeout.connect(self.collect)
        self.job = None
        self.next_job = None

    def zoom_source(self, title):
        self.refresh()
        if self.frame is None:
            return
        origin, axis, size = self.frame
        a, b = beams.limits(size, rf.spacing(self.params)[0])
        scale = max(0.05, size * 2.6)
        if title == "Field limits":
            scale = max(scale, b * 2.5)
        self.view.setCameraPosition(
            pos=QtGui.QVector3D(*origin), distance=scale, elevation=21, azimuth=-61
        )
        self.refresh()

    def show_rays(self, state):
        self.rays_valid.setVisible(state)
        self.rays_spillover.setVisible(state)

    def source_point(self, target, focus, focal):
        p = self.params
        mode = self.position.currentText()
        if mode == "Free":
            return target + p["distance"] * rf.polar_vector(p["polar"], p["az"])
        feed = focus
        if mode != "Design focus":
            feed = rf.main_point(p, p["D"] / 2 if mode == "Outer rim" else -p["D"] / 2)
        delta = feed - target
        dist = np.linalg.norm(delta)
        for key, val in zip(
            ("distance", "polar", "az"),
            (
                dist,
                np.degrees(np.arctan2(np.hypot(*delta[:2]), -delta[2])),
                np.degrees(np.arctan2(delta[1], delta[0])),
            ),
        ):
            if p[key] != val:
                p[key] = val
                self.sync(key)
        return feed

    def schedule(self, *_):
        self.revision += 1
        self.timer.start(90)
        if hasattr(self, "progress_bar"):
            self.progress_bar.setRange(0, 0)
            self.progress_bar.setToolTip("Updating surfaces and contours")
            self.progress_bar.show()

    def monitor_work(self):
        if self.pending_map:
            key, rev, job = self.pending_map
            if job.done():
                self.pending_map = None
                if rev == self.revision:
                    try:
                        self.results = job.result()
                        self.map_key = key
                        self.refresh(background=True)
                    except Exception as exc:
                        self.summary.setText("Map update failed · " + str(exc))
                elif not self.timer.isActive():
                    self.refresh(background=True)
        busy = self.pending_map or self.timer.isActive()
        total = sum(c.isChecked() for c in self.lobe_checks.values()) + int(
            any(c.isChecked() for c in self.regions)
        )
        remaining = len(self.lobe_tasks) + int(bool(self.job or self.next_job))
        if busy:
            self.progress_bar.setRange(0, 0)
            self.progress_bar.setFormat("Updating surfaces…")
            self.progress_bar.show()
        elif remaining:
            self.progress_bar.setRange(0, max(1, total))
            self.progress_bar.setValue(max(0, total - remaining))
            self.progress_bar.setToolTip("Computing field cuts and beam overlays")
            self.progress_bar.setFormat("Computing fields · %v / %m")
            self.progress_bar.show()
        else:
            self.progress_bar.hide()

    # %% [2] Colored meshes and live readings
    overlay = add_overlay
    paint = paint_mesh

    def refresh(self, background=False):
        self.timer.stop()
        p = self.params
        if not background:
            self.revision += 1
            if self.pending_map:
                self.pending_map[2].cancel()
                self.pending_map = None
        feed, target, axes, sub = self.geometry
        key = (
            tuple(
                p[k]
                for k in (
                    "D",
                    "F",
                    "hc",
                    "main_az",
                    "sub_type",
                    "D_sub",
                    "interfocal",
                    "eccentricity",
                    "sub_tilt_deg",
                    "sub_az_deg",
                    "slice_r",
                    "slice_az_deg",
                    "GHz",
                    "M",
                    "N",
                    "pitch",
                    "half",
                    "roll",
                    "taper_m",
                    "taper_n",
                    "shape",
                    "metal_main",
                    "metal_sub",
                    "eirp",
                    "fine",
                )
            )
            + (self.gbt.isChecked(),)
            + tuple(feed)
            + tuple(np.ravel(axes))
        )
        if key != self.map_key and background:
            if not self.pending_map:
                self.pending_map = (
                    key,
                    self.revision,
                    self.pool.submit(
                        rf.evaluate, p.copy(), feed, axes, sub, 8 if p["fine"] else 4
                    ),
                )
            return
        for item in self.aux:
            self.view.removeItem(item)
        self.aux.clear()
        self.draw_axes()
        if key != self.map_key:
            self.results = rf.evaluate(p, feed, axes, sub, 8 if p["fine"] else 4)
            self.map_key = key
        sr, mr, angle, minimum, far, inc, out, emitters = self.results
        self.probe_data = planes.sample(p, feed, target, axes, sub, inc, out)
        self.sub_mesh.setVisible(sub is not None and self.smap.currentText() == "Plain")
        self.main_dish_mesh.setVisible(self.mmap.currentText() == "Plain")
        wave, pitch = rf.spacing(p)
        scale, band = self.units.currentText(), p["band"]

        def fmt(v, k):
            return format_value(v, scale, band, k)

        step = int(self.step.currentText().split()[0])
        rows = []
        legend = []
        summary = []
        for label, result, box, xyz in (
            ("Secondary", sr, self.smap, self.sub_grid if sub is not None else None),
            ("Main", mr, self.mmap, self.main_grid),
        ):
            dock = self.reflectors[label]
            if result is None:
                dock.snapshot = None
                dock.render()
                continue
            local = local_grid(xyz, sub if label == "Secondary" else None)
            departure = self.sub_departure if label == "Secondary" else None
            dock.snapshot = (local, departure, result, step, fmt)
            dock.render()
            kind = (
                box.currentText()
                if box.currentIndex() >= len(MAPS)
                else MAPS[box.currentIndex()]
            )
            if kind != "Plain":
                legend.append(
                    render_surface(
                        self, label, xyz, local, departure, result, kind, step, fmt
                    )
                )
            power = fmt(result.watts, "Power")
            summary.append(f"{label} {power}")
            metal = p["metal_main" if label == "Main" else "metal_sub"]
            rows.append(f"<b>{label}</b> · {metal} · {power}")
            for kind, attr in ATTR.items():
                data = getattr(result, attr)
                rows.append(f"{kind} max &nbsp; {fmt(data.max(), kind)}")
        if sr is not None:
            summary.append(
                f"Transfer {100 * mr.watts / sr.watts:.2f}%"
                if sr.watts
                else "No secondary illumination"
            )
            rows.append(
                "GBT • nominal 8 m • cone cut 14.99°"
                if sub[-1]
                else f"Secondary cut Ø {2 * sub[7]:.4g} m · radius offset {np.hypot(sub[5], sub[6]):.4g} m"
            )
        summary.append(
            f"Exit RMS {angle:.4g}°" if angle is not None else "No main illumination"
        )
        if minimum < far:
            summary.append("⚠ Inside array far-field limit • approximate")
        if p["band"] >= 2000 * p["GHz"]:
            summary.append("⚠ Band extends to zero frequency • reduce bandwidth")
        if pitch > wave:
            summary.append("⚠ Pitch > λ • grating lobes possible")
        if self.gbt.isChecked():
            summary.insert(0, "GBT • f/D 1.9" if sub is not None else "GBT • f/D 0.6")
        if (
            sub is not None
            and sub[-1]
            and any(p[k] != rf.GBT[k] for k in ("sub_tilt_deg", "sub_az_deg"))
        ):
            summary[0] = "Modified Gregorian • GBT cone"
        if p["shape"]:
            summary.insert(0, f"Shaped • {int(np.sqrt(len(p['shape'])))}² controls")
        self.summary.setText("   |   ".join(summary))
        self.array_note.setText(
            f"λ = {wave * 1000:.6g} mm   •   u/λ = {pitch / wave:.4g}\n"
            f"{p['M'] * p['N']} elements   •   {fmt(10 ** (p['eirp'] / 10), 'Power')} EIRP\n"
            f"Array far-field boundary {far:.5g} m   •   nearest sample {minimum:.5g} m"
        )
        pr = []
        kind = self.pmap.currentText()
        for pl in self.probe_data:
            data = getattr(pl, ATTR[kind])
            self.paint(pl.grid(True), color_scale(data, kind, step), False)
            self.draw_contours(pl.grid(True), data, step, kind, fmt, False)
            tag = Anchor(pos=pl.grid(True)[-1, 0], text=pl.name, color="#bbe4ff")
            tag.setDepthValue(100)
            self.overlay(tag)
            legend.append(map_legend(pl.name + " plane", kind, data.max(), step, fmt))
            pr.append(
                f"<b>{pl.name}</b> · {fmt(pl.power.sum(), 'Power')} crossing<br>"
                f"PFD max {fmt(pl.pfd.max(), 'PFD')} · normal max {fmt(pl.flux.max(), 'Normal flux')}<br>"
                f"Cell max {fmt(pl.power.max(), 'Power')}"
            )
        if sub is None and p["second"]:
            pr.append("Return plane requires a secondary.")
        self.plane_note.setText("<br>".join(pr))
        if p["sub_type"] == "Cassegrain":
            try:
                total = optimizer.emitted(p)
                rows.append(
                    f"RF spill (total) {100 * (1 - mr.watts / total):.3f}% · radiated {fmt(total, 'Power')}"
                    if sr.watts <= total * 1.001
                    else "RF spill unresolved • check sampling and range"
                )
                if sr.watts:
                    rows.append(
                        f"Return spill {100 * (1 - mr.watts / sr.watts):.3f}% · fan counts shown separately"
                    )
            except ValueError:
                rows.append("RF spill unavailable at this electrical size")
        if sr is not None and p["metal_sub"] != "PEC":
            rows.append("Transfer and spill include secondary absorption.")
        rows.extend(pr)
        rows.append("Source XYZ (m) " + ", ".join(f"{v:.5g}" for v in feed))
        report = "<br>".join(rows)
        self.rf_data.setText(report)
        self.map_report.setText(report)
        self.legend.setVisible(bool(legend))
        self.legend.setText("<br>".join(legend))
        self.draw_fields(emitters, feed, target, axes, sub)
        self.render_lobes()

    # %% [3] Physical boundary arcs and asynchronous beam cuts
    def draw_fields(self, emitters, feed, target, axes, sub):
        p = self.params
        name = self.emitter.currentText()
        wave, pitch = rf.spacing(p)
        enabled = tuple(b.isChecked() for b in self.regions)
        self.beam_plot.setVisible(any(enabled))
        if name == "Array":
            frame = feed, axes[2], pitch * np.hypot(p["M"] - 1, p["N"] - 1)
        elif name in emitters:
            frame = (
                target if name == "Secondary" else self.dish_center,
                emitters[name][3],
                2 * sub[7] if name == "Secondary" else p["D"],
            )
        else:
            self.frame = None
            self.beam_note.setText("No illuminated surface for this emitter.")
            self.beam_plot.hide()
            self.cut_key = None
            self.next_job = None
            return
        origin, axis, size = frame
        self.frame = frame
        a, b = beams.limits(size, wave)
        note = (
            f"Reactive → Fresnel  {a:.5g} m\nFresnel → far  {b:.5g} m\nAxis  "
            + ", ".join(f"{v:.4f}" for v in axis)
        )
        if size < wave:
            note += "\nAperture < λ. Conventional region estimates omitted."
        self.beam_note.setText(
            note + "\nOrange = reactive limit • cyan = far-field limit"
            if size >= wave
            else note
        )
        if name == "Array" and self.view.opts["distance"] < max(5.0, size * 30):
            positions = (
                axes[0]
                * np.linspace(-(p["M"] - 1) / 2, (p["M"] - 1) / 2, min(128, p["M"]))[
                    :, None
                ]
            )
            positions = (
                positions[:, None, :]
                + axes[1]
                * np.linspace(-(p["N"] - 1) / 2, (p["N"] - 1) / 2, min(128, p["N"]))[
                    :, None
                ]
            )
            self.overlay(
                gl.GLScatterPlotItem(
                    pos=feed + pitch * positions.reshape(-1, 3),
                    color=(0.1, 0.9, 0.9, 1),
                    size=5,
                    pxMode=True,
                )
            )
        if self.rings.isChecked() and size >= wave:
            x = rf.unit(np.cross([0, 1, 0] if abs(axis[1]) < 0.95 else [1, 0, 0], axis))
            y = np.cross(axis, x)
            az = np.linspace(0, 2 * np.pi, 121)[:, None]
            for r, color, title in [
                (a, "#ff9860", "Fresnel"),
                (b, "#58d5e4", "Far field"),
            ]:
                if (
                    r > 10 * self.view.opts["distance"]
                    or r < 0.005 * self.view.opts["distance"]
                ):
                    continue
                for deg in (12, 28, 45):
                    t = np.radians(deg)
                    points = origin + r * (
                        np.cos(t) * axis + np.sin(t) * (np.cos(az) * x + np.sin(az) * y)
                    )
                    self.overlay(
                        gl.GLLinePlotItem(
                            pos=points, color=pg.glColor(color), width=1.3
                        )
                    )
                self.overlay(
                    Anchor(
                        pos=origin + r * axis, text=f"{title} · {r:.3g} m", color=color
                    )
                )
        key = (
            self.map_key,
            name,
            enabled,
            p["cut_span"],
            p["cut_angle"],
            p["autoscale"],
            p["dbi"],
        )
        if key == self.cut_key:
            return
        self.cut_key = key
        self.next_job = None
        self.beam_plot.clear()
        if any(enabled):
            self.beam_plot.setTitle("Calculating field cuts…")
            self.next_job = (key, (p.copy(), axes, name, frame, enabled, emitters))
            self.job_timer.start(45)

    def collect(self):
        if self.job is not None:
            key, future = self.job
            if not future.done():
                return
            self.job = None
            if key == self.cut_key:
                try:
                    traces = future.result()
                    for x, y, label, color in traces:
                        self.beam_plot.plot(
                            x, y, name=label, pen=pg.mkPen(color, width=2)
                        )
                    self.beam_plot.setTitle(
                        key[1]
                        + (
                            " • estimated gain / relative near field"
                            if any("dBi" in t[2] for t in traces)
                            else " • relative field"
                        )
                        if traces
                        else "Finite region unavailable • select Fraunhofer"
                    )
                    if traces:
                        self.beam_plot.setXRange(x[0], x[-1], padding=0.01)
                        peak = max(float(t[1].max()) for t in traces)
                        dbi = any("dBi" in t[2] for t in traces)
                        self.beam_plot.setLabel(
                            "left",
                            (
                                "Gain (dBi) / near (rel dB)"
                                if dbi and len(traces) > 1
                                else ("Gain (dBi)" if dbi else "Relative (dB)")
                            ),
                        )
                        self.beam_plot.setYRange(
                            min(0, peak) - 60 if len(traces) > 1 else peak - 60,
                            peak + 2,
                            padding=0,
                        )
                except Exception as exc:
                    self.beam_plot.setTitle(str(exc))
        if self.next_job:
            key, args = self.next_job
            self.job = key, self.pool.submit(beams.cuts, *args)
            self.next_job = None
        else:
            self.job_timer.stop()
