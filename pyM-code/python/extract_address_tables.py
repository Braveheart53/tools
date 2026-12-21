#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Extract the legacy M.EXE MCB address tables into a Python module
================================================================
===============================================================================
 Title          : Legacy address-table extractor
 Filename       : extract_address_tables.py
 Version        : 0.0.5 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-12-20
 Language       : Python 3.12
 Requires       : Standard library only
 Licence        : Not declared by the owner; no grant inferred.
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
The legacy program assigns every addressable hardware component a relative
MCB address with calls of the form::

    SetAddress( CRYO_CONTROL, 0X48 );          // in a DevCtrl constructor
    rx1826->SetAddress( CRYO_CONTROL, 0X38 );  // per-panel override

There are roughly 640 such calls.  Typing them by hand would invite errors,
so this tool reads the legacy C/C++ sources (read only), finds every call,
and writes ``mcb_legacy_addresses.py`` (project root).  Each generated entry
keeps the source file, line number, enclosing function and trailing comment
so any value can be traced back to the original code.

Handled quirks of the 1990s sources:

* mixed CR, LF and CR/LF line endings (some files are CR-only);
* calls split across several lines;
* block comments (``/* ... */``) - calls inside them are ignored;
* decimal (GPIB bus addresses) as well as hexadecimal values.

USAGE
-----
::

    python python/extract_address_tables.py [LEGACY_SOURCE_DIR]

The default source directory is the MgwattsCopy tree in the user's
Downloads folder.  The output file is overwritten each run.

REVISION HISTORY (newest first)
-------------------------------
0.0.5  2026-12-20  Generated module imports annotations from __future__
                   so it loads on Python 3.8.
0.0.4  2026-11-26  Flat layout: lives in and writes to the project root.
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# %% CONSTANTS
#: Default location of the legacy application source (read only).
DEFAULT_SRC = (Path.home() / "Downloads" / "M-Code" / "Msource"
               / "MgwattsCopy")

#: Generated module, relative to the project root (this file's folder).
OUTPUT_REL = Path("mcb_legacy_addresses.py")

#: Legacy files that hold SetAddress() tables, keyed by the device-class
#: name used in the generated module.  IFROUTER.OLD is a superseded copy
#: and is deliberately excluded.
SOURCE_FILES: dict[str, str] = {
    "RxCtrl": "RXCTRL.CPP",               # Gregorian receivers (base)
    "Rx1826Override": "RX1826/RX1826.CPP",  # K-band panel overrides
    "PfRxCtrl": "PF/PFRXCTRL.CPP",        # Prime Focus receiver
    "IfCtrl": "IFROUTER/IFCTRL.CPP",      # IF router
    "DnCtrl": "CONVRACK/CONVCTRL.CPP",    # Converter rack
    "AfCtrl": "ANALOG/AFCTRL.CPP",        # Analog filter rack
}

# One SetAddress call: optional "obj->" prefix, component name, value.
_CALL_RE = re.compile(
    r"(?:(?P<obj>\w+)\s*->\s*)?SetAddress\s*\(\s*(?P<name>\w+)\s*,"
    r"\s*(?P<value>0[xX][0-9A-Fa-f]+|\d+)\s*\)\s*;"
)
# Start of a C++ member function definition, e.g. "RxCtrl :: RxCtrl(".
# Definitions begin in column 0 in these sources; indented "X::Y(" text is
# a call (e.g. "sSchematic::SetDefColors(") and must not match.
_FUNC_RE = re.compile(r"^(?:\w+\s+)?(\w+\s*::\s*~?\w+)\s*\(")
# Start of a plain C/C++ function definition, e.g. "int Rx1826_Open()".
_CFUNC_RE = re.compile(r"^(?:int|void|static\s+int)\s+(\w+)\s*\(")


# %% DATA STRUCTURES
@dataclass(frozen=True)
class Entry:
    """One extracted ``SetAddress`` call.

    Attributes
    ----------
    name : str
        Component identifier exactly as written in the legacy source.
    address : int
        Relative MCB address (or GPIB bus address for GPIB items).
    literal : str
        The value as it appeared in the source (keeps hex/decimal form).
    obj : str
        Object the call was made on (``""`` for an implicit ``this``).
    function : str
        Enclosing function, best effort.
    file : str
        Source file relative to the legacy tree.
    line : int
        1-based line number of the call's first line.
    comment : str
        Trailing ``//`` comment on that line, if any.
    """

    name: str
    address: int
    literal: str
    obj: str
    function: str
    file: str
    line: int
    comment: str


# %% SOURCE READING
def read_lines(path: Path) -> list[str]:
    """Read a legacy source file and split it into lines.

    The files are 8-bit DOS text, so they are decoded as cp437, and every
    line-ending style (CR/LF, LF, lone CR) is normalised first.

    Parameters
    ----------
    path : Path
        File to read.

    Returns
    -------
    list[str]
        The file's lines without terminators.
    """
    text = path.read_bytes().decode("cp437")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.split("\n")


def strip_block_comments(lines: list[str]) -> list[str]:
    """Blank out ``/* ... */`` comments while keeping line numbers intact.

    ``//`` comments are left in place because their text is captured as
    the entry's description.

    Parameters
    ----------
    lines : list[str]
        Source lines.

    Returns
    -------
    list[str]
        Lines with block-comment text replaced by spaces.
    """
    out: list[str] = []
    in_block = False
    for line in lines:
        buf = []
        i = 0
        while i < len(line):
            if in_block:
                # Look for the end of the block comment.
                if line.startswith("*/", i):
                    in_block = False
                    i += 2
                else:
                    i += 1
                buf.append(" ")
            elif line.startswith("//", i):
                # Rest of the line is a line comment: keep verbatim.
                buf.append(line[i:])
                break
            elif line.startswith("/*", i):
                in_block = True
                buf.append("  ")
                i += 2
            else:
                buf.append(line[i])
                i += 1
        out.append("".join(buf))
    return out


