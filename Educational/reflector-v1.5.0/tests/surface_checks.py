#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
surface_checks.py -- Offset Dual Reflector
Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Exercise the independent cameras, units, geometry and mode transitions.
"""

# %% [1] Integration checks
import numpy as np
from Qt import QtCore
from reflector.surface_views import compare, HEIGHT, DEPARTURE, physical_map
from reflector.scene import Anchor, isolines


def check(m, app):
    w = m.OffsetDualReflectorGUI()
    w.setAttribute(QtCore.Qt.WA_DontShowOnScreen)
    w.resize(1560, 950)
    w.show()
    w.refresh()
    compare(w)
    main, sub = w.reflectors.values()
    for _ in range(4):
        app.processEvents()
    for dock in (main, sub):
        assert dock.isVisible() and dock.view.isValid()
        assert not dock.view.grabFramebuffer().isNull()
        assert any(isinstance(tag, Anchor) for tag in dock.view.items)
        g = dock.snapshot[0]
        data, levels, _ = physical_map(g, None, HEIGHT)
        assert data[0, 0] == 0
        for v, pts in isolines(g, data, 1, False, True, levels):
            np.testing.assert_allclose(pts[:, 2], v, atol=1e-10)
    a, b = main.view.opts["distance"], w.view.opts["distance"]
    sub.top()
    sub.eventFilter(sub.view, QtCore.QEvent(QtCore.QEvent.Wheel))
    sub.view.setCameraPosition(distance=3)
    assert main.view.opts["distance"] == a and w.view.opts["distance"] == b
    w.lines.setChecked(True)
    w.mmap.setCurrentText(HEIGHT)
    w.smap.setCurrentText(DEPARTURE)
    sub.mode.setCurrentText(DEPARTURE)
    w.refresh()
    assert "constant" in sub.legend.text()
    w.params["shape"] = (0.0,) * 5 + (0.001,) + (0.0,) * 10
    w.update_geometry()
    w.refresh()
    assert "mm" in sub.legend.text() and "constant" not in sub.legend.text()
    assert "mm" in w.legend.text()
    assert sub.view.opts["distance"] == 3
    for unit in ("W", "dBW", "dBm", "Jy"):
        w.units.setCurrentText(unit)
        w.refresh()
        for i in range(5):
            sub.mode.setCurrentIndex(i)
            expect = "A/m" if i >= 3 else ("W" if i == 2 and unit == "Jy" else unit)
            assert expect in sub.legend.text(), sub.legend.text()
    main.lines.setChecked(False)
    assert not any(isinstance(t, Anchor) for t in main.view.items)
    w.change_type("Prime Focus Only")
    w.refresh()
    assert sub.snapshot is None and not sub.view.items and not sub.mode.isEnabled()
    w.change_type("Cassegrain")
    w.refresh()
    assert sub.snapshot is not None and sub.mode.isEnabled()
    w.close()
    print("Independent OpenGL views, camera locks, physical and RF contours passed")
