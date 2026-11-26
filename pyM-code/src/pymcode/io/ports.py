# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
USB-serial adapter discovery and selection by VID/PID
=====================================================
===============================================================================
 Title          : Serial port discovery
 Filename       : ports.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pyserial >= 3.5
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
M.EXE talked to fixed ISA UART addresses (COM1..COM4 at 0x3F8/0x2F8/0x3E8/
0x2E8, IRQ 4/3).  Modern PCs reach the MCB through a USB-to-RS-232 adapter
and an RS-232/RS-422 converter, so the COM number changes from PC to PC and
from socket to socket.  This module lists the serial ports pyserial can
see, recognises the common adapter chips by USB vendor/product ID, and
ranks them so the program can pick the MCB port automatically.

Recognised adapters (:data:`KNOWN_ADAPTERS`):

* FTDI FT232R/FT232BM, FT2232, FT4232, FT232H, FT-X series (VID 0x0403) -
  the preferred chips: they switch parity reliably between bytes, which
  the MCB protocol needs (see :mod:`pymcode.io.mcb_serial`).
* Prolific PL2303 family (VID 0x067B).
* Silicon Labs CP210x (VID 0x10C4) and WCH CH340/CH341 (VID 0x1A86).

The XS880 RS-232 adapter is an FTDI FT232R (VID:PID 0403:6001), confirmed
on 2026-11-26 from ``list_ports.bat`` on the bench PC (FTDI serial
A101OB6Z, Windows description "USB Serial Port").  It is therefore
recognised as a rank-0 FTDI adapter and uses the fast D2XX back end.  The
XS880 cannot be told apart from other FT232R adapters by USB ID, so the
label names both.  Any other adapter can be added by VID:PID through
``extra_adapters`` in the configuration file (see :mod:`pymcode.config`);
a description containing ``XS880`` is also matched by name.

RS-422 / RS-485 adapters (0.0.4).  The MCB is RS-422.  FTDI makes USB to
RS-422 and RS-485 cables and converters from the same chips (FT232R,
FT232H, FT2232H, FT4232H), so the USB ID does not say whether the line
side is RS-232, RS-422 or RS-485.  FTDI's own products, and many others,
store a product description in the chip's EEPROM (e.g. "USB-RS422
Cable"); D2XX reports it, and :func:`link_medium` reads the line type from
it.  The result is shown in the *Link* column as ``rs232``, ``rs422``,
``rs485`` or ``?``.  When the description does not say, set it in the
configuration (``port_media``, keyed by FTDI serial number or COM name).
``rs485`` means 2-wire half duplex: the PC hears its own frames, which
:class:`~pymcode.io.mcb_serial.McbLink` detects and strips (echo mode).

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  FTDI RS-422/RS-485 adapters: link type ("medium") from
                   the FTDI EEPROM description via D2XX, user overrides,
                   Link column in the port table; RS-232 or RS-422
                   adapter used depending on what is plugged in, RS-422
                   preferred on a tie (auto_select media_order).
0.0.3  2026-11-26  XS880 identified as FTDI FT232R (0403:6001); label
                   updated.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
from dataclasses import dataclass

from serial.tools import list_ports

# %% KNOWN ADAPTERS
#: ``(vid, pid) -> (rank, label)``.  Lower rank = preferred.
KNOWN_ADAPTERS: dict[tuple[int, int], tuple[int, str]] = {
    # FTDI - first choice.
    # 0403:6001 is also the XS880 RS-232 adapter (confirmed 2026-11-26).
    # Many FTDI RS-422 adapters use the same chip and ID; the Link column
    # (line type) tells them apart.
    (0x0403, 0x6001): (0, "FTDI FT232R/BM (incl. XS880)"),
    # Dual/quad FTDI chips are common in multi-port RS-422/485 converters;
    # each channel appears as its own COM port (D2XX serial ...A, ...B).
    (0x0403, 0x6010): (0, "FTDI FT2232 (dual)"),
    (0x0403, 0x6011): (0, "FTDI FT4232 (quad)"),
    (0x0403, 0x6014): (0, "FTDI FT232H"),
    (0x0403, 0x6015): (0, "FTDI FT-X series (FT230X/FT231X/FT234X)"),
    # Prolific.
    (0x067B, 0x2303): (1, "Prolific PL2303"),
    (0x067B, 0x23A3): (1, "Prolific PL2303GC"),
    (0x067B, 0x23C3): (1, "Prolific PL2303GT"),
    (0x067B, 0x23D3): (1, "Prolific PL2303GL"),
    # Silicon Labs and WCH.
    (0x10C4, 0xEA60): (2, "Silicon Labs CP210x"),
    (0x1A86, 0x7523): (2, "WCH CH340"),
    (0x1A86, 0x5523): (2, "WCH CH341"),
}

