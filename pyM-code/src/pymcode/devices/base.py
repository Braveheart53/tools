# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
DevCtrl: base class for devices on the Monitor and Control Bus
==============================================================
===============================================================================
 Title          : Device-control base class
 Filename       : base.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Email          : wwallace@nrao.edu
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pymcode.io.mcb_serial, pymcode.tables
 Attribution    : AI-assisted (Claude). Port of DEVCTRL.H / DEVCTRL.CPP
                  (J. Downs 1993, K. Finn 1997).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
Every legacy device-control class (RxCtrl, PfRxCtrl, IfCtrl, DnCtrl,
AfCtrl) derives from ``DevCtrl``, which holds the device's MCB block
address, a table of relative component addresses, and wraps reads and
writes with status bookkeeping.  This class keeps the same responsibilities
and method names (in PEP 8 form) so the later device ports read like the
originals:

==========================  ================================
Legacy C++                  Python
==========================  ================================
``McbInit()``               :meth:`DevCtrl.mcb_init`
``McbWrite(raddr, ...)``    :meth:`DevCtrl.mcb_write`
``McbRead(raddr, ...)``     :meth:`DevCtrl.mcb_read`
``SetAddress(id, addr)``    :meth:`DevCtrl.set_address`
``GetCommandResult()``      :attr:`DevCtrl.result_code`
``GetLastAddress()``        :attr:`DevCtrl.last_address`
``CommandError()``          :meth:`DevCtrl.command_error`
``ClearStatus()``           :meth:`DevCtrl.clear_status`
``VoltsToCounts()``         :func:`volts_to_counts`
``CountsToVolts()``         :func:`counts_to_volts`
==========================  ================================

The legacy methods returned ``_OK_`` / ``_FAIL_``; here they return the
data (or None) and raise :class:`~pymcode.io.mcb_serial.McbError` on
failure, while still recording the status code for panels that check it.

REVISION HISTORY (newest first)
-------------------------------
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
from pymcode.io.mcb_serial import (CommandFlags, CommandStatus, CommandType,
                                   McbCommand, McbError, McbLink, MASK_16BIT)
from pymcode.tables.addresses import address_map
from pymcode.tables.device_ids import McbId

# %% CONSTANTS (DEVCTRL.H misc flags)
ON = 1         #: ``_ON_``
OFF = 0        #: ``_OFF_``
EXTERNAL = 2   #: ``_EXTERNAL_``

#: Volts per A/D count on the SIB (2047 counts = 10 V).
VOLTS_PER_COUNT = 4.885187851e-3
#: D/A scale: counts per volt over the -10..+10 V range (4096 / 20).
DA_COUNTS_PER_VOLT = 204.8


# %% CONVERSIONS
def volts_to_counts(volts: float) -> int:
    """Convert a voltage to SIB D/A counts (``DevCtrl::VoltsToCounts``).

    The input is clamped to -10..+10 V; 0 counts = -10 V (offset binary).

    Parameters
    ----------
    volts : float
        Requested output voltage.

    Returns
    -------
    int
        D/A code, 0..4096.
    """
    volts = max(-10.0, min(10.0, volts))
    return int((volts + 10.0) * DA_COUNTS_PER_VOLT)


def counts_to_volts(counts: int) -> float:
    """Convert a SIB A/D word to volts (``DevCtrl::CountsToVolts``).

    The A/D result is a 12-bit two's-complement value left-justified in
    the 16-bit word: shift right 4, sign-extend bit 11, scale.

    Parameters
    ----------
    counts : int
        Raw 16-bit monitor word.

    Returns
    -------
    float
        Voltage.
    """
    c = (counts & 0xFFFF) >> 4
    if c & 0x0800:
        c -= 0x1000                      # sign extension
    return c * VOLTS_PER_COUNT


