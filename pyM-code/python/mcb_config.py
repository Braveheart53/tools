# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Program configuration (replaces the binary M.CFG)
=================================================
===============================================================================
 Title          : Configuration
 Filename       : mcb_config.py
 Version        : 0.0.5 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-12-20
 Language       : Python 3.12
 Requires       : Standard library only
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
M.EXE kept its settings in M.CFG, a binary file written by each task's
``_wr_cfg()``; the first record (``struct mainopt``) held the COM-port
index.  This module stores the equivalent settings as human-readable JSON
in the user's configuration folder:

* Windows: ``%APPDATA%\\pymcode\\config.json``
* other:   ``~/.config/pymcode/config.json``

Unknown keys are ignored and missing keys take defaults, so old files keep
working as fields are added.  A missing or unreadable file simply yields
the defaults (the legacy program showed "config file not found / Using
defaults..." in the same situation).

REVISION HISTORY (newest first)
-------------------------------
0.0.5  2026-12-20  startup_mode (ask / legacy / manual).
0.0.4  2026-11-26  echo (auto/strip/off) and port_media (line type per
                   FTDI serial or COM name) for RS-422/485 adapters.
0.0.2  2026-11-26  backend, ftdi_latency_ms, link_settings().
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import json
import os
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path


# %% LOCATION
def config_dir() -> Path:
    """Return (without creating) the per-user configuration folder."""
    base = os.environ.get("APPDATA")
    if base:
        return Path(base) / "pymcode"
    return Path.home() / ".config" / "pymcode"


def config_path() -> Path:
    """Return the configuration file path."""
    return config_dir() / "config.json"


# %% SETTINGS
@dataclass
class AppConfig:
    """All persistent settings.

    Attributes
    ----------
    port : str
        Last MCB serial port (e.g. ``"COM5"``); ``""`` = auto-detect.
    port_serial : str
        USB serial number of that adapter, so it is found again after the
        COM number changes.
    response_timeout : float
        Seconds per reply byte (see
        :class:`~mcb_serial.LinkSettings`).
    parity_settle : float
        Seconds between SYN and the parity switch.
    backend : str
        Serial back end: ``"auto"``, ``"d2xx"``, ``"win32"`` or
        ``"pyserial"`` (see :func:`mcb_serial.choose_backend`).
    ftdi_latency_ms : int
        FTDI latency timer set by the D2XX back end.
    echo : str
        Echo handling ``"auto"``, ``"strip"`` or ``"off"`` (2-wire RS-485
        links return the PC's own bytes).
    port_media : dict[str, str]
        Line type per FTDI serial number or COM name, overriding what the
        adapter reports, e.g. ``{"A101OB6Z": "rs422"}``.  Values:
        ``rs232``, ``rs422``, ``rs485``.
    extra_adapters : dict[str, str]
        Additional ``"VVVV:PPPP" -> label`` adapters.
    theme : str
        ``"light"``, ``"dark"`` or ``"system"``.
    log_enabled : bool
        Write every bus transaction to CSV.
    log_dir : str
        Folder for logs; ``""`` = ``<config dir>/logs``.
    log_max_bytes : int
        Size at which a log file is rotated.
    log_backups : int
        Number of rotated files kept.
    id_file : str
        Alternative MCB_ID.TXT; ``""`` = packaged copy.
    startup_mode : str
        ``"ask"`` (default) - ask at every start which way to start;
        ``"legacy"`` - exactly like M.EXE (open the saved port, load the
        ID file, no bus traffic until the user acts); ``"manual"`` - open
        nothing and show the port dialog.  (0.0.5)
    """

    port: str = ""
    port_serial: str = ""
    response_timeout: float = 0.050
    parity_settle: float = 0.002
    backend: str = "auto"
    ftdi_latency_ms: int = 2
    echo: str = "auto"
    port_media: dict[str, str] = field(default_factory=dict)
    extra_adapters: dict[str, str] = field(default_factory=dict)
    theme: str = "system"
    log_enabled: bool = True
    log_dir: str = ""
    log_max_bytes: int = 5_000_000
    log_backups: int = 5
    id_file: str = ""
    startup_mode: str = "ask"

    # %%% helpers
    def link_settings(self):
        """Return a :class:`~mcb_serial.LinkSettings`."""
        from mcb_serial import LinkSettings
        return LinkSettings(response_timeout=self.response_timeout,
                            parity_settle=self.parity_settle,
                            backend=self.backend,
                            ftdi_latency_ms=self.ftdi_latency_ms,
                            echo=self.echo)

    def extra_adapter_ids(self) -> dict[tuple[int, int], str]:
        """Return :attr:`extra_adapters` keyed by ``(vid, pid)`` ints."""
        out: dict[tuple[int, int], str] = {}
        for key, label in self.extra_adapters.items():
            try:
                v, p = key.split(":")
                out[(int(v, 16), int(p, 16))] = label
            except ValueError:
                continue                 # ignore malformed entries
        return out

    def resolved_log_dir(self) -> Path:
        """Return the log folder as a :class:`Path`."""
        return Path(self.log_dir) if self.log_dir else config_dir() / "logs"

    # %%% persistence
    @classmethod
    def load(cls, path: Path | None = None) -> AppConfig:
        """Load settings, falling back to defaults on any problem."""
        p = path or config_path()
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known})

    def save(self, path: Path | None = None) -> None:
        """Write settings atomically (temp file then rename)."""
        p = path or config_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        os.replace(tmp, p)
