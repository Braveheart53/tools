# pyM-code progress notes (for resuming work)

Keep this file current at every release. Newest entry first. It is the
first thing to read when picking the work up on another computer.

## Where things are

| Item | Location |
|------|----------|
| Python scripts (program, modules, tools) | `python\` (flat, no package) |
| Tests | `python\tests\` (`run_tests.bat`) |
| Batch files, README, CHANGELOG, this file | project folder |
| Data (MCB_ID.TXT, .SCH schematics) | `data\` |
| Docs (LuaLaTeX source + bookmarked PDFs) | `docs\latex\`, PDFs in `docs\` |
| Live-test answers (test plan Section 3) | `data\sib_test_answers.json` |
| Releases (7z, no Python environment) | `dist\pyM-code_<version>.7z` |
| Python environment (never packed) | `.env\` - rebuild with `setup_env.bat` |
| Legacy DOS source (read-only, not packed) | `%USERPROFILE%\Downloads\M-Code` |

Rebuild docs: `cd docs\latex` then `latexmk -lualatex pymcode_manual.tex`
and `latexmk -lualatex xs880_sib_test_plan.tex`; copy the PDFs to `docs\`.
Release: bump versions, run tests, rebuild docs, grep the tree for the
owner's Windows user name (must be absent), pack with 7-Zip excluding
`.env`, `dist`, caches and LaTeX by-products.

## Rules from the owner

- Semantic versioning, starting at 0.0.1, bumped every release; every
  release is one 7z in `dist\` without the Python environment.
- File header block, Spyder `# %%` cells, detailed comments, PEP 8.
- No Windows user name or e-mail in any file, doc or release.
- Batch files for set-up and running; Python only in `python\`.
- Ask before transmitting on any real port, system-wide installs, or
  destructive steps.

## Status

### 0.0.6 (released 2026-12-20) - patch

- `sync_project.bat check` gave a false "All files match" when started from
  PowerShell 7 (inherited PSModulePath, Get-FileHash missing). Fixed: .NET
  SHA-256, PSModulePath cleared, errors counted. Reported by the desktop
  (TheGym) after pulling 0.0.5. Live test moves to 0.0.7.

### 0.0.5 (released 2026-12-20) - live-test tooling, start-up choice

- Done: answers file + safety gate, T1 loopback, T8 sweep, T9 error checks,
  T10 soak, results record, `run_sib_test.bat`; start-up "exactly like
  M.EXE" or manual; environments for Python 3.8/3.12/3.14/3.15 (all tests
  pass on each; test envs live in `.envs\`, never packed or synced);
  `docs\INSTALL.md`; `sync_project.bat`; `PLAN.md`.
- **Waiting on the owner:** test plan Section 3 answers (fill in
  `data\sib_test_answers.json`, or answer in the thread); FTDI USB-RS485
  adapter models (on order) and whether they are 2-wire or 4-wire.
- Owner facts (2026-12-20): XS880 is RS-232, needs the RS-232/RS-422
  converter (or use the USB-RS485 adapters). Two computers: laptop
  WALLYMOBILETHIN and desktop TheGym, both at
  `%USERPROFILE%\Claude\Projects\pyM-code`, synced through
  `G:\My Drive\Claude\Projects\pyM-code`. On G:\ only `G:\My Drive\Claude`
  may be accessed.

### 0.0.4 (2026-11-26)

FTDI RS-422/485 adapters, echo handling, `sib_test.py` (T2-T8), python\
layout. 38 tests pass, 1 skipped.

### Earlier

0.0.3 XS880 identified as FTDI FT232R (0403:6001, serial A101OB6Z, COM1).
0.0.2 D2XX / win32 / pyserial back ends. 0.0.1 first port.

## Next after 0.0.5

1. Run the live test (T0-T10) once the answers are in; tune defaults from
   T7/T8; document the working XS880 pin-out in the manual.
2. Receiver/rack panels from the .SCH schematics, ADIOS, RxCal, GPIB.
