# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
MCB device identification table (port of M.H ``McbId[]`` and LoadIdFile)
=======================================================================
===============================================================================
 Title          : MCB device ID table
 Filename       : mcb_device_ids.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : Standard library only
 Attribution    : AI-assisted (Claude). Ported from M.H / M.CPP (J. Downs,
                  K. Finn) and MCB.H.
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
Every MCB interface (an NRAO Standard Interface Board, "SIB") answers to an
8-bit *ID byte*.  The site-wide master list of ID bytes is the text file
``MCB_ID.TXT`` (shipped here as ``data/MCB_ID.TXT``, copied
verbatim from the legacy ``m\\`` run directory, dated 27 April 2000).

M.EXE itself only drives the twelve devices listed in ``McbId[]`` in M.H;
those are reproduced in :data:`PROGRAM_DEVICES` in the same order, with the
same index constants (``_LO`` = 0 ... ``_ANALOG`` = 11) as
:class:`DeviceIndex`.

Addressing rules, exactly as in ``LoadIdFile()`` in M.CPP:

* the first ten lines of MCB_ID.TXT are a header and are skipped;
* each data line is ``IDSTRING  IDh  [description]`` separated by white
  space; blank lines separate sections;
* the ID is hexadecimal (``%x`` - a trailing ``h`` is ignored) and must be
  in the range 0x01..0xF0;
* the block start address is ``ID * 0x100`` and the block length is fixed
  at 0x100 (the block-length column was removed from the file in 1997);
* ID strings are compared in upper case and may be at most
  :data:`MAX_ID_CHAR` characters.

Unknown ID strings are ignored by M.EXE (the error message was commented
out); :func:`load_id_file` still returns *every* valid line so the Manual
panel can show all known devices, as the legacy ``GetEntireIDFile()`` did.

REVISION HISTORY (newest first)
-------------------------------
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import re
from dataclasses import dataclass, replace
from enum import IntEnum
from pathlib import Path

# %% CONSTANTS (from MCB.H)
#: Maximum length of an ID string (``MAX_ID_CHAR`` in MCB.H).
MAX_ID_CHAR = 16
#: Maximum description length kept by the legacy code (``MAX_DESC_CHAR``).
MAX_DESC_CHAR = 32
#: Number of possible MCB IDs polled by the Manual panel (0x00..0x7F).
MAX_NUM_MCB_DEVICES = 0x80
#: Number of header lines skipped at the top of MCB_ID.TXT.
ID_FILE_HEADER_LINES = 10
#: Legal ID range enforced by LoadIdFile().
MIN_ID, MAX_ID = 0x01, 0xF0
#: Fixed block length (LoadIdFile sets ``blklen = 0x100``).
DEFAULT_BLOCK_LEN = 0x100

#: ID-byte range assignments printed at the top of MCB_ID.TXT.
ID_RANGES: tuple[tuple[int, int, str], ...] = (
    (0x01, 0x1F, "Gregorian Front-Ends"),
    (0x20, 0x3F, "VLBA DAR and other VLBA equipment"),
    (0x40, 0x4F, "Prime Focus Front-Ends"),
    (0x50, 0x7F, "Other (To be assigned)"),
)


# %% DATA STRUCTURES
@dataclass(frozen=True)
class McbId:
    """One MCB device identification record (``struct mcb_id``).

    Attributes
    ----------
    idstring : str
        Official text identifier, e.g. ``"PF_RX_1"``.
    id : int
        MCB ID byte (0 means "not loaded / unknown", as in M.H).
    blkaddr : int
        Absolute start address of the device's 256-word block.
    blklen : int
        Block length in words.
    description : str
        Free-text description from MCB_ID.TXT (not used for addressing).
    """

    idstring: str
    id: int = 0
    blkaddr: int = 0
    blklen: int = 0
    description: str = ""

    @property
    def is_loaded(self) -> bool:
        """True once a valid ID has been assigned from the ID file."""
        return self.id != 0


class DeviceIndex(IntEnum):
    """Index of each device M.EXE drives (the ``#define`` list in M.H)."""

    LO = 0           # _LO
    RX1826 = 1       # _RX1826
    ADIOS = 2        # _ADIOS
    RX1218 = 3       # _RX1218
    RX810 = 4        # _RX810
    IFROUTER = 5     # _IFROUTER
    PFRX_1 = 6       # _PFRX_1
    C_BAND_RX = 7    # _C_BAND_RX
    L_BAND_RX = 8    # _L_BAND_RX
    S_BAND_RX = 9    # _S_BAND_RX
    CONVRACK_A = 10  # _CONVRACK_A
    ANALOG = 11      # _ANALOG


