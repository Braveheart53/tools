# Secondary shaping study · 1.4.0

See pages 21–25 in [the manual](manual.pdf) for workflow, equations, validation and map units. Choose Optics → Optimize secondary shape. The current dual reflector is the starting geometry. For a new study the parent of an already shaped surface supplies the conic reference. The program exports JSON reports for analysis. They are not scene files.

## Reproduce a comparison

1. Use Feed → Try Cassegrain • inner rim from startup. Keep the source at 16.5 GHz, 9 × 9 elements, half-wave pitch and 0 dBW EIRP. Use PEC. Leave parent refitting and aim search off.
2. Select differential evolution with 72 global trials, one seed starting at 120, fixed world XYZ and the default limits and checks. Run with the array locked. Compare [locked](shape-locked.json).
3. Without applying the result, clear Lock array design and repeat. Compare [joint](shape-joint.json). This also searches array-only control parameters and uses a fixed-array surface as a warm start. The pitch becomes a fixed physical spacing on application. Main power and fractional capture may rank designs differently.
4. Read the q=12 rows. Verify q=4 and q=8 in the JSON. Inspect the control, the candidate, and the paired twin obtained by setting only the spline to zero. An ordinary conic baseline uses identical values when no conic or array variables are free.
5. Review geometric spill, sheet currents, integrated power, RMS and the two field cuts. A change above 0.5 dB in on-axis gain, sector ripple or side level on the finest grids flags unresolved fields. A geometric score improvement does not establish an RF gain improvement.

## Other included experiments

- [Refinement](shape-rimstudy.json) starts at the [fixed rim](fixed-rim.json) conic proposal. It compares differential evolution, particle swarm and dual annealing at seeds 321 and 322. A validated 4 × 4 result permits knot insertion and a 5 × 5 search. Main power changes from 2.50355 to 2.49945 mW while exit RMS decreases from 0.97124 to 0.93884 degrees.
- [Movable mount](shape-free-placement.json) uses a particle swarm on the unoptimized inner rim. Feed XYZ and steering are free and parent refitting is on. Check the twin for the incremental spline effect. Moving the parent and feed accounts for much of the change.
- [GBT](shape-gbt-case.json) checks the reference cone. The small trial improvement fails the sampling uncertainty test. [Power floor](shape-strict-floor.json) sets a deliberately infeasible 100 mW floor and confirms that Apply is disabled.
- [Angular response](cut.png) displays samples about +Z. Side-band samples do not cover the full sphere. The sensitivity table applies one perturbation at a time and uses q=4. The exported coefficients are in metres along local +z. Their order is u first and v second, with v changing fastest. The origin and basis rows transform local coordinates to global coordinates.

## Scope of validation

The verification suite checks a known circular aperture response, spline derivatives, analytical zero correction, knot insertion, rim continuity, near-tangent and multiple roots, sampled hits against independent triangle intersections, matched-control comparisons, solver cancellation, array locks, JSON, application and undo. The optical model uses first-bounce ray tubes and sampled equivalent currents. The solver rejects sampled rear incidence, invalid surfaces, excessive departure and curvature, and a user-defined spherical exclusion zone. Discrete sampling cannot certify every grazing path, obstruction or manufacturing limit. Verify the actual geometry independently using measured data or another physical-optics solver before fabrication.

[Regularized reflector shaping](https://doi.org/10.1002/mop.32956) · [Spline basis](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.BSpline.html) · [Physical optics](https://www.mdpi.com/1424-8220/23/3/1425)
