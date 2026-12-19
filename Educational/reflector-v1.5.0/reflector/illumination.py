#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
illumination.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Trace ray tubes and estimate power flux and surface current density.
"""

# %% [1] Specular geometry
from dataclasses import dataclass
from functools import lru_cache
import numpy as np

ETA = 376.730313668
NR, NA = 24, 96


def dot(a, b):
    return np.einsum("...i,...i->...", a, b)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)


def reflect(d, normal):
    return d - 2 * dot(d, normal)[..., None] * normal


def main_normal(xyz, focal):
    n = -xyz.copy()
    n[..., 2] = 2 * focal
    return unit(n)


def dish_hit(start, d, focal):
    x, y, z = start.T
    dx, dy, dz = d.T
    a = dx * dx + dy * dy
    b = 2 * (x * dx + y * dy) - 4 * focal * dz
    c = x * x + y * y - 4 * focal * z
    disc = b * b - 4 * a * c
    q = -0.5 * (b + np.copysign(np.sqrt(np.maximum(0, disc)), b))
    with np.errstate(divide="ignore", invalid="ignore"):
        ta, tb = q / a, c / q
    t = np.minimum(np.where(ta > 0.001, ta, np.inf), np.where(tb > 0.001, tb, np.inf))
    found = (disc >= 0) & np.isfinite(t)
    return start + np.where(found, t, 95.0)[:, None] * d, found


def polar_vector(theta, phi):
    t, p = np.deg2rad([theta, phi])
    return np.array([np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), -np.cos(t)])


# %% [2] Array with independent raised-cosine weights
def main_point(p, offset=0.0):
    """Physical point at the projected center or a radial displacement from it."""
    a = np.radians(p.get("main_az", 0.0))
    r = p["hc"] + p["D"] / 2 + offset
    return np.array([r * np.cos(a), r * np.sin(a), r * r / (4 * p["F"])])


def spacing(p):
    wave = 0.299792458 / p["GHz"]
    return wave, wave / 2 if p["half"] else p["pitch"] / 1000


def factor(n, cycles, taper):
    """Closed form of the weighted, broadside-normalized array sum."""
    if n == 1:
        return np.ones_like(cycles)

    def uniform(x):
        order = np.rint(x)
        dx = x - order
        sign = np.where((order * (n - 1)) % 2, -1.0, 1.0)
        return sign * np.sinc(n * dx) / np.sinc(dx)

    alpha = taper / 200
    if not alpha or n == 2:
        return uniform(cycles)
    shift = 1 / (n - 1)
    return (
        (1 - alpha) * uniform(cycles)
        + alpha / 2 * (uniform(cycles - shift) + uniform(cycles + shift))
    ) / (1 - alpha - alpha / n)


def pattern(p, u, v, forward):
    wave, pitch = spacing(p)
    m = factor(p["M"], u * (pitch / wave), p["taper_m"])
    n = factor(p["N"], v * (pitch / wave), p["taper_n"])
    return (m * n * np.maximum(forward, 0.0)) ** 2


def convert(value, scale, bandwidth_mhz, density=True):
    """SI input. Spectral flux is defined for densities only."""
    if scale == "Jy" and density:
        return value * 1e20 / bandwidth_mhz, "Jy"
    if scale in ("dBW", "dBm"):
        with np.errstate(divide="ignore"):
            value = 10 * np.log10(value) + (30 if scale == "dBm" else 0)
    else:
        scale = "W"
    return value, scale + ("/m²" if density else "")


# %% [3] Quadrature and ideal surface currents
@dataclass
class Surface:
    watts: float
    power: np.ndarray
    pfd: np.ndarray
    flux: np.ndarray
    rms: np.ndarray

    @property
    def peak(self):
        return np.sqrt(2.0) * self.rms


@lru_cache(maxsize=4)
def disk(q):
    i, j = np.indices((NR * q, NA * q))
    r = (i.ravel() + 0.5) / (NR * q)
    az = 2 * np.pi * (j.ravel() + 0.5) / (NA * q)
    return (
        r * np.cos(az),
        r * np.sin(az),
        2 * np.pi * r / (NR * NA * q * q),
        (i // q * NA + j // q).ravel(),
    )


def reduce_cells(index, values):
    return np.bincount(index, weights=values, minlength=NR * NA).reshape(NR, NA)


def sheet(p, material, d, n, h, mu):
    """Tangential H relative to the PEC factor two and reflected power fraction."""
    if material == "PEC":
        return h, np.ones_like(mu)
    # exp(+ikr) convention. Tangential H is in the incidence plane for TE.
    rs = np.sqrt(np.pi * p["GHz"] * 1e9 * 4e-7 * np.pi / p.get("conductivity", 3.5e7))
    z = (1 - 1j) * rs
    c = np.maximum(mu, 1e-12)
    s = unit(np.cross(d, n))
    tm = dot(h, s)[:, None] * s
    te = h - tm
    effective = te / (1 + z * c[:, None] / ETA) + tm / (1 + z / (ETA * c[:, None]))
    k = np.cross(n, effective)
    loss = 4 * rs * np.sum(abs(k) ** 2, axis=1) / (ETA * c)
    return effective, np.clip(1 - loss, 0, 1)


def surface(index, power, area, mu, h, normal):
    # A ray tube carrying P crosses an effective area A cos(i).
    watts = reduce_cells(index, power)
    incident = power / np.maximum(mu, 1e-12)
    # PEC K = 2 n × H_inc. Sum mean squares of independent ray tubes.
    jt2 = np.sum(abs(np.cross(normal, h)) ** 2, axis=1)
    k2 = reduce_cells(index, 4 * incident * jt2 / ETA) / area
    return Surface(
        float(watts.sum()),
        watts,
        reduce_cells(index, incident) / area,
        watts / area,
        np.sqrt(k2),
    )


def evaluate(p, feed, axes, sub, q=4, *, metrics_only=False):
    """Integrate first-surface solid angle and follow each ray tube to the dish."""
    focal, radius = p["F"], p["D"] / 2
    cx, cy, _ = main_point(p)
    u, v, da, cell = disk(q)
    sub_result = None
    if sub is not None:
        _, center, basis, a, b, x0, y0, radius2, greg, cone = sub
        x, y = x0 + radius2 * u, y0 + radius2 * v
        k = (1 if greg else -1) / b**2
        z = a * np.sqrt(np.maximum(1 - k * (x * x + y * y), 0))
        if cone:
            rho = np.hypot(u, v)
            x, y, z = gbt_xyz(rho, np.arctan2(v, u), a, b).T
        points = center + np.column_stack((x, y, z)) @ basis
        local = unit(np.column_stack((k * x, k * y, z / a**2)))
        area = da * radius2**2 / local[:, 2]
        if cone:
            line = np.column_stack((x, y, z + np.sqrt(a * a - b * b)))
            # dA = r² dΩ / cos(i) from the design focus, even for a moved source.
            solid = da * HALF * np.sin(rho * HALF) / rho
            area = dot(line, line) * solid / dot(unit(line), local)
        if p.get("shape"):
            from .shaping import surface as spline

            sag, n, jac = spline(x, y, sub[3:], p["shape"])
            area = area * local[:, 2] * jac
            points = points + (sag - z)[:, None] * basis[2]
            local = n
        normal = local @ basis
    else:
        x, y = cx + radius * u, cy + radius * v
        points = np.column_stack((x, y, (x * x + y * y) / (4 * focal)))
        normal = main_normal(points, focal)
        area = da * radius**2 / normal[:, 2]

    d = points - feed
    r = np.linalg.norm(d, axis=1)
    d = unit(d)
    ex, ey, bore = axes
    h = unit(np.cross(d, ex))
    gain = pattern(p, d @ ex, d @ ey, d @ bore)
    density = 10 ** (p["eirp"] / 10) * gain / (4 * np.pi * np.maximum(r, 1e-9) ** 2)
    mu = np.maximum(dot(d, normal) * (1 if sub is not None else -1), 0.0)
    power = density * mu * area
    emitters = {}

    def currents(name, xyz, tube, h_unit, n, cosine, area, path_length, direction):
        # Integrate equivalent PEC sheet currents. Use local ray-tube area on the main.
        if metrics_only or not np.any(tube > 0):
            return
        active = tube > 0
        scale = np.sqrt(tube[active] * area[active] / np.maximum(cosine[active], 1e-12))
        current = np.cross(n[active], h_unit[active]) * scale[:, None]
        axis = unit(np.average(direction[active], axis=0, weights=tube[active]))
        emitters[name] = (xyz[active], current, path_length[active], axis)

    incoming = None
    if sub is not None:
        block, valid = dish_hit(np.broadcast_to(feed, d.shape), d, focal)
        shadow = valid & (np.hypot(block[:, 0] - cx, block[:, 1] - cy) <= radius)
        power[shadow & (np.linalg.norm(block - feed, axis=1) < r - 0.0001)] = 0.0
    material = p.get("metal_sub" if sub is not None else "metal_main", "PEC")
    hsheet, reflected = sheet(p, material, d, normal, h, mu)
    first = surface(cell, power, reduce_cells(cell, area), mu, hsheet, normal)
    if sub is None:
        main = first
        main_area_tube, length, hmain, mumain = area, r, hsheet, mu
    else:
        sub_result = first
        currents(
            "Secondary", points, power, hsheet, normal, mu, area, r, reflect(d, normal)
        )
        power = power * reflected
        h = reflect(h, normal)
        d = reflect(d, normal)
        launch = points
        points, valid = dish_hit(points, d, focal)
        dx, dy = points[:, 0] - cx, points[:, 1] - cy
        radial = np.hypot(dx, dy) / radius
        limit = np.where(
            valid & (radial <= 1), np.linalg.norm(points - launch, axis=1), np.inf
        )
        incoming = (launch, d, power, limit)
        normal = main_normal(points, focal)
        mu = -dot(d, normal)
        keep = valid & (radial <= 1) & (mu > 0) & (power > 0)
        ia = (
            np.floor(np.arctan2(dy[keep], dx[keep]) * NA / (2 * np.pi)).astype(int) % NA
        )
        ir = np.minimum((radial[keep] * NR).astype(int), NR - 1)
        points = points[keep]
        d, normal, power = d[keep], normal[keep], power[keep]
        x, y = cx + radius * u, cy + radius * v
        main_area = reduce_cells(
            cell, da * radius**2 * np.sqrt(1 + (x * x + y * y) / (4 * focal * focal))
        )
        bins = ir * NA + ia
        hmain, mumain = h[keep], mu[keep]
        hmain, reflected = sheet(
            p, p.get("metal_main", "PEC"), d, normal, hmain, mumain
        )
        main = surface(bins, power, main_area, mumain, hmain, normal)
        length = r[keep] + limit[keep]
        total = main_area.ravel()[bins]
        main_area_tube = total * power / np.maximum(main.power.ravel()[bins], 1e-300)

    out = reflect(d, normal)
    currents("Main", points, power, hmain, normal, mumain, main_area_tube, length, out)
    angle = np.degrees(np.arctan2(np.hypot(out[:, 0], out[:, 1]), out[:, 2]))
    rms_angle = np.sqrt(np.average(angle**2, weights=power)) if main.watts else None
    wave, pitch = spacing(p)
    diagonal = pitch * np.hypot(p["M"] - 1, p["N"] - 1)
    return (
        sub_result,
        main,
        rms_angle,
        float(r.min()),
        2 * diagonal**2 / wave,
        incoming,
        (points, out, power * reflected),
        emitters,
    )


# %% [4] Green Bank Telescope • NRAO GBT Memo 155, sections 1 to 3
ALPHA, HALF = np.radians([17.899, 14.99])
GBT_AXIS = np.array([np.sin(ALPHA), 0.0, np.cos(ALPHA)])
GBT = dict(
    main_az=0.0,
    D=100.0,
    F=60.0,
    hc=4.0,
    D_sub=8.0,
    interfocal=11.0,
    eccentricity=0.528,
    sub_tilt_deg=5.570,
    sub_az_deg=180.0,
    slice_r=4.640575505,
    slice_az_deg=0.0,
    feed_half_angle=14.99,
    sub_type="Gregorian",
)
EXPERIMENT = dict(
    main_az=0.0,
    D=100.0,
    F=60.0,
    hc=4.0,
    D_sub=10.0,
    interfocal=20.0,
    eccentricity=1.45,
    sub_tilt_deg=18.0,
    sub_az_deg=0.0,
    slice_r=2.5,
    slice_az_deg=0.0,
    feed_half_angle=22.0,
    sub_type="Cassegrain",
)


def gbt_xyz(radius, azimuth, a, b):
    """Local ellipsoid points for normalized cone radius and clock angle."""
    e = np.sqrt(1 - (b / a) ** 2)
    angle = HALF * radius
    lateral = np.stack(
        (
            np.cos(ALPHA) * np.cos(azimuth),
            np.sin(azimuth),
            -np.sin(ALPHA) * np.cos(azimuth),
        ),
        axis=-1,
    )
    ray = np.cos(angle)[..., None] * GBT_AXIS + np.sin(angle)[..., None] * lateral
    distance = a * (1 - e * e) / (1 - e * ray[..., 2])
    return distance[..., None] * ray - [0.0, 0.0, a * e]


def in_rim(hit, sub):
    _, _, _, a, b, x, y, radius, _, cone = sub
    if cone:
        v = hit + [0.0, 0.0, np.sqrt(a * a - b * b)]
        return dot(v, GBT_AXIS) >= np.linalg.norm(v, axis=1) * np.cos(HALF) - 1e-9
    return np.hypot(hit[:, 0] - x, hit[:, 1] - y) <= radius + 1e-4