#: Any other product from these vendors is still a likely adapter.
KNOWN_VENDORS: dict[int, tuple[int, str]] = {
    0x0403: (0, "FTDI"),
    0x067B: (1, "Prolific"),
    0x10C4: (2, "Silicon Labs"),
    0x1A86: (2, "WCH"),
}

#: Description substrings matched when VID/PID is unknown.
NAME_HINTS: tuple[str, ...] = ("XS880", "FTDI", "USB SERIAL", "USB-SERIAL",
                               "RS-232", "RS232", "RS-422", "RS422",
                               "RS-485", "RS485")

#: Line-type values for :attr:`PortInfo.medium`.
MEDIA = ("rs232", "rs422", "rs485", "?")

#: Tie-break order when several equally ranked adapters are plugged in:
#: RS-422 reaches the MCB directly; RS-232 needs an RS-232/RS-422
#: converter, so it comes last.  (0.0.4)
PREFERRED_MEDIA = ("rs422", "rs485", "rs232")

#: Rank for ports that are not USB adapters (motherboard COM ports).
RANK_OTHER = 8
#: Rank for ports that should not be auto-selected (modems, Bluetooth).
RANK_AVOID = 9


# %% DATA STRUCTURES
@dataclass(frozen=True)
class PortInfo:
    """A serial port as seen by pyserial, with its adapter classification."""

    device: str          # e.g. "COM5" or "/dev/ttyUSB0"
    description: str     # OS description string
    vid: int | None      # USB vendor ID, None for non-USB ports
    pid: int | None      # USB product ID
    serial_number: str   # USB serial number ("" if none)
    manufacturer: str    # USB manufacturer string
    adapter: str         # recognised adapter label ("" if unknown)
    rank: int            # selection preference, lower is better
    medium: str = "?"    # line type: rs232 / rs422 / rs485 / ?   (0.0.4)
    ftdi_serial: str = ""        # FTDI EEPROM serial via D2XX     (0.0.4)
    ftdi_description: str = ""   # FTDI EEPROM product description (0.0.4)

    @property
    def vid_pid(self) -> str:
        """``"VVVV:PPPP"`` in hex, or ``"-"`` for a non-USB port."""
        if self.vid is None or self.pid is None:
            return "-"
        return f"{self.vid:04X}:{self.pid:04X}"


# %% CLASSIFICATION
def classify(vid: int | None, pid: int | None, description: str,
             extra: dict[tuple[int, int], str] | None = None
             ) -> tuple[int, str]:
    """Rank one port.

    Parameters
    ----------
    vid, pid : int | None
        USB IDs reported by the OS.
    description : str
        OS description, used for name hints and to avoid Bluetooth/modems.
    extra : dict | None
        User-configured ``(vid, pid) -> label`` additions (rank 0).

    Returns
    -------
    tuple[int, str]
        ``(rank, adapter_label)``.
    """
    desc = description.upper()
    if vid is not None and pid is not None:
        if extra and (vid, pid) in extra:
            return 0, extra[(vid, pid)]
        if (vid, pid) in KNOWN_ADAPTERS:
            return KNOWN_ADAPTERS[(vid, pid)]
        if vid in KNOWN_VENDORS:
            rank, vendor = KNOWN_VENDORS[vid]
            return rank + 1, f"{vendor} (PID {pid:04X})"
    if "BLUETOOTH" in desc or "MODEM" in desc:
        return RANK_AVOID, ""
    for hint in NAME_HINTS:
        if hint in desc:
            return 3, f"name match '{hint}'"
    return RANK_OTHER, ""


def link_medium(*texts: str) -> str:
    """Infer the line type from description strings.

    Parameters
    ----------
    *texts : str
        Descriptions to inspect, most specific first (FTDI EEPROM
        description, then the OS description).

    Returns
    -------
    str
        ``"rs422"``, ``"rs485"``, ``"rs232"`` or ``"?"``.
    """
    for text in texts:
        t = text.upper().replace("-", "").replace(" ", "")
        if "RS422" in t:
            return "rs422"
        if "RS485" in t:
            return "rs485"
        if "RS232" in t:
            return "rs232"
    return "?"


def _d2xx_by_com() -> dict[str, dict]:
    """Map ``"COMn"`` -> D2XX device record (empty if D2XX unavailable).

    Opening a device through D2XX to ask its COM number transmits nothing;
    devices already open elsewhere are skipped.
    """
    try:
        from pymcode.io import ftdi_d2xx
        if not ftdi_d2xx.d2xx_available():
            return {}
        return {d["com"].upper(): d for d in ftdi_d2xx.list_d2xx_devices()
                if d["com"]}
    except OSError:
        return {}


