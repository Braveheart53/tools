#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
design_checks.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Regression checks for independent coordinates, menus and the bounded search.
"""

# %% [1] Geometry and UI checks
import json
from time import sleep, perf_counter
import numpy as np
from reflector import optimizer as opt
from reflector.positions import polar, cartesian, coordinate_data
from reflector.search_dialog import SearchDialog


def wait(app, dialog):
    end = perf_counter() + 60
    while dialog.future and perf_counter() < end:
        app.processEvents()
        sleep(0.01)
    assert dialog.future is None, "Optimization timeout"


def test_design(m, app):
    w = m.OffsetDualReflectorGUI()
    w.setAttribute(m.QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
    w.show()
    app.processEvents()
    assert w.gbt.isChecked()
    assert len(w.coordinate_rows) == 7
    actions = {a.text(): a for a in w.view_menu.actions()}
    actions["XZ Plane"].trigger()
    assert w.view.opts["azimuth"] == -90
    actions["3D Iso"].trigger()
    for action in (w.dense, w.fine):
        action.trigger()
        assert action.isChecked()
        action.trigger()
    assert not w.params["fine"]
    for point in [(0, 0), (0, 0, 0), (0, 0, 4), (-5, 8), (-35, 9, -28), (75, -9, 6)]:
        np.testing.assert_allclose(cartesian(polar(point)), point, atol=1e-10)
    for key, editor in w.coordinate_rows.items():
        start, origin = coordinate_data(w, key)
        editor.mode.setCurrentText("Cartesian")
        editor.mode.setCurrentText("Polar")
        values = [float(e.text()) for _, e in editor.fields]
        np.testing.assert_allclose(cartesian(values) + origin, start, atol=1e-8)
        assert w.gbt.isChecked()

    def move(key, xyz):
        row = w.coordinate_rows[key]
        row.mode.setCurrentText("Cartesian")
        for (_, edit), v in zip(row.fields, xyz):
            edit.setText(str(v))
        row.move_item()
        np.testing.assert_allclose(coordinate_data(w, key)[0], xyz, atol=1e-9)

    w.rim_example()
    move("main", (0, 54))
    np.testing.assert_allclose(w.geometry[0], [0.0, 4.0, 1 / 15], atol=1e-9)
    assert w.coordinate_rows["feed"].mode.currentText() == "Polar"
    np.testing.assert_allclose(w.main_grid[0, 0], w.dish_center)
    move("focus", (5, 4, 42))
    move("slice", (1.2, -0.7))
    move("feed", (2, 0, 1))
    for box in w.probes:
        box.setChecked(True)
    for key, loc in (
        ("first", [2, 0, 22]),
        ("second", [0, 10, 30]),
        ("horizontal", [0, 22, -2]),
    ):
        move(key, loc)
    w.refresh()
    for pl, key in zip(w.probe_data, ("first", "second", "horizontal")):
        np.testing.assert_allclose(pl.center, w.params[key + "_center"])
        w.coordinate_rows[key].unpin()
    assert w.coordinate_rows["feed"].mode.currentText() == "Cartesian"
    w.combo_sub.setCurrentText("Prime Focus Only")
    assert not w.coordinate_rows["focus"].isEnabled()
    w.position.setCurrentText("Design focus")
    w.refresh()
    assert w.results[2] < 1e-7
    for box in w.probes:
        box.setChecked(False)
    w.preset(m.rf.GBT, True)
    assert w.params["main_az"] == 0
    print("Menus and seven coordinate editors passed")

    # %% [2] Cancellation, physical budget, constrained result, application and undo
    start = opt.seed(w)
    np.testing.assert_allclose(opt.emitted(dict(start, M=1, N=1)), 1 / 6, rtol=1e-10)
    assert opt.measure(w.engine, start, 8).valid
    dlg = SearchDialog(w)
    dlg.table.item(0, 2).setText("invalid")
    dlg.launch()
    assert dlg.future is None and not dlg.apply.isEnabled()
    dlg.populate()
    dlg.launch()
    dlg.request_stop()
    wait(app, dlg)
    assert not dlg.apply.isEnabled() and w.gbt.isChecked()
    dlg.lock.setChecked(True)
    dlg.launch()
    wait(app, dlg)
    result = dlg.outcome
    assert result and result.proposal and dlg.apply.isEnabled(), dlg.status.text()
    assert all(result.start[k] == result.proposal[k] for k in opt.COORDS)
    assert result.after.spill < result.before.spill
    assert result.after.return_spill <= result.before.return_spill
    assert result.after.rms_deg <= result.max_angle
    assert result.after.score > result.before.score
    assert all(lo <= result.proposal[k] <= hi for k, (lo, hi) in result.bounds.items())
    json.dumps(result.record(), allow_nan=False)
    before = w.geometry[0].copy()
    w.apply_search(result)
    np.testing.assert_allclose(w.results[1].watts, result.after.main_W, rtol=1e-7)
    assert w.fine.isChecked() and w.params["sub_type"] == "Cassegrain"
    w.undo_action.trigger()
    np.testing.assert_allclose(w.geometry[0], before)
    assert w.gbt.isChecked() and not w.fine.isChecked()
    assert not w.undo_action.isEnabled()
    dlg.lock.setChecked(False)
    assert not dlg.apply.isEnabled()
    dlg.close()
    # A fully locked pose with only an ineffective angle at zero slice radius cannot improve.
    flat = dict(start, slice_r=0.0)
    no_gain = opt.optimize(
        w.engine, flat, {"slice_az_deg": (-10.0, 10.0)}, generations=1
    )
    assert no_gain.proposal is None
    # %% [3] Overlay angular samples and independent drawing scales
    from reflector import beams

    w.refresh()
    power_before = w.results[1].watts
    for check in w.lobe_checks.values():
        check.setChecked(True)
    w.refresh()
    end = perf_counter() + 60
    while w.lobe_tasks and perf_counter() < end:
        app.processEvents()
        sleep(0.02)
    assert set(w.lobe_items) == {"Array", "Secondary", "Main"}, w.lobe_note.text()
    assert w.rays_valid.visible() and w.ray_check.isChecked()
    assert not w.view.grabFramebuffer().isNull()
    # Compare a meridian of each 3D surface to the independent 2D cut.
    feed, target, axes, sub = w.geometry
    for name, (_, grid) in w.lobe_cache.items():
        span, db, lateral = grid
        assert (
            db.shape == (41, 64) and np.isfinite(db).all() and db.max() > 0 and span > 0
        )
        frame = (
            (feed, axes[2], np.hypot(8, 8) * m.rf.spacing(w.params)[1])
            if name == "Array"
            else (
                target if name == "Secondary" else w.dish_center,
                w.results[7][name][3],
                2 * sub[7] if name == "Secondary" else w.params["D"],
            )
        )
        p = dict(w.params, cut_angle=0.0)
        cut = beams.cuts(p, axes, name, frame, (False, False, True), w.results[7])[0][1]
        both = np.r_[db[:0:-1, 32], db[:, 0]]
        # The 161-point cut can peak between the 81 common angular samples.
        common = cut[::2]
        np.testing.assert_allclose(both, common, atol=1e-5)
    for key in w.lobe_checks:
        original = {k: items[1][0] for k, items in w.lobe_items.items()}
        field = key.lower() + "_scale"
        new_size = w.params[field] * 1.4
        edit, slider = w.controls[field]
        edit.setText(str(new_size))
        edit.setModified(True)
        edit.editingFinished.emit()
        assert 2 * slider.value() == slider.maximum()
        assert w.lobe_items[key][0][1] == new_size
        assert all(
            w.lobe_items[k][1][0] is before
            for k, before in original.items()
            if k != key
        )
        assert w.results[1].watts == power_before
    w.expand.setChecked(False)
    w.refresh()
    assert not any(item[0][2] for item in w.lobe_items.values())
    w.combo_sub.setCurrentText("Prime Focus Only")
    w.refresh()
    assert "Secondary" not in w.lobe_items
    for check in w.lobe_checks.values():
        check.setChecked(False)
    w.refresh()
    assert not w.lobe_items
    print("Overlay samples, three scales, toggles and power invariance passed")

    w.close()
    print(
        "Radiated power, cancellation, fixed feed, scoring, apply, undo and no-gain checks passed"
    )
