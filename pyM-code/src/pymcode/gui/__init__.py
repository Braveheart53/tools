# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Qt user interface (qtpy, targeting PySide6)
==========================================
===============================================================================
 Title          : pymcode.gui
 Filename       : __init__.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Modified       : 2026-11-26
 Attribution    : AI-assisted (Claude).
===============================================================================

``QT_API`` is set to ``pyside6`` before qtpy is first imported (unless the
user already chose a binding), so qtpy targets PySide6 by default.
"""

import os

# %% BINDING SELECTION
os.environ.setdefault("QT_API", "pyside6")
