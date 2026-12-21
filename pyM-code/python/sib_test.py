#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# %% MODULE HEADER
"""
Scripted live SIB test runner (read-only unless told otherwise)
==============================================================
===============================================================================
 Title          : SIB test runner
 Filename       : sib_test.py
 Version        : 0.0.5 (Semantic Versioning 2.0.0)
 Author         : William W. Wallace (application owner)
 Company        : NRAO/GBO
 Created        : 2026-11-26
 Modified       : 2026-12-20
 Language       : Python 3.12
 Requires       : pyM-code modules in python/ (project environment)
 Attribution    : AI-assisted (Claude).
 Status         : Internal draft - not yet run against a real SIB.
===============================================================================

DESCRIPTION
-----------
Automates the XS880/SIB test plan (``docs/xs880_sib_test_plan.pdf``) so the
hardware checks are repeatable and leave a report.  Every step that writes
to the bus needs its own explicit flag; without flags the runner only
**reads**.

Safety gate (0.0.5)
    On a real port nothing is transmitted until the test plan's Section 3
    answers needed for the requested steps are recorded in
    ``data/sib_test_answers.json`` (or ``--answers FILE``).  The gate
    refuses, for example, ``--allow-setup`` unless C1 is ``true``,
    ``--read`` addresses outside the C3 list, and any ``--write`` other
    than the one register named in C4.  It also refuses to write a
    register that the legacy address tables name as a cryo, noise-cal,
    LO, attenuator, switch, bias, laser or power control on that device
    (test plan rule 3), unless ``--allow-protected`` is given.
    ``--check`` prints the gate result and exits without opening the port.
    Simulator runs (``--sim``) are never gated.

=====================  ======================================  ==============
Step (test plan)       What it does                            Needs
=====================  ======================================  ==============
check (T0)             answers + gate result, no port opened   --check
loopback (T1)          XS880 TX looped to RX, no SIB: expects  --loopback
                       our own SYN back (proves the path)
probe (T2/T3 read)     read set-up registers 2n, 2n+1          --id
setup (T3)             write block start/length, read back     --allow-setup
reads (T4)             read relative addresses in the block    --read
poll (T5)              McbSetDeviceAddr on IDs 00-7F           --allow-poll
write (T6)             write one value, read back, restore     --write
timing (T7)            mean/median/max read time per back end  --timing N
sweep (T8)             latency x timeout grid (D2XX)           --sweep
errors (T9.1)          init an absent ID: must fail, no hang   --error-checks
soak (T10)             read loop for N minutes, failure rate   --soak MIN
=====================  ======================================  ==============

Every transaction is also written to the rotating CSV log
(``%APPDATA%/pymcode/logs/mcb_log.csv``), as test plan rule 6 requires.
The report ends with a *results record* in the layout of the test plan's
Appendix A.

USAGE
-----
::

    python python/sib_test.py --check --id 57
    python python/sib_test.py --sim --id 57 --allow-setup --read 0-7
    python python/sib_test.py --port COM1 --id 57 --loopback --echo off
    python python/sib_test.py --port COM1 --id 57            (read-only probe)
    python python/sib_test.py --port COM1 --id 57 --allow-setup --read 0-7 ^
           --timing 200 --compare-backends --sweep

``run_sib_test.bat`` in the project folder runs the same with the project
environment.  Reports go to ``%APPDATA%/pymcode/logs/sib_test_<date>_<time>``
(``.txt`` and ``.json``) and are printed to the console.

Exit codes: 0 all executed steps passed, 1 a step failed, 3 refused by the
safety gate.

REVISION HISTORY (newest first)
-------------------------------
0.0.5  2026-12-20  Safety gate from data/sib_test_answers.json (--answers,
                   --check, --allow-protected); T1 --loopback, T8 --sweep,
                   T9 --error-checks, T10 --soak; transactions logged to
                   the CSV log; results record in the report.
0.0.4  2026-11-26  First version.
===============================================================================
"""

from __future__ import annotations

