# Offset Dual Reflector 1.5.0

William W. Wallace · 2026-12-19 · Python 3.12 · Qt.py · OpenGL

Model prime-focus, offset Gregorian and Cassegrain antennas. Start with the [bookmarked manual](docs/manual.pdf) or [LuaLaTeX source](docs/manual.tex).

## Launch

Run from this directory in a prepared Python 3.12 environment. The Windows Run.cmd launcher uses the active python command. The application runs offline after setup.

~~~text
python offset_dual_reflector_gui.py
python offset_dual_reflector_gui.py --verify
python offset_dual_reflector_gui.py --compare-rim
~~~

The second command runs optical regression, RF and GUI tests. The last writes a comparison CSV to standard output. Verification needs a working desktop OpenGL driver. For Spyder, start a fresh compatible PySide6 kernel.

## Set up dependencies if needed

Use a prepared environment or create one with mamba.

~~~text
mamba env create -f env/reflector-py312.yml
mamba activate reflector-py312
~~~

An alternative in a clean Python 3.12 environment is `python -m pip install -r env/requirements.txt`. Do not mix incompatible Qt installations. For offline deployment prepare the environment separately. Neither archive contains an interpreter, an environment or dependency wheels.

## New in 1.5.0

Use **Optics → Optimize secondary shape** (Ctrl+Shift+S). For the inner-rim comparison first select **Feed → Try Cassegrain • inner rim**. The [study window](docs/study.png) starts with a locked array and feed. Clear **Lock array design** to search M, N, common pitch, both amplitude tapers and roll. Frequency and EIRP stay fixed. XYZ, manual pointing and parent refitting have independent controls.

Inspect [sag in mm](docs/sag.png), [sampled principal cuts](docs/cut.png) and the [sensitivity sweep](docs/sensitivity.png). Use **Limits → Min main (mW)** if the solution must deliver a particular intercepted power. A better score can accompany lower absolute power. Angular convergence warnings apply to gain, ripple and sampled side levels. The study is a numerical comparison. Independent verification and mechanical clearance checks remain necessary before fabrication.

Only **Apply shape** changes the live geometry. **Undo optimization** restores one previous design. **Remove spline correction** retains the other settings. The [shape examples and validation notes](docs/shape-plan.md) explain the control and twin comparisons.

Each map now has its own [physical color scale](docs/units.png). The low threshold, midpoint, maximum, contour labels and readouts use matching units. Current stays in A/m and Jy applies to spectral densities. The contour step remains a logarithmic spacing.

## Reflector views

Open **View → Compare both reflectors** (Ctrl+Shift+R) or open either dock separately. See the [three-camera example](docs/compare.png) and page 26. Each view has independent zoom, orbit, pan, Fit, Top, field choice, contours and labels. Maps sets common RF units. Height uses signed metres relative to the cut center. Secondary departure uses millimetres relative to its parent conic.

## Other controls

- [Feed](docs/feed.png) offers target-relative polar and Cartesian sliders. Enable Drag feed and drag the green handle in Screen, XY, XZ or YZ. Shift-drag vertically for depth. Use Positions for absolute feed XYZ. Item axes in every tab control the same scene.
- [Maps](docs/currents.png) shows RMS and peak sheet currents in A/m with separate PEC or aluminum surfaces, optional contour lines and labels. The bar under the viewport covers background calculations.
- [Fields](docs/overlays.png) defaults to estimated dBi for all far fields. Choose Relative dB for normalized patterns. Each 3D radius covers the top 30 dB in its sampled cone. Disable Expand narrow beams to see true angles.
- [Optics → Optimize Cassegrain](docs/optimizer.png) provides four techniques, six depths and separate locks for feed XYZ and array parameters. The trial starts at the current Cassegrain or a preview of the Cassegrain inner-rim case. The Array panel offers [weights and secondary placement](docs/weighting.png) for the current dual reflector. Locking XYZ leaves aim independently selectable.
- Review aperture uniformity and far-field ripple advice separately. Only Apply result changes the design. Undo optimization restores one design. JSON export includes bounds, solver, design, scores and independent advice.
- View controls cameras and ray visibility. Sampling controls dense fan and fine integration. About links to the local manual. Individual question marks explain inputs.

## Interpretation

The results are educational estimates from geometric optics and sampled physical optics. Modeled radiation uses forward cosine elements, ideal feed efficiency and a prescribed EIRP. The dBi plots use total feed radiation as their common reference. Check sampling convergence, especially in sidelobes and on highly defocused surfaces. A near-field curve does not predict coupling. Conductivity is nominal and omits coatings, seams and roughness.

See the [rim sweep](docs/rim_comparison.csv), [fixed](docs/fixed-rim.json) and [movable](docs/movable-rim.json) examples, [method comparison](docs/methods.csv) and [shape study guide](docs/shape-plan.md). The reference.txt file is a test fixture. Keep it with the tests. Compile docs/manual.tex twice with LuaLaTeX in docs to rebuild the PDF.

## Distribution

Extract the repo archive into a dedicated project folder for version control. Attach the distribution archive to a GitHub Release. Retain manifests, documentation and tests with the program. The .gitignore in the repository package excludes local caches and archives.
