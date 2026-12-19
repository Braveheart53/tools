#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
offset_dual_reflector_gui.py -- Offset Dual Reflector

Author  : William W. Wallace
Version : 1.5.0
Created : 2026-12-18
Language: Python 3.12

PURPOSE
-------
Explore offset prime, Gregorian and Cassegrain configurations.
Run with --verify for local checks or --compare-rim for CSV output.
"""

# %% [1] Environment Setup & Imports
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

__version__ = "1.5.0"
# Use the active interpreter and its Qt libraries.
os.environ["PYQTGRAPH_QT_LIB"] = "PySide6"
# Force Qt.py abstraction layer to bind specifically to PySide6 before importing Qt modules
os.environ["QT_PREFERRED_BINDING"] = "PySide6"

from Qt import QtCore, QtGui, QtWidgets

if __name__ == "__main__" and not {"--verify", "--compare-rim"}.intersection(sys.argv):
    existing = QtWidgets.QApplication.instance()
    app = existing or QtWidgets.QApplication(sys.argv)
    startup = QtWidgets.QProgressDialog("Loading numerical libraries…", "", 0, 3)
    startup.setWindowTitle("Offset Dual Reflector")
    startup.setCancelButton(None)
    startup.setMinimumDuration(0)
    startup.setValue(0)
    startup.show()
    app.processEvents()

import numpy as np
from scipy.integrate import dblquad
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from reflector.panel import Panel
from reflector.optimizer import pointing
from reflector import illumination as rf, shaping


# %% [2] Analytic Optical Geometry & Ray-Tracing Engine
class DualReflectorOpticsEngine:
    """
    Pure mathematical engine for 3D offset parabolic main reflectors paired with
    arbitrarily polar-offset and offset-sliced Gregorian (ellipsoidal) or
    Cassegrain (hyperboloidal) subreflectors.

    Global Parent Coordinate System:
        - Origin (0, 0, 0): Vertex of parent paraboloid z = (x^2 + y^2) / (4F).
        - +Z axis: Collimated aperture propagation direction.
        - Primary Focus F1: Located at (0, 0, F).
    """

    @staticmethod
    def compute_arc_length(r1: float, r2: float, F: float) -> float:
        """
        Computes exact closed-form parabolic arc length L in the XZ symmetry plane
        from inner radial bound r1 to outer radial bound r2:
            L = int_{r1}^{r2} sqrt(1 + (r / (2F))^2) dr
        """

        def antideriv(r: float) -> float:
            u = r / (2.0 * F)
            return 0.5 * r * np.sqrt(1.0 + u**2) + F * np.arcsinh(u)

        return float(antideriv(r2) - antideriv(r1))

    @staticmethod
    @lru_cache(maxsize=128)
    def compute_surface_area(r0: float, D: float, F: float) -> float:
        """
        Numerically integrates the exact 3D curved surface area of the offset paraboloid
        bounded by the circular projected aperture (x - r0)^2 + y^2 <= (D/2)^2.
        """
        R = 0.5 * D

        def integrand(rho: float, phi: float) -> float:
            x = r0 + rho * np.cos(phi)
            y = rho * np.sin(phi)
            return rho * np.sqrt(1.0 + (x**2 + y**2) / (4.0 * F**2))

        area, _ = dblquad(integrand, 0.0, 2.0 * np.pi, 0.0, R, epsabs=1e-4, epsrel=1e-4)
        return float(area)

    @staticmethod
    def build_conic_frame(F1: np.ndarray, c2: float, tilt_deg: float, az_deg: float):
        """
        Constructs the 3D position of secondary feed focus F2, geometric conic center C,
        and an orthonormal local basis (u_x, u_y, u_z) using arbitrary polar coordinates
        relative to F1:
            - c2: Interfocal distance 2c = ||F2 - F1||.
            - tilt_deg: Polar angle measured away from -Z axis (0 deg = straight down).
            - az_deg: Azimuthal rotation around global Z axis (0 deg = +X symmetry plane).

        Returns:
            F2 (3,), center (3,), u_x (3,), u_y (3,), u_z (3,)
            where u_z points from F2 through F1 toward the subreflector vertex.
        """
        theta = np.deg2rad(tilt_deg)
        phi = np.deg2rad(az_deg)

        # Unit vector from F1 toward F2
        u_axis = np.array(
            [
                np.sin(theta) * np.cos(phi),
                np.sin(theta) * np.sin(phi),
                -np.cos(theta),
            ],
            dtype=float,
        )

        # Local conic longitudinal axis (+z_l) points from F2 through F1 toward vertex
        u_z = -u_axis

        # Transverse unit vector in the meridional tilt plane
        u_x = np.array(
            [
                np.cos(theta) * np.cos(phi),
                np.cos(theta) * np.sin(phi),
                np.sin(theta),
            ],
            dtype=float,
        )

        # Right-handed azimuthal transverse unit vector
        u_y = np.cross(u_z, u_x)
        u_y /= np.linalg.norm(u_y)

        F2 = F1 + c2 * u_axis
        center = 0.5 * (F1 + F2)
        return F2, center, u_x, u_y, u_z

    @staticmethod
    def eval_conic_zl(
        xl: np.ndarray, yl: np.ndarray, a: float, b: float, is_gregorian: bool
    ) -> np.ndarray:
        """
        Evaluates local longitudinal height z_l(x_l, y_l) on the positive sheet (z_l > 0)
        of the prolate ellipsoid (Gregorian) or hyperboloid (Cassegrain).
        """
        r2_norm = (xl**2 + yl**2) / (b**2)
        if is_gregorian:
            return a * np.sqrt(np.maximum(0.0, 1.0 - r2_norm))
        return a * np.sqrt(1.0 + r2_norm)

    @staticmethod
    def intersect_paraboloid(P0: np.ndarray, d: np.ndarray, F: float):
        """
        Computes the nearest forward (t > 1e-3) intersection of ray P(t) = P0 + t*d
        with the parent paraboloid x^2 + y^2 = 4*F*z.
        """
        A = d[0] ** 2 + d[1] ** 2
        B = 2.0 * (P0[0] * d[0] + P0[1] * d[1]) - 4.0 * F * d[2]
        C = P0[0] ** 2 + P0[1] ** 2 - 4.0 * F * P0[2]

        if abs(A) < 1e-10:
            if abs(B) < 1e-10:
                return None
            t = -C / B
            return P0 + t * d if t > 1e-3 else None

        disc = B**2 - 4.0 * A * C
        if disc < 0.0:
            return None

        sqrt_disc = np.sqrt(disc)
        ts = [(-B - sqrt_disc) / (2.0 * A), (-B + sqrt_disc) / (2.0 * A)]
        valid_ts = [t for t in ts if t > 1e-3]
        if not valid_ts:
            return None
        return P0 + min(valid_ts) * d

    @staticmethod
    def intersect_offset_subreflector(
        P0: np.ndarray,
        d: np.ndarray,
        center: np.ndarray,
        u_x: np.ndarray,
        u_y: np.ndarray,
        u_z: np.ndarray,
        a: float,
        b: float,
        x_off: float,
        y_off: float,
        R_sub: float,
        is_gregorian: bool,
    ):
        """
        Computes ray intersection with the conic subreflector in local frame (u_x, u_y, u_z),
        clipped to the offset circular slicing cylinder:
            (x_l - x_off)^2 + (y_l - y_off)^2 <= R_sub^2
        """
        rel = P0 - center
        p_l = np.array([np.dot(rel, u_x), np.dot(rel, u_y), np.dot(rel, u_z)])
        d_l = np.array([np.dot(d, u_x), np.dot(d, u_y), np.dot(d, u_z)])

        if is_gregorian:
            # Ellipsoid: (x_l^2 + y_l^2)/b^2 + z_l^2/a^2 = 1
            A = (d_l[0] ** 2 + d_l[1] ** 2) / (b**2) + (d_l[2] ** 2) / (a**2)
            B = 2.0 * (
                (p_l[0] * d_l[0] + p_l[1] * d_l[1]) / (b**2)
                + (p_l[2] * d_l[2]) / (a**2)
            )
            C = (p_l[0] ** 2 + p_l[1] ** 2) / (b**2) + (p_l[2] ** 2) / (a**2) - 1.0
        else:
            # Hyperboloid: z_l^2/a^2 - (x_l^2 + y_l^2)/b^2 = 1
            A = (d_l[2] ** 2) / (a**2) - (d_l[0] ** 2 + d_l[1] ** 2) / (b**2)
            B = 2.0 * (
                (p_l[2] * d_l[2]) / (a**2)
                - (p_l[0] * d_l[0] + p_l[1] * d_l[1]) / (b**2)
            )
            C = (p_l[2] ** 2) / (a**2) - (p_l[0] ** 2 + p_l[1] ** 2) / (b**2) - 1.0

        if abs(A) < 1e-10:
            return None
        disc = B**2 - 4.0 * A * C
        if disc < 0.0:
            return None

        sqrt_disc = np.sqrt(disc)
        candidates = []
        for t in [(-B - sqrt_disc) / (2.0 * A), (-B + sqrt_disc) / (2.0 * A)]:
            if t > 1e-3:
                hit_l = p_l + t * d_l
                # Must lie on positive sheet (z_l > 0) and inside offset slicing cylinder
                if hit_l[2] > 0.0 and np.hypot(hit_l[0] - x_off, hit_l[1] - y_off) <= (
                    R_sub + 1e-4
                ):
                    candidates.append((t, hit_l))

        if not candidates:
            return None

        _, best_l = min(candidates, key=lambda item: item[0])
        return center + best_l[0] * u_x + best_l[1] * u_y + best_l[2] * u_z


# %% [3] Batched double-precision ray tracing
_WORKERS = min(4, os.cpu_count() or 1)
_POOL = ThreadPoolExecutor(max_workers=_WORKERS, thread_name_prefix="optics")


def roots(A, B, C, linear=False):
    """Return forward roots, using infinity for rejected candidates."""
    disc = B * B - 4 * A * C
    quadratic = np.abs(A) >= 1e-10
    denom = np.where(quadratic, 2 * A, 1.0)
    for sign in (-1, 1):
        t = (-B + sign * np.sqrt(np.maximum(disc, 0))) / denom
        t = np.where(quadratic & (disc >= 0), t, np.inf)
        if linear and sign == -1:
            np.divide(-C, B, out=t, where=~quadratic & (np.abs(B) >= 1e-10))
        yield np.where(t > 1e-3, t, np.inf)


def trace_batch(d, F1, r0, radius, sub, source=None, shape=()):
    """Pack line pairs in plane-major order, preserving the scalar tolerances."""
    F = F1[2]
    feed = (F1 if source is None else source) if sub is None else sub[0]
    path = np.empty((len(d), 4 if sub is None else 6, 3))
    path[:, 0] = feed
    lengths = np.full(len(d), 2)
    if sub is not None:
        _, center, basis, a, b, x, y, R, greg, cone = sub
        p = (feed - center) @ basis.T
        v = d @ basis.T
        radial = (1 if greg else -1) / b**2
        weights = np.array([radial, radial, 1 / a**2])
        A = (v * v) @ weights
        B = 2 * (v @ (weights * p))
        C = (p * p) @ weights - 1
        best = np.full(len(d), np.inf)
        for t in roots(A, B, C, linear=True):
            local = p + np.where(np.isfinite(t), t, 0)[:, None] * v
            inside = (local[:, 2] > 0) & rf.in_rim(local, sub)
            np.minimum(best, t, out=best, where=inside)
        if shape:
            best = shaping.intersect(p, v, sub[3:], shape)
        path[:, 1] = feed + 45 * d
        idx = np.flatnonzero(np.isfinite(best))
        start = center + (p + best[idx, None] * v[idx]) @ basis
        path[idx, 1] = path[idx, 2] = start
        normal = rf.unit(((start - center) @ basis.T * weights) @ basis)
        if shape:
            xy = (start - center) @ basis.T
            normal = shaping.surface(xy[:, 0], xy[:, 1], sub[3:], shape)[1] @ basis
        d = rf.reflect(d[idx], normal)
        lengths[idx] = 4
    else:
        idx = np.arange(len(d))
        start = np.broadcast_to(feed, d.shape)

    hit, found = rf.dish_hit(start, d, F)
    path[idx, -3] = hit
    cx, cy = (r0, 0.0) if np.isscalar(r0) else r0
    inside = found & ((hit[:, 0] - cx) ** 2 + (hit[:, 1] - cy) ** 2 <= radius**2 + 1e-3)
    good = idx[inside]
    path[good, -2] = hit[inside]
    path[good, -1] = hit[inside] + 35 * rf.reflect(
        d[inside], rf.main_normal(hit[inside], F)
    )
    lengths[good] = 0
    spill = path[np.arange(path.shape[1]) < lengths[:, None]]
    return path[good].reshape(-1, 3), spill, len(path) - len(good)


def trace_fan(d, *geometry):
    if len(d) < 16384 or _WORKERS == 1:
        return trace_batch(d, *geometry)
    jobs = [
        _POOL.submit(trace_batch, block, *geometry)
        for block in np.array_split(d, _WORKERS)
    ]
    green, red, counts = zip(*(job.result() for job in jobs))
    return np.concatenate(green), np.concatenate(red), sum(counts)


@lru_cache(maxsize=8)
def polar_faces(nr, nphi):
    # Share one center vertex and wrap the last angular sector to the first.
    rings = np.arange(1, 1 + (nr - 1) * (nphi - 1), dtype=np.int32).reshape(
        nr - 1, nphi - 1
    )
    nxt = np.roll(rings, -1, axis=1)
    cap = np.column_stack((np.zeros_like(rings[0]), rings[0], nxt[0]))
    left = np.stack((rings[:-1], rings[1:], nxt[:-1]), axis=-1)
    right = np.stack((nxt[:-1], rings[1:], nxt[1:]), axis=-1)
    return np.vstack((cap, left.reshape(-1, 3), right.reshape(-1, 3)))


# %% [4] PySide6 / Qt.py + PyQtGraph 3D GUI Window
class ReflectorView(gl.GLViewWidget):
    """Let Qt and the system OpenGL driver select any compatible renderer."""

    renderer_changed = QtCore.Signal(str)
    zoomed = QtCore.Signal()

    def wheelEvent(self, event):
        super().wheelEvent(event)
        self.zoomed.emit()

    def initializeGL(self):
        super().initializeGL()
        from OpenGL import GL

        name = GL.glGetString(GL.GL_RENDERER) or b"Unknown"
        self.renderer_changed.emit("OpenGL renderer: " + name.decode(errors="replace"))


class OffsetDualReflectorGUI(QtWidgets.QMainWindow, Panel):
    """
    Main interactive GUI window providing parameter sliders, multi-plane ray-fan
    controls, live optical readouts, and an OpenGL 3D viewport.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle(
            f"3D Polar-Offset Dual-Reflector Simulator v{__version__} (Gregorian / Cassegrain)"
        )
        self.resize(1520, 940)

        self.engine = DualReflectorOpticsEngine()

        # GBT geometry and pointing controls. Circular experiments use independent presets.
        self.params = {
            **rf.GBT,
            # Feed pointing & multi-plane ray fan controls
            "auto_aim": True,  # Auto-aim feed boresight at sliced subreflector center
            "feed_aim_theta": 0.0,  # Manual feed polar aim offset (deg) when auto_aim is False
            "feed_aim_phi": 0.0,  # Manual feed azimuth aim offset (deg)
            "rays_per_plane": 17,  # Number of rays across [-theta_feed, +theta_feed] per plane
            "num_planes": 4,  # Number of azimuthal ray-fan planes (1 - 16)
            "plane_span_deg": 135.0,  # Total azimuthal angle span covered by the planes (0 - 180 deg)
            "plane_start_deg": 0.0,  # Starting azimuthal rotation of first ray plane (-180 to 180 deg)
        }

        self.pool = _POOL
        self.version = __version__
        self.faces = polar_faces(rf.NR + 1, rf.NA + 1)
        self._init_ui()
        self.update_geometry()

    def eventFilter(self, obj, event):
        return Panel.handle_drag(self, obj, event) or super().eventFilter(obj, event)

    def _init_ui(self):
        """Builds the left control panel and right 3D OpenGL scene."""
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        main_layout = QtWidgets.QHBoxLayout(central)

        self.setup_panels(main_layout)
        # --- Right OpenGL 3D Viewport ---
        self.view = ReflectorView()
        self.statusBar().showMessage("Waiting for OpenGL context")
        self.view.renderer_changed.connect(
            lambda name: self.statusBar().showMessage(name)
        )
        self.view.setBackgroundColor((16, 20, 26, 255))
        self.view.setCameraPosition(
            pos=QtGui.QVector3D(45, 0, 35), distance=230, elevation=24, azimuth=-60
        )
        self.setup_scene()
        self.view.zoomed.connect(self.schedule)

        grid = gl.GLGridItem()
        grid.setSize(x=240, y=240)
        grid.setSpacing(x=20, y=20)
        grid.setColor((70, 80, 95, 100))
        self.view.addItem(grid)

        axis = gl.GLAxisItem()
        axis.setSize(x=30, y=30, z=30)
        self.view.addItem(axis)
        axis.setVisible(False)

        # 3D Scene Items
        self.parent_wireframe = gl.GLLinePlotItem(
            mode="lines", width=1.0, color=pg.glColor((120, 130, 145, 60))
        )
        self.main_dish_mesh = gl.GLMeshItem(
            smooth=True,
            drawEdges=True,
            edgeColor=pg.glColor((0, 180, 255, 75)),
            shader="shaded",
        )
        self.rim_line = gl.GLLinePlotItem(
            mode="line_strip", width=3.0, color=pg.glColor((0, 230, 255, 255))
        )

        self.sub_parent_wire = gl.GLLinePlotItem(
            mode="lines", width=1.0, color=pg.glColor((255, 200, 100, 55))
        )
        self.sub_mesh = gl.GLMeshItem(
            smooth=True,
            drawEdges=True,
            edgeColor=pg.glColor((255, 180, 50, 105)),
            shader="shaded",
        )
        self.sub_rim_line = gl.GLLinePlotItem(
            mode="line_strip", width=2.5, color=pg.glColor((255, 210, 70, 255))
        )

        self.rays_valid = gl.GLLinePlotItem(
            mode="lines", width=1.5, color=pg.glColor((70, 255, 145, 215))
        )
        self.rays_spillover = gl.GLLinePlotItem(
            mode="lines", width=1.5, color=pg.glColor((255, 75, 75, 220))
        )
        self.focal_points = gl.GLScatterPlotItem(size=12.0, pxMode=True)

        for item in [
            self.parent_wireframe,
            self.main_dish_mesh,
            self.rim_line,
            self.sub_parent_wire,
            self.sub_mesh,
            self.sub_rim_line,
            self.rays_valid,
            self.rays_spillover,
            self.focal_points,
        ]:
            self.view.addItem(item)

    @staticmethod
    def build_polar_mesh(X: np.ndarray, Y: np.ndarray, Z: np.ndarray, color: tuple):
        """Converts structured 2D coordinate grids (X, Y, Z) into a shaded GLMeshItem."""
        nr, nphi = X.shape
        verts = np.column_stack([np.r_[a[0, 0], a[1:, :-1].ravel()] for a in (X, Y, Z)])
        faces = polar_faces(nr, nphi)
        mesh_data = gl.MeshData(vertexes=verts, faces=faces)
        mesh_data.setVertexColors(np.tile(color, (len(verts), 1)).astype(np.float32))
        return mesh_data

    def update_geometry(self):
        """Rebuilds all reflector surfaces, sliced rims, multi-plane rays, and metrics."""
        D = self.params["D"]
        F = self.params["F"]
        hc = self.params["hc"]
        sub_type = self.params["sub_type"]
        D_sub = self.params["D_sub"]
        c2 = self.params["interfocal"]
        e = self.params["eccentricity"]

        r1 = hc
        r2 = hc + D
        r0 = 0.5 * (r1 + r2)
        R_main = 0.5 * D
        F1 = np.array([0.0, 0.0, F])

        theta1 = 2.0 * np.arctan(r1 / (2.0 * F))
        theta2 = 2.0 * np.arctan(r2 / (2.0 * F))
        theta0 = 2.0 * np.arctan(r0 / (2.0 * F))

        arc_len = self.engine.compute_arc_length(r1, r2, F)
        surf_area = self.engine.compute_surface_area(r0, D, F)
        proj_area = np.pi * R_main**2

        # --- 1. Parent Paraboloid Wireframe ---

        phi_ring = np.linspace(0, 2 * np.pi, 48)
        self.dish_center = rf.main_point(self.params)
        cx, cy, _ = self.dish_center
        main_key = (D, F, hc, cx, cy)
        if main_key != getattr(self, "_main_key", None):
            r_max_parent = max(r2 * 1.12, 60.0)
            r_ring = np.linspace(0, r_max_parent, 12)
            wire_pts = []
            for rv in r_ring[1:]:
                pts = np.column_stack(
                    [
                        rv * np.cos(phi_ring),
                        rv * np.sin(phi_ring),
                        np.full_like(phi_ring, rv**2 / (4.0 * F)),
                    ]
                )
                for k in range(len(pts) - 1):
                    wire_pts.extend([pts[k], pts[k + 1]])
            self.parent_wireframe.setData(
                pos=np.array(wire_pts) if wire_pts else np.zeros((0, 3))
            )

            # --- 2. Main Offset Reflector Mesh & Rim ---
            nr, nphi = rf.NR + 1, rf.NA + 1
            rho = np.linspace(0, R_main, nr)
            phi = np.linspace(0, 2 * np.pi, nphi)
            RHO, PHI = np.meshgrid(rho, phi, indexing="ij")
            Xm = cx + RHO * np.cos(PHI)
            Ym = cy + RHO * np.sin(PHI)
            Zm = (Xm**2 + Ym**2) / (4.0 * F)

            self.main_grid = np.stack((Xm, Ym, Zm), axis=-1)
            self.main_dish_mesh.setMeshData(
                meshdata=self.build_polar_mesh(Xm, Ym, Zm, (0.05, 0.55, 0.90, 0.88))
            )
            self.rim_line.setData(pos=np.column_stack([Xm[-1], Ym[-1], Zm[-1]]))
            self._main_key = main_key

        # --- 3. Multi-Plane Ray Fan Setup ---
        feed_half_rad = np.deg2rad(self.params["feed_half_angle"])
        n_rays = self.params["rays_per_plane"]
        n_planes = self.params["num_planes"]
        span_rad = np.deg2rad(self.params["plane_span_deg"])
        start_rad = np.deg2rad(self.params["plane_start_deg"])

        if self.dense.isChecked():
            n_rays = 128 * (n_rays - 1) + 1
        cone_angles = np.linspace(-feed_half_rad, feed_half_rad, n_rays)
        if n_planes == 1:
            plane_angles = np.array([start_rad])
        else:
            plane_angles = np.linspace(start_rad, start_rad + span_rad, n_planes)

        pts_scatter = [F1]
        pts_colors = [(1.0, 0.25, 0.25, 1.0)]  # Red: Primary focus F1

        sub = None
        cone = self.gbt.isChecked() and sub_type == "Gregorian"
        if sub_type == "Prime Focus Only":
            self.sub_mesh.setVisible(False)
            self.sub_rim_line.setVisible(False)
            self.sub_parent_wire.setVisible(False)

            target = self.dish_center
            if self.gbt.isChecked():
                arm = 2 * F * np.tan(np.radians(45.5 / 2))
                target = np.array([arm, 0.0, arm**2 / (4 * F)])
            feed = self.source_point(target, F1, F)
            if self.params["auto_aim"]:
                boresight = rf.unit(target - feed)
            else:
                boresight = rf.polar_vector(
                    self.params["feed_aim_theta"], self.params["feed_aim_phi"]
                )
            if (
                self.position.currentText() == "Design focus"
                and self.params["auto_aim"]
                and not self.gbt.isChecked()
                and self.params["main_az"] == 0
            ):
                boresight = np.array([np.sin(theta0), 0.0, -np.cos(theta0)])
                e1 = np.array([np.cos(theta0), 0.0, np.sin(theta0)])
                e2 = np.array([0.0, 1.0, 0.0])
            else:
                if np.linalg.norm(boresight) < 0.5:
                    boresight = np.array([0.0, 0.0, -1.0])
                e1 = rf.unit(
                    np.cross(
                        boresight, [0, 1, 0] if abs(boresight[1]) < 0.9 else [1, 0, 0]
                    )
                )
                e2 = np.cross(e1, boresight)
            pts_scatter.extend([feed, target])
            pts_colors.extend([(0.2, 1.0, 0.4, 1.0), (1.0, 0.95, 0.2, 1.0)])
        else:
            self.sub_mesh.setVisible(self.smap.currentIndex() == 0)
            self.sub_rim_line.setVisible(True)
            self.sub_parent_wire.setVisible(True)

            is_gregorian = sub_type == "Gregorian"
            e_eff = min(e, 0.96) if is_gregorian else max(e, 1.05)
            c = 0.5 * c2
            a = c / e_eff
            b = np.sqrt(max(abs(a**2 - c**2), 1e-4))

            # Build 3D polar-positioned subreflector coordinate frame
            F2, center, u_x, u_y, u_z = self.engine.build_conic_frame(
                F1, c2, self.params["sub_tilt_deg"], self.params["sub_az_deg"]
            )

            # Arbitrary polar offset slicing of the subreflector rim in local (x_l, y_l) plane
            r_slice = self.params["slice_r"]
            psi_slice = np.deg2rad(self.params["slice_az_deg"])
            x_off = r_slice * np.cos(psi_slice)
            y_off = r_slice * np.sin(psi_slice)
            R_sub = 0.5 * D_sub

            # For Gregorian ellipsoid, clamp local coordinates inside real ellipsoid radius b
            if is_gregorian:
                max_extent = np.hypot(x_off, y_off) + R_sub
                if max_extent > 0.98 * b:
                    scale = (0.98 * b) / max_extent
                    x_off *= scale
                    y_off *= scale
                    R_sub *= scale

            if cone:
                x_off = float(rf.gbt_xyz(np.array(0.0), np.array(0.0), a, b)[0])
            coeff = self.params["shape"]
            frame = (a, b, x_off, y_off, R_sub, is_gregorian, cone)
            sub_key = (
                coeff,
                cone,
                F,
                a,
                b,
                is_gregorian,
                x_off,
                y_off,
                R_sub,
                *u_z,
                *u_x,
            )
            if sub_key != getattr(self, "_sub_key", None):
                # Generate offset-sliced subreflector surface mesh
                rs = np.linspace(0, R_sub, rf.NR + 1)
                ps = np.linspace(0, 2 * np.pi, rf.NA + 1)
                RS, PS = np.meshgrid(rs, ps, indexing="ij")
                XL = x_off + RS * np.cos(PS)
                YL = y_off + RS * np.sin(PS)
                ZL = self.engine.eval_conic_zl(XL, YL, a, b, is_gregorian)

                if cone:
                    XL, YL, ZL = np.moveaxis(rf.gbt_xyz(RS / R_sub, PS, a, b), -1, 0)
                self.sub_departure = (
                    shaping.delta(XL, YL, frame, coeff)[0]
                    if coeff
                    else np.zeros_like(ZL)
                )
                ZL = ZL + self.sub_departure
                Xs = center[0] + XL * u_x[0] + YL * u_y[0] + ZL * u_z[0]
                Ys = center[1] + XL * u_x[1] + YL * u_y[1] + ZL * u_z[1]
                Zs = center[2] + XL * u_x[2] + YL * u_y[2] + ZL * u_z[2]

                sub_color = (
                    (0.98, 0.65, 0.15, 0.90)
                    if is_gregorian
                    else (0.95, 0.45, 0.75, 0.90)
                )
                self.sub_grid = np.stack((Xs, Ys, Zs), axis=-1)
                self.sub_mesh.setMeshData(
                    meshdata=self.build_polar_mesh(Xs, Ys, Zs, sub_color)
                )
                self.sub_rim_line.setData(pos=np.column_stack([Xs[-1], Ys[-1], Zs[-1]]))

                # Parent conic reference ring around vertex (0, 0, a)
                parent_r = min(0.95 * b, np.hypot(x_off, y_off) + R_sub * 1.15)
                p_ring_x = parent_r * np.cos(phi_ring)
                p_ring_y = parent_r * np.sin(phi_ring)
                p_ring_z = self.engine.eval_conic_zl(
                    p_ring_x, p_ring_y, a, b, is_gregorian
                )
                ring_3d = (
                    center
                    + np.outer(p_ring_x, u_x)
                    + np.outer(p_ring_y, u_y)
                    + np.outer(p_ring_z, u_z)
                )
                sub_wire_pts = []
                for k in range(len(ring_3d) - 1):
                    sub_wire_pts.extend([ring_3d[k], ring_3d[k + 1]])
                self.sub_parent_wire.setData(pos=np.array(sub_wire_pts))
                self._sub_key = sub_key

            # Center point on sliced subreflector surface
            z_off_center = float(
                self.engine.eval_conic_zl(
                    np.array(x_off), np.array(y_off), a, b, is_gregorian
                )
            )
            if coeff:
                z_off_center += float(shaping.delta(x_off, y_off, frame, coeff)[0])
            P_sub_center = center + x_off * u_x + y_off * u_y + z_off_center * u_z

            target = P_sub_center
            feed = self.source_point(target, F2, F)
            pts_scatter.extend([feed, target])
            pts_colors.extend(
                [
                    (0.2, 1.0, 0.4, 1.0),  # Green: Secondary feed focus F2
                    (1.0, 0.95, 0.2, 1.0),  # Yellow: Sliced subreflector center
                ]
            )

            boresight, e1, e2 = pointing(self.params, feed, target, (u_x, u_y, u_z))

            sub = (
                feed,
                center,
                np.stack((u_x, u_y, u_z)),
                a,
                b,
                x_off,
                y_off,
                R_sub,
                is_gregorian,
                cone,
            )

        roll = np.radians(self.params["roll"])
        axes = (
            np.cos(roll) * e1 + np.sin(roll) * e2,
            -np.sin(roll) * e1 + np.cos(roll) * e2,
            boresight,
        )
        self.geometry = (feed, target, axes, sub)
        self.sync_delta(feed - target, getattr(self, "keep_delta", None))
        for editor in self.coordinate_rows.values():
            editor.sync()
        self.schedule()
        alpha = plane_angles[:, None, None]
        beta = cone_angles[None, :, None]
        transverse = np.cos(alpha) * e1 + np.sin(alpha) * e2
        directions = (np.cos(beta) * boresight + np.sin(beta) * transverse).reshape(
            -1, 3
        )
        total_rays = len(directions)
        green, red, spillover_count = trace_fan(
            directions, F1, (cx, cy), R_main, sub, feed, self.params["shape"]
        )
        self.rays_valid.setData(pos=green)
        self.rays_spillover.setData(pos=red)
        self.focal_points.setData(pos=np.array(pts_scatter), color=np.array(pts_colors))

        # --- 4. Update Live Optical & Geometric Metrics Readout ---
        spill_pct = 100.0 * spillover_count / max(total_rays, 1)
        status_str = (
            "CONTAINED (0% Spillover)"
            if spillover_count == 0
            else f"SPILLOVER ({spill_pct:.1f}%)"
        )
        self.lbl_metrics.setText(
            f"Inner Edge r1:          {r1:8.2f} m\n"
            f"Outer Edge r2:          {r2:8.2f} m\n"
            f"Center Offset r0:       {r0:8.2f} m\n"
            f"Prime F/D Ratio:        {F / D:8.3f}\n"
            f"--------------------------------------\n"
            f"Symmetry Arc Length L:  {arc_len:8.3f} m\n"
            f"3D Curved Surface Area: {surf_area:8.2f} m^2\n"
            f"Projected Aperture:     {proj_area:8.2f} m^2\n"
            f"Curvature Area Gain:    +{(surf_area / proj_area - 1) * 100:6.2f} %\n"
            f"--------------------------------------\n"
            f"Main Edge Angles:       {np.rad2deg(theta1):.2f} deg, {np.rad2deg(theta2):.2f} deg\n"
            f"Main Boresight theta_0: {np.rad2deg(theta0):.2f} deg\n"
            f"Traced Rays / Planes:   {total_rays} rays / {n_planes} planes\n"
            f"Ray fan only:           {status_str}"
            + ("\nGBT parent f/D (208 m):   0.288" if self.gbt.isChecked() else "")
            + (
                "\nGBT Gregorian f/D:        1.900\nEffective focal length: 190 m\nPhysical rim: 7.55 × 7.95 m"
                if cone
                else ""
            )
        )


# %% [5] Application Entry Point
if __name__ == "__main__":
    if "--verify" in sys.argv or "--compare-rim" in sys.argv:
        from pathlib import Path
        import runpy

        task = "verify_reflector.py" if "--verify" in sys.argv else "compare_rim.py"
        runpy.run_path(
            str(Path(__file__).resolve().parent / "tests" / task), run_name="__main__"
        )
        raise SystemExit(0)
    startup.setLabelText("Building optics and maps…")
    startup.setValue(1)
    app.processEvents()
    window = OffsetDualReflectorGUI()
    startup.setLabelText("Initializing OpenGL…")
    startup.setValue(2)
    app.processEvents()
    window.show()
    app.processEvents()
    startup.setValue(3)
    startup.close()
    if existing is None:
        app.exec()