# %% IMPORTS
import argparse
import json
import re
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

from pymcode import __version__
from mcb_addresses import address_map
from mcb_config import AppConfig
from mcb_datalog import TransactionLogger
from mcb_devctrl import counts_to_volts
from mcb_device_ids import load_id_file
from mcb_serial import LinkSettings, McbEchoError, McbError, McbLink
from mcb_simulator import SimulatedBus, SimulatedSerial

# %% CONSTANTS
#: Project folder (python/ is one level below it).
PROJECT_DIR = Path(__file__).resolve().parent.parent

#: Default answers file (test plan Section 3).
DEFAULT_ANSWERS = PROJECT_DIR / "data" / "sib_test_answers.json"

#: Exit code when the safety gate refuses the run.
EXIT_REFUSED = 3

#: Accepted values of answer A1.  Plain "rs232" is not accepted: an RS-232
#: port cannot drive the SIB's RS-422 line without a converter.
LINE_STANDARDS = ("rs422", "rs485", "rs232-converter")

#: Accepted values of answer A2.
WIRINGS = ("4-wire", "2-wire")

#: Which legacy address table describes each device (by MCB_ID.TXT name).
#: Used only to recognise protected registers before a write.
DEVICE_TABLES: dict[str, str] = {
    "18-26.5RX": "Rx1826",
    "12-18RX": "RxCtrl", "8-10.1RX": "RxCtrl", "3.95-5.85RX": "RxCtrl",
    "1.15-1.75RX": "RxCtrl", "1.73-2.6RX": "RxCtrl",
    "PF_RX_1": "PfRxCtrl",
    "IF_ROUTER": "IfCtrl",
    "CONVRACK_A": "DnCtrl",
    "ANALOGRACK": "AfCtrl",
}

#: Component names that must not be written during these tests (test plan
#: Section 4, rule 3): cryogenics, noise cal, LO, attenuators, switches,
#: amplifier bias/gate/power, lasers, filters and polarisation selects.
PROTECTED_PATTERN = re.compile(
    r"CRYO|CAL|NOISE|(^|_)LO(_|$)|ATTEN|SWITCH|XFER|(^|_)SW(_|$)|VAC|"
    r"POWER|BIAS|GATE|LASER|PPS|PHASE|POLARI|SELECT|FILTER|TRANSFER|AMP")

#: Defaults for the T8 sweep (ms).
SWEEP_LATENCY_MS = (1, 2, 16)
SWEEP_TIMEOUT_MS = (10, 20, 50)


# %% HELPERS
def parse_list(text: str) -> list[int]:
    """Parse ``"0,1,4-7"`` (hex) into ``[0, 1, 4, 5, 6, 7]``."""
    out: list[int] = []
    for part in filter(None, (p.strip() for p in text.split(","))):
        if "-" in part:
            a, b = (int(x, 16) for x in part.split("-", 1))
            out.extend(range(a, b + 1))
        else:
            out.append(int(part, 16))
    return out


def parse_write(spec: str) -> tuple[int, int]:
    """Parse ``"REL=VALUE"`` (hex) into ``(rel, value)``."""
    rel_s, val_s = spec.split("=", 1)
    return int(rel_s, 16), int(val_s, 16)


def device_name(dev_id: int) -> str:
    """Return the MCB_ID.TXT name of ``dev_id`` or ``""``."""
    return {e.id: e.idstring for e in load_id_file()[0]}.get(dev_id, "")


def protected_components(dev_id: int, rel: int) -> list[str]:
    """Return protected legacy components at relative address ``rel``.

    Only the address table of the device's own type is consulted (the same
    relative address means different things on different SIBs).  A device
    with no table returns ``[]``.
    """
    table = DEVICE_TABLES.get(device_name(dev_id))
    if table is None:
        return []
    return sorted(n for n, a in address_map(table).items()
                  if a == rel and PROTECTED_PATTERN.search(n))


