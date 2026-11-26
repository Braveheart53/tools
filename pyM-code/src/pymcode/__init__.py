#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
pyM-code: Python 3.12 re-implementation of the GBT M.EXE M&C diagnostic tool
===========================================================================
===============================================================================
 Title          : pyM-code package
 Filename       : __init__.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial, qtpy + PySide6 (GUI only)
 Licence        : Not declared by the owner; no grant inferred.
 Attribution    : AI-assisted (Claude). Port of the NRAO M.EXE program
                  (J. Downs 1992-94, K. Finn 1997, W. Grammer 1997-2000).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
M.EXE was a DOS program used to exercise Green Bank Telescope RF hardware
over the NRAO Monitor and Control Bus (MCB): Gregorian and Prime Focus
receivers, LO/IF routers, the Converter Rack and the Analog Filter Rack.
This package re-implements it in layers that mirror the original design
(see the legacy INFO/SYSTEM.TXT):

==================  ==========================================  ===========
Legacy level        Legacy files                                 Package
==================  ==========================================  ===========
I/O routines        MCBCOMM.C, C Communications Toolkit         ``io``
Device control      DEVCTRL.*, *CTRL.*                          ``devices``
ID / address data   M.H, MCB_ID.TXT, SetAddress() tables        ``tables``
User interface      M.CPP, *PANEL.*, GMEN library, *.SCH        ``gui``
==================  ==========================================  ===========

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  FTDI RS-422/RS-485 adapters: link type, echo handling,
                   scripted SIB test runner (tools/sib_test.py).
0.0.3  2026-11-26  XS880 identified as FTDI FT232R (0403:6001); docs.
0.0.2  2026-11-26  Fast FTDI: D2XX back end (about 7x faster parity
                   switch), fast Win32 switch, back-end selection.
0.0.1  2026-11-26  First version: tables, MCB serial layer, simulator,
                   device base class, Manual panel GUI, documentation.
===============================================================================
"""

# %% VERSION
#: Package version (Semantic Versioning 2.0.0); bumped on every update.
__version__ = "0.0.4"

__all__ = ["__version__"]
