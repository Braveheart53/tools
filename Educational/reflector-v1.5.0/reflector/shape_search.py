#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
shape_search.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Compare physically constrained spline corrections with matched conic controls.
"""

# %% [1] Inputs and validation
from dataclasses import dataclass, asdict
from time import perf_counter
from concurrent.futures import CancelledError
from types import SimpleNamespace
import numpy as np
from scipy.optimize import (
    differential_evolution,
    dual_annealing,
    least_squares,
    minimize,
)
from . import illumination as rf, shaping as sh, optimizer as opt, beams

METHODS = (
    "Differential evolution",
    "Particle swarm",
    "Dual annealing",
    "Compare all three",
)


@dataclass(frozen=True)
class Settings:
    lock_array: bool = True
    lock_feed: bool = True
    refit: bool = False
    steer: bool = False
    method: str = METHODS[0]
    budget: int = 72
    seed: int = 120
    repeats: int = 1
    refine: bool = False
    residual_fit: bool = True
    sensitivity: bool = True
    stroke: float = 25.0
    slope: float = 3.0
    curvature: float = 2.0
    rms: float = 1.0
    min_power: float = 0.0
    sector: float = 0.25
    gain: float = -120.0
    ripple: float = 160.0
    mask: float = 160.0
    weight: float = 0.45
    keepout: tuple = (0.0, 0.0, 0.0, 0.0)
    tolerance: float = 0.1
    band: float = 2.0


def inspect_surface(sub, coeff, c, dense):
    feed, origin, basis, *frame = sub
    size = 32 if dense else 9
    u, v = np.meshgrid(
        np.linspace(0, 1, size + 1),
        np.arange(4 * size) * np.pi / (2 * size),
        indexing="ij",
    )
    x, y = sh.sample(frame, u, v)
    x, y = x.ravel(), y.ravel()
    z, n, j = sh.surface(x, y, frame, coeff)
    h, hx, hy = sh.delta(x, y, frame, coeff)
    xyz = np.stack((x, y, z), axis=-1) @ basis + origin
    incidence = rf.dot(rf.unit(xyz - feed), n @ basis)
    step = frame[4] * 1e-4

    # Differentiate the analytic slopes for principal curvatures.
    def slopes(x, y):
        _, a, b = sh.parent(x, y, frame)
        _, i, k = sh.delta(x, y, frame, coeff)
        return np.stack((a + i, b + k, i, k))

    xx, xy, ux, vx = (slopes(x + step, y) - slopes(x - step, y)) / (2 * step)
    yx, yy, uy, vy = (slopes(x, y + step) - slopes(x, y - step)) / (2 * step)
    fx, fy = -n[:, 0] * j, -n[:, 1] * j
    avg = ((1 + fy**2) * xx - 2 * fx * fy * xy + (1 + fx**2) * yy) / (2 * j**3)
    gauss = (xx * yy - xy * yx) / j**4
    peak = np.max(abs(avg) + np.sqrt(np.maximum(0, avg**2 - gauss)))
    area = u.ravel() * j
    bend = np.average(ux**2 + vy**2 + 2 * uy * vx, weights=area)
    angle = np.degrees(np.arctan(np.hypot(hx, hy))).max()
    departure = 1000 * np.max(abs(h))
    center = np.array(c.keepout[:3])
    clearance = np.linalg.norm(xyz - center, axis=1).min() - c.keepout[3]
    ok = (
        departure <= c.stroke + 1e-8
        and angle <= c.slope
        and peak <= c.curvature
        and np.min(incidence) > 1e-5
        and np.min(z) > 0
        and (c.keepout[3] <= 0 or clearance > 0)
    )
    return dict(
        stroke_mm=float(departure),
        slope_deg=float(angle),
        curvature_per_m=float(peak),
        clearance_m=float(clearance),
        bend=float(max(0, bend)),
        safe=bool(ok),
    )


def field(p, result, c, q, check):
    """Full patch gain on orthogonal cuts. Higher q adds new directions."""
    wave = rf.spacing(p)[0]
    width = wave / p["D"]
    count = {1: 2, 2: 2, 4: 3, 8: 4, 12: 6}[q]
    pos = np.r_[
        np.linspace(0, c.sector, count + 1), np.linspace(1.25, 4, 2 * count + 1)
    ]
    x = np.r_[-pos[:0:-1], pos]
    b = width * x
    d = np.column_stack([np.sin(b), np.zeros_like(b), np.cos(b)])
    src = result[7]["Main"][:3]

    def cut(d):
        values = []
        for block in np.array_split(d, max(1, int(np.ceil(len(d) / 6)))):
            check()
            values.extend(beams.field_cut(src, block, None, wave))
        return beams.levels(dict(p, dbi=True), "Main", np.array(values))

    y = np.stack([cut(d), cut(d[:, [1, 0, 2]])])
    gain = float(y[0, len(x) // 2])
    ripple = float(np.ptp(y[:, abs(x) <= c.sector]))
    mask = float(y[:, abs(x) >= 1.25].max() - gain)
    return dict(
        gain_dbi=gain,
        ripple_db=ripple,
        side_dbc=mask,
        angles_deg=np.degrees(b).tolist(),
        cuts_dbi=y.tolist(),
    )


def evaluate(engine, p, c, q, check=lambda: None, angular=True):
    check()
    feed, target, axes, sub = opt.geometry(engine, p)
    shape = inspect_surface(sub, p["shape"], c, q >= 4)
    if not shape["safe"]:
        return None
    try:
        total = opt.emitted(p)
    except ValueError:
        return None
    result = rf.evaluate(p, feed, axes, sub, q, metrics_only=not angular)
    sec, main, angle, rmin, far, inc, out, emit = result
    if (
        not main.watts
        or rmin < max(0.01, far)
        or sec.watts > total * 1.001
        or np.linalg.norm(target - feed) > 1e4
    ):
        return None
    if p["sub_type"] == "Gregorian" and not sub[-1] and sub[7] < p["D_sub"] / 2 - 1e-9:
        return None
    cx, cy, _ = rf.main_point(p)
    x, y, z = np.vstack((feed, inc[0])).T
    if np.any(
        (np.hypot(x - cx, y - cy) <= p["D"] / 2)
        & (z < (x * x + y * y) / (4 * p["F"]) - 1e-7)
    ):
        return None
    cell = main.power.reshape(8, 3, 24, 4).sum(axis=(1, 3))
    area = (2 * np.arange(8)[:, None] + 1) / (64 * 24)
    u = float(np.sum(np.sqrt(cell * area)) ** 2 / main.watts)
    reflected = float(inc[2].sum())
    capture = main.watts / total
    # Dimensionless squared stroke and bending energy, plus an exit-error penalty.
    penalty = 0.000005 * (
        (shape["stroke_mm"] / c.stroke) ** 2
        + shape["bend"] * sub[7] ** 4 / (c.stroke / 1000) ** 2
    )
    score = (
        capture * (1 - c.weight + c.weight * u) / (1 + 0.30 * (angle / c.rms) ** 2)
        - penalty
    )
    metrics = dict(
        q=q,
        main_W=main.watts,
        secondary_W=sec.watts,
        radiated_W=total,
        spill=max(0.0, 1 - (main.watts + sec.watts - reflected) / total),
        secondary_loss_W=max(0.0, sec.watts - reflected),
        main_loss_W=max(0.0, main.watts - float(out[2].sum())),
        uniformity=u,
        exit_deg=float(angle),
        score=float(score),
        primary_A_m=float(main.rms.max()),
        secondary_A_m=float(sec.rms.max()),
        **shape,
    )
    if angular:
        metrics.update(field(p, result, c, q, check))
    return metrics


def feasible(m, c):
    return bool(
        m
        and 1e3 * m["main_W"] >= c.min_power
        and m["exit_deg"] <= c.rms
        and m["gain_dbi"] >= c.gain
        and m["ripple_db"] <= c.ripple
        and m["side_dbc"] <= c.mask
    )


def rank(m, c):
    if not m:
        return -10.0
    excess = max(0, m["exit_deg"] / c.rms - 1)
    if c.min_power > 0:
        excess += max(0.0, 1 - 1e3 * m["main_W"] / c.min_power)
    if "gain_dbi" in m:
        excess += sum(
            max(0, v) / 10
            for v in (
                c.gain - m["gain_dbi"],
                m["ripple_db"] - c.ripple,
                m["side_dbc"] - c.mask,
            )
        )
    return m["score"] - excess


def dominates(a, b):
    left = np.array(
        [
            a[k]
            for k in (
                "main_W",
                "uniformity",
                "gain_dbi",
                "spill",
                "ripple_db",
                "side_dbc",
            )
        ]
    )
    right = np.array(
        [
            b[k]
            for k in (
                "main_W",
                "uniformity",
                "gain_dbi",
                "spill",
                "ripple_db",
                "side_dbc",
            )
        ]
    )
    diff = (left - right) * [1, 1, 1, -1, -1, -1]
    return bool(np.all(diff >= 0) and np.any(diff > 0))


def knobs(p, c):
    allowed = set()
    if not c.lock_array:
        allowed.update(opt.ARRAY)
    if not c.lock_feed:
        allowed.update(opt.COORDS)
    if c.steer:
        allowed.update(opt.AIM)
    if c.refit:
        allowed.update(("sub_tilt_deg", "sub_az_deg"))
        if not p["cone"]:
            allowed.update(
                ("interfocal", "slice_r", "slice_az_deg", "D_sub", "eccentricity")
            )
    limits = opt.bounds_for(p)
    if p["sub_type"] == "Gregorian":
        limits["eccentricity"] = (
            max(0.05, p["eccentricity"] - 0.22),
            min(0.96, p["eccentricity"] + 0.22),
        )
    return {k: v for k, v in limits.items() if k in allowed}


# %% [2] Bounded global search and local refinement
def explore(engine, starts, bounds, n, c, method, seed, check, notify):
    names = list(bounds)
    size = len(names)
    if not n and not size:
        return starts[:1], 0
    lo, hi = np.array(
        [*bounds.values(), *([(-c.stroke / 1000, c.stroke / 1000)] * (n * n))]
    ).T
    dim = len(lo)
    cont = [i for i in range(dim) if i >= size or names[i] not in ("M", "N")]
    rng = np.random.default_rng(seed)

    def encode(p):
        a = np.array(
            [p[k] for k in names]
            + list((p.get("shape") or (0.0,) * (n * n)) if n else ())
        )
        return np.clip((a - lo) / (hi - lo), 0, 1)

    def decode(t):
        x = lo + t * (hi - lo)
        p = starts[0].copy()
        p.update(zip(names, map(float, x[:size])))
        p["shape"] = tuple(map(float, x[size:]))
        for k in ("M", "N"):
            p[k] = int(round(p[k]))
        if "pitch" in names:
            p["half"] = False
        if any(k in names for k in opt.AIM):
            p["auto_aim"] = False
        return p

    trials = []
    cache = {}
    fit_beam = c.gain > -120 or c.ripple < 160 or c.mask < 160

    def value(x):
        check()
        k = tuple(x)
        if k not in cache:
            metrics = evaluate(engine, decode(x), c, 2, check, fit_beam)
            cache[k] = metrics
            trials.append((rank(metrics, c), x.copy()))
            if len(trials) % 10 == 0:
                notify(len(trials))
        return cache[k]

    def cost(x):
        return -rank(value(x), c)

    width = min(24, max(8, c.budget // 6))
    init = rng.uniform(0, 1, (width, dim))
    start = encode(starts[0])
    init[: width // 2] = np.clip(start + rng.normal(0, 0.06, (width // 2, dim)), 0, 1)
    for i, p in enumerate(starts):
        init[i] = encode(p)
    if n:
        # Include smooth tilts, pistons and low-amplitude local perturbations.
        for i in range(4):
            a = init[-1 - i]
            a[:] = start
            t = np.linspace(-0.4, 0.4, n)
            a[size:] = 0.5 + (np.tile(t, n) if i < 2 else np.repeat(t, n)) * (
                -1 if i % 2 else 1
            )
    box = [(0.0, 1.0)] * dim
    steps = c.budget // width
    if method == METHODS[0]:
        differential_evolution(
            cost,
            box,
            init=init,
            maxiter=steps - 1,
            tol=0,
            atol=0,
            seed=seed,
            polish=False,
        )
    elif method == METHODS[1]:
        x = init.copy()
        best = x.copy()
        speed = np.zeros_like(x)
        scores = np.full(width, np.inf)
        for _ in range(steps):
            y = np.array([cost(t) for t in x])
            take = y < scores
            scores[take] = y[take]
            best[take] = x[take]
            speed = (
                0.72 * speed
                + 1.49 * rng.random(x.shape) * (best - x)
                + 1.49 * rng.random(x.shape) * (best[scores.argmin()] - x)
            )
            x = np.clip(x + np.clip(speed, -0.3, 0.3), 0, 1)
    else:
        for p in starts:
            cost(encode(p))
        anneal_start = min(range(len(starts)), key=lambda i: cost(encode(starts[i])))
        dual_annealing(
            cost,
            box,
            x0=encode(starts[anneal_start]),
            seed=seed,
            maxfun=c.budget - len(starts),
            no_local_search=True,
            initial_temp=10.0,
        )

    def winner():
        return max(trials, key=lambda a: a[0])[1].copy()

    for key in ("M", "N"):
        if key in names:
            i = names.index(key)
            initial = winner()
            for sign in (-1, 1):
                t = initial.copy()
                t[i] = np.clip(t[i] + sign / (hi[i] - lo[i]), 0, 1)
                cost(t)
    if cont:
        base = winner()

        def merge(x):
            v = base.copy()
            v[cont] = x
            return v

        minimize(
            lambda x: cost(merge(x)),
            base[cont],
            method="Powell",
            bounds=[(0, 1)] * len(cont),
            options=dict(maxfev=max(32, c.budget // 2), xtol=0.002, ftol=0.0001),
        )
        if c.residual_fit:
            base = winner()

            def residual(x):
                t = merge(x)
                m = value(t)
                err = (
                    [2.0, 2.0, 2.0]
                    if not m
                    else [
                        1 - m["main_W"] / m["radiated_W"],
                        np.sqrt(c.weight) * (1 - m["uniformity"]),
                        0.2 * m["exit_deg"] / c.rms,
                    ]
                )
                return np.r_[err, 0.01 * (t[size:] - 0.5)]

            least_squares(
                residual, base[cont], bounds=(0, 1), max_nfev=3, diff_step=0.001
            )
    selected = []
    for merit, x in sorted(trials, key=lambda v: -v[0]):
        if merit <= -10 or len(selected) >= 4:
            break
        if not any(np.linalg.norm(x - j) < 0.025 for j in selected):
            selected.append(x)
    return [decode(x) for x in selected], len(trials)


def validate(engine, p, c, check, progress, qset=(4, 8, 12)):
    data = []
    for q in qset:
        check()
        progress(f"Full current sum · q={q}")
        m = evaluate(engine, p, c, q, check)
        if not m:
            return []
        data.append(m)
    return data


def stable(grids):
    return bool(
        len(grids) == 3
        and all(
            abs(grids[-1][k] - grids[-2][k]) <= 0.5
            for k in ("gain_dbi", "ripple_db", "side_dbc")
        )
    )


def confirm(test, control, c):
    if len(test) != 3 or len(control) != 3 or not all(feasible(m, c) for m in test):
        return False
    gaps = [a["score"] - b["score"] for a, b in zip(test, control)]
    error = sum(abs(x[-1]["score"] - x[-2]["score"]) for x in (test, control))
    return min(gaps) > max(1e-6, error)


def sweep(engine, p, c, check):
    """One-at-a-time perturbations with a fixed physical pitch for frequency changes."""
    nominal = dict(p, half=False, pitch=1000 * rf.spacing(p)[1])
    out = {}
    for sign in (-1, 1):

        def run(label, **changes):
            check()
            m = evaluate(engine, dict(nominal, **changes), c, 4, check)
            out[label + (" +" if sign > 0 else " -")] = (
                None
                if not m
                else {k: v for k, v in m.items() if k not in ("angles_deg", "cuts_dbi")}
            )

        run("frequency", GHz=p["GHz"] * (1 + sign * c.band / 100))
        run("pitch", pitch=nominal["pitch"] * (1 + sign * 0.01))
        run("conductivity", conductivity=3.5e7 * (1 + sign * 0.1))
        run("feed X", X=p["X"] + sign * 0.001)
        run("alignment", sub_tilt_deg=p["sub_tilt_deg"] + sign * 0.01)
        ar = np.array(p["shape"] or (0.0,) * 16)
        run(
            "figure",
            shape=tuple(ar + sign * c.tolerance * 0.001 * np.cos(np.arange(len(ar)))),
        )
    return out


# %% [3] Matched experiments and audit record
def search(engine, start, c, cancel=None, progress=lambda text: None):
    t0 = perf_counter()

    def check():
        if cancel and cancel.is_set():
            raise CancelledError()

    check()
    if start["sub_type"] == "Prime Focus Only":
        raise ValueError("Select dual optics first.")
    if not (
        0 < c.sector < 1.25
        and c.rms > 0
        and c.stroke > 0
        and c.budget >= 48
        and c.method in METHODS
    ):
        raise ValueError("Check sector, search budget, method and shape bounds.")
    raw = dict(start, shape=())
    bounds = knobs(raw, c)
    methods = METHODS[:3] if c.method == METHODS[-1] else [c.method]
    history = []
    candidates = []

    def stage(label, starts, limits, n):
        pooled = []
        for method in methods:
            for repeat in range(c.repeats):
                seed = c.seed + repeat

                def notify(count):
                    progress(f"{label} · {method} · seed {seed} · {count} trials")

                notify(0)
                pool, evals = explore(
                    engine, starts, limits, n, c, method, seed, check, notify
                )
                history.append(
                    dict(stage=label, method=method, seed=seed, evaluations=evals)
                )
                for p in pool[:2]:
                    m = evaluate(engine, p, c, 4, check)
                    if m:
                        p.update(opt.gui_values(engine, p))
                        pooled.append((rank(m, c), p, m))
                        candidates.append(
                            dict(
                                stage=label,
                                method=method,
                                seed=seed,
                                design=p,
                                metrics=m,
                            )
                        )
        return sorted(pooled, key=lambda a: -a[0])

    original = validate(engine, raw, c, check, progress)
    if len(original) != 3:
        raise ValueError(
            "Parent conic fails range, clearance, curvature or front-face checks. Inspect limits and feed position."
        )
    control, baseline = raw, original
    if bounds:
        for _, p, m in stage("Conic", [raw], bounds, 0)[:3]:
            if feasible(m, c):
                trial = [m] + validate(engine, p, c, check, progress, (8, 12))
                if (
                    len(trial) == 3
                    and all(feasible(a, c) for a in trial)
                    and (
                        not all(feasible(a, c) for a in baseline)
                        or trial[-1]["score"] > baseline[-1]["score"]
                    )
                ):
                    control, baseline = p, trial
    starts = [control]
    if start.get("shape") and len(start["shape"]) == 16:
        starts.append(start)
    if not c.lock_array:
        locked = {k: v for k, v in bounds.items() if k not in opt.ARRAY}
        a = stage("Shape A · array fixed", [raw], locked, 4)
        if a:
            starts.append(a[0][1])
    elif not np.isclose(control["D_sub"], raw["D_sub"]):
        starts.append(raw)
    pool = stage(
        "Shape B · joint" if not c.lock_array else "Shape A · array fixed",
        starts,
        bounds,
        4,
    )
    winner, final, preview, preview_grid = None, [], None, []
    paired = []

    def consider(pool):
        nonlocal winner, final, preview, preview_grid, paired
        for _, proposal, m in pool[:3]:
            if not feasible(m, c):
                continue
            if preview is not None and m["score"] <= baseline[0]["score"]:
                continue
            trial = [m] + validate(engine, proposal, c, check, progress, (8, 12))
            if len(trial) != 3:
                continue
            if preview is None:
                preview, preview_grid = proposal, trial
            if confirm(trial, baseline, c) and (
                not final or trial[-1]["score"] > final[-1]["score"]
            ):
                twin = (
                    baseline
                    if not bounds
                    else validate(engine, dict(proposal, shape=()), c, check, progress)
                )
                if not confirm(trial, twin, c):
                    continue
                if (c.gain > -120 or c.mask < 160 or c.ripple < 160) and not stable(
                    trial
                ):
                    continue
                winner, final, paired = proposal, trial, twin
                break

    consider(pool)
    if winner is None and bounds:
        # Isolate shape improvements with all of the matched control parameters fixed.
        consider(stage("Shape · fixed control", [control], {}, 4))
    if c.refine and winner is not None:
        refined = dict(winner, shape=sh.refine(winner["shape"]))
        consider(stage("Shape · 5 by 5", [refined], bounds, 5))
    if not paired and preview:
        paired = (
            validate(engine, dict(preview, shape=()), c, check, progress)
            if bounds
            else baseline
        )
    if len(paired) != 3:
        preview, preview_grid = None, []
    for p in (control, winner, preview):
        if p:
            p.update(opt.gui_values(engine, p))
    pareto = [
        row
        for row in candidates
        if feasible(row["metrics"], c)
        and not any(
            feasible(other["metrics"], c)
            and dominates(other["metrics"], row["metrics"])
            for other in candidates
        )
    ]
    sensitivity = {}
    if c.sensitivity and (winner or preview):
        progress("Sensitivity · 12 perturbations")
        sensitivity = sweep(engine, winner or preview, c, check)
    check()
    sub = opt.geometry(engine, winner or preview or control)[3]
    record = dict(
        version="1.5.0",
        settings=asdict(c),
        bounds=bounds,
        history=history,
        frame=dict(
            origin_m=sub[1].tolist(),
            basis_rows=sub[2].tolist(),
            a_b_x_y_radius_m=list(sub[3:8]),
            coefficient_units="m along local +z, row-major indexed by u then v",
            cone=bool(sub[-1]),
        ),
        start=start,
        original_conic=original,
        control=control,
        control_grids=baseline,
        accepted=winner is not None,
        candidate=winner or preview,
        candidate_grids=final or preview_grid,
        paired_conic=paired,
        field_stable=stable(final or preview_grid) and stable(baseline),
        pareto_q4=pareto,
        sensitivity_q4=sensitivity,
        seconds=perf_counter() - t0,
    )
    return SimpleNamespace(
        proposal=winner, record=record, control=control, preview=winner or preview
    )
