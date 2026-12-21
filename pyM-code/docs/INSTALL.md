# Installing pyM-code

pyM-code is plain Python scripts. A release (`pyM-code_<version>.7z`)
contains no Python environment; you create one with **mamba** from the
environment file for the Python version you want. Everything is installed
inside the project folder (`.env`), never system-wide.

## 1. Install mamba (Miniforge) once per computer

Miniforge is the conda-forge installer and includes `mamba`.

| What | Link |
|------|------|
| Miniforge download page | <https://conda-forge.org/download/> |
| Latest release (all platforms) | <https://github.com/conda-forge/miniforge/releases/latest> |
| Windows installer (64-bit) | `Miniforge3-Windows-x86_64.exe` from the release page above |
| Documentation | <https://github.com/conda-forge/miniforge#readme> |
| mamba documentation | <https://mamba.readthedocs.io/> |

Windows: run the installer, choose **Just Me** (no administrator rights
needed), keep the default folder `%USERPROFILE%\miniforge3`, and leave
"Add to PATH" unticked. `setup_env.bat` finds mamba there by itself (also
in `%LOCALAPPDATA%\miniforge3`, `%ProgramData%\miniforge3` and
`%USERPROFILE%\mambaforge`).

Linux / macOS: download `Miniforge3-<OS>-<arch>.sh` and run
`bash Miniforge3-<OS>-<arch>.sh`.

## 2. Unpack the release

Unpack `pyM-code_<version>.7z` (7-Zip: <https://www.7-zip.org/>) into a
folder of its own, e.g. `%USERPROFILE%\Claude\Projects\pyM-code`.

## 3. Create the environment

From the project folder, double-click `setup_env.bat` (Python 3.12), or
run it with a version:

```
setup_env.bat          Python 3.12 (reference version)
setup_env.bat 3.8      Python 3.8
setup_env.bat 3.14     Python 3.14
setup_env.bat 3.15     Python 3.15 (newest)
```

| Python | Environment file | Status (2026-12-20) |
|--------|------------------|---------------------|
| 3.8 | `envs\environment_py38.yml` | End-of-life since Oct 2024; supported for old PCs. PySide6 6.6. Tests pass. |
| 3.12 | `environment.yml` = `envs\environment_py312.yml` | Reference version used for releases. Tests pass. |
| 3.14 | `envs\environment_py314.yml` | Tests pass. |
| 3.15 | `envs\environment_py315.yml` | Newest Python (3.15.0 released 2026-10-09). Tests pass. |

To change the Python version later, delete the `.env` folder and run
`setup_env.bat <version>` again.

By hand (any platform), from the project folder:

```
mamba env create -p ./.env -f envs/environment_py312.yml
./.env/python python/pymcode.py --version
```

(On Windows the interpreter is `.env\python.exe`.)

## 4. Run

| File | Does |
|------|------|
| `run_pymcode.bat` | Start the program (asks: start like M.EXE, or manual) |
| `list_ports.bat` | List serial adapters; writes `ports_report.txt`; sends nothing |
| `run_tests.bat` | Test suite, no hardware needed |
| `run_sib_test.bat` | Live SIB test runner (see `docs\xs880_sib_test_plan.pdf`) |
| `sync_project.bat` | Push / pull the project through Google Drive (two computers) |

Spyder: open `python\pymcode.py` and press F5. To run it in the project
environment, set *Tools > Preferences > Python interpreter* to
`.env\python.exe` and install the matching `spyder-kernels` into `.env`
(`mamba install -p .\.env spyder-kernels`; Spyder tells you the version
it needs).

## 5. FTDI D2XX driver (optional, faster)

FTDI adapters (XS880, USB-RS485 / USB-RS422 cables) are about 7x faster
with FTDI's D2XX driver (`ftd2xx.dll`), which the normal FTDI Windows
driver package installs: <https://ftdichip.com/drivers/d2xx-drivers/>.
Without it pyM-code uses the COM-port driver.
