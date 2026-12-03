# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Light / Dark / System theme for the pyM-code windows
====================================================
===============================================================================
 Title          : GUI theme
 Filename       : mcb_gui_theme.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : qtpy with PySide6
 Attribution    : AI-assisted (Claude). Same approach as fsp_gui_theme.py.
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
:func:`apply_theme` sets a palette and a small style sheet on *one window*
(its children inherit them).  Nothing is applied to the QApplication, so
running inside Spyder does not restyle Spyder.  ``"system"`` follows the
operating system's colour scheme when Qt reports it (Qt >= 6.5) and falls
back to light.

REVISION HISTORY (newest first)
-------------------------------
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import os

os.environ.setdefault("QT_API", "pyside6")   # qtpy -> PySide6

from qtpy.QtCore import Qt
from qtpy.QtGui import QColor, QGuiApplication, QPalette
from qtpy.QtWidgets import QWidget

# %% PALETTES
#: role -> colour, per mode.
_COLOURS: dict[str, dict[QPalette.ColorRole, str]] = {
    "light": {
        QPalette.ColorRole.Window: "#f3f4f6",
        QPalette.ColorRole.WindowText: "#111827",
        QPalette.ColorRole.Base: "#ffffff",
        QPalette.ColorRole.AlternateBase: "#eef0f3",
        QPalette.ColorRole.Text: "#111827",
        QPalette.ColorRole.Button: "#e5e7eb",
        QPalette.ColorRole.ButtonText: "#111827",
        QPalette.ColorRole.Highlight: "#2563eb",
        QPalette.ColorRole.HighlightedText: "#ffffff",
        QPalette.ColorRole.ToolTipBase: "#ffffdc",
        QPalette.ColorRole.ToolTipText: "#111827",
        QPalette.ColorRole.PlaceholderText: "#6b7280",
    },
    "dark": {
        QPalette.ColorRole.Window: "#1f2329",
        QPalette.ColorRole.WindowText: "#e5e7eb",
        QPalette.ColorRole.Base: "#15181d",
        QPalette.ColorRole.AlternateBase: "#262b32",
        QPalette.ColorRole.Text: "#e5e7eb",
        QPalette.ColorRole.Button: "#2d333b",
        QPalette.ColorRole.ButtonText: "#e5e7eb",
        QPalette.ColorRole.Highlight: "#3b82f6",
        QPalette.ColorRole.HighlightedText: "#ffffff",
        QPalette.ColorRole.ToolTipBase: "#2d333b",
        QPalette.ColorRole.ToolTipText: "#e5e7eb",
        QPalette.ColorRole.PlaceholderText: "#8b949e",
    },
}

#: Status colours used by panels (ok, fail, idle) per mode.
STATUS_COLOURS = {
    "light": {"ok": "#15803d", "fail": "#b91c1c", "idle": "#6b7280"},
    "dark": {"ok": "#4ade80", "fail": "#f87171", "idle": "#9ca3af"},
}


# %% API
def resolve_mode(mode: str) -> str:
    """Map ``"system"`` to ``"light"`` or ``"dark"``."""
    if mode in ("light", "dark"):
        return mode
    try:
        hints = QGuiApplication.styleHints()
        if hints.colorScheme() == Qt.ColorScheme.Dark:
            return "dark"
    except AttributeError:
        pass                                    # Qt < 6.5
    return "light"


def apply_theme(window: QWidget, mode: str) -> str:
    """Apply a theme to ``window`` and its children.

    Parameters
    ----------
    window : QWidget
        Top-level window.
    mode : str
        ``"light"``, ``"dark"`` or ``"system"``.

    Returns
    -------
    str
        The concrete mode applied (``"light"`` or ``"dark"``).
    """
    concrete = resolve_mode(mode)
    pal = QPalette()
    for role, colour in _COLOURS[concrete].items():
        pal.setColor(role, QColor(colour))
    # Disabled text is dimmed in both modes.
    dim = QColor(_COLOURS[concrete][QPalette.ColorRole.PlaceholderText])
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText,
                 QPalette.ColorRole.WindowText):
        pal.setColor(QPalette.ColorGroup.Disabled, role, dim)
    window.setPalette(pal)
    window.setProperty("pymcodeTheme", concrete)
    return concrete