# %% EXTRACTION
def extract(src_root: Path, rel: str) -> list[Entry]:
    """Extract every ``SetAddress`` call from one legacy file.

    Parameters
    ----------
    src_root : Path
        Root of the legacy source tree.
    rel : str
        File path relative to ``src_root`` (forward slashes).

    Returns
    -------
    list[Entry]
        Entries in source order.
    """
    lines = strip_block_comments(read_lines(src_root / rel))
    entries: list[Entry] = []
    function = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        # Track the enclosing function for traceability.
        m = _FUNC_RE.match(line) or _CFUNC_RE.match(line)
        if m:
            function = re.sub(r"\s+", "", m.group(1)).replace("::", "::")
        if "SetAddress" in line.split("//")[0]:
            # Join continuation lines until the statement ends with ';'.
            code = line.split("//")[0]
            comment = line.split("//", 1)[1].strip() if "//" in line else ""
            j = i
            while ";" not in code and j + 1 < len(lines):
                j += 1
                nxt = lines[j]
                code += " " + nxt.split("//")[0]
                if not comment and "//" in nxt:
                    comment = nxt.split("//", 1)[1].strip()
            for c in _CALL_RE.finditer(code):
                lit = c.group("value")
                entries.append(Entry(
                    name=c.group("name"),
                    address=int(lit, 0) if lit.lower().startswith("0x")
                    else int(lit, 10),
                    literal=lit,
                    obj=c.group("obj") or "",
                    function=function,
                    file=rel,
                    line=i + 1,
                    comment=comment,
                ))
            i = j
        i += 1
    return entries


def count_raw_calls(src_root: Path, rel: str) -> int:
    """Count ``SetAddress(`` occurrences outside block comments.

    Used as a cross-check: every occurrence (other than the method
    declaration/definition in DEVCTRL) must have produced an entry.
    """
    lines = strip_block_comments(read_lines(src_root / rel))
    return sum(ln.split("//")[0].count("SetAddress") for ln in lines)


# %% CODE GENERATION
def _display_path(p: Path) -> str:
    """Return ``p`` with the user's home folder shown as ``~``.

    Keeps the Windows user name out of generated files.
    """
    try:
        return "~/" + p.resolve().relative_to(Path.home()).as_posix()
    except ValueError:
        return p.as_posix()


def render(tables: dict[str, list[Entry]], src_root: Path) -> str:
    """Render the generated Python module text.

    Parameters
    ----------
    tables : dict[str, list[Entry]]
        Entries per device class.
    src_root : Path
        Legacy root, recorded in the module docstring.

    Returns
    -------
    str
        Module source.
    """
    out: list[str] = [
        "# -*- coding: utf-8 -*-",
        "# %% MODULE HEADER",
        '"""',
        "Legacy M.EXE relative MCB address tables (GENERATED - do not edit)",
        "=" * 79,
        " Title          : Legacy MCB address tables",
        " Filename       : mcb_legacy_addresses.py",
        " Generator      : extract_address_tables.py 0.0.5",
        f" Source         : {_display_path(src_root)}",
        " Author         : William W. Wallace (application owner)",
        " Company        : NRAO/GBO",
        " Attribution    : Generated by an AI-assisted (Claude) tool.",
        "=" * 79,
        "",
        "Every ``SetAddress(component, address)`` call found in the legacy",
        "sources, in source order.  Each row is::",
        "",
        "    (name, address, literal, obj, function, file, line, comment)",
        "",
        "Regenerate with ``python python/extract_address_tables.py``.",
        '"""',
        "",
        "from __future__ import annotations   # Python 3.8: dict[...] hint",
        "",
        "# %% TABLES",
        "# fmt: off",
        "LEGACY_ADDRESSES: dict[str, tuple[tuple, ...]] = {",
    ]
    for cls, entries in tables.items():
        out.append(f"    # {len(entries)} entries")
        out.append(f"    {cls!r}: (")
        for e in entries:
            out.append(
                f"        ({e.name!r}, 0x{e.address:02X}, {e.literal!r}, "
                f"{e.obj!r}, {e.function!r}, {e.file!r}, {e.line}, "
                f"{e.comment!r}),"
            )
        out.append("    ),")
    out.append("}")
    out.append("# fmt: on")
    out.append("")
    return "\n".join(out)


# %% MAIN
def main(argv: list[str] | None = None) -> int:
    """Command-line entry point.

    Returns
    -------
    int
        0 on success, 1 if the cross-check count does not match.
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("src", nargs="?", type=Path, default=DEFAULT_SRC)
    args = ap.parse_args(argv)

    project = Path(__file__).resolve().parent
    tables: dict[str, list[Entry]] = {}
    ok = True
    for cls, rel in SOURCE_FILES.items():
        entries = extract(args.src, rel)
        raw = count_raw_calls(args.src, rel)
        tables[cls] = entries
        flag = "ok" if raw == len(entries) else "MISMATCH"
        ok &= raw == len(entries)
        print(f"{rel:28s} {len(entries):4d} entries  (raw {raw:4d}) {flag}")

    total = sum(len(v) for v in tables.values())
    dest = project / OUTPUT_REL
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(render(tables, args.src), encoding="utf-8")
    print(f"total {total} entries -> {dest}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
