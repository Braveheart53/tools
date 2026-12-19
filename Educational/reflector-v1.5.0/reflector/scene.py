#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scene.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Feed manipulation, labeled surface isolines and optional local axes.
"""

# %% [1] Feed and frame controls
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from Qt import QtCore, QtGui, QtWidgets as W
from . import illumination as rf, planes
from .controls import NOTES, SPEC
from .positions import ITEMS, polar

CART = ("dx", "dy", "dz")
for k in CART:
    SPEC[k] = (
        "Δ" + k[1].upper() + " (m)",
        -75,
        75,
        0.1,
        -10000,
        10000,
        "Δ = source − target in global axes. r = √(ΔX²+ΔY²+ΔZ²). Enter a signed offset to select Free.",
    )
NOTES.update(
    {
        "Coordinates": "Polar is measured from −Z, with azimuth from +X. Cartesian offsets are source minus target. Use Positions for absolute XYZ.",
        "Drag feed": "Drag the green source marker with the left button. The default plane faces the camera. Shift-drag vertically to change depth. Orbit or change the plane for a different constraint.",
        "Drag plane": "Constrain the displacement by n·Δ = 0. For a plane seen edge-on, orbit first. Shift changes depth along the view axis.",
        "Far-field scale": "G = 4π U / Pfeed in dBi after 10 log₁₀. Assumes a lossless feed. Reflectors use coherent physical-optics currents and include capture. Relative mode normalizes each trace or cone. Finite regions are always relative.",
        "Contour lines": "Linear interpolation of averaged vertex values between surface cells. Levels are measured down from each map maximum. Lines are drawn over the mesh for visibility.",
        "Label contours": "One physical value per visible contour level. Zoom a small surface for readability. K is in A/m.",
    }
)
for part in ("Main", "Secondary"):
    NOTES[part + " material"] = (
        "PEC assumes zero resistance. Aluminum uses σ = 35 MS/m, Rs = √(πfμ₀/σ), a smooth thick conductor. K = n × Htotal. Absorbed flux = Rs |Krms|²."
    )
FRAMES = {
    "world": "Global XYZ",
    "primary": "Primary focus F₁",
    **{k: v[0] for k, v in ITEMS.items()},
    "target": "Aim target",
    "array": "Array M, N, boresight",
}
COLORS = ("#ff7369", "#6ddb92", "#63b8ff")


def isolines(grid, data, step, is_current, disk, levels=None):
    """Interpolate linear values on triangles. Wrap azimuth and merge the polar origin."""
    if levels is None:
        if data.max() <= 0:
            return
        levels = (
            data.max() * 10 ** (-step * i / (20 if is_current else 10))
            for i in range(1, 9)
        )
        a = np.pad(data, 1, mode="edge")
        if disk:
            a[:, 0], a[:, -1] = a[:, -2].copy(), a[:, 1].copy()
        values = (a[:-1, :-1] + a[1:, :-1] + a[:-1, 1:] + a[1:, 1:]) / 4
        if disk:
            values[0] = data[0].mean()
    else:
        # Signed geometry samples are already on mesh vertices.
        values = data
    ids = np.arange(values.size).reshape(values.shape)
    u, v, w, z = [
        p.ravel() for p in (ids[:-1, :-1], ids[1:, :-1], ids[:-1, 1:], ids[1:, 1:])
    ]
    faces = np.vstack((np.stack((u, v, w), 1), np.stack((w, v, z), 1)))
    vals = values.ravel()[faces]
    xyz = grid.reshape(-1, 3)
    for level in levels:
        below = vals < level
        cross = below != np.roll(below, -1, axis=1)
        tri, side = np.where(cross)
        if not tri.size:
            continue
        left, right = faces[tri, side], faces[tri, (side + 1) % 3]
        lo, hi = values.ravel()[left], values.ravel()[right]
        pts = xyz[left] + ((level - lo) / (hi - lo))[:, None] * (xyz[right] - xyz[left])
        yield level, pts


class Scene:
    def feed_inputs(self, group, feed):
        box = group(feed, "Source relative to target")
        modes = W.QStackedWidget()
        self.feed_mode = self.option(
            box,
            "Coordinates",
            ["Polar", "Cartesian"],
            "Polar",
            lambda s: modes.setCurrentIndex(int(s == "Cartesian")),
        )
        for keys in (("distance", "polar", "az"), CART):
            page = W.QWidget()
            layout = W.QVBoxLayout(page)
            layout.setContentsMargins(0, 0, 0, 0)
            for k in keys:
                self.params.setdefault(k, 0.0)
                self.field(layout, k)
            modes.addWidget(page)
        box.addWidget(modes)
        self.drag_on = self.option(
            box, "Drag feed", None, False, lambda _: self.labels.update()
        )
        self.drag_plane = self.option(
            box, "Drag plane", ["Screen", "XY", "XZ", "YZ"], "Screen", lambda _: None
        )
        caption = W.QLabel(
            "Drag the green marker. Shift + vertical drag changes depth."
        )
        caption.setWordWrap(True)
        box.addWidget(caption)

    def sync_delta(self, delta, keep=None):
        for k, value in zip(CART, delta):
            self.params[k] = 0.0 if abs(value) < 1e-12 else float(value)
            if k != keep:
                self.sync(k)

    def move_delta(self, delta, keep=None):
        r, t, a = polar(delta)
        if not 0.01 <= r <= 10000:
            self.statusBar().showMessage(
                "Source distance must be 0.01 to 10,000 m", 3500
            )
            if keep:
                self.sync(keep)
            return
        self.position.blockSignals(True)
        self.position.setCurrentText("Free")
        self.position.blockSignals(False)
        for k, v in zip(("distance", "polar", "az"), (r, t, a)):
            self.params[k] = float(v)
            self.sync(k)
        self.keep_delta = keep
        self.update_geometry()
        self.keep_delta = None

    def scene_controls(self):
        menu = self.view_menu.addMenu("Item axes")
        self.frame_actions = {}
        for k, title in FRAMES.items():
            a = menu.addAction(title)
            a.setCheckable(True)
            a.toggled.connect(self.schedule)
            self.frame_actions[k] = a
        menu.addSeparator()
        menu.addAction("Hide all axes").triggered.connect(
            lambda: [a.setChecked(False) for a in self.frame_actions.values()]
        )
        for i in range(self.tabs.count()):
            row = W.QHBoxLayout()
            button = W.QPushButton("Item axes")
            button.setMenu(menu)
            row.addWidget(button, 1)
            row.addWidget(
                self.help_button(
                    "Local axes",
                    "Red X, green Y, blue Z. Feed offsets use global axes. Array axes rotate with roll and aim. Slice and F₂ use the conic basis. Plane Z is the normal. Axes lengths follow camera zoom. Settings are shared across panels.",
                )
            )
            self.tabs.widget(i).widget().layout().insertLayout(0, row)

    def draw_axes(self):
        feed, target, axes, sub = self.geometry
        p = self.params
        eye = np.eye(3)
        f1 = np.array([0.0, 0.0, p["F"]])
        frames = {
            "world": (np.zeros(3), eye),
            "main": (self.dish_center, eye),
            "feed": (feed, eye),
            "primary": (f1, eye),
            "target": (target, eye),
            "array": (feed, axes),
        }
        if sub is not None:
            frames.update(focus=(2 * sub[1] - f1, sub[2]), slice=(target, sub[2]))
        centers = planes.centers(p, feed, target)
        for key, normal in (
            ("first", target - feed),
            ("second", self.dish_center - target),
            ("horizontal", eye[2]),
        ):
            if key == "second" and sub is None:
                continue
            pl = planes.Plane(key, centers[key], rf.unit(normal), 1)
            frames[key] = (centers[key], (pl.x, pl.y, pl.z))
        for key, action in self.frame_actions.items():
            action.setEnabled(key in frames)
            if not action.isChecked() or key not in frames:
                continue
            origin, basis = frames[key]
            scale = self.view.opts["distance"] * (0.079 if key == "array" else 0.052)
            names = ("M", "N", "B") if key == "array" else ("X", "Y", "Z")
            for direction, name, color in zip(basis, names, COLORS):
                end = origin + scale * direction
                self.draw_line(np.array([origin, end]), color, 2)
                tag = Anchor(pos=end, text=name, color=color)
                tag.setDepthValue(180)
                self.overlay(tag)

    def draw_line(self, points, color, width=1):
        line = gl.GLLinePlotItem(
            pos=points.astype("f"), mode="lines", color=pg.glColor(color), width=width
        )
        line.setGLOptions({0x0B71: False, 0x0BE2: False})
        line.setDepthValue(125)
        self.overlay(line)

    def draw_contours(self, xyz, data, step, kind, fmt, disk=True, levels=None):
        if not self.lines.isChecked():
            return
        for i, (level, pts) in enumerate(
            isolines(xyz, data, step, kind in ("RMS K", "Peak K"), disk, levels)
        ):
            self.draw_line(pts, "#eef8ff")
            if not self.line_labels.isChecked():
                continue
            # Choose a different angular sector for successive levels.
            direction = (
                np.cos(i * 2.4) * self.view_basis()[0]
                + np.sin(i * 2.4) * self.view_basis()[1]
            )
            anchor = pts[np.argmax(pts @ direction)]
            tag = Anchor(
                pos=anchor,
                text=fmt(level, kind),
                color="#ffffff",
                font=QtGui.QFont("Sans Serif", 9),
            )
            tag.setDepthValue(160)
            self.overlay(tag)

    # %% [2] Mouse projection and plane intersection
    def view_basis(self):
        v = self.view.viewMatrix()
        return np.array([[v.row(i).x(), v.row(i).y(), v.row(i).z()] for i in range(3)])

    def projection(self):
        v = self.view
        camera = v.cameraPosition()
        origin = np.array([camera.x(), camera.y(), camera.z()])
        focal = 0.5 * v.width() / np.tan(np.radians(v.opts["fov"] / 2))
        center = np.array([v.width(), v.height()]) / 2
        return origin, self.view_basis(), focal, center

    def feed_pixel(self):
        origin, basis, focal, center = self.projection()
        x, y, z = basis @ (self.geometry[0] - origin)
        if z >= 0:
            return np.full(2, np.inf)
        return center + np.array([x, -y]) * focal / (-z)

    def drag_point(self, xy, depth):
        pixel, start = self.drag_start
        origin, (right, up, back), focal, center = self.projection()
        offset = xy - pixel
        if depth:
            return start - back * offset[1] * np.dot(start - origin, back) / focal
        normal = {
            "Screen": back,
            "XY": np.eye(3)[2],
            "XZ": np.eye(3)[1],
            "YZ": np.eye(3)[0],
        }[self.drag_plane.currentText()]

        def hit(q):
            a, b = (q - center) / focal
            ray = a * right - b * up - back
            den = np.dot(ray, normal)
            if abs(den) < 1.0e-5:
                raise ValueError
            distance = np.dot(start - origin, normal) / den
            if distance <= 0.001:
                raise ValueError
            return origin + distance * ray

        return start + hit(xy) - hit(pixel)

    def handle_drag(self, obj, event):
        if obj is getattr(self, "view", None) and hasattr(self, "drag_on"):
            kind = event.type()
            if hasattr(self, "labels"):
                if kind == QtCore.QEvent.Resize:
                    self.labels.setGeometry(self.view.rect())
                if kind in (
                    QtCore.QEvent.MouseMove,
                    QtCore.QEvent.Wheel,
                    QtCore.QEvent.Resize,
                    QtCore.QEvent.KeyPress,
                ):
                    self.labels.update()
            types = QtCore.QEvent
            if kind in (
                types.MouseButtonPress,
                types.MouseMove,
                types.MouseButtonRelease,
            ):
                q = event.position()
                xy = np.array([q.x(), q.y()])
                if (
                    kind == types.MouseButtonPress
                    and self.drag_on.isChecked()
                    and event.button() == QtCore.Qt.LeftButton
                ):
                    if np.linalg.norm(xy - self.feed_pixel()) <= 18:
                        self.drag_start = xy, self.geometry[0].copy()
                        self.view.setCursor(QtCore.Qt.ClosedHandCursor)
                        return True
                elif getattr(self, "drag_start", None) is not None:
                    if kind == types.MouseButtonRelease:
                        self.drag_start = None
                        self.view.unsetCursor()
                        self.schedule()
                    elif kind == types.MouseMove:
                        try:
                            pos = self.drag_point(
                                xy, bool(event.modifiers() & QtCore.Qt.ShiftModifier)
                            )
                            self.move_delta(pos - self.geometry[1])
                        except ValueError:
                            self.statusBar().showMessage(
                                "Orbit to see the drag plane or use Screen", 2500
                            )
                    return True
        return False


# %% [4] Paint text once, above the native OpenGL framebuffer on both Qt builds.
class Anchor(gl.GLTextItem):
    def paint(self, *args):
        # The sibling overlay owns the painter, depth and collision handling.
        pass


class Labels(W.QWidget):
    def __init__(self, owner):
        super().__init__(owner.view)
        self.win = owner
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
        self.setAttribute(QtCore.Qt.WA_NoSystemBackground)
        self.setGeometry(owner.view.rect())
        self.show()

    def paintEvent(self, event):
        w = self.win
        if not hasattr(w, "geometry"):
            return
        origin, basis, focal, center = w.projection()
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        try:
            occupied = []
            if hasattr(w, "drag_on") and w.drag_on.isChecked():
                x, y = w.feed_pixel()
                if np.isfinite([x, y]).all():
                    painter.setPen(QtGui.QPen(QtGui.QColor("#22ff96"), 2))
                    painter.setBrush(QtGui.QColor(0, 50, 35, 160))
                    painter.drawEllipse(QtCore.QPointF(x, y), 10, 10)
                    painter.drawEllipse(QtCore.QPointF(x, y), 3, 3)
            painter.setFont(QtGui.QFont("Sans Serif", 9))
            for tag in w.view.items:
                if not isinstance(tag, Anchor) or not tag.visible():
                    continue
                x, y, z = basis @ (tag.pos - origin)
                if z >= 0:
                    continue
                a, b = center + np.array([x, -y]) * focal / (-z)
                if not (0 <= a < self.width() and 0 <= b < self.height()):
                    continue
                rect = (
                    painter.fontMetrics().boundingRect(tag.text).adjusted(-6, -4, 6, 4)
                )
                for offset in (0, -24, 24, -48, 48, -72, 72):
                    rect.moveTopLeft(
                        QtCore.QPoint(
                            int(min(a + 5, self.width() - rect.width())),
                            int(b - 10 + offset),
                        )
                    )
                    if not self.rect().contains(rect) or any(
                        r.intersects(rect) for r in occupied
                    ):
                        continue
                    occupied.append(QtCore.QRect(rect))
                    painter.setPen(QtGui.QPen(tag.color, 1))
                    painter.drawLine(
                        QtCore.QPointF(a, b),
                        QtCore.QPointF(rect.left(), rect.center().y()),
                    )
                    painter.setBrush(QtGui.QColor(11, 23, 35, 217))
                    painter.setPen(QtCore.Qt.NoPen)
                    painter.drawRoundedRect(rect, 3, 3)
                    painter.setPen(tag.color)
                    painter.drawText(rect, QtCore.Qt.AlignCenter, tag.text)
                    break
        finally:
            painter.end()