#: The twelve devices of ``McbId[nMCBDEVICES]`` in M.H, same order, with
#: the legacy comments.  IDs are filled in by :func:`resolve_program_devices`.
PROGRAM_DEVICES: tuple[McbId, ...] = (
    McbId("LO_ROUTER", description="LO ROUTER"),
    McbId("18-26.5RX", description="K BAND, 18-26.5 GHz receiver"),
    McbId("ADIOS", description="ADIOS"),
    McbId("12-18RX", description="12-18 GHz Receiver"),
    McbId("8-10.1RX", description="8-10.1 GHz Receiver"),
    McbId("IF_ROUTER", description="IF ROUTER"),
    McbId("PF_RX_1", description="Prime Focus Receiver #1"),
    McbId("3.95-5.85RX", description="C-BAND, 3.95-5.85 GHz receiver"),
    McbId("1.15-1.75RX", description="L-BAND, 1.15-1.75 GHz receiver"),
    McbId("1.73-2.6RX", description="S-BAND, 1.73-2.6 GHz receiver"),
    McbId("CONVRACK_A", description="Converter Rack"),
    McbId("ANALOGRACK", description="Analog Filter Rack"),
)


@dataclass(frozen=True)
class IdFileIssue:
    """A problem found while reading MCB_ID.TXT (``ShowLoadIdErr`` cases)."""

    line: int      # 1-based line number in the file
    kind: str      # "bad_id_string", "invalid_id"
    text: str      # offending line


# %% ID FILE PARSER
_HEX_RE = re.compile(r"^([0-9A-Fa-f]+)")


def default_id_file() -> Path:
    """Return the path of the packaged MCB_ID.TXT."""
    # This module is in <project>\python; the data folder is <project>\data.
    return Path(__file__).resolve().parent.parent / "data" / "MCB_ID.TXT"


def parse_hex_id(token: str) -> int | None:
    """Parse an ID token the way C ``sscanf("%x")`` does.

    Leading hex digits are converted; anything after them (normally the
    ``h`` suffix) is ignored.

    Parameters
    ----------
    token : str
        Token such as ``"4Ah"``.

    Returns
    -------
    int | None
        The value, or ``None`` if the token starts with no hex digit.
    """
    m = _HEX_RE.match(token)
    return int(m.group(1), 16) if m else None


def load_id_file(path: str | Path | None = None
                 ) -> tuple[list[McbId], list[IdFileIssue]]:
    """Read every valid device line from an MCB_ID.TXT file.

    Parameters
    ----------
    path : str | Path | None
        File to read; ``None`` reads the packaged copy.

    Returns
    -------
    tuple[list[McbId], list[IdFileIssue]]
        Valid entries in file order, and the issues found.

    Raises
    ------
    OSError
        If the file cannot be opened (legacy ``LOAD_OPEN_ERROR``).
    """
    p = Path(path) if path is not None else default_id_file()
    # DOS text: decode as cp437 and accept any line-ending style.
    text = p.read_bytes().decode("cp437")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    entries: list[McbId] = []
    issues: list[IdFileIssue] = []
    for n, raw in enumerate(lines, start=1):
        if n <= ID_FILE_HEADER_LINES:
            continue                      # header block
        parts = raw.split(None, 2)
        if len(parts) < 2:
            continue                      # blank / section separator
        idstr, idtok = parts[0].upper(), parts[1]
        desc = parts[2].strip() if len(parts) > 2 else ""
        if len(idstr) > MAX_ID_CHAR:
            issues.append(IdFileIssue(n, "bad_id_string", raw))
            continue
        dev_id = parse_hex_id(idtok)
        if dev_id is None or not MIN_ID <= dev_id <= MAX_ID:
            issues.append(IdFileIssue(n, "invalid_id", raw))
            continue
        entries.append(McbId(
            idstring=idstr,
            id=dev_id,
            blkaddr=dev_id * 0x100,
            blklen=DEFAULT_BLOCK_LEN,
            description=desc,
        ))
    return entries, issues


def resolve_program_devices(entries: list[McbId]
                            ) -> dict[DeviceIndex, McbId]:
    """Fill in the M.EXE device list from ID-file entries (``MatchIdString``).

    Parameters
    ----------
    entries : list[McbId]
        Output of :func:`load_id_file`.

    Returns
    -------
    dict[DeviceIndex, McbId]
        One record per :class:`DeviceIndex`; a device whose ID string is
        not in the file keeps ``id == 0`` (``is_loaded`` is False).
    """
    by_name = {e.idstring: e for e in entries}
    out: dict[DeviceIndex, McbId] = {}
    for idx, dev in zip(DeviceIndex, PROGRAM_DEVICES):
        hit = by_name.get(dev.idstring)
        out[idx] = (replace(dev, id=hit.id, blkaddr=hit.blkaddr,
                            blklen=hit.blklen) if hit else dev)
    return out


def describe_id(dev_id: int) -> str:
    """Return the MCB_ID.TXT range assignment text for an ID byte."""
    for lo, hi, text in ID_RANGES:
        if lo <= dev_id <= hi:
            return text
    return "Unassigned"
