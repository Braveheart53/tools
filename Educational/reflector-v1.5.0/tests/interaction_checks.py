#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
interaction_checks.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Verify feed dragging, overlay labels, material loss, gain and optimizer controls.
"""

# %% [1] Interactive controls and solver invariants
from time import perf_counter, sleep
import numpy as np
from Qt import QtCore, QtGui
from reflector import illumination as rf, optimizer as opt, beams
from reflector.scene import Anchor
from reflector.search_dialog import SearchDialog


def check(m, app):
    w = m.OffsetDualReflectorGUI()
    w.setAttribute(QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
    w.resize(1380, 915)
    w.show()
    app.processEvents()
    w.refresh()
    p = w.params
    assert p["dbi"]
    feed, target, axes, sub = w.geometry
    values = w.results[1].rms
    w.feed_mode.setCurrentText("Cartesian")
    np.testing.assert_allclose(feed, w.geometry[0])
    np.testing.assert_allclose(
        [p[k] for k in ("dx", "dy", "dz")], feed - target, atol=1e-10
    )
    w.commit("dx", 2.25, True)
    assert w.position.currentText() == "Free"
    np.testing.assert_allclose(w.geometry[0][0] - target[0], 2.25)
    w.drag_on.setChecked(True)
    qt = QtCore.Qt
    ev = QtCore.QEvent

    def drag(plane, shift):
        start = w.geometry[0].copy()
        w.drag_plane.setCurrentText(plane)
        mods = qt.ShiftModifier if shift else qt.NoModifier
        xy = w.feed_pixel()
        assert np.isfinite(xy).all()
        for kind, delta, button, buttons in (
            (ev.MouseButtonPress, 0, qt.LeftButton, qt.LeftButton),
            (ev.MouseMove, 1, qt.NoButton, qt.LeftButton),
            (ev.MouseButtonRelease, 1, qt.LeftButton, qt.NoButton),
        ):
            q = QtCore.QPointF(*(xy + delta * np.array([8.0, -6.0])))
            app.sendEvent(w.view, QtGui.QMouseEvent(kind, q, q, button, buttons, mods))
        vector = w.geometry[0] - start
        assert np.linalg.norm(vector) > 0.05 and w.drag_start is None
        if shift:
            np.testing.assert_allclose(w.view_basis()[:2] @ vector, 0, atol=1e-6)
        elif plane != "Screen":
            assert abs(vector[{"XY": 2, "XZ": 1, "YZ": 0}[plane]]) < 1e-8
        else:
            np.testing.assert_allclose(w.feed_pixel() - xy, [8, -6], atol=0.001)

    for plane in ["Screen", "XY", "YZ", "XZ"]:
        drag(plane, False)
    drag("Screen", True)
    w.preset(rf.GBT, True)
    w.smap.setCurrentIndex(4)
    w.mmap.setCurrentIndex(5)
    w.lines.setChecked(True)
    w.probes[0].setChecked(True)
    for a in w.frame_actions.values():
        a.setChecked(True)
    w.materials["metal_main"].setCurrentText("Aluminum")
    w.refresh()
    app.processEvents()
    assert np.any(w.results[1].rms < values) and w.results[1].rms.max() < values.max()
    assert w.results[6][2].sum() < w.results[1].watts
    assert any(isinstance(v, Anchor) and "A/m" in v.text for v in w.aux)
    assert any(isinstance(v, Anchor) and "W/m" in v.text for v in w.aux)
    assert not w.grab().isNull()
    w.line_labels.setChecked(False)
    w.refresh()
    assert not any(isinstance(v, Anchor) and "A/m" in v.text for v in w.aux)
    first = w.results[1].watts
    w.materials["metal_sub"].setCurrentText("Aluminum")
    w.refresh()
    assert w.results[1].watts < first
    # Background requests superseded by later edits cannot win a race.
    w.commit("eirp", 5.0, True)
    w.refresh(background=True)
    w.monitor_work()
    assert w.progress_bar.isVisible()
    w.commit("eirp", 10.0, True)
    end = perf_counter() + 15
    while (w.timer.isActive() or w.pending_map) and perf_counter() < end:
        app.processEvents()
        sleep(0.02)
    w.monitor_work()
    assert not w.progress_bar.isVisible()
    np.testing.assert_allclose(w.results[1].watts, first * 10, rtol=0.001)
    single = dict(p, M=1, N=1)
    np.testing.assert_allclose(
        beams.levels(single, "Array", np.ones(1)), 10 * np.log10(6)
    )
    for name, frame in [
        ("Array", (feed, axes[2], 0.1)),
        ("Main", (w.dish_center, w.results[7]["Main"][3], 100.0)),
    ]:
        cut = beams.cuts(p, axes, name, frame, (False, False, True), w.results[7])[0]
        rel = beams.cuts(
            dict(p, dbi=False), axes, name, frame, (False, False, True), w.results[7]
        )[0]
        assert "dBi" in cut[2] and cut[1].max() > 0 and abs(rel[1].max()) < 1e-10
    print(
        "Mouse, frames, labeled contours, aluminum loss, dBi and last-request rendering passed",
        flush=True,
    )
    w.commit("eirp", 0.0, True)
    w.refresh()
    d = SearchDialog(w, current=True)
    assert d.lock.isChecked() and not d.array_lock.isChecked()
    assert d.depth.count() == 6 and d.method.count() == 4
    np.testing.assert_allclose(
        opt.measure(w.engine, d.start).main_W, w.results[1].watts
    )
    d.close()
    w.rim_example()
    for box in w.materials.values():
        box.setCurrentText("PEC")
    d = SearchDialog(w)
    assert d.array_lock.isChecked()
    d.array_lock.setChecked(False)
    assert all(
        d.table.item(i, 0).checkState() == qt.Checked
        for i, (k, *_) in enumerate(opt.VARIABLES)
        if k in opt.ARRAY
    )
    d.close()
    s = opt.seed(w)
    for method in opt.METHODS:
        r = opt.optimize(
            w.engine, s, opt.bounds_for(s, True), generations=2, method=method
        )
        assert r.method == method and r.evaluations > 0
        if r.proposal:
            assert all(isinstance(r.proposal[k], int) for k in ("M", "N"))
            assert all(r.proposal[k] == s[k] for k in opt.COORDS)
            w.apply_search(r)
            assert not w.half.isChecked()
            np.testing.assert_allclose(w.results[1].watts, r.after.main_W, rtol=1e-8)
            w.undo_search()
            assert w.half.isChecked()
    w.close()
    print("Current Gregorian seed, array lock and four bounded methods passed")
