#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
planes.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Measure flux and power at user-selected observation planes.
"""

# %% [1] Finite plane frames and straight-path shadow tests
from dataclasses import dataclass
import numpy as np
from .illumination import main_point, unit, dish_hit, pattern, in_rim

SIZE = 64


@dataclass
class Plane:
    name: str
    center: np.ndarray
    z: np.ndarray
    width: float

    def __post_init__(self):
        up = [0, 1, 0] if abs(self.z[1]) < 0.9 else [1, 0, 0]
        self.x = unit(np.cross(up, self.z))
        self.y = np.cross(self.z, self.x)
        self.power = np.zeros((SIZE, SIZE))
        self.pfd = np.zeros_like(self.power)

    @property
    def flux(self):
        return self.power / (self.width / SIZE) ** 2

    def grid(self, vertices=False):
        t = np.linspace(-0.5, 0.5, SIZE + 1) * self.width
        if not vertices:
            t = (t[:-1] + t[1:]) / 2
        return self.center + t[:, None, None] * self.x + t[None, :, None] * self.y

    def accumulate(self, origin, direction, watts, limit):
        den = direction @ self.z
        with np.errstate(divide="ignore", invalid="ignore"):
            t = ((self.center - origin) @ self.z) / den
        keep = (t > 0.001) & (t < limit) & (np.abs(den) > 1e-9) & (watts > 0)
        delta = origin[keep] - self.center + t[keep, None] * direction[keep]
        xy = (delta @ np.stack([self.x, self.y]).T / self.width + 0.5) * SIZE
        inside = np.all((xy >= 0) & (xy < SIZE), axis=1)
        ij = tuple(xy[inside].astype(int).T)
        np.add.at(self.power, ij, watts[keep][inside])
        np.add.at(
            self.pfd,
            ij,
            (watts[keep] / np.abs(den[keep]))[inside] / (self.width / SIZE) ** 2,
        )


def blocked_by_sub(feed, d, distance, sub):
    _, center, basis, a, b, x, y, radius, greg, cone = sub
    p = (feed - center) @ basis.T
    v = d @ basis.T
    k = (1 if greg else -1) / b**2
    w = np.array([k, k, 1 / a**2])
    A, B, C = (v * v) @ w, 2 * (v @ (p * w)), (p * p) @ w - 1
    disc = B * B - 4 * A * C
    stop = np.zeros(len(d), bool)
    for sign in (-1, 1):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(
                np.abs(A) < 1e-14,
                -C / B,
                (-B + sign * np.sqrt(np.maximum(disc, 0))) / (2 * A),
            )
        hit = p + np.where(np.isfinite(t), t, 0)[:, None] * v
        stop |= (
            (disc >= 0)
            & (t > 0.001)
            & (t < distance - 0.0001)
            & (hit[:, 2] > 0)
            & in_rim(hit, sub)
        )
    return stop


# %% [2] Direct illumination and two specular paths
def direct(plane, p, feed, axes, sub):
    vec = plane.grid().reshape(-1, 3) - feed
    d = unit(vec)
    r = np.linalg.norm(vec, axis=1)
    ex, ey, bore = axes
    gain = pattern(p, d @ ex, d @ ey, d @ bore)
    hit, valid = dish_hit(np.broadcast_to(feed, d.shape), d, p["F"])
    R = p["D"] / 2
    cx, cy, _ = main_point(p)
    stop = (
        valid
        & (np.hypot(hit[:, 0] - cx, hit[:, 1] - cy) <= R)
        & (np.linalg.norm(hit - feed, axis=1) < r - 0.0001)
    )
    if sub is not None:
        if p.get("shape"):
            from .shaping import intersect

            t = intersect((feed - sub[1]) @ sub[2].T, d @ sub[2].T, sub[3:], p["shape"])
            stop |= t < r - 0.0001
        else:
            stop |= blocked_by_sub(feed, d, r, sub)
    s = 10 ** (p["eirp"] / 10) * gain / (4 * np.pi * np.maximum(r, 0.001) ** 2)
    s[stop | (r < 0.001)] = 0.0
    plane.pfd[:] = s.reshape(SIZE, SIZE)
    plane.power[:] = (s * np.abs(d @ plane.z)).reshape(SIZE, SIZE) * (
        plane.width / SIZE
    ) ** 2


def centers(p, feed, target):
    dish = main_point(p)
    defaults = {
        "first": feed + (target - feed) * p["along1"] / 100,
        "second": target + (dish - target) * p["along2"] / 100,
        "horizontal": np.array([dish[0], dish[1], p["height"]]),
    }
    return {
        key: np.asarray(p.get(key + "_center", value), float)
        for key, value in defaults.items()
    }


def sample(p, feed, target, axes, sub, incoming, outgoing):
    planes = []
    dish = main_point(p)
    positions = centers(p, feed, target)
    if p["first"]:
        v = target - feed
        pl = Plane("Feed", positions["first"], unit(v), p["width1"])
        direct(pl, p, feed, axes, sub)
        planes.append(pl)
    if p["second"] and sub is not None and np.linalg.norm(dish - target) > 0.001:
        v = dish - target
        pl = Plane("Return", positions["second"], unit(v), p["width2"])
        pl.accumulate(*incoming)
        planes.append(pl)
    if p["horizontal"]:
        pl = Plane(
            "XY", positions["horizontal"], np.array([0.0, 0.0, 1.0]), p["width3"]
        )
        direct(pl, p, feed, axes, sub)
        if sub is not None:
            pl.accumulate(*incoming)
        pl.accumulate(*outgoing, np.inf)
        planes.append(pl)
    return planes
