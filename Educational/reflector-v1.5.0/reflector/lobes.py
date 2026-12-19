#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lobes.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Render independently scalable, normalized far-field patterns in the optical scene.
"""

# %% [1] Evaluate a two-dimensional grid of observation directions
from functools import lru_cache
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from Qt import QtCore
from . import illumination as rf, beams
from .scene import Anchor
from .controls import SPEC, NOTES

COLORS = {"Array": "#42e1ff", "Secondary": "#ffab44", "Main": "#c397ff"}
LENGTHS = {"Array": 12.0, "Secondary": 40.0, "Main": 85.0}
COUNT, NPHI = 41, 64


def length_key(name):
    return name.lower() + "_scale"


for name in COLORS:
    SPEC[length_key(name)] = (
        "Peak length (display m)",
        0.0,
        150.0,
        0.5,
        0.001,
        1e6,
        "Drawing radius = peak length × max(0, 1 + relative dB / 30). Display only. This does not change physical power, distance, rays or the other beams.",
    )
    NOTES[name + " beam"] = (
        "3D Fraunhofer pattern at the "
        + name.lower()
        + ". Relative dB = 20 log₁₀(|E|/max |E|) over the sampled cone. dBi uses feed radiated power. Each drawing spans 30 dB down from its peak."
    )
NOTES["Expand narrow beams"] = (
    "For visibility, map a narrow angular half-span to 45° in the drawing. Turn off to use true direction angles. Radius still represents relative field level."
)


def radiation_grid(p, axes, name, frame, emitters):
    origin, axis, size = frame
    wave, _ = rf.spacing(p)
    span = beams.half_span(p, size, wave)
    x, y = beams.transverse(name, axes, axis)
    phi = np.linspace(0, 2 * np.pi, NPHI, endpoint=False)[:, None]
    lateral = np.cos(phi) * x + np.sin(phi) * y
    beta = np.radians(np.linspace(0.0, span, COUNT))[:, None, None]
    directions = (np.cos(beta) * axis + np.sin(beta) * lateral).reshape(-1, 3)
    if name == "Array":
        field = np.sqrt(
            rf.pattern(p, directions @ x, directions @ y, directions @ axis)
        )
    else:
        source = beams.patches(p, origin, emitters[name])
        field = beams.field_cut(source, directions, None, wave)
    peak = field.max()
    if not np.isfinite(peak) or peak <= 0:
        raise ValueError("No measurable field in cone")
    relative = beams.levels(p, name, field).reshape(COUNT, NPHI)
    return span, relative, lateral


@lru_cache(maxsize=1)
def triangles():
    v = np.arange(COUNT * NPHI, dtype=np.int32).reshape(COUNT, NPHI)
    n = np.roll(v, -1, axis=1)
    left = np.stack([v[:-1], v[1:], n[:-1]], axis=-1)
    right = np.stack([n[:-1], v[1:], n[1:]], axis=-1)
    return np.vstack([left.reshape(-1, 3), right.reshape(-1, 3)])


def lobe_points(frame, grid, length, expand):
    origin, axis, _ = frame
    span, db, lateral = grid
    half = max(span, 45.0) if expand else span
    theta = np.radians(np.linspace(0, half, COUNT))[:, None, None]
    visual = np.cos(theta) * axis + np.sin(theta) * lateral
    return origin + length * np.clip(1 + (db[..., None] - db.max()) / 30, 0, 1) * visual


# %% [2] Render in the main OpenGL view, independent of the angular cut
class Overlay:
    def initialize_lobes(self, layout, group, note):
        box = group(layout, "3D far-field overlays")
        self.lobe_checks = {}
        self.lobe_items = {}
        self.lobe_cache = {}
        self.lobe_tasks = {}
        self.lobe_timer = QtCore.QTimer(self)
        self.lobe_timer.timeout.connect(self.poll_lobes)
        for name in COLORS:
            key = length_key(name)
            self.params[key] = LENGTHS[name]
            self.lobe_checks[name] = self.option(
                box, name + " beam", None, False, self.schedule
            )
            self.field(box, key)
        self.expand = self.option(box, "Expand narrow beams", None, True, self.schedule)
        self.lobe_note = note(box, "")
        self.lobe_note.setWordWrap(True)

    def poll_lobes(self):
        if any(job.done() for _, job in self.lobe_tasks.values()):
            self.render_lobes()

    def render_lobes(self):
        p = self.params
        if self.map_key is None:
            return
        feed, target, axes, sub = self.geometry
        emitters = self.results[7]
        _, pitch = rf.spacing(p)
        labels = []
        for name, check in self.lobe_checks.items():
            key = (self.map_key, name, p["autoscale"], p["cut_span"], p["dbi"])
            available = name == "Array" or name in emitters
            enabled = check.isChecked() and available
            length = p[length_key(name)]
            style = (key, length, self.expand.isChecked())
            if name in self.lobe_items:
                prev, items = self.lobe_items[name]
                if not enabled or style != prev:
                    for item in items:
                        self.view.removeItem(item)
                    del self.lobe_items[name]
            if name in self.lobe_tasks:
                requested, job = self.lobe_tasks[name]
                if job.done():
                    del self.lobe_tasks[name]
                    if requested == key and enabled:
                        try:
                            self.lobe_cache[name] = (key, job.result())
                        except Exception as exc:
                            self.lobe_cache[name] = (key, str(exc))
            if not check.isChecked():
                continue
            if not available:
                labels.append(name + " unavailable")
                continue
            if name == "Array":
                frame = (feed, axes[2], pitch * np.hypot(p["M"] - 1, p["N"] - 1))
            else:
                frame = (
                    target if name == "Secondary" else self.dish_center,
                    emitters[name][3],
                    2 * sub[7] if name == "Secondary" else p["D"],
                )
            cached, grid = self.lobe_cache.get(name, (None, None))
            if cached != key:
                if name not in self.lobe_tasks:
                    job = self.pool.submit(
                        radiation_grid, p.copy(), axes, name, frame, emitters
                    )
                    self.lobe_tasks[name] = (key, job)
                labels.append(name + " computing…")
                continue
            if isinstance(grid, str):
                labels.append(name + " • " + grid)
                continue
            span, db, _ = grid
            factor = max(1, 45 / span) if self.expand.isChecked() else 1.0
            unit = "dBi" if p["dbi"] else "rel dB"
            peak_text = f"{db.max():.2f} {unit}"
            legend = f"{name} {peak_text} · ±{span:.4g}° · {factor:.3g}× angular"
            labels.append(f'<span style="color:{COLORS[name]}">●</span> {legend}')
            if name in self.lobe_items:
                continue
            points = lobe_points(frame, grid, length, self.expand.isChecked())
            rgba = np.tile(pg.glColor(COLORS[name]), (COUNT * NPHI, 1))
            scale = np.clip(1 + (db.ravel() - db.max()) / 30, 0, 1)
            rgba[:, :3] *= 0.42 + 0.58 * scale[:, None]
            rgba[:, 3] = 0.15 + 0.37 * scale
            mesh = gl.GLMeshItem(
                vertexes=points.reshape(-1, 3).astype("f"),
                faces=triangles(),
                vertexColors=rgba.astype("f"),
                computeNormals=False,
                smooth=True,
                glOptions="translucent",
            )
            mesh.setDepthValue(12)
            color = pg.glColor(COLORS[name])
            items = [mesh]
            for j in range(0, NPHI, NPHI // 8):
                line = gl.GLLinePlotItem(
                    pos=points[:, j],
                    color=(*color[:3], 0.68),
                    width=1.0,
                    glOptions="translucent",
                )
                line.setDepthValue(13)
                items.append(line)
            label = Anchor(
                pos=points.reshape(-1, 3)[db.argmax()],
                text=name + " " + peak_text,
                color=COLORS[name],
            )
            label.setDepthValue(110)
            items.append(label)
            for item in items:
                self.view.addItem(item)
            self.lobe_items[name] = style, items
        self.labels.update()
        if self.lobe_tasks:
            self.lobe_timer.start(70)
        else:
            self.lobe_timer.stop()
        self.lobe_note.setText(
            "<br>".join(labels)
            if labels
            else "Enable any combination. Sliders set peak drawing length only."
        )
        self.lobe_legend.setVisible(bool(labels))
        self.lobe_legend.setText(
            "Far field · 30 dB below cone peak &nbsp; "
            + " &nbsp; | &nbsp; ".join(labels)
        )