class Report:
    """Collects lines for the console and the report files."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.data: dict = {"version": __version__,
                           "started": datetime.now().isoformat()}
        #: Results record, test id -> (passed, measured text).
        self.record: dict[str, tuple[bool, str]] = {}

    def __call__(self, text: str = "") -> None:
        print(text)
        self.lines.append(text)

    def result(self, test: str, passed: bool, measured: str) -> None:
        """Store one row of the results record (Appendix A)."""
        self.record[test] = (passed, measured)

    def save(self, cfg: AppConfig) -> str:
        """Write ``.txt`` and ``.json`` next to the bus logs."""
        folder = cfg.resolved_log_dir()
        folder.mkdir(parents=True, exist_ok=True)
        stem = folder / datetime.now().strftime("sib_test_%Y%m%d_%H%M%S_%f")
        self.data["record"] = {k: {"pass": p, "measured": m}
                               for k, (p, m) in self.record.items()}
        stem.with_suffix(".txt").write_text("\n".join(self.lines) + "\n",
                                            encoding="utf-8")
        stem.with_suffix(".json").write_text(
            json.dumps(self.data, indent=2, default=str), encoding="utf-8")
        return str(stem.with_suffix(".txt"))

    def print_record(self) -> None:
        """Print the results record in test order."""
        if not self.record:
            return
        self("")
        self("Results record (test plan Appendix A)")
        self("  test  pass  measured / observed")
        for k in sorted(self.record, key=lambda s: int(s[1:].split(".")[0])):
            p, m = self.record[k]
            self(f"  {k:<5} {'PASS' if p else 'FAIL'}  {m}")


# %% SAFETY GATE (test plan Section 3 answers)
def load_answers(path: Path) -> dict:
    """Read the answers file; a missing or broken file gives ``{}``."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _filled(ans: dict, key: str) -> bool:
    """True when an answer is present and not blank."""
    v = ans.get(key)
    return v is not None and str(v).strip() != ""


def gate_problems(ans: dict, args) -> list[str]:
    """Return why the requested real-port run may not transmit.

    An empty list means the run may go ahead.  The rules follow the test
    plan: A1-A3 before any transmission (also the T1 loopback, which
    needs no SIB); B1-B3 and an answered C1 before talking to a SIB; C1,
    C2, C3, C4 as permission for set-up writes, polls, reads and the one
    test write.
    """
    p: list[str] = []
    if not ans:
        return ["answers file missing or unreadable - fill in "
                "data/sib_test_answers.json (test plan Section 3)"]
    a1 = str(ans.get("A1_line_standard", "")).strip().lower()
    if a1 not in LINE_STANDARDS:
        p.append(f"A1 line standard must be one of {', '.join(LINE_STANDARDS)}"
                 f" (got {a1!r}); plain RS-232 cannot drive the SIB directly")
    a2 = str(ans.get("A2_wiring", "")).strip().lower()
    if a1 in ("rs422", "rs485") and a2 not in WIRINGS:
        p.append(f"A2 wiring must be 4-wire or 2-wire (got {a2!r})")
    if not _filled(ans, "A3_adapter_pinout"):
        p.append("A3 adapter connector/pin-out not recorded")
    if args.loopback:                   # T1: no SIB attached
        return p
    b1 = str(ans.get("B1_sib_id", "")).strip()
    try:
        b1_id = int(b1, 16)
    except ValueError:
        b1_id = None
    if b1_id is None:
        p.append("B1 SIB ID not recorded")
    elif args.id is not None and b1_id != args.id:
        p.append(f"--id {args.id:02X} does not match B1 SIB ID {b1_id:02X}")
    if not _filled(ans, "B2_live_hardware"):
        p.append("B2 (live RF/cryo/LO/power hardware attached?) not answered")
    if not _filled(ans, "B3_sib_pinout"):
        p.append("B3 SIB connector/pin-out not recorded")
    c1 = ans.get("C1_allow_setup")
    if not isinstance(c1, bool):
        p.append("C1 (set-up register writes) not answered true/false")
    if args.allow_setup and c1 is not True:
        p.append("--allow-setup needs C1 = true")
    c2 = ans.get("C2_allow_poll")
    if (args.allow_poll or args.error_checks) and c2 is not True:
        p.append("--allow-poll / --error-checks need C2 = true (they write "
                 "set-up registers of other IDs)")
    if args.read:
        safe = set(parse_list(str(ans.get("C3_safe_reads", ""))))
        extra = sorted(set(parse_list(args.read)) - safe)
        if extra:
            p.append("--read addresses not in C3 safe list: "
                     + ", ".join(f"{r:02X}" for r in extra))
    if args.soak and not args.read:
        p.append("--soak needs --read (the addresses to loop over)")
    if args.write:
        c4 = str(ans.get("C4_safe_write", "")).strip()
        try:
            same = c4 != "" and parse_write(c4) == parse_write(args.write)
        except ValueError:
            same = False
        if not same:
            p.append(f"--write {args.write} is not the C4 register "
                     f"({c4 or 'none given'})")
    return p


