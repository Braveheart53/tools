#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
shape_checks.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Validate spline geometry, held-out ray hits, map units and optimizer handoff.
"""

# %% [1] Reference triangulation and projection
import json
from threading import Event
from concurrent.futures import CancelledError
import numpy as np
from scipy.special import j1
from Qt import QtCore
from reflector import (
    optimizer as opt,
    illumination as rf,
    shaping as sh,
    shape_search as ss,
    beams,
)
from reflector.shape_dialog import ShapeDialog
from reflector.scene import Anchor
from reflector.panel import format_value


def triangle_hits(frame, coeff, origin, dirs):
    """Independent ray/triangle test on a fine polar tessellation."""
    r, phi = np.meshgrid(
        np.linspace(0, 1, 145), np.linspace(0, 2 * np.pi, 385), indexing="ij"
    )
    x, y = sh.sample(frame, r, phi)
    z = sh.surface(x, y, frame, coeff)[0]
    pos = np.stack([x, y, z], axis=2)
    a, b, c, d = [
        p.reshape(-1, 3)
        for p in (pos[:-1, :-1], pos[1:, :-1], pos[:-1, 1:], pos[1:, 1:])
    ]
    v0 = np.vstack((a, c))
    e1 = np.vstack((b, b)) - v0
    e2 = np.vstack((c, d)) - v0
    offset = origin - v0
    q = np.cross(offset, e1)
    result = []
    for direction in dirs:
        h = np.cross(direction, e2)
        det = rf.dot(e1, h)
        nz = abs(det) > 1e-13
        den = np.where(nz, det, 1.0)
        u = rf.dot(offset, h) / den
        v = rf.dot(q, direction) / den
        t = rf.dot(e2, q) / den
        result.append(np.min(t[nz & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.001)]))
    return result


def geometry_tests(m, w):
    p = opt.seed(w, True)
    feed, _, axes, sub = opt.geometry(w.engine, p)
    frame = sub[3:]
    origin = (feed - sub[1]) @ sub[2].T
    phi = np.linspace(-np.pi, np.pi, 49)
    x, y = sh.sample(frame, np.ones_like(phi), phi)
    coeff = tuple(0.017 * np.sin(np.arange(16)))
    for a in sh.delta(x, y, frame, coeff):
        np.testing.assert_allclose(a, 0, atol=1e-11)
    rho = np.linspace(0.01, 0.98, 49)
    x, y = sh.sample(frame, rho, phi)
    z, hx, hy = sh.delta(x, y, frame, coeff)
    for a, b in zip((z, hx, hy), sh.delta(x, y, frame, sh.refine(coeff))):
        np.testing.assert_allclose(a, b, atol=1e-10)
    step = 1e-5
    for ref, dx, dy in ((hx, step, 0), (hy, 0, step)):
        grad = (
            sh.delta(x + dx, y + dy, frame, coeff)[0]
            - sh.delta(x - dx, y - dy, frame, coeff)[0]
        ) / (2 * step)
        np.testing.assert_allclose(ref, grad, atol=1e-9)
    sag, normal, jac = sh.surface(x, y, frame, coeff)
    pts = np.stack([x, y, sag], axis=-1)
    dirs = rf.unit(pts - origin)
    distances = sh.intersect(origin, dirs, frame, coeff)
    np.testing.assert_allclose(
        distances, np.linalg.norm(pts - origin, axis=1), atol=1e-8
    )
    np.testing.assert_allclose(
        distances[::13], triangle_hits(frame, coeff, origin, dirs[::13]), atol=0.0004
    )
    np.testing.assert_allclose(normal[:, 2] * jac, 1.0)
    zero = (0.0,) * 16
    analytic = rf.evaluate(p, feed, axes, sub, 2)
    flat = rf.evaluate(dict(p, shape=zero), feed, axes, sub, 2)
    for a, b in zip(analytic[:2], flat[:2]):
        np.testing.assert_allclose(a.rms, b.rms, atol=1e-11)
        np.testing.assert_allclose(a.power, b.power, atol=1e-13)
    for k in ("Main", "Secondary"):
        for a, b in zip(analytic[7][k], flat[7][k]):
            np.testing.assert_allclose(a, b, atol=1e-10)
    assert (
        ss.evaluate(w.engine, p, ss.Settings(keepout=(*map(float, sub[1]), 1e3)), 1)
        is None
    )
    # Reversed directions must not produce a root.
    assert np.isinf(sh.intersect(origin, -dirs, frame, coeff)).all()
    print(
        p["sub_type"],
        "zero surface, knot insertion, gradients, rim and triangle reference passed",
        flush=True,
    )


def check(m, app):
    w = m.OffsetDualReflectorGUI()
    w.setAttribute(QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
    w.show()
    app.processEvents()
    geometry_tests(m, w)
    w.rim_example()
    geometry_tests(m, w)
    # Hyperboloid has two roots along x. Their merging limit is tangent.
    frame = (3.0, 2.0, 0.0, 0.0, 2.0, False, False)
    for eps in (0.0, 1e-8, 0.1):
        o = np.array([-3.0, 0.0, 3.0 + eps])
        t = sh.intersect(o, np.array([[1.0, 0.0, 0.0]]), frame, (0.0,) * 16)
        np.testing.assert_allclose(t, 3.0 - 2 * np.sqrt((o[2] / 3) ** 2 - 1), atol=2e-6)
    # Independently known uniform circular aperture response for the far-field kernel.
    x, y, a, _ = rf.disk(2)
    xyz = np.column_stack([x, y, np.zeros_like(x)])
    j = np.column_stack([np.zeros_like(x), a, np.zeros_like(x)])
    ka = np.linspace(0, 6, 10)
    u = ka / (2 * np.pi)
    amp = beams.field_cut(
        (xyz, j, np.zeros_like(x)),
        np.column_stack((u, u * 0, np.sqrt(1 - u * u))),
        None,
        1.0,
    )
    np.testing.assert_allclose(
        amp[1:] / amp[0], abs(2 * j1(ka[1:]) / ka[1:]), atol=0.0003
    )
    w.lines.setChecked(True)
    w.probes[0].setChecked(True)
    w.step.setCurrentText("1 dB")
    for units in ("W", "dBm", "dBW", "Jy"):
        w.units.setCurrentText(units)
        w.smap.setCurrentIndex(1)
        w.mmap.setCurrentIndex(2)
        w.pmap.setCurrentIndex(2)
        w.refresh()
        legend = w.legend.text()
        for arr, kind in [
            (w.results[0].pfd, "PFD"),
            (w.results[1].flux, "Normal flux"),
            (w.probe_data[0].power, "Power / cell"),
        ]:
            for i in (0, 4, 8):
                assert (
                    format_value(
                        arr.max() * 10 ** (-i / 10), units, w.params["band"], kind
                    )
                    in legend
                )
        tags = [i.text for i in w.aux if isinstance(i, Anchor)]
        assert any(("Jy" if units == "Jy" else units + "/m²") in tag for tag in tags)
        assert "0 dB &nbsp;" not in legend
        w.mmap.setCurrentIndex(4)
        w.refresh()
        assert "A/m" in w.legend.text()
    w.probes[0].setChecked(False)
    w.lines.setChecked(False)
    w.units.setCurrentText("W")
    w.refresh()
    print(
        "Near tangent, multiple hits, circular aperture and physical legend units passed",
        flush=True,
    )
    p = opt.seed(w, True)
    m0 = dict(main_W=1.0, exit_deg=0.0, gain_dbi=0.0, ripple_db=0.0, side_dbc=-10.0)
    weak = [dict(m0, score=a) for a in (0.7, 0.7, 0.7011)]
    ref = [dict(m0, score=a) for a in (0.69999, 0.69999, 0.69999)]
    assert not ss.confirm(weak, ref, ss.Settings())
    assert not ss.feasible(m0, ss.Settings(min_power=2000))
    stop = Event()
    stop.set()
    try:
        ss.search(w.engine, p, ss.Settings(), stop)
    except CancelledError:
        pass
    else:
        raise AssertionError("Cancellation ignored")
    for locked in (True, False):
        d = ShapeDialog(w)
        d.fields["lock_array"].setChecked(locked)
        d.fields["sensitivity"].setChecked(False)
        c = d.settings()
        assert c.lock_array == locked
        r = ss.search(w.engine, p, c)
        json.dumps(r.record, allow_nan=False)
        d.present(r.record)
        assert d.apply.isEnabled() and r.proposal is not None
        assert len(r.record["paired_conic"]) == 3
        assert all(p[k] == r.proposal[k] for k in opt.COORDS)
        if locked:
            assert all(p[k] == r.proposal[k] for k in opt.ARRAY)
        else:
            assert set(opt.ARRAY) <= r.record["bounds"].keys()
        assert np.isclose(w.results[1].watts, r.record["original_conic"][0]["main_W"])
        w.apply_search(r)
        np.testing.assert_allclose(
            w.results[1].watts, r.record["candidate_grids"][1]["main_W"], rtol=1e-7
        )
        np.testing.assert_allclose(
            w.geometry[0], [r.proposal[k] for k in opt.COORDS], atol=1e-9
        )
        assert w.params["shape"] and not w.view.grabFramebuffer().isNull()
        w.undo_search()
        assert not w.params["shape"] and w.half.isChecked()
        d.close()
    print("Matched controls, locks, JSON, preview, apply and undo passed", flush=True)
    w.close()
