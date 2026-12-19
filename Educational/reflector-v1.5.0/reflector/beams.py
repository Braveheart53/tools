#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
beams.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Estimate angular field cuts from ideal equivalent current sources.
"""

# %% [1] Equivalent sources and field scales
import numpy as np
from .illumination import dot, unit, spacing, pattern


def limits(size, wavelength):
    return 0.62 * np.sqrt(size**3 / wavelength), 2 * size**2 / wavelength


def array_sources(p, axes):
    wave, pitch = spacing(p)

    def elements(n, taper):
        i = np.arange(n) - (n - 1) / 2
        w = (
            1 - taper / 100 * np.sin(np.pi * i / max(1, n - 1)) ** 2
            if n > 2
            else np.ones(n)
        )
        return i * pitch, w

    m, wm = elements(p["M"], p["taper_m"])
    n, wn = elements(p["N"], p["taper_n"])
    xyz = (m[:, None, None] * axes[0] + n[None, :, None] * axes[1]).reshape(-1, 3)
    j = (wm[:, None] * wn).reshape(-1, 1) * axes[0]
    return xyz, j, np.zeros(len(j))


# %% [2] Complex frequency-domain dipole sum, normalized cuts
def field_cut(sources, angles, distance, wave):
    """Exp(+i k r) convention. Keep induction and electrostatic terms at finite R."""
    xyz, current, length = sources
    k = 2 * np.pi / wave
    amp = []
    for start in range(0, len(angles), 12):
        direction = angles[start : start + 12, None, :]
        if distance is None:
            phase = length - dot(direction, xyz)
            # Project the coherent sum once per observation direction.
            weight = np.exp(1j * k * phase)
            total = np.einsum("ij,jk->ik", weight, current)
            n = direction[:, 0, :]
            field = total - dot(n, total)[:, None] * n
            amp.extend(np.linalg.norm(field, axis=1))
            continue
        else:
            delta = distance * direction - xyz
            r = np.maximum(np.linalg.norm(delta, axis=2), 1e-12)
            n = delta / r[..., None]
            proj = n * dot(n, current)[..., None]
            inv = 1 / (k * r)
            vec = (
                current
                - proj
                + (inv * inv - 1j * inv)[..., None] * (3 * proj - current)
            )
            weight = np.exp(1j * k * (r + length)) / r
        field = np.einsum("ijk,ij->ik", vec, weight)
        amp.extend(np.linalg.norm(field, axis=1))
    return np.asarray(amp)


def transverse(name, axes, axis):
    x = (
        axes[0]
        if name == "Array"
        else unit(
            np.cross([0.0, 1.0, 0.0] if abs(axis[1]) < 0.95 else [1.0, 0.0, 0.0], axis)
        )
    )
    y = axes[1] if name == "Array" else np.cross(axis, x)
    return x, y


def half_span(p, size, wave):
    return (
        p["cut_span"]
        if not p["autoscale"]
        else min(85.0, np.degrees(4 * wave / max(size, wave)))
    )


def patches(p, origin, emitter):
    xyz, j, length, _ = emitter
    # Uniform stratified thinning for interactive work. Raise the cap for the fine grid.
    cap = 12288 if p["fine"] else 4096
    if len(xyz) > cap:
        rng = np.random.default_rng(31)
        ix = ((np.arange(cap) + rng.random(cap)) * len(xyz) / cap).astype(int)
        xyz, j, length = xyz[ix], j[ix] * (len(xyz) / cap), length[ix]
    return xyz - origin, j, length


def levels(p, name, field, far=True):
    """Far-zone system gain referenced to total feed power (ideal feed efficiency)."""
    if not far or not p.get("dbi", False):
        return 20 * np.log10(np.maximum(field / field.max(), 1e-4))
    from .optimizer import emitted

    reference = emitted(p)
    if name == "Array":
        gain = 10 ** (p["eirp"] / 10) * field**2 / reference
    else:
        gain = 4 * np.pi * field**2 / (spacing(p)[0] ** 2 * reference)
    return 10 * np.log10(np.maximum(gain, 1e-16))


def cuts(p, axes, name, frame, enabled, emitters):
    origin, axis, size = frame
    wave, pitch = spacing(p)
    near, far = limits(size, wave)
    span = half_span(p, size, wave)
    degrees = np.linspace(-span, span, 161)
    ang = np.radians(degrees)[:, None]
    x, y = transverse(name, axes, axis)
    rot = np.radians(p["cut_angle"])
    across = np.cos(rot) * x + np.sin(rot) * y
    directions = np.cos(ang) * axis + np.sin(ang) * across
    if name == "Array":
        if p["M"] * p["N"] > 16384 and any(enabled[:2]):
            raise ValueError(
                "Finite array model supports up to 16,384 elements. Reduce M or N, or select far field only."
            )
        source = array_sources(p, axes) if any(enabled[:2]) else None
    else:
        source = patches(p, origin, emitters[name])
    results = []
    for active, r, label, color in zip(
        enabled,
        (near * 0.75, np.sqrt(near * far), None),
        ("Reactive", "Fresnel", "Fraunhofer"),
        ("#ff9860", "#58d5e4", "#d5ed79"),
    ):
        if not active:
            continue
        if r is None and name == "Array":
            a = np.sqrt(pattern(p, directions @ x, directions @ y, directions @ axis))
        else:
            if r is not None and (near >= far or near <= 0 or size < wave):
                continue
            a = field_cut(source, directions, r, wave)
        label += "" if r is None else f" · {r:.4g} m"
        if a.max() > 0:
            db = levels(p, name, a, r is None)
            label += " · dBi" if r is None and p.get("dbi") else " · rel dB"
            results.append((degrees, db, label, color))
    return results
