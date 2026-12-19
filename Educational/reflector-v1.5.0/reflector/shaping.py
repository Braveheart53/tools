#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
shaping.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-19
Language: Python 3.12

PURPOSE
-------
Edge-clamped tensor splines, surface derivatives, fabrication checks and intersections.
"""

# %% [1] Surface in the same local frame as the parent conic
import numpy as np
from . import illumination as rf


def cubic(t, n):
    """Open cubic basis. The five-node option inserts one knot at 1/2."""
    a = np.clip((1 + t) * 0.5, 0, 1)
    b = 1 - a
    val = np.stack([b**3, 3 * a * b * b, 3 * a * a * b, a**3], -1)
    der = 1.5 * np.stack([-b * b, b * b - 2 * a * b, 2 * a * b - a * a, a * a], -1)
    if n == 5:
        # Piecewise Bezier extraction for [0,0,0,0,.5,1,1,1,1].
        left = np.array(
            [
                [1, 0, 0, 0, 0],
                [0, 1, 0, 0, 0],
                [0, 0.5, 0.5, 0, 0],
                [0, 0.25, 0.5, 0.25, 0],
            ]
        )
        val, der = cubic(2 * np.minimum(a, b) * 2 - 1, 4)
        val = val @ left
        der = der @ left * 2
        val = np.where((a > 0.5)[..., None], val[..., ::-1], val)
        der = np.where((a > 0.5)[..., None], -der[..., ::-1], der)
    return val, der


def parent(x, y, frame):
    a, b, x0, y0, R, greg, cone = frame
    k = (1 if greg else -1) / b**2
    z = a * np.sqrt(np.maximum(1 - k * (x * x + y * y), 1e-14))
    return z, -k * a * a * x / z, -k * a * a * y / z


def coordinates(x, y, frame):
    """Return u,v and derivatives on the nominal projected disk, including GBT cone."""
    a, b, x0, y0, R, greg, cone = frame
    if not cone:
        return (x - x0) / R, (y - y0) / R, 1 / R, 0.0, 0.0, 1 / R
    z, gx, gy = parent(x, y, frame)
    z = z + np.sqrt(a * a - b * b)
    ca, sa = np.cos(rf.ALPHA), np.sin(rf.ALPHA)
    l2 = x * x + y * y + z * z
    inv = 1 / (np.sqrt(l2) * np.sin(rf.HALF))
    u, v = (ca * x - sa * z) * inv, y * inv
    hx, hy = (x + z * gx) / l2, (y + z * gy) / l2
    return (
        u,
        v,
        (ca - sa * gx) * inv - u * hx,
        -sa * gy * inv - u * hy,
        -v * hx,
        inv - v * hy,
    )


def delta(x, y, frame, coeff):
    """Local axial displacement (metres) and analytic x/y derivatives."""
    if not coeff:
        zero = np.zeros_like(x, dtype=float)
        return zero, zero, zero
    c = np.asarray(coeff, float)
    n = int(np.sqrt(c.size))
    c = c.reshape(n, n)
    u, v, ux, uy, vx, vy = coordinates(x, y, frame)
    envelope = np.maximum(0, 1 - u * u - v * v)
    bx, dx = cubic(u, n)
    by, dy = cubic(v, n)
    tmp = bx @ c
    g = np.sum(tmp * by, axis=-1)
    du = envelope * (envelope * np.sum((dx @ c) * by, axis=-1) - 4 * u * g)
    dv = envelope * (envelope * np.sum(tmp * dy, axis=-1) - 4 * v * g)
    return envelope**2 * g, du * ux + dv * vx, du * uy + dv * vy


def surface(x, y, frame, coeff):
    z, gx, gy = parent(x, y, frame)
    h, hx, hy = delta(x, y, frame, coeff)
    normal = np.stack((-(gx + hx), -(gy + hy), np.ones_like(z)), axis=-1)
    jac = np.linalg.norm(normal, axis=-1)
    return z + h, normal / jac[..., None], jac


def sample(frame, rho, phi):
    a, b, x, y, r, greg, cone = frame
    if cone:
        return np.moveaxis(rf.gbt_xyz(rho, phi, a, b), -1, 0)[:2]
    return x + r * rho * np.cos(phi), y + r * rho * np.sin(phi)


def inside(x, y, frame):
    u, v, *_ = coordinates(x, y, frame)
    ok = u * u + v * v <= 1 + 1e-9
    if frame[-2]:
        ok &= x * x + y * y < frame[1] ** 2
    return ok


def refine(coeff):
    """Exact knot insertion with no change to the initial 4 by 4 surface."""
    a = np.array(
        [
            [1, 0, 0, 0],
            [0.5, 0.5, 0, 0],
            [0, 0.5, 0.5, 0],
            [0, 0, 0.5, 0.5],
            [0, 0, 0, 1],
        ]
    )
    return tuple(map(float, (a @ np.asarray(coeff).reshape(4, 4) @ a.T).ravel()))


# %% [2] Bracket the frontmost hit, then bisect unsafe Newton steps
def intersect(origin, dirs, frame, coeff):
    if len(dirs) > 2048:
        return np.concatenate(
            [
                intersect(origin, d, frame, coeff)
                for d in np.array_split(dirs, (len(dirs) + 2047) // 2048)
            ]
        )
    a, b, x0, y0, r, greg, cone = frame
    if cone:
        x0 = y0 = 0.0
        r = b
    radius = np.hypot(x0, y0) + r
    top = a if greg else a * np.sqrt(1 + (radius / b) ** 2)
    extent = max(map(abs, coeff), default=0.0)
    low = np.array([x0 - r, y0 - r, 0.0]) - 1e-8
    high = np.array([x0 + r, y0 + r, top + extent]) + 1e-8
    parallel = np.abs(dirs) < 1e-14
    v = np.where(parallel, 1, dirs)
    t0, t1 = (low - origin) / v, (high - origin) / v
    lo = np.maximum(
        0.001, np.max(np.where(parallel, -np.inf, np.minimum(t0, t1)), axis=1)
    )
    hi = np.min(np.where(parallel, np.inf, np.maximum(t0, t1)), axis=1)
    ok = (
        (hi >= lo)
        & np.isfinite(hi)
        & ~np.any(parallel & ((origin < low) | (origin > high)), axis=1)
    )
    best = np.full(len(dirs), np.inf)
    row = np.flatnonzero(ok)
    if not len(row):
        return best
    t = lo[row, None] + (hi - lo)[row, None] * np.linspace(0, 1, 33)

    def residual(ids, t):
        x, y, z = np.moveaxis(origin + dirs[ids] * t[..., None], -1, 0)
        h, n, j = surface(x, y, frame, coeff)
        return z - h, rf.dot(n, dirs[ids]) * j

    f, g = residual(row[:, None], t)
    # Split cells at turning points to retain two roots even near a tangent.
    i, j = np.where(g[:, :-1] * g[:, 1:] < 0)
    ids = row[i]
    aa, bb = t[i, j], t[i, j + 1]
    ga = g[i, j]
    if len(i):
        for _ in range(22):
            mid = (aa + bb) / 2
            same = residual(ids, mid)[1] * ga > 0
            aa = np.where(same, mid, aa)
            bb = np.where(same, bb, mid)
    idx, k = np.where(f[:, :-1] * f[:, 1:] <= 0)
    ids = np.r_[row[idx], ids, ids]
    middle = (aa + bb) * 0.5
    left = np.r_[t[idx, k], t[i, j], middle]
    right = np.r_[t[idx, k + 1], middle, t[i, j + 1]]
    if not len(ids):
        return best
    fl = residual(ids, left)[0]
    fr = residual(ids, right)[0]
    keep = (fl * fr <= 0) | (np.minimum(abs(fl), abs(fr)) < 1e-10)
    ids, left, right, fl, fr = [x[keep] for x in (ids, left, right, fl, fr)]
    if not len(ids):
        return best
    root = np.where(abs(fl) < abs(fr), left, right)
    for _ in range(34):
        value, grad = residual(ids, root)
        done = abs(value) < 2e-11
        if np.all(done):
            break
        same = fl * value > 0
        left = np.where(same, root, left)
        right = np.where(same, right, root)
        step = root - value / np.where(abs(grad) > 1e-14, grad, 1.0)
        root = np.where(
            done,
            root,
            np.where((step > left) & (step < right), step, (left + right) / 2),
        )
    hit = origin + root[:, None] * dirs[ids]
    ok = (
        inside(hit[:, 0], hit[:, 1], frame)
        & (hit[:, 2] > 0)
        & (abs(residual(ids, root)[0]) < 1e-8)
    )
    np.minimum.at(best, ids[ok], root[ok])
    return best
