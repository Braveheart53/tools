#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
compare_rim.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Compare the design focus and near-rim feed while varying the cut.
"""

# %% [1] Vary diameter and offset, keeping all other inputs at startup defaults.
import csv
import sys
import offset_dual_reflector_gui as m
from reflector import illumination as rf

app = m.QtWidgets.QApplication.instance() or m.QtWidgets.QApplication([])
win = m.OffsetDualReflectorGUI()
win.rim_example()
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(
    [
        "source",
        "Dsub_m",
        "offset_m",
        "q",
        "secondary_W",
        "main_W",
        "transfer_percent",
        "exit_rms_deg",
    ]
)
for mode in ["Design focus", "Inner rim"]:
    win.position.setCurrentText(mode)
    for diameter, offset in [
        (10, 0),
        (10, 2.5),
        (10, 5),
        (15, 2.5),
        (20, 2.5),
        (20, 5),
        (30, 2.5),
    ]:
        win.params.update(D_sub=diameter, slice_r=offset)
        win.update_geometry()
        feed, _, axes, sub = win.geometry
        for q in (4, 8):
            first, main, error, *_ = rf.evaluate(win.params, feed, axes, sub, q)
            writer.writerow(
                [
                    mode,
                    diameter,
                    offset,
                    q,
                    first.watts,
                    main.watts,
                    100 * main.watts / first.watts,
                    error,
                ]
            )
win.close()
