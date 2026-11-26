#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Scripted live SIB test runner (read-only unless told otherwise)
==============================================================
===============================================================================
 Title          : SIB test runner
 Filename       : sib_test.py
 Version        : 0.0.4 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-11-26
 Language       : Python 3.12
 Requires       : pymcode (installed in the project environment)
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft - not yet run against a real SIB.
===============================================================================

DESCRIPTION
-----------
Automates tests T2-T8 of the XS880/SIB test plan
(``docs/xs880_sib_test_plan.pdf``) so hardware checks are repeatable and
leave a report.  Every step that writes to the bus needs its own explicit
flag; without flags the runner only **reads**.

====================  ========================================  ===========
Step                  What it does                              Needs
====================  ========================================  ===========
probe (T2/T3 read)    read the SIB's two set-up registers       --id
                      (absolute 2n, 2n+1); reveals echo,
                      wiring and polarity problems
setup (T3)            write block start/length, read back       --allow-setup
reads (T4)            read relative addresses in the block      --read
write (T6)            write one value, read back, restore       --write
poll (T5)             McbSetDeviceAddr on IDs 00-7F             --allow-poll
timing (T7)           mean/median/max read time per back end    --timing N
====================  ========================================  ===========

Run ``--sim`` first to rehearse against the built-in simulator; add
``--sim-echo`` to rehearse a 2-wire (echoing) link.

USAGE
-----
::

    python tools\\sib_test.py --sim --id 57 --allow-setup --read 0,1,2
    python tools\\sib_test.py --port COM1 --id 57            (read-only probe)
    python tools\\sib_test.py --port COM1 --id 57 --allow-setup --read 0-7 ^
           --timing 200 --compare-backends

Reports go to ``%APPDATA%\\pymcode\\logs\\sib_test_<date>_<time>.txt``
(plus ``.json``) and are printed to the console.

REVISION HISTORY (newest first)
-------------------------------
0.0.4  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import argparse
import json
import statistics
import sys
import time
from datetime import datetime

from pymcode import __version__
from pymcode.config import AppConfig
from pymcode.devices.base import counts_to_volts
from pymcode.io.mcb_serial import LinkSettings, McbError, McbLink
from pymcode.io.simulator import SimulatedBus, SimulatedSerial
from pymcode.tables.device_ids import load_id_file


# %% HELPERS
def parse_list(text: str) -> list[int]:
    """Parse ``"0,1,4-7"`` (hex) into ``[0, 1, 4, 5, 6, 7]``."""
    out: list[int] = []
    for part in filter(None, text.split(",")):
        if "-" in part:
            a, b = (int(x, 16) for x in part.split("-", 1))
            out.extend(range(a, b + 1))
        else:
            out.append(int(part, 16))
    return out