def protect_problems(args) -> list[str]:
    """Refuse writes to protected registers (test plan rule 3)."""
    if not args.write or args.allow_protected:
        return []
    rel, _ = parse_write(args.write)
    hits = protected_components(args.id, rel)
    if hits:
        return [f"relative address {rel:02X}h on this device is "
                f"{', '.join(hits)} (protected); choose another register "
                "or add --allow-protected"]
    return []


# %% LINK
def open_link(args, cfg: AppConfig, backend: str | None = None,
              listener=None, **overrides) -> McbLink:
    """Open the real port or the simulator with the configured timing.

    ``overrides`` may set ``response_timeout`` and ``ftdi_latency_ms``
    (the T8 sweep).
    """
    s = cfg.link_settings()
    if backend:
        s.backend = backend
    if args.echo:
        s.echo = args.echo
    for k, v in overrides.items():
        setattr(s, k, v)
    if args.sim:
        if args.loopback:               # T1: nothing on the bus, port echoes
            bus, echo = SimulatedBus([]), True
        else:
            bus = SimulatedBus([args.id] if args.id is not None else [])
            echo = args.sim_echo
        port = SimulatedSerial(bus, echo=echo)
        return McbLink(port, LinkSettings(response_timeout=0.005,
                                          parity_settle=0.0, echo=s.echo),
                       listener)
    return McbLink.open(args.port, s, listener)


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
def step_loopback(link: McbLink, dev: int, rep: Report) -> bool:
    """T1: with TX looped to RX and no SIB, our own SYN must come back.

    With ``--echo off`` the expected result is :class:`McbEchoError`
    (``expected ACK, got 0x16``).  With ``auto``/``strip`` the echo is
    recognised and stripped, and the read then times out; ``echo detected``
    is the proof in that case.
    """
    rep("[loopback] one read with TX looped to RX (no SIB connected)")
    try:
        link.request_monitor(2 * dev)
        rep("        FAIL: a reply arrived - is a SIB still connected?")
        ok = False
    except McbEchoError as e:
        rep(f"        got our own frame back: {e}")
        ok = True
    except McbError as e:
        ok = link.echo_detected
        rep(f"        {e}; echo detected: {link.echo_detected}")
    rep(f"        -> {'PASS' if ok else 'FAIL'} (adapter, cable and driver "
        "carry data)" if ok else "        -> FAIL: nothing came back - "
        "check the loop, adapter and driver")
    rep.result("T1", ok, "own SYN returned" if ok else "no echo")
    rep.data["loopback"] = ok
    return ok


