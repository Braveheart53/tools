# Offset Dual Reflector 1.2.0

William W. Wallace · 2026-12-19 · Python 3.12 · Qt.py

Start with the [bookmarked guide](docs/manual.pdf). The [LuaLaTeX source](docs/manual.tex), sample views and [rim comparison](docs/rim_comparison.csv) are included. The archive extracts directly into the current folder. Use a fresh directory for each version.

## Launch

Use an active Python 3.12 environment with NumPy, SciPy, PySide6, Qt.py, pyqtgraph and PyOpenGL. Run the following commands from the project root.

~~~text
python offset_dual_reflector_gui.py
python offset_dual_reflector_gui.py --verify
python offset_dual_reflector_gui.py --compare-rim
~~~

The first command opens the simulator. The second checks the original optics and new models. The last writes the reference comparison to standard output. Run.cmd uses the python command already selected in the terminal. For Spyder, use the same environment and a fresh kernel compatible with PySide6.

## Prepare an environment only if necessary

Create a separate environment with mamba.

~~~text
mamba env create -f env/reflector-py312.yml
mamba activate reflector-py312
~~~

For offline use in a clean CPython 3.12 Windows x64 environment, install the supplied wheels there.

~~~text
python -m pip install --no-index --find-links env/wheels -r env/requirements.txt
~~~

Leave a working environment intact. Use one compatible Qt stack. The application does not inject import or DLL paths, install an interpreter, or switch environments. An OpenGL desktop driver is required. Python executables and machine-specific environments are excluded. Wheel archives preserve upstream metadata and licenses. See docs for LGPL and GPL texts. Qt sources are available from https://download.qt.io/archive/qt/ and Qt for Python from https://code.qt.io/cgit/pyside/pyside-setup.git/ (6.9.0).

## New in 1.2.0

- In **Fields**, display [3D beams over the ray traces](docs/overlays.png) for the array (cyan), secondary (amber) and main (violet). Each has a separate scale slider and numeric entry. The scales change drawing lengths only. Turn off **Expand narrow beams** to see true direction angles. See page 12 of the manual.

- Open **Optics → Optimize Cassegrain** (Ctrl+Shift+O) or use the Feed panel. From Gregorian or prime mode, the dialog previews an inner-rim Cassegrain using your existing dish and array. The scene only changes when you apply.
- Check **Lock feed position** for the fixed-mount case. Edit search limits, deselect fixed variables and choose an exit RMS limit and uniformity weight. The optimizer uses integrated RF power independently of the diagnostic fan. Apply enables fine integration. Optics → Undo optimization restores the last pre-application geometry.
- The [fixed-feed](docs/fixed-rim.json) and [movable-feed](docs/movable-rim.json) results include the initial and proposed parameters, bounds, numerical scores and convergence checks. All data are simulated. The score favors illuminated area and delivered power. A higher score need not give a better outgoing beam.
- Use **Positions** to switch seven items independently between Cartesian and polar. Changing format alone leaves geometry intact. Press Move to commit. For sampling planes, Move pins their centers and Follow reattaches them. Read the origin labels before entering coordinates.
- Camera presets moved to **View** (Ctrl+1 to Ctrl+4 for standard views). Dense fan and Fine integration moved to **Sampling**. Show rays is in View and Feed. Use the question marks for equations, and About to open the local guide.

## Interpretation

Power levels use geometric optics with a far-zone array pattern. Jy is spectral flux density averaged over the chosen band. Integrated watts, local density and relative field are different quantities. The ray fan is an illustration. Normalized coherent cuts and near fields use simplified equivalent sources. Finite sampling, omitted coupling, edge diffraction and additional bounces limit accuracy. This software is an educational comparison tool.

The original optical implementation is retained as reference.txt for regression only. The runtime does not import a project from GitHub. See the manual for references, assumptions and the integration study.

