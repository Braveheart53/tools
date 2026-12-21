# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Relative MCB address look-ups for each device class
===================================================
===============================================================================
 Title          : MCB address tables
 Filename       : mcb_addresses.py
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
In M.EXE each device-control class reserves an array of relative addresses
and fills it in its constructor with ``SetAddress(component, address)``.
The K-band (18-26.5 GHz) panel then overrides the receiver defaults from
``Rx1826_Open()`` because that receiver's SIB is wired differently.

The raw calls live, verbatim and with source references, in the generated
module :mod:`mcb_legacy_addresses`.  This module turns them into
ready-to-use ``{component_name: relative_address}`` maps:

==================  ===============================  ======================
Table name          Legacy class / file              Used by
==================  ===============================  ======================
``RxCtrl``          RxCtrl, RXCTRL.CPP               Ku, X, C, L, S band
``Rx1826``          RxCtrl + Rx1826_Open overrides   K band (18-26.5 GHz)
``PfRxCtrl``        PfRxCtrl, PF/PFRXCTRL.CPP        Prime Focus #1
``IfCtrl``          IfCtrl, IFROUTER/IFCTRL.CPP      IF Router
``DnCtrl``          DnCtrl, CONVRACK/CONVCTRL.CPP    Converter Rack
``AfCtrl``          AfCtrl, ANALOG/AFCTRL.CPP        Analog Filter Rack
==================  ===============================  ======================

When a component is assigned twice in one constructor the *last* call wins,
exactly as it did in C++ (the array element was simply overwritten).

Note: in ``DnCtrl`` the GIGATRONICS_* entries are decimal GPIB bus
addresses (8..11), not MCB addresses; :data:`GPIB_COMPONENTS` lists them.

REVISION HISTORY (newest first)
-------------------------------
0.0.5  2026-12-20  lru_cache instead of functools.cache (Python 3.8).
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
from dataclasses import dataclass
from functools import lru_cache

from mcb_legacy_addresses import LEGACY_ADDRESSES

# %% CONSTANTS
#: Map from public table name to the legacy table(s) merged, in order.
TABLE_SOURCES: dict[str, tuple[str, ...]] = {
    "RxCtrl": ("RxCtrl",),
    "Rx1826": ("RxCtrl", "Rx1826Override"),
    "PfRxCtrl": ("PfRxCtrl",),
    "IfCtrl": ("IfCtrl",),
    "DnCtrl": ("DnCtrl",),
    "AfCtrl": ("AfCtrl",),
}

#: Components whose "address" is a GPIB primary address, not an MCB one.
GPIB_COMPONENTS: frozenset[str] = frozenset({
    "GIGATRONICS_1_FREQ", "GIGATRONICS_1_POWER",
    "GIGATRONICS_2_FREQ", "GIGATRONICS_2_POWER",
    "GIGATRONICS_3_FREQ", "GIGATRONICS_3_POWER",
    "GIGATRONICS_4_FREQ", "GIGATRONICS_4_POWER",
})


# %% DATA STRUCTURES
@dataclass(frozen=True)
class AddressEntry:
    """One legacy ``SetAddress`` call, unpacked from the generated tuple."""

    name: str       # component identifier, e.g. "CRYO_CONTROL"
    address: int    # relative address within the device's block
    literal: str    # value as written in the legacy source
    obj: str        # object the call was made on ("" = this)
    function: str   # enclosing legacy function
    file: str       # legacy source file
    line: int       # line number in that file
    comment: str    # trailing comment, if any


# %% LOOK-UPS
def entries(legacy_table: str) -> tuple[AddressEntry, ...]:
    """Return the raw entries of one *legacy* table in source order.

    Parameters
    ----------
    legacy_table : str
        A key of :data:`LEGACY_ADDRESSES` (e.g. ``"Rx1826Override"``).
    """
    return tuple(AddressEntry(*row) for row in LEGACY_ADDRESSES[legacy_table])


@lru_cache(maxsize=None)          # functools.cache needs Python 3.9
def address_map(table: str) -> dict[str, int]:
    """Return ``{component: relative_address}`` for a public table name.

    Later assignments override earlier ones (base class first, then any
    panel override), reproducing the legacy array-overwrite behaviour.

    Parameters
    ----------
    table : str
        One of the keys of :data:`TABLE_SOURCES`.

    Raises
    ------
    KeyError
        For an unknown table name.
    """
    out: dict[str, int] = {}
    for legacy in TABLE_SOURCES[table]:
        for e in entries(legacy):
            out[e.name] = e.address
    return out


def lookup(table: str, component: str) -> int:
    """Return one component's relative address (``KeyError`` if absent)."""
    return address_map(table)[component]


def components_at(table: str, address: int) -> list[str]:
    """Return every component sharing a relative address.

    Many switches share one 16-bit control register (e.g. all four noise
    cal controls at 0x49 on most receivers); this shows which.
    """
    return [n for n, a in address_map(table).items() if a == address]


def table_names() -> list[str]:
    """Return the public table names."""
    return list(TABLE_SOURCES)