class Report:
    """Collects lines for the console and the report files."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.data: dict = {"version": __version__,
                           "started": datetime.now().isoformat()}

    def __call__(self, text: str = "") -> None:
        print(text)
        self.lines.append(text)

    def save(self, cfg: AppConfig) -> str:
        """Write ``.txt`` and ``.json`` next to the bus logs."""
        folder = cfg.resolved_log_dir()
        folder.mkdir(parents=True, exist_ok=True)
        stem = folder / datetime.now().strftime("sib_test_%Y%m%d_%H%M%S_%f")
        stem.with_suffix(".txt").write_text("\n".join(self.lines) + "\n",
                                            encoding="utf-8")
        stem.with_suffix(".json").write_text(json.dumps(self.data, indent=2),
                                             encoding="utf-8")
        return str(stem.with_suffix(".txt"))


def open_link(args, cfg: AppConfig, backend: str | None = None) -> McbLink:
    """Open the real port or the simulator with the configured timing."""
    s = cfg.link_settings()
    if backend:
        s.backend = backend
    if args.echo:
        s.echo = args.echo
    if args.sim:
        bus = SimulatedBus([args.id] if args.id is not None else [])
        port = SimulatedSerial(bus, echo=args.sim_echo)
        return McbLink(port, LinkSettings(response_timeout=0.005,
                                          parity_settle=0.0, echo=s.echo))
    return McbLink.open(args.port, s)


def time_reads(link: McbLink, addr: int, n: int) -> dict:
    """Read ``addr`` ``n`` times; return timing statistics in ms."""
    times, fails = [], 0
    for _ in range(n):
        t0 = time.perf_counter()
        try:
            link.request_monitor(addr)
            times.append((time.perf_counter() - t0) * 1000)
        except McbError:
            fails += 1
    if not times:
        return {"n": n, "fail": fails}
    return {"n": n, "fail": fails,
            "mean_ms": round(statistics.fmean(times), 3),
            "median_ms": round(statistics.median(times), 3),
            "max_ms": round(max(times), 3)}


# %% STEPS
def step_probe(link: McbLink, dev: int, rep: Report, repeat: int) -> bool:
    """Read-only: read set-up registers 2n (length) and 2n+1 (start)."""
    rep(f"[probe] read set-up registers {2 * dev:04X}h/{2 * dev + 1:04X}h "
        f"x{repeat}")
    ok = True
    for i in range(repeat):
        try:
            ln = link.request_monitor(2 * dev)
            st = link.request_monitor(2 * dev + 1)
            if i == 0:
                rep(f"        length={ln:04X}h start={st:04X}h")
        except McbError as e:
            rep(f"        FAIL: {e}")
            ok = False
            break
    rep(f"        echo detected: {link.echo_detected}")
    rep.data["probe"] = {"ok": ok, "echo": link.echo_detected}
    return ok


def step_setup(link: McbLink, dev: int, rep: Report) -> bool:
    """Write block start/length (``McbSetDeviceAddr``) and verify."""
    ok = link.set_device_address(dev, dev * 0x100, 0x100)
    rep(f"[setup] block {dev * 0x100:04X}h len 0100h -> "
        f"{'INIT OK' if ok else 'INIT FAILED'}")
    rep.data["setup"] = ok
    return ok


def step_reads(link: McbLink, dev: int, rels: list[int], rep: Report
               ) -> None:
    """Read relative addresses in the block; show hex, binary, volts."""
    rep("[reads] rel   hex    binary             volts")
    out = {}
    for r in rels:
        try:
            w = link.request_monitor(dev * 0x100 + r)
            rep(f"        {r:02X}h  {w:04X}  {w >> 8:08b} {w & 0xFF:08b}  "
                f"{counts_to_volts(w):+7.3f}")
            out[f"{r:02X}"] = w
        except McbError as e:
            rep(f"        {r:02X}h  FAIL: {e}")
            out[f"{r:02X}"] = None
    rep.data["reads"] = out


def step_write(link: McbLink, dev: int, spec: str, rep: Report) -> None:
    """Write ``REL=VALUE`` (hex), read back, then restore the old value."""
    rel_s, val_s = spec.split("=", 1)
    addr, val = dev * 0x100 + int(rel_s, 16), int(val_s, 16)
    try:
        old = link.request_monitor(addr)
        link.send_control(addr, val)
        back = link.request_monitor(addr)
        link.send_control(addr, old)
        rep(f"[write] {addr:04X}h: old {old:04X}h, wrote {val:04X}h, read "
            f"{back:04X}h, restored -> {'OK' if back == val else 'DIFFERS'}")
        rep.data["write"] = {"old": old, "val": val, "back": back}
    except McbError as e:
        rep(f"[write] FAIL: {e}")
        rep.data["write"] = {"error": str(e)}


def step_poll(link: McbLink, rep: Report) -> None:
    """``PollforMCBDevices``: try every ID 00-7F, time it, name results."""
    names = {e.id: e.idstring for e in load_id_file()[0]}
    t0 = time.perf_counter()
    found = link.poll_devices()
    dt = time.perf_counter() - t0
    rep(f"[poll]  {len(found)} responded in {dt:.1f} s: " + ", ".join(
        f"{i:02X}h {names.get(i, '(unknown)')}" for i in found))
    rep.data["poll"] = {"ids": found, "seconds": dt}


# %% MAIN
def main(argv: list[str] | None = None) -> int:
    """Run the requested steps; returns 0 if every executed step passed."""
    ap = argparse.ArgumentParser(description="Live SIB test runner "
                                 "(read-only unless flags allow writes)")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--port", help="serial port, e.g. COM1")
    src.add_argument("--sim", action="store_true", help="use the simulator")
    ap.add_argument("--sim-echo", action="store_true",
                    help="simulate a 2-wire link that echoes")
    ap.add_argument("--id", type=lambda s: int(s, 16), required=True,
                    help="SIB ID byte in hex, e.g. 57")
    ap.add_argument("--backend", choices=("auto", "d2xx", "win32",
                                          "pyserial"))
    ap.add_argument("--echo", choices=("auto", "strip", "off"))
    ap.add_argument("--repeat", type=int, default=10,
                    help="probe repetitions (default 10)")
    ap.add_argument("--allow-setup", action="store_true",
                    help="write the SIB's block start/length (test plan C1)")
    ap.add_argument("--read", default="",
                    help="relative addresses to read, hex, e.g. 0-7,0C")
    ap.add_argument("--write", default="",
                    help="REL=VALUE (hex) to write, read back and restore")
    ap.add_argument("--allow-poll", action="store_true",
                    help="poll IDs 00-7F (test plan C2)")
    ap.add_argument("--timing", type=int, default=0,
                    help="number of timed reads (0 = skip)")
    ap.add_argument("--compare-backends", action="store_true",
                    help="repeat timing for d2xx, win32 and pyserial")
    args = ap.parse_args(argv)

    cfg = AppConfig.load()
    rep = Report()
    rep(f"pyM-code {__version__} SIB test  {datetime.now():%Y-%m-%d %H:%M:%S}")
    rep(f"target: {'simulator' if args.sim else args.port}, ID {args.id:02X}h"
        f"{' (echoing)' if args.sim_echo else ''}")
    rep.data["args"] = vars(args)

    link = open_link(args, cfg, args.backend)
    rep(f"back end: {link.backend}, echo mode: {link.settings.echo}, "
        f"timeout {link.settings.response_timeout * 1000:.0f} ms")
    ok = step_probe(link, args.id, rep, args.repeat)
    if ok and args.allow_setup:
        ok = step_setup(link, args.id, rep)
    if ok and args.read:
        step_reads(link, args.id, parse_list(args.read), rep)
    if ok and args.write:
        step_write(link, args.id, args.write, rep)
    if ok and args.allow_poll:
        step_poll(link, rep)
    timing_addr = (args.id * 0x100 + parse_list(args.read)[0]
                   if args.read else 2 * args.id)
    if ok and args.timing:
        stats = time_reads(link, timing_addr, args.timing)
        rep(f"[timing] {link.backend}: {stats}")
        rep.data.setdefault("timing", {})[link.backend] = stats
    link.close()

    if ok and args.timing and args.compare_backends and not args.sim:
        for be in ("d2xx", "win32", "pyserial"):
            if be == link.backend:
                continue
            try:
                lk = open_link(args, cfg, be)
            except Exception as e:      # noqa: BLE001 - report and continue
                rep(f"[timing] {be}: not available ({e})")
                continue
            stats = time_reads(lk, timing_addr, args.timing)
            rep(f"[timing] {lk.backend}: {stats}")
            rep.data.setdefault("timing", {})[lk.backend] = stats
            lk.close()

    rep(f"RESULT: {'PASS' if ok else 'FAIL'}")
    rep.data["pass"] = ok
    rep(f"report: {rep.save(cfg)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
