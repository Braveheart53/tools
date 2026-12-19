#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
surface_views.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Isolate each reflector in its physical local frame. Share meshes, RF samples,
unit conversion and contour calculations with the full optical scene.
"""

# %% [1] Surface quantities and physical coordinates
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from Qt import QtCore, QtGui, QtWidgets as W
from . import illumination as rf
from .scene import Scene, Labels

HEIGHT = "Surface height"
DEPARTURE = "Conic departure"
MAPS = ["Plain", "PFD", "Normal flux", "Power / cell", "RMS K", "Peak K", HEIGHT]
ATTR = dict(zip(MAPS[1:6], ["pfd", "flux", "power", "rms", "peak"]))
HELP = (
    "Surface height = z − z at the cut center, in metres. Use global Z on the main "
    "and the local conic axis on the secondary. Conic departure = 1000 × (z − z_parent) "
    "in mm on the secondary. Geometry uses nine equal intervals between vertex extrema. "
    "PFD = incident power per perpendicular area. Normal flux = PFD × |n·s|. "
    "Cell power = normal flux × area. K is sheet current in A/m, peak = √2 × RMS. "
    "RF color thresholds follow Maps → Units and Contour step. "
    "Drag to orbit, middle-drag to pan and scroll to zoom. Fit restores the full surface."
)


def local_grid(xyz, sub):
    relative = xyz - xyz[0, 0]
    return relative if sub is None else relative @ sub[2].T


def physical_map(local, departure, kind):
    """Return exact node values, interior contours and colors at cell midpoints."""
    values = local[..., 2] if kind == HEIGHT else 1000 * departure
    lo, hi = float(values.min()), float(values.max())
    middle = (
        values[1:, 1:] + values[:-1, 1:] + values[1:, :-1] + values[:-1, :-1]
    ) * 0.25
    if hi == lo:
        return values, (), np.broadcast_to(RGB[4], middle.shape + (4,)).copy()
    levels = np.linspace(lo, hi, 10)[1:-1]
    return values, levels, RGB[np.searchsorted(levels, middle, side="right")]


PALETTE = [
    "#192738",
    "#323177",
    "#3356a5",
    "#167ead",
    "#129e99",
    "#60bc74",
    "#c9d953",
    "#ffbd47",
    "#fa6545",
]
RGB = np.array([pg.glColor(c) for c in PALETTE])


def format_value(value, scale, band, kind):
    if kind == HEIGHT:
        return f"{value:.5g} m"
    if kind == DEPARTURE:
        return f"{value:.5g} mm"
    if kind in ("Peak K", "RMS K"):
        return f"{value:.4g} A/m"
    val, unit = rf.convert(value, scale, band, kind not in ("Power / cell", "Power"))
    return f"{val:.5g} {unit}"


def color_scale(a, kind, step):
    factor = 20 if kind in ("Peak K", "RMS K") else 10
    db = factor * np.log10(np.maximum(a / max(a.max(), 1e-280), 1e-20))
    return RGB[np.clip(np.floor((db + 8 * step) / step).astype(int) + 1, 0, 8)]


def map_legend(label, kind, peak, step, fmt):
    """Each color breakpoint uses the same conversion as its isoline and tab readout."""
    title = f"<b>{label} · {kind}</b>"
    if peak <= 0:
        return title + " &nbsp; no illumination"
    b = 20 if kind in ("RMS K", "Peak K") else 10
    ticks = [fmt(peak * 10 ** (-i * step / b), kind) for i in range(8, -1, -1)]

    def chips(colors):
        return "".join(
            f'<span style="background:{color}">&nbsp;&nbsp;&nbsp;</span>'
            for color in colors
        )

    return (
        title
        + " &nbsp; "
        + chips(PALETTE[:1])
        + " &lt; "
        + ticks[0]
        + " &nbsp; "
        + chips(PALETTE[1:5])
        + " "
        + ticks[4]
        + " "
        + chips(PALETTE[5:])
        + " &nbsp; "
        + ticks[-1]
    )


def add_overlay(self, item):
    self.view.addItem(item)
    self.aux.append(item)


def paint_mesh(self, xyz, colors, polar=True):
    if polar:
        # Polar mesh stores a center fan then the two halves of every annulus.
        verts = np.concatenate([xyz[:1, 0], xyz[1:, :-1].reshape(-1, 3)])
        faces = self.faces
        rgba = np.concatenate(
            [colors[0], colors[1:].reshape(-1, 4), colors[1:].reshape(-1, 4)]
        )
    else:
        w = len(xyz)
        verts = xyz.reshape(-1, 3)
        i = np.arange(w * w, dtype=np.int32).reshape(w, w)[:-1, :-1].reshape(-1, 1)
        faces = (i + np.array([0, w, 1, 1, w, w + 1], np.int32)).reshape(-1, 3)
        rgba = colors.reshape(-1, 4).repeat(2, axis=0)
        rgba[:, 3] = np.where(rgba[:, 0] == RGB[0, 0], 0.14, 0.77)
        border = xyz[[0, 0, -1, -1, 0], [0, -1, -1, 0, 0]]
        self.overlay(
            gl.GLLinePlotItem(pos=border, color=(0.76, 0.88, 0.99, 0.9), width=2)
        )
    md = gl.MeshData(vertexes=verts, faces=faces, faceColors=rgba.astype("f"))
    self.overlay(
        gl.GLMeshItem(
            meshdata=md,
            smooth=False,
            computeNormals=False,
            glOptions="opaque" if polar else "translucent",
        )
    )


# %% [2] Shared rendering
def render_surface(target, label, xyz, local, departure, result, kind, step, fmt):
    if kind in ATTR:
        data = getattr(result, ATTR[kind])
        target.paint(xyz, color_scale(data, kind, step))
        target.draw_contours(xyz, data, step, kind, fmt)
        return map_legend(label, kind, data.max(), step, fmt)
    values, levels, colors = physical_map(local, departure, kind)
    target.paint(xyz, colors)
    target.draw_contours(xyz, values, step, kind, fmt, levels=levels)
    low, high = values.min(), values.max()
    chips = "".join(
        f'<span style="background:{c}">&nbsp;&nbsp;</span>' for c in PALETTE
    )
    scale = fmt(low, kind)
    if len(levels):
        scale += " &nbsp; " + chips + " &nbsp; " + fmt(high, kind)
    else:
        scale += " · constant"
    return f"<b>{label} · {kind}</b> &nbsp; {scale}"


class ReflectorDock(W.QDockWidget):
    """Local camera and plot selection. Hidden views consume no map calculation."""

    view_basis = Scene.view_basis
    projection = Scene.projection
    draw_contours = Scene.draw_contours
    draw_line = Scene.draw_line
    overlay = add_overlay
    paint = paint_mesh

    def __init__(self, owner, label):
        super().__init__(label + " reflector", owner)
        self.setObjectName(label + "ReflectorView")
        self.setAllowedAreas(
            QtCore.Qt.LeftDockWidgetArea | QtCore.Qt.RightDockWidgetArea
        )
        self.faces = owner.faces
        self.label = label
        self.aux = []
        self.snapshot = None
        self.radius = None
        self.fitted = True
        body = W.QWidget()
        self.setWidget(body)
        layout = W.QVBoxLayout(body)
        layout.setContentsMargins(4, 2, 4, 4)
        layout.setSpacing(3)
        row = W.QHBoxLayout()
        layout.addLayout(row)
        self.mode = W.QComboBox()
        self.mode.addItems(MAPS[1:] + ([DEPARTURE] if label == "Secondary" else []))
        self.mode.setCurrentText(HEIGHT)
        self.mode.setToolTip(HELP)
        row.addWidget(self.mode, 1)
        for title, action in (("Fit", self.fit), ("Top", self.top), ("?", self.help)):
            button = W.QPushButton(title)
            button.setMaximumWidth(45)
            button.clicked.connect(action)
            row.addWidget(button)
        self.view = gl.GLViewWidget()
        self.view.setMinimumSize(305, 135)
        self.view.setBackgroundColor("#10141a")
        layout.addWidget(self.view, 1)
        self.labels = Labels(self)
        self.view.installEventFilter(self)
        self.legend = W.QLabel()
        self.legend.setStyleSheet("background:#152331;color:#ecf5ff;padding:4px")
        self.legend.setWordWrap(True)
        layout.addWidget(self.legend)
        options = W.QHBoxLayout()
        layout.addLayout(options)
        self.lines = W.QCheckBox("Contours")
        self.line_labels = W.QCheckBox("Labels")
        for box in (self.lines, self.line_labels):
            box.setChecked(True)
            box.toggled.connect(self.render)
            options.addWidget(box)
        self.line_labels.setToolTip("Show physical contour values when Contours is on")
        options.addStretch()
        self.mode.currentTextChanged.connect(self.render)
        self.visibilityChanged.connect(self.render)
        self.view.setCameraPosition(elevation=62, azimuth=-75)
        owner.addDockWidget(QtCore.Qt.RightDockWidgetArea, self)
        self.hide()

    def help(self):
        W.QMessageBox.information(self, "Reflector maps", HELP)

    def eventFilter(self, obj, event):
        if obj is getattr(self, "view", None):
            t = event.type()
            if t == QtCore.QEvent.Resize:
                self.labels.setGeometry(self.view.rect())
                if self.fitted:
                    self.fit()
            if t in (
                QtCore.QEvent.Wheel,
                QtCore.QEvent.MouseButtonPress,
                QtCore.QEvent.KeyPress,
            ):
                self.fitted = False
            if t in (
                QtCore.QEvent.Resize,
                QtCore.QEvent.Wheel,
                QtCore.QEvent.MouseMove,
                QtCore.QEvent.KeyPress,
            ):
                self.labels.update()
        return super().eventFilter(obj, event)

    def fit(self):
        if self.radius:
            ratio = min(1, self.view.height() / max(self.view.width(), 1))
            half = np.deg2rad(self.view.opts["fov"] / 2)
            dist = 1.07 * self.radius * np.sqrt(1 + 1 / (np.tan(half) * ratio) ** 2)
            self.view.setCameraPosition(pos=QtGui.QVector3D(0, 0, 0), distance=dist)
            self.fitted = True
            self.labels.update()

    def top(self):
        self.view.setCameraPosition(elevation=90, azimuth=-90)
        self.fit()

    def render(self, *_):
        if not self.isVisible():
            return
        self.view.clear()
        self.aux.clear()
        self.labels.update()
        self.mode.setEnabled(self.snapshot is not None)
        if self.snapshot is None:
            self.radius = None
            self.legend.setText(
                "No secondary in prime focus mode."
                if self.label == "Secondary"
                else "Waiting for geometry"
            )
            return
        local, departure, result, step, fmt = self.snapshot
        radius = float(np.linalg.norm(local, axis=-1).max())
        if self.radius is None or (self.fitted and radius != self.radius):
            self.radius = radius
            self.fit()
        self.radius = radius
        kind = self.mode.currentText()
        text = render_surface(
            self, self.label, local, local, departure, result, kind, step, fmt
        )
        self.legend.setText(text.split("</b>")[-1].replace("&nbsp; ", "", 1).strip())
        self.overlay(gl.GLLinePlotItem(pos=local[-1], color=(0.8, 0.92, 1, 1), width=1))


def setup_views(owner):
    owner.reflectors = {}
    owner.view_menu.addSeparator()
    show = owner.view_menu.addAction("Compare both reflectors")
    show.setShortcut("Ctrl+Shift+R")
    show.triggered.connect(lambda: compare(owner))
    for name in ("Main", "Secondary"):
        dock = ReflectorDock(owner, name)
        owner.reflectors[name] = dock
        owner.view_menu.addAction(dock.toggleViewAction())


def compare(owner):
    for dock in owner.reflectors.values():
        dock.show()
        dock.raise_()
    docks = [d for d in owner.reflectors.values() if not d.isFloating()]
    if len(docks) == 2:
        owner.splitDockWidget(*docks, QtCore.Qt.Vertical)
        owner.resizeDocks(docks, [1, 1], QtCore.Qt.Vertical)
        owner.resizeDocks(
            [docks[0]], [max(315, owner.width() // 4)], QtCore.Qt.Horizontal
        )