def step_probe(link: McbLink, dev: int, rep: Report, repeat: int) -> bool:
    """T2, read-only: read set-up registers 2n (length) and 2n+1 (start)."""
    rep(f"[probe] read set-up registers {2 * dev:04X}h/{2 * dev + 1:04X}h "
        f"x{repeat}")
    ok, done, first = True, 0, ""
    for i in range(repeat):
        try:
            ln = link.request_monitor(2 * dev)
            st = link.request_monitor(2 * dev + 1)
            done += 1
            if i == 0:
                first = f"length={ln:04X}h start={st:04X}h"
                rep(f"        {first}")
        except McbError as e:
            rep(f"        FAIL: {e}")
            ok = False
            break
    rep(f"        echo detected: {link.echo_detected}")
    rep.data["probe"] = {"ok": ok, "echo": link.echo_detected,
                         "clean": done}
    rep.result("T2", ok, f"{done}/{repeat} clean, echo "
               f"{link.echo_detected}; {first}")
    return ok


def step_setup(link: McbLink, dev: int, rep: Report) -> bool:
    """T3: write block start/length (``McbSetDeviceAddr``) and verify."""
    ok = link.set_device_address(dev, dev * 0x100, 0x100)
    rep(f"[setup] block {dev * 0x100:04X}h len 0100h -> "
        f"{'INIT OK' if ok else 'INIT FAILED'}")
    rep.data["setup"] = ok
    rep.result("T3", ok, f"2n=0100h 2n+1={dev * 0x100:04X}h"
               if ok else "INIT FAILED")
    return ok


def step_reads(link: McbLink, dev: int, rels: list[int], rep: Report
               ) -> bool:
    """T4: read relative addresses in the block; show hex, binary, volts."""
    rep("[reads] rel   hex    binary             volts")
    out, fails = {}, 0
    for r in rels:
        try:
            w = link.request_monitor(dev * 0x100 + r)
            rep(f"        {r:02X}h  {w:04X}  {w >> 8:08b} {w & 0xFF:08b}  "
                f"{counts_to_volts(w):+7.3f}")
            out[f"{r:02X}"] = w
        except McbError as e:
            rep(f"        {r:02X}h  FAIL: {e}")
            out[f"{r:02X}"] = None
            fails += 1
    rep.data["reads"] = out
    rep.result("T4", fails == 0, f"{len(rels) - fails}/{len(rels)} read")
    return fails == 0


def step_write(link: McbLink, dev: int, spec: str, rep: Report) -> bool:
    """T6: write ``REL=VALUE`` (hex), read back, then restore the old value."""
    rel, val = parse_write(spec)
    addr = dev * 0x100 + rel
    try:
        old = link.request_monitor(addr)
        link.send_control(addr, val)
        back = link.request_monitor(addr)
        link.send_control(addr, old)
        ok = back == val
        rep(f"[write] {addr:04X}h: old {old:04X}h, wrote {val:04X}h, read "
            f"{back:04X}h, restored -> {'OK' if ok else 'DIFFERS'}")
        rep.data["write"] = {"old": old, "val": val, "back": back}
        rep.result("T6", ok, f"{rel:02X}h wrote {val:04X} read {back:04X}")
        return ok
    except McbError as e:
        rep(f"[write] FAIL: {e}")
        rep.data["write"] = {"error": str(e)}
        rep.result("T6", False, str(e))
        return False


def step_poll(link: McbLink, dev: int, rep: Report) -> bool:
    """T5: ``PollforMCBDevices`` - try every ID 00-7F, time it, name them."""
    names = {e.id: e.idstring for e in load_id_file()[0]}
    t0 = time.perf_counter()
    found = link.poll_devices()
    dt = time.perf_counter() - t0
    rep(f"[poll]  {len(found)} responded in {dt:.1f} s: " + ", ".join(
        f"{i:02X}h {names.get(i, '(unknown)')}" for i in found))
    # Polling moved the blocks of every ID back to id*100h: re-init ours.
    link.set_device_address(dev, dev * 0x100, 0x100)
    rep.data["poll"] = {"ids": found, "seconds": dt}
    ok = dev in found
    rep.result("T5", ok, "IDs " + " ".join(f"{i:02X}" for i in found)
               + f", {dt:.1f} s")
    return ok


