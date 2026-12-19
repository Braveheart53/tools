#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
controls.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Define the numeric ranges, equation help and recentering behavior.
"""

# %% [1] Numeric controls: label, initial window, precision step, limits and help
from Qt import QtCore, QtWidgets as W
from .illumination import spacing

SPEC = {
    "D": (
        "Main diameter D (m)",
        50,
        110,
        0.5,
        0.1,
        1e4,
        "R = D/2. Diameter of the circular aperture projected onto XY.",
    ),
    "F": (
        "Parent focal length F (m)",
        30,
        80,
        0.5,
        0.1,
        1e4,
        "z = (x²+y²)/(4F). Moves the primary focus to (0,0,F).",
    ),
    "hc": (
        "Inner clearance (m)",
        0,
        80,
        0.5,
        0,
        1e4,
        "r₀ = h + D/2. The near and far radii are h and h+D along the selected aperture azimuth.",
    ),
    "D_sub": (
        "Secondary diameter (m)",
        2,
        30,
        0.25,
        0.01,
        1e4,
        "Rₛ = Dₛ/2. Experimental projected slice radius. GBT uses the nominal 8 m and a cone cut. A Gregorian cut is scaled to fit within 0.98b.",
    ),
    "interfocal": (
        "Focus spacing 2c (m)",
        5,
        45,
        0.5,
        0.1,
        1e4,
        "F₂ = F₁ + 2c û. This sets the design foci independently of the actual source.",
    ),
    "eccentricity": (
        "Conic eccentricity e",
        0.2,
        2.5,
        0.01,
        0.02,
        100,
        "a = c/e, b² = |a² − c²|. Use e ≤ 0.96 for a Gregorian or e ≥ 1.05 for a Cassegrain.",
    ),
    "sub_tilt_deg": (
        "Design axis tilt θ (°)",
        0,
        65,
        0.5,
        -3600,
        3600,
        "û = (sin θ cos φ, sin θ sin φ, −cos θ). Tilt of F₁ → F₂ from global −Z.",
    ),
    "sub_az_deg": (
        "Design axis azimuth φ (°)",
        -180,
        180,
        1,
        -3600,
        3600,
        "φ = atan2(ûy, ûx). Rotates the conic about global Z from +X toward +Y.",
    ),
    "slice_r": (
        "Slice offset (m)",
        0,
        15,
        0.1,
        0,
        1e4,
        "(xₛ,yₛ) = r(cos ψ,sin ψ). Moves the circular cut across the parent conic.",
    ),
    "slice_az_deg": (
        "Slice azimuth ψ (°)",
        -180,
        180,
        1,
        -3600,
        3600,
        "ψ = atan2(yₛ,xₛ). Direction of the offset in the local transverse plane.",
    ),
    "distance": (
        "Distance from slice center (m)",
        0,
        150,
        0.1,
        0.01,
        1e4,
        "P = S + r û. S is the center point on the secondary. In prime mode S is the main dish center.",
    ),
    "polar": (
        "Position polar θ from −Z (°)",
        0,
        180,
        0.1,
        -3600,
        3600,
        "Pz = Sz − r cos θ. 0° is straight down, 90° horizontal and 180° straight up.",
    ),
    "az": (
        "Position azimuth φ (°)",
        -180,
        180,
        0.1,
        -3600,
        3600,
        "(Px,Py) = (Sx,Sy) + r sin θ (cos φ,sin φ). Global angle from +X toward +Y.",
    ),
    "feed_aim_theta": (
        "Manual aim tilt (°)",
        -35,
        35,
        0.5,
        -3600,
        3600,
        "b = z′ cos θ + sin θ (x′ cos φ + y′ sin φ). Tilt from the conic +z′ axis or global −Z in prime mode.",
    ),
    "feed_aim_phi": (
        "Manual aim azimuth (°)",
        -180,
        180,
        1,
        -3600,
        3600,
        "φ = atan2(b·y′,b·x′). Azimuth of the pointing vector in the local transverse plane.",
    ),
    "feed_half_angle": (
        "Visible fan half-angle (°)",
        5,
        65,
        0.5,
        0.01,
        180,
        "β spans [−θ,+θ]. These diagnostic rays are independent of array illumination and integration.",
    ),
    "num_planes": (
        "Fan planes",
        1,
        16,
        1,
        1,
        64,
        "N = planes × rays per plane. Central rays are counted in every plane.",
    ),
    "plane_span_deg": (
        "Fan span (°)",
        0,
        180,
        1,
        0,
        360,
        "Δα = span/(planes−1). One plane uses just the start angle.",
    ),
    "plane_start_deg": (
        "First plane angle (°)",
        -180,
        180,
        1,
        -3600,
        3600,
        "αᵢ = α₀ + i Δα. Rotates the fan around the boresight.",
    ),
    "rays_per_plane": (
        "Rays per plane",
        5,
        41,
        2,
        2,
        257,
        "Δβ = 2θ/(N−1). Odd counts include the boresight.",
    ),
    "GHz": (
        "Center frequency (GHz)",
        1,
        40,
        0.1,
        0.001,
        1e4,
        "λ = c/f, c = 299792458 m/s. Spacing follows frequency when half-wave is on.",
    ),
    "M": (
        "Elements along M",
        1,
        33,
        1,
        1,
        1024,
        "Lₘ = (M−1)u. More elements narrow the M-plane beam at fixed spacing.",
    ),
    "N": (
        "Elements along N",
        1,
        33,
        1,
        1,
        1024,
        "Lₙ = (N−1)u. Total radiator count = M × N.",
    ),
    "pitch": (
        "Element spacing u (mm)",
        0,
        30,
        0.01,
        0.0001,
        1e5,
        "u = λ/2 by default. Both axes use the same spacing. Editing sets a fixed pitch. Large u may cause grating lobes.",
    ),
    "taper_m": (
        "M edge taper (%)",
        0,
        100,
        1,
        0,
        100,
        "wᵢ = 1 − T sin²(πi/(M−1)), i centered on zero, T = percent/100. Larger T reduces edge excitation and broadens the beam.",
    ),
    "taper_n": (
        "N edge taper (%)",
        0,
        100,
        1,
        0,
        100,
        "wⱼ = 1 − T sin²(πj/(N−1)), j centered on zero. The two axes multiply. One or two elements use uniform weights.",
    ),
    "roll": (
        "Array roll (°)",
        -180,
        180,
        1,
        -3600,
        3600,
        "eₘ = e₁ cos ρ + e₂ sin ρ. Rotates the rectangular pattern and linear electric polarization about boresight.",
    ),
    "eirp": (
        "Total array EIRP (dBW)",
        -30,
        60,
        0.1,
        -180,
        180,
        "EIRP = 10^(dBW/10) W at boresight for the entire array over the selected band. Do not multiply by M × N.",
    ),
    "band": (
        "Bandwidth (MHz)",
        0,
        200,
        0.1,
        0.000001,
        1e7,
        "Sν [Jy] = 10²⁶ S [W/m²] / B [Hz]. Band-average at fixed total EIRP. The center-frequency pattern is held constant.",
    ),
}
INTEGERS = {"M", "N", "num_planes", "rays_per_plane"}
NOTES = {
    "Optics": "Gregorian: z′²/a² + ρ²/b² = 1. Cassegrain: z′²/a² − ρ²/b² = 1. Only z′ > 0 is used. Prime focus bypasses the secondary.",
    "Position": "Design follows F₂ (F₁ in prime mode). Free uses P = S + r û. Rim presets use the inner or outer point along the aperture azimuth. Adjust any position field for a free offset.",
    "Aim": "Auto points along b = (S−P)/|S−P|. Switch off to use the two local aim angles. Both the visible fan and array point along b.",
    "Dense": "N′ = 128(N−1)+1 per plane. Only display rays change. Use the integration option for surface accuracy.",
    "Spacing": "u = c/(2f). Switch off for a fixed pitch common to both axes. A pitch edit also disables tracking.",
    "Plot": "PFD S is perpendicular to propagation. Normal flux is S cos i. For a perfect conductor K = 2 n × Hᵢ, Hᵣₘₛ = √(S/376.73). Sinusoidal peak = √2 × RMS. Colors use eight selectable dB bands relative to each surface maximum. Dark cells are below the scale.",
    "Units": "dBW = 10 log₁₀(P/W), dBm = dBW + 30. Densities use the same references per square metre. Jy = 10²⁶ S/B. Integrated power remains W in Jy mode. Current is always A/m.",
    "Resolution": "24 × 96 map cells. Each first-surface cell uses 4² or 8² midpoint samples. Compare both for convergence, especially for narrow beams or caustics.",
    "Readings": "P = Σ S cos i ΔA. Main capture = Pmain / Psecondary. Exit error = √(Σ Pᵢ θᵢ² / Σ Pᵢ) relative to +Z. L = ∫√(1+(x/2F)²) dx. Area = ∫√(1+ρ²/(4F²)) dx dy. Spillover = missed display rays / all display rays. Green paths reach the aperture; red paths miss. The yellow marker is the target, green the source, red F₁.",
    "Beam": "A = Σ wⱼ exp(i 2π j u s/λ) / Σ wⱼ, with direction cosine s. Relative power = |Aₘ Aₙ|² max(0,cos θ)². The array is broadside, with a cosine field element and no back lobe.",
    "Rays": "d′ = d − 2(d·n)n. Display rays reflect about each local normal. Visibility does not change the power integral.",
}


# %% [2] Recenterable, fixed-span controls
class Controls:
    def help_button(self, title, text):
        b = W.QToolButton()
        b.setText("?")
        b.setToolTip(text)
        b.setAccessibleName("Explain " + title)
        b.clicked.connect(lambda: W.QMessageBox.information(self, title, text))
        return b

    def option(self, layout, title, choices, initial, change):
        row = W.QHBoxLayout()
        if choices:
            row.addWidget(W.QLabel(title))
            box = W.QComboBox()
            box.addItems(choices)
            box.setCurrentText(initial)
            box.currentTextChanged.connect(change)
        else:
            box = W.QCheckBox(title)
            box.setChecked(initial)
            box.toggled.connect(change)
        row.addWidget(box, 1)
        row.addWidget(self.help_button(title, NOTES[title]))
        layout.addLayout(row)
        return box

    def limits(self, key):
        lo, hi = SPEC[key][4:6]
        if key == "eccentricity":
            return (1.05, hi) if self.params["sub_type"] == "Cassegrain" else (lo, 0.96)
        return lo, hi

    def field(self, layout, key):
        label, low, high, step, _, _, note = SPEC[key]
        row = W.QHBoxLayout()
        name = W.QLabel(label)
        name.setToolTip(note)
        edit = W.QLineEdit()
        edit.setAccessibleName(label)
        edit.setFixedWidth(100)
        edit.setAlignment(QtCore.Qt.AlignRight)
        edit.setToolTip(
            "Type a value and press Enter to center the slider. Decimal or scientific notation."
        )
        row.addWidget(name, 1)
        row.addWidget(edit)
        row.addWidget(self.help_button(label, note))
        layout.addLayout(row)
        slider = W.QSlider(QtCore.Qt.Horizontal)
        slider.setAccessibleName(label)
        steps = int(round((high - low) / step))
        slider.setRange(0, 2 * steps)
        slider.setSingleStep(2)
        layout.addWidget(slider)
        self.controls[key] = (edit, slider)
        self.sync(key, center=False)

        def slide(index):
            raw = slider.property("origin") + index * step / 2
            value = min(max(raw, self.limits(key)[0]), self.limits(key)[1])
            value = int(round(value)) if key in INTEGERS else round(value, 10)
            self.commit(key, value, False)

        def enter():
            if not edit.isModified():
                return
            lo, hi = self.limits(key)
            try:
                value = float(edit.text())
                if not lo <= value <= hi or (
                    key in INTEGERS and not value.is_integer()
                ):
                    raise ValueError
            except ValueError:
                edit.setText(f"{self.params[key]:.10g}")
                kind = "an integer" if key in INTEGERS else "a number"
                W.QMessageBox.warning(
                    self, label, f"Enter {kind} between {lo:g} and {hi:g}."
                )
                return
            self.commit(key, int(value) if key in INTEGERS else value, True)

        edit.editingFinished.connect(enter)
        slider.valueChanged.connect(slide)

    def sync(self, key, center=True):
        value = self.params[key]
        edit, slider = self.controls[key]
        low, high, step = SPEC[key][1:4]
        origin = value - (high - low) / 2 if center else low
        slider.blockSignals(True)
        slider.setProperty("origin", float(origin))
        slider.setValue(round(2 * (value - origin) / step))
        slider.setToolTip(
            f"{origin:.7g} to {origin + high - low:.7g} • physical limits apply"
        )
        slider.blockSignals(False)
        edit.setText(f"{value:.10g}")

    def commit(self, key, value, recenter):
        if key in ("dx", "dy", "dz"):
            delta = self.geometry[0] - self.geometry[1]
            delta[("dx", "dy", "dz").index(key)] = value
            self.move_delta(delta, None if recenter else key)
            if not recenter:
                self.controls[key][0].setText(f"{self.params[key]:.10g}")
            return
        for name, slider in (
            ("first", "along1"),
            ("second", "along2"),
            ("horizontal", "height"),
        ):
            if key == slider:
                self.params.pop(name + "_center", None)
        if key in (
            "D",
            "F",
            "hc",
            "D_sub",
            "interfocal",
            "eccentricity",
            "sub_tilt_deg",
            "sub_az_deg",
            "slice_r",
            "slice_az_deg",
        ):
            self.gbt.blockSignals(True)
            self.gbt.setChecked(False)
            self.gbt.blockSignals(False)
        if key == "cut_span":
            self.automatic.setChecked(False)
        if key == "pitch":
            self.half.setChecked(False)
        if key in ("distance", "polar", "az"):
            self.position.blockSignals(True)
            self.position.setCurrentText("Free")
            self.position.blockSignals(False)
        self.params[key] = value
        if recenter:
            self.sync(key)
        else:
            self.controls[key][0].setText(f"{value:.10g}")
        if key.endswith("_scale"):
            if not self.timer.isActive():
                self.render_lobes()
            return
        if key == "GHz" and self.params["half"]:
            self.track(True)
        else:
            self.update_geometry()

    def track(self, checked):
        self.params["half"] = checked
        if checked:
            self.params["pitch"] = 1000 * spacing(self.params)[1]
            self.sync("pitch")
        self.update_geometry()


SPEC.update(
    {
        "along1": (
            "Feed path position (%)",
            0,
            100,
            0.5,
            0.01,
            500,
            "C = P + t(S−P), t = percent/100. Normal points from the feed toward the target. Values above 100 extend the path.",
        ),
        "along2": (
            "Return path position (%)",
            0,
            100,
            0.5,
            0.01,
            500,
            "C = S + t(D−S). D is the point at the main aperture center. Only secondary-reflected rays before their next hit are counted.",
        ),
        "height": (
            "Global plane Z (m)",
            -60,
            90,
            0.5,
            -1e4,
            1e4,
            "z = constant, centered on the aperture axis. Use z < 0 below the dish. Counts direct, secondary and outgoing crossings in either direction.",
        ),
        **{
            f"width{i}": (
                "Plane width (m)",
                1,
                201,
                1,
                0.01,
                1e5,
                "ΔA = (width/64)². A wider square captures a larger footprint at coarser resolution.",
            )
            for i in (1, 2, 3)
        },
    }
)
NOTES.update(
    {
        "Feed plane": "Samples direct PFD S = EIRP Grel/(4πr²) at 64² centers. Reflectors block direct paths. In prime mode this is the direct path to the main.",
        "Return plane": "Pcell = Σ Pᵢ for paths from the secondary crossing the plane before hitting the main. Rays missing the main continue along their trajectories.",
        "Horizontal plane": "At fixed global z, add absolute crossing powers for all modeled paths, including spillover. Normal flux = Σ Sᵢ |cos i|. The dish blocks transmission. These are unsigned crossings, not net power.",
        "Plane plot": "Power per cell is the intercepted watts in that cell. PFD is incident flux perpendicular to each ray. Normal flux = Pcell/ΔA. Jy applies only to densities. Planes are transparent probes.",
        "Main plot": NOTES["Plot"],
        "Secondary plot": NOTES["Plot"],
    }
)
