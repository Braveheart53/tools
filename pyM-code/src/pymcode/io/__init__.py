# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Low-level I/O: serial port discovery, MCB protocol and a bus simulator
=====================================================================
===============================================================================
 Title          : pymcode.io
 Filename       : __init__.py
 Version        : 0.0.2 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Modified       : 2026-11-26
 Attribution    : AI-assisted (Claude).
===============================================================================

Sub-modules
-----------
ports       USB-serial adapter discovery by VID/PID (FTDI, Prolific, ...).
mcb_serial  MCB link protocol (port of MCBCOMM.C); picks a back end.
ftdi_d2xx   FTDI D2XX back end (fast parity switch, latency timer). 0.0.2
win32_fast  pyserial with a single-SetCommState parity switch.     0.0.2
simulator   In-memory SIB/MCB simulator exposing the pyserial interface.
"""