def step_error_checks(link: McbLink, absent: int, rep: Report) -> bool:
    """T9.1: initialising an ID nobody answers must fail quickly, no hang."""
    t0 = time.perf_counter()
    ok_init = link.set_device_address(absent, absent * 0x100, 0x100)
    dt = time.perf_counter() - t0
    ok = (not ok_init) and dt < 2.0
    rep(f"[errors] init absent ID {absent:02X}h -> "
        f"{'INIT OK (unexpected!)' if ok_init else 'INIT FAILED'} in "
        f"{dt * 1000:.0f} ms -> {'PASS' if ok else 'FAIL'}")
    rep(r"        T9.2/T9.3 (unplug SIB cable / USB during a loop) are "
        "manual: use the GUI READ loop.")
    rep.data["error_checks"] = {"absent_id": absent, "init": ok_init,
                                "ms": dt * 1000}
    rep.result("T9", ok, f"absent {absent:02X}h failed in {dt * 1000:.0f} ms"
               " (T9.2/3 manual)")
    return ok


def step_sweep(args, cfg: AppConfig, addr: int, n: int, rep: Report,
               listener) -> bool:
    """T8: timing over FTDI latency timer x reply timeout (D2XX back end)."""
    lats = parse_dec_list(args.sweep_latency) or list(SWEEP_LATENCY_MS)
    tos = parse_dec_list(args.sweep_timeout) or list(SWEEP_TIMEOUT_MS)
    rep(f"[sweep] {n} reads per point; latency {lats} ms x timeout {tos} ms")
    rep("        lat  tmo   mean    max  fail")
    rows, best = [], None
    for lat in lats:
        for to in tos:
            try:
                lk = open_link(args, cfg, None if args.sim else "d2xx",
                               listener, ftdi_latency_ms=lat,
                               response_timeout=to / 1000)
            except Exception as e:      # noqa: BLE001 - report and stop
                rep(f"        D2XX not available ({e}); sweep skipped")
                rep.result("T8", False, "D2XX not available")
                return False
            if args.sim:
                # A fresh simulator forgets the block set-up; a real SIB
                # keeps it, so this happens only in rehearsal.
                lk.set_device_address(args.id, args.id * 0x100, 0x100)
            st = time_reads(lk, addr, n)
            lk.close()
            rows.append({"latency_ms": lat, "timeout_ms": to, **st})
            mean = st.get("mean_ms", float("nan"))
            rep(f"        {lat:3d}  {to:3d}  {mean:6.2f} "
                f"{st.get('max_ms', float('nan')):6.2f}  {st['fail']:4d}")
            if st["fail"] == 0 and "mean_ms" in st and (
                    best is None or st["mean_ms"] < best["mean_ms"]):
                best = rows[-1]
    rep.data["sweep"] = rows
    if best is None:
        rep("        no error-free point")
        rep.result("T8", False, "no error-free point")
        return False
    rep(f"        best: latency {best['latency_ms']} ms, timeout "
        f"{best['timeout_ms']} ms, mean {best['mean_ms']} ms")
    rep.result("T8", True, f"best latency {best['latency_ms']} ms / timeout "
               f"{best['timeout_ms']} ms, mean {best['mean_ms']} ms")
    return True


def step_soak(link: McbLink, dev: int, rels: list[int], minutes: float,
              rep: Report) -> bool:
    """T10: read loop over ``rels`` for ``minutes``; pass if < 0.1 % fail."""
    rep(f"[soak]  {minutes:g} min over {len(rels)} address(es)")
    end = time.monotonic() + minutes * 60
    n = fails = 0
    next_note = time.monotonic() + 60
    while time.monotonic() < end:
        for r in rels:
            n += 1
            try:
                link.request_monitor(dev * 0x100 + r)
            except McbError:
                fails += 1
        if time.monotonic() >= next_note:   # progress once a minute
            print(f"        ... {n} reads, {fails} failures")
            next_note += 60
    rate = fails / n if n else 1.0
    ok = n > 0 and rate < 0.001
    rep(f"        {fails} failures / {n} reads ({rate * 100:.3f} %) -> "
        f"{'PASS' if ok else 'FAIL'}")
    rep.data["soak"] = {"reads": n, "fail": fails, "minutes": minutes}
    rep.result("T10", ok, f"{fails} / {n} reads")
    return ok