def list_serial_ports(extra: dict[tuple[int, int], str] | None = None,
                      media: dict[str, str] | None = None,
                      use_d2xx: bool = True) -> list[PortInfo]:
    """List and rank every serial port, best candidate first.

    Parameters
    ----------
    extra : dict | None
        Extra ``(vid, pid) -> label`` adapters from the configuration.
    media : dict | None
        Line-type overrides keyed by FTDI serial or COM name
        (configuration ``port_media``), e.g. ``{"A101OB6Z": "rs422"}``.
    use_d2xx : bool
        Enrich FTDI ports with the EEPROM serial and description.

    Returns
    -------
    list[PortInfo]
        Sorted by (rank, device name).
    """
    media = {k.upper(): v for k, v in (media or {}).items()}
    ftdi = _d2xx_by_com() if use_d2xx else {}
    out: list[PortInfo] = []
    for p in list_ports.comports():
        rank, label = classify(p.vid, p.pid, p.description or "", extra)
        d = ftdi.get(p.device.upper(), {})
        medium = (media.get(d.get("serial", "").upper())
                  or media.get(p.device.upper())
                  or link_medium(d.get("description", ""),
                                 p.description or "", p.product or ""))
        out.append(PortInfo(
            device=p.device,
            description=p.description or "",
            vid=p.vid,
            pid=p.pid,
            serial_number=p.serial_number or "",
            manufacturer=p.manufacturer or "",
            adapter=label,
            rank=rank,
            medium=medium if medium in MEDIA else "?",
            ftdi_serial=d.get("serial", ""),
            ftdi_description=d.get("description", ""),
        ))
    out.sort(key=lambda i: (i.rank, _natural_key(i.device)))
    return out


def auto_select(ports: list[PortInfo], preferred: str = "",
                preferred_serial: str = "",
                media_order: tuple[str, ...] = PREFERRED_MEDIA
                ) -> PortInfo | None:
    """Choose the MCB port from whatever adapters are plugged in.

    Order of preference:

    1. the adapter with the configured serial number (USB or FTDI; it
       survives COM renumbering when the adapter moves to another socket);
    2. the configured device name, if it still exists;
    3. the single best-ranked USB adapter;
    4. among equally ranked adapters (e.g. an RS-232 XS880 and an FTDI
       RS-422 adapter both plugged in), the one whose line type comes
       first in ``media_order`` - by default RS-422, because it connects
       to the MCB without a converter - if exactly one has it.  (0.0.4)

    So an RS-232 or an RS-422 adapter is used, depending on which is
    available; with only one plugged in, that one is chosen.  Returns
    ``None`` when the choice is still ambiguous, so the GUI asks the user
    instead of guessing (the legacy BUGS.TXT item 5 records how a wrong
    guess once grabbed the serial mouse).
    """
    if preferred_serial:
        for p in ports:
            if preferred_serial in (p.serial_number, p.ftdi_serial):
                return p
    if preferred:
        for p in ports:
            if p.device.upper() == preferred.upper():
                return p
    usb = [p for p in ports if p.rank < RANK_OTHER]
    if not usb:
        return None
    best = [p for p in usb if p.rank == usb[0].rank]
    if len(best) == 1:
        return best[0]
    # Tie: prefer the line type that reaches the MCB most directly.
    for medium in media_order:
        if medium == "rs232" and any(p.medium == "?" for p in best):
            return None                  # an unknown one may be RS-422: ask
        hits = [p for p in best if p.medium == medium]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            return None                  # two of the same kind: ask
    return None


def _natural_key(name: str) -> tuple:
    """Sort ``COM10`` after ``COM9``."""
    head = name.rstrip("0123456789")
    tail = name[len(head):]
    return (head, int(tail) if tail else -1)


def format_port_table(ports: list[PortInfo]) -> str:
    """Return a plain-text table of ports for ``--list-ports``."""
    rows = [f"{'Device':10s} {'VID:PID':10s} {'Rank':4s} {'Link':5s} "
            f"{'Adapter':30s} Description"]
    for p in ports:
        desc = p.description
        if p.ftdi_description:
            desc += f"  [FTDI: {p.ftdi_description}, {p.ftdi_serial}]"
        rows.append(f"{p.device:10s} {p.vid_pid:10s} {p.rank:<4d} "
                    f"{p.medium:5s} {p.adapter[:30]:30s} {desc}")
    if not ports:
        rows.append("(no serial ports found)")
    return "\n".join(rows)
