#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
optimizer.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.2.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Bounded Cassegrain illumination search and independent fine-grid checks.
"""

# %% [1] Design variables and physical power budget
from concurrent.futures import CancelledError
from dataclasses import dataclass, asdict
from functools import lru_cache
from threading import Event
import numpy as np
from scipy.optimize import differential_evolution
from scipy.special import roots_legendre
from . import illumination as rf

# key, display name, initial half span, lower and upper permissible values
VARIABLES = (
    ("D_sub", "Cut diameter (m)", 6.0, 0.01, 10000.0),
    ("interfocal", "Focus spacing (m)", 12.0, 0.1, 10000.0),
    ("eccentricity", "Eccentricity", 0.55, 1.05, 100.0),
    ("sub_tilt_deg", "Axis tilt (°)", 20.0, -3600.0, 3600.0),
    ("sub_az_deg", "Axis azimuth (°)", 20.0, -3600.0, 3600.0),
    ("slice_r", "Cut offset (m)", 5.0, 0.0, 10000.0),
    ("slice_az_deg", "Cut azimuth (°)", 30.0, -3600.0, 3600.0),
    ("X", "Feed X (m)", 5.0, -10000.0, 10000.0),
    ("Y", "Feed Y (m)", 5.0, -10000.0, 10000.0),
    ("Z", "Feed Z (m)", 5.0, -10000.0, 10000.0),
    ("feed_aim_theta", "Aim tilt (°)", 16.0, -3600.0, 3600.0),
    ("feed_aim_phi", "Aim azimuth (°)", 35.0, -3600.0, 3600.0),
)
COORDS = ("X", "Y", "Z")
AIM = ("feed_aim_theta", "feed_aim_phi")


def bounds_for(p, lock_feed=False):
    return {
        k: (max(lo, p[k] - span), min(hi, p[k] + span))
        for k, _, span, lo, hi in VARIABLES
        if not (lock_feed and k in COORDS)
    }


def emitted(p):
    wave, pitch = rf.spacing(p)
    return _radiated(p["M"], p["N"], pitch / wave, p["taper_m"], p["taper_n"]) * 10 ** (p["eirp"] / 10)


@lru_cache(maxsize=16)
def _radiated(m, n, ratio, tm, tn):
    """Integral of normalized gain / 4π over the forward hemisphere."""
    order = max(64, int(np.ceil(6 * max(m - 1, n - 1) * ratio)))
    if order > 1024:
        raise ValueError(
            "Array electrically too large for the optimizer quadrature. Reduce pitch or size."
        )
    nodes, weights = roots_legendre(order)
    mu = (nodes + 1) / 2
    # Four equal quadrants of the even separable pattern.
    phi = (nodes + 1) * (np.pi / 4)
    radius = np.sqrt(1 - mu[:, None] ** 2)
    x = rf.factor(m, ratio * radius * np.cos(phi), tm)
    y = rf.factor(n, ratio * radius * np.sin(phi), tn)
    return float(np.sum(weights[:, None] * weights * (x * y * mu[:, None]) ** 2) / 8)


def pointing(p, feed, target, basis):
    ux, uy, uz = basis
    if p["auto_aim"]:
        bore = rf.unit(target - feed) if np.linalg.norm(target - feed) > 1e-6 else uz
    else:
        th, ph = np.radians([p["feed_aim_theta"], p["feed_aim_phi"]])
        bore = rf.unit(np.cos(th) * uz + np.sin(th) * (np.cos(ph) * ux + np.sin(ph) * uy))
    ref = ux if abs(np.dot(bore, ux)) < 0.9 else uy
    e1 = rf.unit(np.cross(ref, bore))
    return bore, e1, np.cross(bore, e1)


def geometry(engine, p):
    _, center, *basis = engine.build_conic_frame(
        np.array([0.0, 0.0, p["F"]]), p["interfocal"], p["sub_tilt_deg"], p["sub_az_deg"]
    )
    basis = np.stack(basis)
    c = p["interfocal"] / 2
    a = c / p["eccentricity"]
    b = np.sqrt(max(c * c - a * a, 1e-4))
    psi = np.radians(p["slice_az_deg"])
    x, y = p["slice_r"] * np.array([np.cos(psi), np.sin(psi)])
    z = engine.eval_conic_zl(x, y, a, b, False)
    target = center + np.array([x, y, z]) @ basis
    feed = np.array([p[k] for k in COORDS], float)
    sub = (feed, center, basis, a, b, x, y, p["D_sub"] / 2, False, False)
    bore, e1, e2 = pointing(p, feed, target, basis)
    roll = np.radians(p["roll"])
    axes = (np.cos(roll) * e1 + np.sin(roll) * e2, -np.sin(roll) * e1 + np.cos(roll) * e2, bore)
    return feed, target, axes, sub


def seed(window):
    """Freeze a GUI snapshot. Outside Cassegrain, start an experiment without modifying the scene."""
    p = window.params.copy()
    if p["sub_type"] == "Cassegrain":
        feed = window.geometry[0]
    else:
        for key, val in rf.EXPERIMENT.items():
            if key not in ("D", "F", "hc", "main_az", "feed_half_angle"):
                p[key] = val
        p["auto_aim"] = True
        feed = rf.main_point(p, -p["D"] / 2)
    p.update(zip(COORDS, map(float, feed)))
    if p["auto_aim"]:
        _, _, axes, sub = geometry(window.engine, p)
        x, y, z = sub[2] @ axes[2]
        p["feed_aim_theta"] = float(np.degrees(np.arctan2(np.hypot(x, y), z)))
        p["feed_aim_phi"] = float(np.degrees(np.arctan2(y, x))) if np.hypot(x, y) > 1e-10 else 0.0
    p.update(gui_values(window.engine, p))
    return p


def gui_values(engine, p):
    """Convert world-space feed to the existing target-relative polar controls."""
    feed, target, _, _ = geometry(engine, p)
    delta = feed - target
    result = {k: p[k] for k, *_ in VARIABLES if k not in COORDS}
    result.update(
        distance=float(np.linalg.norm(delta)),
        polar=float(np.degrees(np.arctan2(np.hypot(*delta[:2]), -delta[2]))),
        az=float(np.degrees(np.arctan2(delta[1], delta[0]))),
        auto_aim=p["auto_aim"],
        sub_type="Cassegrain",
    )
    return result


# %% [2] Score and validation
@dataclass(frozen=True)
class Metrics:
    emitted_W: float
    secondary_W: float
    main_W: float
    spill: float
    return_spill: float
    uniformity: float
    rms_deg: float | None
    score: float
    valid: bool


def measure(engine, p, q=4, weight=0.30):
    feed, target, axes, sub = geometry(engine, p)
    total = emitted(p)
    first, main, angle, rmin, far, inc, *_ = rf.evaluate(p, feed, axes, sub, q, metrics_only=True)
    # Binning by projected annuli. For a spatially uniform power density U = 1.
    # Coarsen the display grid for the objective to reduce sensitivity to sparse bins.
    bins = main.power.reshape(8, 3, 24, 4).sum(axis=(1, 3))
    area_fraction = (2 * np.arange(8)[:, None] + 1) / (8**2 * 24)
    uniformity = float(np.sum(np.sqrt(bins * area_fraction)) ** 2 / main.watts) if main.watts else 0.0
    capture = main.watts / total
    transfer = main.watts / first.watts if first.watts else 0.0
    score = capture * (1 - weight + weight * uniformity)

    # Reject feed under the physical dish or sampled secondary points penetrating it.
    def behind(xyz):
        x, y, z = xyz.T
        cx, cy, _ = rf.main_point(p)
        return (np.hypot(x - cx, y - cy) <= p["D"] / 2) & (z < (x * x + y * y) / (4 * p["F"]) - 1e-7)

    valid = (
        np.isfinite(score)
        and not behind(feed)
        and not np.any(behind(inc[0]))
        and 0.01 <= np.linalg.norm(target - feed) <= 1e4
        and rmin >= max(0.01, far)
        and first.watts <= total * 1.001
        and main.watts <= first.watts * 1.000001
    )
    return Metrics(
        total,
        first.watts,
        main.watts,
        1 - capture,
        1 - transfer,
        uniformity,
        None if angle is None else float(angle),
        score,
        bool(valid),
    )


@dataclass
class Result:
    start: dict
    proposal: dict | None
    before: Metrics
    after: Metrics | None
    evaluations: int
    bounds: dict
    generations: int
    max_angle: float
    weight: float
    coarse_check: Metrics | None

    def record(self):
        return {"version": "1.2.0", "seed": 120, "grid": "q=8, cross-check q=4", **asdict(self)}


def optimize(
    engine, start, bounds, generations=24, max_angle=1.0, weight=0.30, cancel=None, progress=None
):
    """Deterministic population search with independent finer re-evaluation."""
    if not bounds or not 0 <= weight <= 1 or not 0 < max_angle <= 180 or not 1 <= generations <= 200:
        raise ValueError("Select one or more variables and valid optimization settings.")
    allowed = {k: (lo, hi) for k, _, _, lo, hi in VARIABLES}
    for k, (low, high) in bounds.items():
        lo, hi = allowed[k]
        if not lo <= low < high <= hi:
            raise ValueError(f"Invalid limits for {k}. Use {lo:g} ≤ lower < upper ≤ {hi:g}.")
    cancel = cancel or Event()

    def check():
        if cancel.is_set():
            raise CancelledError()

    check()
    baseline = measure(engine, start, 8, weight)
    ref4 = measure(engine, start, 4, weight)
    if not baseline.valid:
        raise ValueError(
            "Check the starting geometry, feed clearance, array far-field range and power budget."
        )
    keys = tuple(bounds)
    manual = any(k in bounds for k in AIM)

    def candidate(x):
        p = start.copy()
        p.update(zip(keys, map(float, x)))
        if manual:
            p["auto_aim"] = False
        return p

    def merit(m):
        if not m.valid or m.rms_deg is None:
            return -1.0
        penalty = max(0.0, m.rms_deg / max_angle - 1.0) + max(0.0, m.return_spill - baseline.return_spill)
        return m.score / (1.0 + 5 * penalty)

    tested = []
    population = max(16, 3 * len(keys))
    budget = (generations + 1) * population

    def objective(x):
        check()
        m = measure(engine, candidate(x), 1, weight)
        value = merit(m)
        tested.append((value, x.copy()))
        if progress and len(tested) % population == 0:
            progress(len(tested), budget, "Searching")
        return -value

    lo, hi = np.asarray(list(bounds.values())).T
    initial = np.clip([start[k] for k in keys], lo, hi)
    rng = np.random.default_rng(120)
    init = rng.uniform(lo, hi, (population, len(keys)))
    count = population // 2
    init[:count] = np.clip(initial + rng.normal(size=(count, len(keys))) * 0.08 * (hi - lo), lo, hi)
    init[0] = initial
    differential_evolution(
        objective,
        list(bounds.values()),
        init=init,
        seed=120,
        maxiter=generations,
        polish=False,
        tol=0,
        atol=0,
        mutation=(0.4, 0.95),
        recombination=0.72,
    )
    check()
    shortlist = []
    for value, x in sorted(tested, key=lambda row: -row[0]):
        if value <= 0 or len(shortlist) >= 10:
            break
        if all(np.max(np.abs((x - other) / (hi - lo))) > 0.008 for other in shortlist):
            shortlist.append(x)
    best = Result(start, None, baseline, None, len(tested), bounds, generations, max_angle, weight, None)

    def improves(m, base):
        return (
            m.valid
            and m.rms_deg is not None
            and m.rms_deg <= max_angle
            and m.return_spill <= base.return_spill + 1e-10
            and m.main_W > base.main_W
            and m.score > base.score
        )

    for i, x in enumerate(shortlist):
        check()
        if progress:
            progress(i, len(shortlist), "Checking finalists")
        p = candidate(x)
        mid = measure(engine, p, 4, weight)
        if not improves(mid, ref4):
            continue
        check()
        fine = measure(engine, p, 8, weight)
        uncertainty = abs(fine.main_W - mid.main_W) + abs(baseline.main_W - ref4.main_W)
        if (
            improves(fine, baseline)
            and fine.main_W - baseline.main_W > uncertainty
            and uncertainty < 0.02 * fine.main_W
            and (best.after is None or fine.score > best.after.score)
        ):
            p.update(gui_values(engine, p))
            best.proposal, best.after, best.coarse_check = p, fine, mid
    check()
    return best
