#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Generate LaTeX tables for the manual from the live Python tables
================================================================
===============================================================================
 Title          : Manual table generator
 Filename       : make_doc_tables.py
 Version        : 0.0.1 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pymcode (installed or on PYTHONPATH)
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft.
===============================================================================

DESCRIPTION
-----------
Writes ``docs/latex/generated/*.tex`` (device-ID table, one address table
per device class, version macro) so the manual always shows exactly what
the code uses.  Run before compiling the manual::

    python python/make_doc_tables.py
    cd docs/latex && latexmk -lualatex pymcode_manual.tex

REVISION HISTORY (newest first)
-------------------------------
0.0.1  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
from pathlib import Path

from pymcode import __version__
from mcb_addresses import entries
from mcb_device_ids import (DeviceIndex, load_id_file,
                                       resolve_program_devices)
from mcb_legacy_addresses import LEGACY_ADDRESSES

# %% PATHS
#: Output folder: <project>/docs/latex/generated (this file is in python\).
OUT = (Path(__file__).resolve().parent.parent / "docs" / "latex"
       / "generated")


# %% HELPERS
def tex(s: str) -> str:
    """Escape LaTeX special characters."""
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
           "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\~{}",
           "^": r"\^{}"}
    return "".join(rep.get(c, c) for c in s)


# %% GENERATORS
def device_table() -> str:
    """Longtable of every MCB_ID.TXT entry, marking the M.EXE devices."""
    all_ids, _ = load_id_file()
    used = {d.idstring: i for i, d in
            resolve_program_devices(all_ids).items()}
    rows = [r"\begin{longtable}{@{}l l l l p{0.42\textwidth}@{}}",
            r"\caption{MCB device IDs (MCB\_ID.TXT, 27~April~2000)}"
            r"\label{tab:ids}\\",
            r"\toprule ID string & ID & Block & M.EXE index & Description \\"
            r"\midrule\endhead"]
    for e in all_ids:
        idx = used.get(e.idstring)
        mark = tex(f"_{DeviceIndex(idx).name}") if idx is not None else ""
        rows.append(f"\\texttt{{{tex(e.idstring)}}} & {e.id:02X}h & "
                    f"{e.blkaddr:04X}h & {mark} & {tex(e.description)} \\\\")
    rows += [r"\bottomrule", r"\end{longtable}"]
    return "\n".join(rows)


def address_tables() -> str:
    """One longtable per legacy SetAddress table."""
    titles = {
        "RxCtrl": "RxCtrl (RXCTRL.CPP) - Gregorian receivers",
        "Rx1826Override": "Rx1826\\_Open overrides (RX1826/RX1826.CPP) - "
                          "K band",
        "PfRxCtrl": "PfRxCtrl (PF/PFRXCTRL.CPP) - Prime Focus",
        "IfCtrl": "IfCtrl (IFROUTER/IFCTRL.CPP) - IF Router",
        "DnCtrl": "DnCtrl (CONVRACK/CONVCTRL.CPP) - Converter Rack",
        "AfCtrl": "AfCtrl (ANALOG/AFCTRL.CPP) - Analog Filter Rack",
    }
    out: list[str] = []
    for key in LEGACY_ADDRESSES:
        out.append(f"\\subsection{{{titles[key]}}}")
        out.append(r"\begin{longtable}{@{}r l r p{0.38\textwidth}@{}}")
        out.append(r"\toprule Line & Component & Rel.\ addr & Comment \\"
                   r"\midrule\endhead")
        for e in entries(key):
            out.append(f"{e.line} & \\texttt{{{tex(e.name)}}} & "
                       f"{e.address:02X}h & {tex(e.comment)} \\\\")
        out.append(r"\bottomrule")
        out.append(r"\end{longtable}")
    return "\n".join(out)


# %% MAIN
def main() -> None:
    """Write all generated files."""
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "version.tex").write_text(
        f"\\newcommand{{\\pymversion}}{{{__version__}}}\n", encoding="utf-8")
    (OUT / "device_ids.tex").write_text(device_table(), encoding="utf-8")
    (OUT / "addresses.tex").write_text(address_tables(), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