def parse_dec_list(text: str) -> list[int]:
    """Parse ``"1,2,16"`` (decimal) into ints; ``""`` gives ``[]``."""
    return [int(x) for x in filter(None, (t.strip() for t in text.split(",")))]


# %% MAIN
def build_parser() -> argparse.ArgumentParser:
    """Command-line options (see the module docstring)."""
    ap = argparse.ArgumentParser(description="Live SIB test runner "
                                 "(read-only unless flags allow writes)")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--port", help="serial port, e.g. COM1")
    src.add_argument("--sim", action="store_true", help="use the simulator")
    src.add_argument("--check", action="store_true",
                     help="show the safety-gate result only; opens no port")
    ap.add_argument("--sim-echo", action="store_true",
                    help="simulate a 2-wire link that echoes")
    ap.add_argument("--id", type=lambda s: int(s, 16), default=None,
                    help="SIB ID byte in hex, e.g. 57 (default: B1 from the "
                    "answers file)")
    ap.add_argument("--answers", type=Path, default=DEFAULT_ANSWERS,
                    help="test plan Section 3 answers (JSON)")
    ap.add_argument("--backend", choices=("auto", "d2xx", "win32",
                                          "pyserial"))
    ap.add_argument("--echo", choices=("auto", "strip", "off"))
    ap.add_argument("--repeat", type=int, default=10,
                    help="probe repetitions (default 10)")
    ap.add_argument("--loopback", action="store_true",
                    help="T1: adapter TX looped to RX, no SIB")
    ap.add_argument("--allow-setup", action="store_true",
                    help="write the SIB's block start/length (C1)")
    ap.add_argument("--read", default="",
                    help="relative addresses to read, hex, e.g. 0-7,0C (C3)")
    ap.add_argument("--write", default="",
                    help="REL=VALUE (hex) to write, read back, restore (C4)")
    ap.add_argument("--allow-protected", action="store_true",
                    help="permit --write to a protected register")
    ap.add_argument("--allow-poll", action="store_true",
                    help="poll IDs 00-7F (C2)")
    ap.add_argument("--timing", type=int, default=0,
                    help="number of timed reads (0 = skip)")
    ap.add_argument("--compare-backends", action="store_true",
                    help="repeat timing for d2xx, win32 and pyserial")
    ap.add_argument("--sweep", action="store_true",
                    help="T8 latency x timeout sweep (D2XX)")
    ap.add_argument("--sweep-latency", default="",
                    help="latency timer values in ms, e.g. 1,2,16")
    ap.add_argument("--sweep-timeout", default="",
                    help="reply timeouts in ms, e.g. 10,20,50")
    ap.add_argument("--error-checks", action="store_true",
                    help="T9.1: init an absent ID (needs C2)")
    ap.add_argument("--absent-id", type=lambda s: int(s, 16), default=0x7E,
                    help="ID used by --error-checks (default 7E)")
    ap.add_argument("--soak", type=float, default=0.0,
                    help="T10: minutes of read loop over --read")
    return ap


