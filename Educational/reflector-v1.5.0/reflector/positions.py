#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
positions.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Independent position editors. Switching display modes never writes back rounded coordinates.
"""

# %% [1] Coordinate transforms
import numpy as np
from Qt import QtWidgets as W
from . import illumination as rf
from .planes import centers

ITEMS = {
    "main": (
        "Main • aperture center",
        "Projected XY from parent axis. Height follows z = r²/(4F).",
    ),
    "focus": (
        "Secondary • design focus F₂",
        "Cartesian XYZ is global. Polar origin is F₁. Focus spacing and conic tilt follow this point.",
    ),
    "slice": (
        "Secondary • slice center",
        "Local transverse xy from the conic vertex. Height follows the conic.",
    ),
    "feed": (
        "Feed • source",
        "Cartesian XYZ is global. Polar origin is the aim target. Moving the feed selects free placement.",
    ),
    "first": (
        "Feed plane",
        "Global center. Move pins this point. Normal follows the feed path.",
    ),
    "second": (
        "Return plane",
        "Global center. Move pins this point. Normal follows the secondary-to-main path.",
    ),
    "horizontal": (
        "Horizontal plane",
        "Global center. A negative Z places the probe below the dish.",
    ),
}
PLANES = {"first": "along1", "second": "along2", "horizontal": "height"}


def polar(v):
    x, y = v[:2]
    rho = np.hypot(x, y)
    az = np.degrees(np.arctan2(y, x))
    if len(v) == 2:
        return np.array([rho, az])
    return np.array([np.linalg.norm(v), np.degrees(np.arctan2(rho, -v[2])), az])


def cartesian(values):
    r = values[0]
    if len(values) == 2:
        a = np.radians(values[1])
        return r * np.array([np.cos(a), np.sin(a)])
    return r * rf.polar_vector(*values[1:])


def coordinate_data(window, key):
    p = window.params
    feed, target, _, sub = window.geometry
    f1 = np.array([0.0, 0.0, p["F"]])
    if key == "main":
        return window.dish_center[:2], np.zeros(2)
    if key == "focus":
        return 2 * sub[1] - f1, f1
    if key == "slice":
        return np.array(sub[5:7]), np.zeros(2)
    if key == "feed":
        return feed, target
    return centers(p, feed, target)[key], np.zeros(3)


# %% [2] Per-item controls
class PositionEditor(W.QGroupBox):
    def __init__(self, window, key):
        title, description = ITEMS[key]
        super().__init__(title)
        self.owner = window
        self.key = key
        self.planar = key in ("main", "slice")
        layout = W.QVBoxLayout(self)
        self.mode = W.QComboBox()
        self.mode.addItems(["Polar", "Cartesian"])
        if key in PLANES:
            self.mode.setCurrentIndex(1)
        self.mode.currentIndexChanged.connect(lambda: self.sync(True))
        head = W.QHBoxLayout()
        head.addWidget(self.mode)
        head.addStretch()
        if key in PLANES:
            self.follow = W.QPushButton("Follow")
            self.follow.setToolTip(
                "Reattach to the path percentage or aperture-centered height in Planes."
            )
            self.follow.clicked.connect(self.unpin)
            head.addWidget(self.follow)
        move = W.QPushButton("Move")
        move.clicked.connect(self.move_item)
        head.addWidget(move)
        eq = (
            "x = r cos φ, y = r sin φ."
            if self.planar
            else "P = origin + r(sin θ cos φ, sin θ sin φ, −cos θ). θ starts at −Z. φ turns from +X toward +Y."
        )
        head.addWidget(
            window.help_button(
                title,
                description + "\n\n" + eq + "\nDistances in metres, angles in degrees.",
            )
        )
        layout.addLayout(head)
        grid = W.QGridLayout()
        self.fields = []
        for i in range(2 if self.planar else 3):
            label = W.QLabel()
            edit = W.QLineEdit()
            edit.returnPressed.connect(self.move_item)
            grid.addWidget(label, 0, i)
            grid.addWidget(edit, 1, i)
            self.fields.append((label, edit))
        layout.addLayout(grid)
        hint = W.QLabel(description)
        hint.setWordWrap(True)
        layout.addWidget(hint)

    def sync(self, force=False):
        if not hasattr(self.owner, "geometry"):
            return
        dual = self.owner.geometry[3] is not None
        self.setEnabled(dual or self.key not in ("focus", "slice", "second"))
        if not self.isEnabled():
            for _, edit in self.fields:
                edit.clear()
            return
        if self.key in PLANES:
            self.follow.setEnabled(
                self.owner.params.get(self.key + "_center") is not None
            )
        if not force and any(e.isModified() for _, e in self.fields):
            return
        pos, origin = coordinate_data(self.owner, self.key)
        if self.mode.currentIndex() == 0:
            names = (
                ["Radius (m)", "φ (°)"]
                if self.planar
                else ["Radius (m)", "θ (°)", "φ (°)"]
            )
            pos = polar(pos - origin)
        else:
            names = ["X (m)", "Y (m)", "Z (m)"]
        for (label, edit), name, value in zip(self.fields, names, pos):
            label.setText(name)
            edit.setAccessibleName(self.title() + " " + name)
            edit.setText(f"{value:.12g}" if abs(value) > 1e-12 else "0")

    def unpin(self):
        self.owner.params.pop(self.key + "_center", None)
        self.sync(True)
        self.owner.schedule()

    def move_item(self):
        try:
            values = np.array([float(edit.text()) for _, edit in self.fields])
            if not np.isfinite(values).all() or np.max(np.abs(values)) > 1e6:
                raise ValueError(
                    "Use finite coordinates with magnitude at most 1,000,000."
                )
            pos, origin = coordinate_data(self.owner, self.key)
            if self.mode.currentIndex() == 0:
                if values[0] < 0:
                    raise ValueError("Radius must be nonnegative.")
                dest = origin + cartesian(values)
            else:
                dest = values
            if self.key in PLANES or not np.allclose(pos, dest, rtol=1e-11, atol=1e-10):
                self.apply(dest, origin)
            self.sync(True)
        except ValueError as exc:
            W.QMessageBox.warning(self, self.title(), str(exc))

    def apply(self, dest, origin):
        win = self.owner
        p = win.params
        if self.key in PLANES:
            p[self.key + "_center"] = tuple(map(float, dest))
            if self.key == "horizontal" and abs(dest[2]) <= 1e4:
                p["height"] = float(dest[2])
                win.sync("height")
            win.schedule()
            return
        v = polar(dest - origin)
        if self.key == "main":
            changes = {"hc": v[0] - p["D"] / 2, "main_az": v[1]}
        elif self.key == "slice":
            changes = {"slice_r": v[0], "slice_az_deg": v[1]}
        elif self.key == "focus":
            changes = {
                "interfocal": v[0],
                "sub_tilt_deg": v[1],
                "sub_az_deg": v[2] if np.hypot(*dest[:2]) > 1e-10 else p["sub_az_deg"],
            }
        else:
            changes = {"distance": v[0], "polar": v[1], "az": v[2]}
        for k, value in changes.items():
            if k == "main_az":
                continue
            low, high = win.limits(k)
            if not low - 1e-9 <= value <= high + 1e-9:
                if k == "hc":
                    raise ValueError(
                        "Center radius must be at least D/2 and clearance cannot exceed 10,000 m."
                    )
                raise ValueError(f"{k} must be between {low:g} and {high:g}.")
            changes[k] = float(np.clip(value, low, high))
        if self.key == "feed":
            win.position.blockSignals(True)
            win.position.setCurrentText("Free")
            win.position.blockSignals(False)
        else:
            win.gbt.blockSignals(True)
            win.gbt.setChecked(False)
            win.gbt.blockSignals(False)
        p.update(changes)
        for k in changes.keys() & win.controls.keys():
            win.sync(k)
        win.update_geometry()
