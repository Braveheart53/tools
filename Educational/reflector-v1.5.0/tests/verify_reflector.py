#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_reflector.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Check geometric regression, RF calculations and offscreen rendering.
"""

# %% [1] Identify the active interpreter and guard against mixed libraries
import sys
from pathlib import Path
from time import perf_counter

root = Path(__file__).resolve().parents[1]

print("Interpreter:", sys.executable, flush=True)
import offset_dual_reflector_gui as m
import numpy as np
import Qt

print(
    f"Qt.py {Qt.__version__} | {Qt.__binding__} {Qt.__binding_version__} | Qt {Qt.__qt_version__}"
)
print("Qt.py path:", Qt.__file__)
for name in ("Qt", "PySide6", "shiboken6", "numpy", "scipy", "pyqtgraph", "OpenGL"):
    source = Path(sys.modules[name].__file__).resolve()
    if source.is_relative_to(root / "vendor"):
        raise RuntimeError(
            f"Unexpected {name} location: {source}. Check PYTHONPATH and the interpreter."
        )

# %% [2] Compare optics with the original and test dense fans
m.QtCore.QCoreApplication.setAttribute(m.QtCore.Qt.AA_ShareOpenGLContexts)
app = m.QtWidgets.QApplication([])
scope = {"__name__": "reference"}
exec((root / "reference.txt").read_text(encoding="utf8"), scope)
old = scope["OffsetDualReflectorGUI"]()
new = m.OffsetDualReflectorGUI()
new.gbt.setChecked(False)
new.params.update(old.params)
rng = np.random.default_rng(42)
for mode, ecc in zip(
    ("Gregorian", "Cassegrain", "Prime Focus Only"), (0.65, 1.45, 0.65)
):
    for i in range(12):
        settings = dict(sub_type=mode, eccentricity=ecc)
        if i:
            settings.update(
                num_planes=16,
                rays_per_plane=41,
                auto_aim=bool(i % 2),
                feed_aim_theta=rng.uniform(-35, 35),
                sub_az_deg=rng.uniform(-180, 180),
                sub_tilt_deg=rng.uniform(0, 60),
                slice_r=rng.uniform(0, 8),
                feed_half_angle=rng.uniform(5, 65),
            )
        for w in old, new:
            w.params.update(settings)
            w.update_geometry()
        if mode != "Prime Focus Only" or settings.get("auto_aim", True):
            assert (
                old.lbl_metrics.text()
                .replace("Parent F/D Ratio:", "Prime F/D Ratio: ")
                .replace("Beam Containment:", "Ray fan only:    ")
                == new.lbl_metrics.text()
            )
        if mode == "Prime Focus Only" and not settings.get("auto_aim", True):
            continue
        for key in ("rays_valid", "rays_spillover"):
            np.testing.assert_allclose(
                getattr(old, key).pos, getattr(new, key).pos, atol=1e-5, rtol=1e-6
            )
    for w in old, new:
        t = perf_counter()
        for j in range(20):
            w.params["feed_half_angle"] = 20 + j
            w.update_geometry()
        print(
            mode,
            "current" if w is new else "original",
            round((perf_counter() - t) * 50, 3),
            "ms/update",
        )
    new.dense.setChecked(True)
    new.update_geometry()
    green, red = new.rays_valid.pos.copy(), new.rays_spillover.pos.copy()
    workers = m._WORKERS
    m._WORKERS = 1
    new.update_geometry()
    np.testing.assert_allclose(new.rays_valid.pos, green, atol=1e-5)
    np.testing.assert_allclose(new.rays_spillover.pos, red, atol=1e-5)
    m._WORKERS = workers
    new.dense.setChecked(False)
# %% [3] Verify the OpenGL context and rendered frames
from OpenGL import GL

surface = m.QtGui.QOffscreenSurface()
surface.create()
ctx = m.QtGui.QOpenGLContext()
if ctx.create() and ctx.makeCurrent(surface):
    print(GL.glGetString(GL.GL_RENDERER))
    ctx.doneCurrent()
else:
    print("No offscreen GL context")
new.setAttribute(m.QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
new.show()
app.processEvents()
print(new.statusBar().currentMessage())
for mode in ("Gregorian", "Cassegrain", "Prime Focus Only"):
    new.combo_sub.setCurrentText(mode)
    new.params["sub_type"] = mode
    new.update_geometry()
    app.processEvents()
    frame = new.view.grabFramebuffer()
    assert not frame.isNull()
    print(mode, frame.size())
new.close()
# %% [4] RF regression and controls
from reflector import illumination as rf, planes
from reflector.controls import SPEC
from reflector.panel import MAPS
from time import sleep


def check_rf(window):
    p = window.params
    assert set(window.controls) == set(SPEC)
    assert (p["M"], p["N"], p["GHz"], p["eirp"]) == (9, 9, 16.5, 0.0)
    assert np.isclose(rf.spacing(p)[1], 0.299792458 / 33)

    def enter(key, val):
        edit, slide = window.controls[key]
        old_span = slide.maximum() - slide.minimum()
        edit.setText(str(val))
        edit.setModified(True)
        edit.editingFinished.emit()
        assert p[key] == val and 2 * slide.value() == old_span == slide.maximum()

    window.refresh()
    source, target, axes, sub = window.geometry
    assert sub[-1] and np.isclose(np.linalg.norm(target - source), 15.10, atol=0.002)
    assert np.isclose(np.linalg.norm(target - np.array([0, 0, 60.0])), 5.73, atol=0.01)
    assert (
        abs(np.linalg.norm(window.sub_grid[-1, 0] - window.sub_grid[-1, 48]) - 7.95)
        < 0.01
    )
    assert window.results[2] < 1e-7
    assert np.isclose(window.results[0].watts, window.results[1].watts, rtol=0.002)
    assert "1.900" in window.lbl_metrics.text()
    window.combo_sub.setCurrentText("Prime Focus Only")
    assert np.isclose(np.degrees(np.arccos(-window.geometry[2][2][2])), 45.5)
    window.combo_sub.setCurrentText("Gregorian")
    enter("D", 140)
    enter("D", 100)
    enter("band", 2.0)
    enter("pitch", 6.4)
    assert not p["half"]
    window.half.setChecked(True)
    enter("GHz", 16.5)
    window.rim_example()
    feed, target, axes, sub = window.geometry
    np.testing.assert_allclose(feed, [4, 0, 16 / 240])
    window.refresh()
    sr, main, error = window.results[:3]
    assert 0 < main.watts < sr.watts and 0.6 < error < 0.7
    assert np.isclose(main.watts, 0.0004793, rtol=0.002)
    assert np.isclose(rf.convert(1.0, "Jy", 2.0)[0], 5e19)
    assert np.isclose(rf.convert(0.001, "dBm", 1.0)[0], 0)
    assert rf.convert(1.0, "Jy", 2.0, False) == (1.0, "W")
    for surface in (sr, main):
        assert np.all(surface.pfd >= surface.flux - 1e-12)
        np.testing.assert_allclose(surface.peak, surface.rms * np.sqrt(2))
    # Direct weighted sum as an independent check of the closed form.
    t = np.array([-0.33, 0, 0.51, 1.0, 1.2])
    for n in [3, 4, 9, 20]:
        i = np.arange(n) - (n - 1) / 2
        w = 1 - 0.8 * np.sin(np.pi * i / (n - 1)) ** 2
        expected = np.cos(2 * np.pi * t[:, None] * i) @ w / w.sum()
        np.testing.assert_allclose(rf.factor(n, t, 80), expected, atol=1e-12)
    # Independent cosine test, normal-incidence PEC and flux scaling.
    face = rf.surface(
        np.array([0]),
        np.array([1.0]),
        np.ones((rf.NR, rf.NA)),
        np.array([1.0]),
        np.array([[0.0, 1, 0]]),
        np.array([[0.0, 0, 1]]),
    )
    assert np.isclose(face.rms[0, 0], 2 / np.sqrt(rf.ETA))
    for box in window.probes:
        box.setChecked(True)
    window.refresh()
    a, b, c = window.probe_data
    assert 0 < b.power.sum() <= sr.watts and c.power.sum() > 0
    for pl in (a, b, c):
        assert np.all(np.isfinite(pl.pfd)) and np.all(pl.flux <= pl.pfd + 1e-12)
        assert np.isclose(pl.flux.sum() * (pl.width / planes.SIZE) ** 2, pl.power.sum())
    # A vertical pencil ray through a plane before and after a hard stop.
    test = planes.Plane("test", np.zeros(3), np.array([0.0, 0.0, 1.0]), 20.0)
    for limit in [2.0, 10.0]:
        test.accumulate(
            np.array([[0.0, 0.0, 5.0]]),
            np.array([[0.0, 0.0, -1.0]]),
            np.array([1.0]),
            limit,
        )
    assert test.power.sum() == 1.0
    enter("rays_per_plane", 21)
    window.refresh()
    assert window.results[1].watts == main.watts
    enter("eirp", 10.0)
    window.refresh()
    assert np.isclose(window.results[1].watts, 10 * main.watts)
    np.testing.assert_allclose(
        window.results[1].rms, main.rms * np.sqrt(10), atol=1e-12
    )
    enter("eirp", 0.0)
    window.setAttribute(m.QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
    window.show()
    for i, kind in enumerate(MAPS):
        window.units.setCurrentIndex(i % 4)
        window.smap.setCurrentIndex(i)
        window.mmap.setCurrentIndex(i)
        window.pmap.setCurrentIndex(i % 3)
        window.refresh()
        app.processEvents()
        assert not window.view.grabFramebuffer().isNull()
    window.far_scale.setCurrentText("Relative dB")
    for b in window.regions:
        b.setChecked(True)
    window.zoom_source("Field limits")
    for name in ["Array", "Secondary", "Main"]:
        window.emitter.setCurrentText(name)
        window.refresh()
        end = perf_counter() + 45
        while window.job_timer.isActive() and perf_counter() < end:
            app.processEvents()
            sleep(0.01)
        curves = window.beam_plot.listDataItems()
        assert len(curves) == 3, window.beam_plot.plotItem.titleLabel.text
        for curve in curves:
            assert np.isfinite(curve.yData).all() and abs(curve.yData.max()) < 1e-9
        print("Field cuts", name, len(curves))
    for b in window.regions:
        b.setChecked(False)
    enter("distance", 65)
    enter("polar", 25)
    enter("az", 87)
    assert window.position.currentText() == "Free"
    source, tgt, _, _ = window.geometry
    np.testing.assert_allclose(source - tgt, 65 * rf.polar_vector(25, 87))
    window.position.setCurrentText("Design focus")
    window.refresh()
    assert window.results[2] < 1e-7
    assert window.manual.isLocalFile() and Path(window.manual.toLocalFile()).is_file()
    print("RF, control, plane and geometry tests passed")
    window.close()


check_rf(m.OffsetDualReflectorGUI())
from runpy import run_path

run_path(str(root / "tests" / "design_checks.py"))["test_design"](m, app)
run_path(str(root / "tests" / "interaction_checks.py"))["check"](m, app)
run_path(str(root / "tests" / "shape_checks.py"))["check"](m, app)
run_path(str(root / "tests" / "surface_checks.py"))["check"](m, app)
print("PASS", m.__version__)