def main(argv: list[str] | None = None) -> int:
    """Run the requested steps; see the module docstring for exit codes."""
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.id is None:                 # take the ID from answer B1
        try:
            args.id = int(str(load_answers(args.answers)
                              .get("B1_sib_id", "")).strip(), 16)
        except ValueError:
            if not args.check:
                ap.error("--id is required (answer B1 is not filled in)")
    cfg = AppConfig.load()
    rep = Report()
    target = ("simulator" if args.sim else
              "(check only)" if args.check else args.port)
    rep(f"pyM-code {__version__} SIB test  {datetime.now():%Y-%m-%d %H:%M:%S}")
    id_text = "(none)" if args.id is None else f"{args.id:02X}h"
    rep(f"target: {target}, ID {id_text} {device_name(args.id)}"
        f"{' (echoing)' if args.sim_echo else ''}")
    rep.data["args"] = vars(args)

    # %%% safety gate (real port only)
    if not args.sim:
        ans = load_answers(args.answers)
        problems = gate_problems(ans, args) + protect_problems(args)
        rep.data["gate"] = problems
        if ans:
            rep(f"answers: {args.answers.name} "
                f"({ans.get('answered_by') or 'unsigned'}, "
                f"{ans.get('answered_on') or 'undated'}); live hardware: "
                f"{ans.get('B2_live_hardware') or '?'}")
        if problems:
            rep("SAFETY GATE: nothing will be transmitted because")
            for pr in problems:
                rep(f"  - {pr}")
            rep("RESULT: REFUSED")
            rep(f"report: {rep.save(cfg)}")
            return EXIT_REFUSED
        rep("SAFETY GATE: OK for the requested steps")
        if args.check:
            rep(f"report: {rep.save(cfg)}")
            return 0

    # %%% transaction log (test plan rule 6)
    logger = (TransactionLogger(cfg.resolved_log_dir(), cfg.log_max_bytes,
                                cfg.log_backups)
              if cfg.log_enabled else None)
    link = open_link(args, cfg, args.backend, logger)
    rep(f"back end: {link.backend}, echo mode: {link.settings.echo}, "
        f"timeout {link.settings.response_timeout * 1000:.0f} ms")

    # %%% steps, in test-plan order; stop at the first failure (rule 5)
    if args.loopback:
        ok = step_loopback(link, args.id, rep)
        link.close()
    else:
        ok = step_probe(link, args.id, rep, args.repeat)
        if ok and args.allow_setup:
            ok = step_setup(link, args.id, rep)
        if ok and args.read:
            ok = step_reads(link, args.id, parse_list(args.read), rep)
        if ok and args.allow_poll:
            ok = step_poll(link, args.id, rep)
        if ok and args.write:
            ok = step_write(link, args.id, args.write, rep)
        timing_addr = (args.id * 0x100 + parse_list(args.read)[0]
                       if args.read else 2 * args.id)
        if ok and args.timing:
            stats = time_reads(link, timing_addr, args.timing)
            rep(f"[timing] {link.backend}: {stats}")
            rep.data.setdefault("timing", {})[link.backend] = stats
        if ok and args.error_checks:
            ok = step_error_checks(link, args.absent_id, rep)
        if ok and args.soak:
            ok = step_soak(link, args.id, parse_list(args.read), args.soak,
                           rep)
        link.close()

        if ok and args.timing and args.compare_backends and not args.sim:
            for be in ("d2xx", "win32", "pyserial"):
                if be == link.backend:
                    continue
                try:
                    lk = open_link(args, cfg, be, logger)
                except Exception as e:      # noqa: BLE001 - report, continue
                    rep(f"[timing] {be}: not available ({e})")
                    continue
                stats = time_reads(lk, timing_addr, args.timing)
                rep(f"[timing] {lk.backend}: {stats}")
                rep.data.setdefault("timing", {})[lk.backend] = stats
                lk.close()
        if args.timing and "timing" in rep.data:
            t = rep.data["timing"]
            rep.result("T7", ok and all(s["fail"] == 0 for s in t.values()),
                       ", ".join(f"{b} {s.get('mean_ms', '-')} ms"
                                 for b, s in t.items()))
        if ok and args.sweep:
            ok = step_sweep(args, cfg, timing_addr,
                            args.timing or 50, rep, logger)

    if logger is not None:
        logger.close()
    rep.print_record()
    rep(f"RESULT: {'PASS' if ok else 'FAIL'}")
    rep.data["pass"] = ok
    rep(f"report: {rep.save(cfg)}")
    return 0 if ok else 1


# %% RUN
if __name__ == "__main__":
    sys.exit(main())