# %% BASE CLASS
class DevCtrl:
    """Base class for an MCB device.

    Parameters
    ----------
    link : McbLink
        Bus connection.
    mcb : McbId
        The device's ID record (from
        :func:`pymcode.tables.device_ids.resolve_program_devices`).
    table : str | None
        Name of the address table in :mod:`pymcode.tables.addresses` that
        pre-loads :attr:`addresses` (e.g. ``"RxCtrl"``).
    """

    def __init__(self, link: McbLink, mcb: McbId, table: str | None = None):
        self.link = link
        self.mcb = mcb
        # Component name -> relative address (legacy ``ioAddr[]``).
        self.addresses: dict[str, int] = (dict(address_map(table))
                                          if table else {})
        self.result_code = CommandStatus.NONE   # ``mcbResultCode``
        self.last_address = 0xFFFF              # ``lastAddress``

    # %%% addressing
    def set_address(self, component: str, address: int) -> None:
        """Override one component's relative address (``SetAddress``)."""
        self.addresses[component] = address

    def address_of(self, component: str) -> int:
        """Relative address of a component (``KeyError`` if unknown)."""
        return self.addresses[component]

    def mcb_init(self) -> bool:
        """Program the SIB's block address and length (``McbInit``).

        Returns
        -------
        bool
            True if the SIB accepted and read back its addressing.
        """
        return self.link.set_device_address(self.mcb.id, self.mcb.blkaddr,
                                            self.mcb.blklen)

    # %%% I/O
    def mcb_write(self, raddr: int, data: int, mask: int = MASK_16BIT,
                  readback: bool = False) -> None:
        """Write a control word (``McbWrite``).

        Parameters
        ----------
        raddr : int
            Relative address.
        data : int
            16-bit data; *not* masked before writing.
        mask : int
            Read-back comparison mask (bits not wired are ignored).
        readback : bool
            Read the address back and verify (``READBACK`` flag).

        Raises
        ------
        McbError
            On failure; :attr:`result_code` holds the legacy status.
        """
        flags = (CommandFlags.READBACK | CommandFlags.IS_MASKED
                 if readback else CommandFlags.NONE)
        cmd = McbCommand(CommandType.CONTROL, raddr, data & 0xFFFF, mask,
                         flags)
        try:
            self.link.command(cmd, self.mcb.blkaddr)
        finally:
            self.result_code = cmd.status
            self.last_address = raddr

    def mcb_read(self, raddr: int, mask: int = MASK_16BIT) -> int:
        """Read a monitor word (``McbRead``), masked by ``mask``."""
        cmd = McbCommand(CommandType.DATA_REQ, raddr, 0, mask,
                         CommandFlags.IS_MASKED)
        try:
            self.link.command(cmd, self.mcb.blkaddr)
        finally:
            self.result_code = cmd.status
            self.last_address = raddr
        return cmd.data

    def read_volts(self, component: str) -> float:
        """Read an analog monitor channel by component name, in volts."""
        return counts_to_volts(self.mcb_read(self.address_of(component)))

    # %%% status
    def command_error(self) -> bool:
        """True if the last command failed (``CommandError``)."""
        return bool(self.result_code & (CommandStatus.CMD_FAIL
                                        | CommandStatus.READBACK_FAIL))

    def clear_status(self) -> None:
        """Reset the status bookkeeping (``ClearStatus``)."""
        self.result_code = CommandStatus.NONE
        self.last_address = 0xFFFF

    def set_write_fail(self) -> None:
        """Flag an invalid "set state" request (``SetWrFail``)."""
        self.result_code = CommandStatus.CMD_FAIL
        self.last_address = 0xFFFF

    def set_read_fail(self) -> None:
        """Flag an invalid state read from the device (``SetRdFail``)."""
        self.result_code = CommandStatus.READBACK_FAIL


__all__ = ["DevCtrl", "volts_to_counts", "counts_to_volts", "ON", "OFF",
           "EXTERNAL", "McbError"]
