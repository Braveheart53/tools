# %% [1] Environment Setup & Imports
import os
import sys

# Force Qt.py abstraction layer to bind specifically to PySide6 before importing Qt modules
os.environ["QT_PREFERRED_BINDING"] = "PySide6"

import numpy as np
from scipy.integrate import dblquad
from Qt import QtCore, QtGui, QtWidgets
import pyqtgraph as pg
import pyqtgraph.opengl as gl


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
        u_axis = np.array([
            np.sin(theta) * np.cos(phi),
            np.sin(theta) * np.sin(phi),
            -np.cos(theta),
        ], dtype=float)

        # Local conic longitudinal axis (+z_l) points from F2 through F1 toward vertex
        u_z = -u_axis

        # Transverse unit vector in the meridional tilt plane
        u_x = np.array([
            np.cos(theta) * np.cos(phi),
            np.cos(theta) * np.sin(phi),
            np.sin(theta),
        ], dtype=float)

        # Right-handed azimuthal transverse unit vector
        u_y = np.cross(u_z, u_x)
        u_y /= np.linalg.norm(u_y)

        F2 = F1 + c2 * u_axis
        center = 0.5 * (F1 + F2)
        return F2, center, u_x, u_y, u_z

    @staticmethod
    def eval_conic_zl(xl: np.ndarray, yl: np.ndarray, a: float, b: float, is_gregorian: bool) -> np.ndarray:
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
            B = 2.0 * ((p_l[0] * d_l[0] + p_l[1] * d_l[1]) / (b**2) + (p_l[2] * d_l[2]) / (a**2))
            C = (p_l[0] ** 2 + p_l[1] ** 2) / (b**2) + (p_l[2] ** 2) / (a**2) - 1.0
        else:
            # Hyperboloid: z_l^2/a^2 - (x_l^2 + y_l^2)/b^2 = 1
            A = (d_l[2] ** 2) / (a**2) - (d_l[0] ** 2 + d_l[1] ** 2) / (b**2)
            B = 2.0 * ((p_l[2] * d_l[2]) / (a**2) - (p_l[0] * d_l[0] + p_l[1] * d_l[1]) / (b**2))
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
                if hit_l[2] > 0.0 and np.hypot(hit_l[0] - x_off, hit_l[1] - y_off) <= (R_sub + 1e-4):
                    candidates.append((t, hit_l))

        if not candidates:
            return None

        _, best_l = min(candidates, key=lambda item: item[0])
        return center + best_l[0] * u_x + best_l[1] * u_y + best_l[2] * u_z


# %% [3] PySide6 / Qt.py + PyQtGraph 3D GUI Window
class OffsetDualReflectorGUI(QtWidgets.QMainWindow):
    """
    Main interactive GUI window providing parameter sliders, multi-plane ray-fan
    controls, live optical readouts, and an OpenGL 3D viewport.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Polar-Offset Dual-Reflector Simulator (Gregorian / Cassegrain)")
        self.resize(1520, 940)

        self.engine = DualReflectorOpticsEngine()

        # Default physical & optical parameters
        self.params = {
            # Main offset dish parameters
            "D": 100.0,               # Projected main aperture diameter (50 - 110 m)
            "F": 60.0,                # Parent focal length (30 - 80 m)
            "hc": 4.0,                # Offset clearance height (0 - 80 m)
            # Subreflector conic & 3D polar positioning relative to F1
            "sub_type": "Gregorian",  # "Gregorian", "Cassegrain", "Prime Focus Only"
            "D_sub": 10.0,            # Sliced subreflector rim diameter (2 - 30 m)
            "interfocal": 20.0,       # Interfocal distance 2c between F1 and F2 (5 - 45 m)
            "eccentricity": 0.65,     # Conic eccentricity e (<1 Gregorian, >1 Cassegrain)
            "sub_tilt_deg": 18.0,     # Polar tilt of F1->F2 axis from -Z (0 - 65 deg)
            "sub_az_deg": 0.0,        # Azimuthal rotation of F1->F2 axis around Z (-180 to +180 deg)
            # Arbitrary polar offset slicing of subreflector rim in local (x_l, y_l) plane
            "slice_r": 2.5,           # Radial slice offset r_slice from conic vertex (0 - 15 m)
            "slice_az_deg": 0.0,      # Azimuthal slice direction psi_slice (-180 to +180 deg)
            # Feed pointing & multi-plane ray fan controls
            "auto_aim": True,         # Auto-aim feed boresight at sliced subreflector center
            "feed_aim_theta": 0.0,    # Manual feed polar aim offset (deg) when auto_aim is False
            "feed_aim_phi": 0.0,      # Manual feed azimuth aim offset (deg)
            "feed_half_angle": 22.0,  # Ray cone half-angle theta_feed (5 - 65 deg)
            "rays_per_plane": 17,     # Number of rays across [-theta_feed, +theta_feed] per plane
            "num_planes": 4,          # Number of azimuthal ray-fan planes (1 - 16)
            "plane_span_deg": 135.0,  # Total azimuthal angle span covered by the planes (0 - 180 deg)
            "plane_start_deg": 0.0,   # Starting azimuthal rotation of first ray plane (-180 to 180 deg)
        }

        self._init_ui()
        self.update_geometry()

    def _init_ui(self):
        """Builds the left control panel and right 3D OpenGL scene."""
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        main_layout = QtWidgets.QHBoxLayout(central)

        # --- Left Scrollable Sidebar ---
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(445)
        sidebar = QtWidgets.QWidget()
        ctrl_layout = QtWidgets.QVBoxLayout(sidebar)
        scroll.setWidget(sidebar)
        main_layout.addWidget(scroll)

        # Group 1: Main Offset Parabolic Reflector
        grp_main = QtWidgets.QGroupBox("1. Main Offset Parabolic Reflector")
        lay_main = QtWidgets.QVBoxLayout(grp_main)
        self.s_D = self._add_slider(lay_main, "Projected Diameter D (m)", 50.0, 110.0, self.params["D"], 0.5, "D")
        self.s_F = self._add_slider(lay_main, "Parent Focal Length F (m)", 30.0, 80.0, self.params["F"], 0.5, "F")
        self.s_hc = self._add_slider(lay_main, "Offset Clearance Height h_c (m)", 0.0, 80.0, self.params["hc"], 0.5, "hc")
        ctrl_layout.addWidget(grp_main)

        # Group 2: Subreflector 3D Polar Positioning & Offset Slicing
        grp_sub = QtWidgets.QGroupBox("2. Subreflector 3D Polar Offset & Rim Slicing")
        lay_sub = QtWidgets.QVBoxLayout(grp_sub)

        row_type = QtWidgets.QHBoxLayout()
        row_type.addWidget(QtWidgets.QLabel("Optics Type:"))
        self.combo_sub = QtWidgets.QComboBox()
        self.combo_sub.addItems(["Gregorian", "Cassegrain", "Prime Focus Only"])
        self.combo_sub.currentTextChanged.connect(self._on_sub_type_changed)
        row_type.addWidget(self.combo_sub)
        lay_sub.addLayout(row_type)

        self.s_Dsub = self._add_slider(lay_sub, "Sliced Subreflector Diameter D_sub (m)", 2.0, 30.0, self.params["D_sub"], 0.25, "D_sub")
        self.s_2c = self._add_slider(lay_sub, "Interfocal Distance 2c (m)", 5.0, 45.0, self.params["interfocal"], 0.5, "interfocal")
        self.s_ecc = self._add_slider(lay_sub, "Conic Eccentricity e", 0.20, 2.50, self.params["eccentricity"], 0.01, "eccentricity")
        self.s_tilt = self._add_slider(lay_sub, "Feed Axis Polar Tilt theta_tilt (deg)", 0.0, 65.0, self.params["sub_tilt_deg"], 0.5, "sub_tilt_deg")
        self.s_az = self._add_slider(lay_sub, "Feed Axis Azimuth phi_az (deg)", -180.0, 180.0, self.params["sub_az_deg"], 1.0, "sub_az_deg")
        self.s_sl_r = self._add_slider(lay_sub, "Subreflector Slice Radial Offset r_slice (m)", 0.0, 15.0, self.params["slice_r"], 0.1, "slice_r")
        self.s_sl_az = self._add_slider(lay_sub, "Subreflector Slice Azimuth psi_slice (deg)", -180.0, 180.0, self.params["slice_az_deg"], 1.0, "slice_az_deg")
        ctrl_layout.addWidget(grp_sub)

        # Group 3: Feed Pointing & Multi-Plane Optical Ray Fan
        grp_rays = QtWidgets.QGroupBox("3. Multi-Plane Optical Ray Fan & Feed Aim")
        lay_rays = QtWidgets.QVBoxLayout(grp_rays)

        self.chk_auto_aim = QtWidgets.QCheckBox("Auto-Aim Feed Boresight at Sliced Subreflector Center")
        self.chk_auto_aim.setChecked(self.params["auto_aim"])
        self.chk_auto_aim.toggled.connect(self._on_auto_aim_toggled)
        lay_rays.addWidget(self.chk_auto_aim)

        self.s_aim_th = self._add_slider(lay_rays, "Manual Aim Polar Offset d_theta (deg)", -35.0, 35.0, self.params["feed_aim_theta"], 0.5, "feed_aim_theta")
        self.s_aim_ph = self._add_slider(lay_rays, "Manual Aim Azimuth d_phi (deg)", -180.0, 180.0, self.params["feed_aim_phi"], 1.0, "feed_aim_phi")
        self.s_aim_th.setEnabled(False)
        self.s_aim_ph.setEnabled(False)

        self.s_feed = self._add_slider(lay_rays, "Feed Illumination Half-Angle theta_feed (deg)", 5.0, 65.0, self.params["feed_half_angle"], 0.5, "feed_half_angle")
        self.s_nplanes = self._add_slider(lay_rays, "Number of Ray Planes (N_planes)", 1, 16, self.params["num_planes"], 1, "num_planes", is_int=True)
        self.s_pspan = self._add_slider(lay_rays, "Ray Planes Azimuth Span d_alpha (deg)", 0.0, 180.0, self.params["plane_span_deg"], 1.0, "plane_span_deg")
        self.s_pstart = self._add_slider(lay_rays, "Ray Planes Start Angle alpha_0 (deg)", -180.0, 180.0, self.params["plane_start_deg"], 1.0, "plane_start_deg")
        self.s_nrays = self._add_slider(lay_rays, "Rays per Plane", 5, 41, self.params["rays_per_plane"], 2, "rays_per_plane", is_int=True)
        ctrl_layout.addWidget(grp_rays)

        # Group 4: Live Geometric & Spillover Readouts
        grp_metrics = QtWidgets.QGroupBox("4. Computed Geometry & Spillover Readouts")
        lay_metrics = QtWidgets.QVBoxLayout(grp_metrics)
        self.lbl_metrics = QtWidgets.QLabel()
        self.lbl_metrics.setStyleSheet("font-family: Consolas, monospace; font-size: 12px;")
        self.lbl_metrics.setWordWrap(True)
        lay_metrics.addWidget(self.lbl_metrics)
        ctrl_layout.addWidget(grp_metrics)

        # Camera View Presets
        cam_row = QtWidgets.QHBoxLayout()
        btn_iso = QtWidgets.QPushButton("3D Iso")
        btn_xz = QtWidgets.QPushButton("XZ Plane")
        btn_yz = QtWidgets.QPushButton("YZ Plane")
        btn_xy = QtWidgets.QPushButton("XY Top")
        btn_iso.clicked.connect(lambda: self.view.setCameraPosition(distance=230, elevation=25, azimuth=-60))
        btn_xz.clicked.connect(lambda: self.view.setCameraPosition(distance=230, elevation=0, azimuth=-90))
        btn_yz.clicked.connect(lambda: self.view.setCameraPosition(distance=230, elevation=0, azimuth=0))
        btn_xy.clicked.connect(lambda: self.view.setCameraPosition(distance=230, elevation=90, azimuth=-90))
        for b in (btn_iso, btn_xz, btn_yz, btn_xy):
            cam_row.addWidget(b)
        ctrl_layout.addLayout(cam_row)

        ctrl_layout.addStretch()

        # --- Right OpenGL 3D Viewport ---
        self.view = gl.GLViewWidget()
        self.view.setBackgroundColor((16, 20, 26, 255))
        self.view.setCameraPosition(pos=QtGui.QVector3D(45, 0, 35), distance=230, elevation=24, azimuth=-60)
        main_layout.addWidget(self.view, stretch=1)

        grid = gl.GLGridItem()
        grid.setSize(x=240, y=240)
        grid.setSpacing(x=20, y=20)
        grid.setColor((70, 80, 95, 100))
        self.view.addItem(grid)

        axis = gl.GLAxisItem()
        axis.setSize(x=30, y=30, z=30)
        self.view.addItem(axis)

        # 3D Scene Items
        self.parent_wireframe = gl.GLLinePlotItem(mode="lines", width=1.0, color=(120, 130, 145, 60))
        self.main_dish_mesh = gl.GLMeshItem(smooth=True, drawEdges=True, edgeColor=(0, 180, 255, 75), shader="shaded")
        self.rim_line = gl.GLLinePlotItem(mode="line_strip", width=3.0, color=(0, 230, 255, 255))

        self.sub_parent_wire = gl.GLLinePlotItem(mode="lines", width=1.0, color=(255, 200, 100, 55))
        self.sub_mesh = gl.GLMeshItem(smooth=True, drawEdges=True, edgeColor=(255, 180, 50, 105), shader="shaded")
        self.sub_rim_line = gl.GLLinePlotItem(mode="line_strip", width=2.5, color=(255, 210, 70, 255))

        self.rays_valid = gl.GLLinePlotItem(mode="lines", width=1.5, color=(70, 255, 145, 215))
        self.rays_spillover = gl.GLLinePlotItem(mode="lines", width=1.5, color=(255, 75, 75, 220))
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

    def _add_slider(self, layout, label_text, min_val, max_val, init_val, step, key, is_int=False):
        """Creates a synchronized label + QSlider control widget."""
        container = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(container)
        v.setContentsMargins(0, 2, 0, 2)

        top = QtWidgets.QHBoxLayout()
        lbl_name = QtWidgets.QLabel(label_text)
        fmt = f"{int(init_val)}" if is_int else f"{init_val:.2f}"
        lbl_val = QtWidgets.QLabel(fmt)
        lbl_val.setStyleSheet("font-weight: bold; color: #38bdf8;")
        top.addWidget(lbl_name)
        top.addStretch()
        top.addWidget(lbl_val)
        v.addLayout(top)

        slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        steps = int(round((max_val - min_val) / step))
        slider.setRange(0, steps)
        slider.setValue(int(round((init_val - min_val) / step)))

        def on_change(idx):
            val = int(round(min_val + idx * step)) if is_int else (min_val + idx * step)
            self.params[key] = val
            lbl_val.setText(f"{val}" if is_int else f"{val:.2f}")
            self.update_geometry()

        slider.valueChanged.connect(on_change)
        v.addWidget(slider)
        layout.addWidget(container)
        return slider

    def _on_auto_aim_toggled(self, checked: bool):
        self.params["auto_aim"] = checked
        self.s_aim_th.setEnabled(not checked)
        self.s_aim_ph.setEnabled(not checked)
        self.update_geometry()

    def _on_sub_type_changed(self, text: str):
        self.params["sub_type"] = text
        if text == "Gregorian" and self.params["eccentricity"] >= 0.98:
            self.params["eccentricity"] = 0.65
            self.s_ecc.setValue(int(round((0.65 - 0.20) / 0.01)))
        elif text == "Cassegrain" and self.params["eccentricity"] <= 1.02:
            self.params["eccentricity"] = 1.45
            self.s_ecc.setValue(int(round((1.45 - 0.20) / 0.01)))
        self.update_geometry()

    @staticmethod
    def build_polar_mesh(X: np.ndarray, Y: np.ndarray, Z: np.ndarray, color: tuple):
        """Converts structured 2D coordinate grids (X, Y, Z) into a shaded GLMeshItem."""
        nr, nphi = X.shape
        verts = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
        faces = []
        for i in range(nr - 1):
            for j in range(nphi - 1):
                p0 = i * nphi + j
                p1 = p0 + 1
                p2 = (i + 1) * nphi + j
                p3 = p2 + 1
                faces.append([p0, p2, p1])
                faces.append([p1, p2, p3])
        faces = np.array(faces, dtype=np.int32)
        mesh_data = gl.MeshData(vertexes=verts, faces=faces)
        mesh_data.setFaceColors(np.tile(color, (len(faces), 1)))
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
        r_max_parent = max(r2 * 1.12, 60.0)
        r_ring = np.linspace(0, r_max_parent, 12)
        phi_ring = np.linspace(0, 2 * np.pi, 48)
        wire_pts = []
        for rv in r_ring[1:]:
            pts = np.column_stack([
                rv * np.cos(phi_ring),
                rv * np.sin(phi_ring),
                np.full_like(phi_ring, rv**2 / (4.0 * F)),
            ])
            for k in range(len(pts) - 1):
                wire_pts.extend([pts[k], pts[k + 1]])
        self.parent_wireframe.setData(pos=np.array(wire_pts) if wire_pts else np.zeros((0, 3)))

        # --- 2. Main Offset Reflector Mesh & Rim ---
        nr, nphi = 28, 64
        rho = np.linspace(0, R_main, nr)
        phi = np.linspace(0, 2 * np.pi, nphi)
        RHO, PHI = np.meshgrid(rho, phi, indexing="ij")
        Xm = r0 + RHO * np.cos(PHI)
        Ym = RHO * np.sin(PHI)
        Zm = (Xm**2 + Ym**2) / (4.0 * F)

        self.main_dish_mesh.setMeshData(meshdata=self.build_polar_mesh(Xm, Ym, Zm, (0.05, 0.55, 0.90, 0.88)))
        self.rim_line.setData(pos=np.column_stack([Xm[-1], Ym[-1], Zm[-1]]))

        # --- 3. Multi-Plane Ray Fan Setup ---
        feed_half_rad = np.deg2rad(self.params["feed_half_angle"])
        n_rays = self.params["rays_per_plane"]
        n_planes = self.params["num_planes"]
        span_rad = np.deg2rad(self.params["plane_span_deg"])
        start_rad = np.deg2rad(self.params["plane_start_deg"])

        cone_angles = np.linspace(-feed_half_rad, feed_half_rad, n_rays)
        if n_planes == 1:
            plane_angles = np.array([start_rad])
        else:
            plane_angles = np.linspace(start_rad, start_rad + span_rad, n_planes)

        valid_ray_segments = []
        spill_ray_segments = []
        pts_scatter = [F1]
        pts_colors = [(1.0, 0.25, 0.25, 1.0)]  # Red: Primary focus F1

        spillover_count = 0
        total_rays = 0

        if sub_type == "Prime Focus Only":
            self.sub_mesh.setVisible(False)
            self.sub_rim_line.setVisible(False)
            self.sub_parent_wire.setVisible(False)

            boresight = np.array([np.sin(theta0), 0.0, -np.cos(theta0)])
            e1 = np.array([np.cos(theta0), 0.0, np.sin(theta0)])
            e2 = np.array([0.0, 1.0, 0.0])

            for alpha in plane_angles:
                transverse_dir = np.cos(alpha) * e1 + np.sin(alpha) * e2
                for beta in cone_angles:
                    total_rays += 1
                    ray_dir = np.cos(beta) * boresight + np.sin(beta) * transverse_dir
                    hit = self.engine.intersect_paraboloid(F1, ray_dir, F)
                    if hit is not None and (((hit[0] - r0) ** 2 + hit[1] ** 2) <= R_main**2 + 1e-3):
                        valid_ray_segments.extend([F1, hit, hit, hit + np.array([0.0, 0.0, 35.0])])
                    else:
                        spillover_count += 1
                        end_pt = hit if hit is not None else (F1 + 95.0 * ray_dir)
                        spill_ray_segments.extend([F1, end_pt])

        else:
            self.sub_mesh.setVisible(True)
            self.sub_rim_line.setVisible(True)
            self.sub_parent_wire.setVisible(True)

            is_gregorian = (sub_type == "Gregorian")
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

            # Generate offset-sliced subreflector surface mesh
            rs = np.linspace(0, R_sub, 20)
            ps = np.linspace(0, 2 * np.pi, 48)
            RS, PS = np.meshgrid(rs, ps, indexing="ij")
            XL = x_off + RS * np.cos(PS)
            YL = y_off + RS * np.sin(PS)
            ZL = self.engine.eval_conic_zl(XL, YL, a, b, is_gregorian)

            Xs = center[0] + XL * u_x[0] + YL * u_y[0] + ZL * u_z[0]
            Ys = center[1] + XL * u_x[1] + YL * u_y[1] + ZL * u_z[1]
            Zs = center[2] + XL * u_x[2] + YL * u_y[2] + ZL * u_z[2]

            sub_color = (0.98, 0.65, 0.15, 0.90) if is_gregorian else (0.95, 0.45, 0.75, 0.90)
            self.sub_mesh.setMeshData(meshdata=self.build_polar_mesh(Xs, Ys, Zs, sub_color))
            self.sub_rim_line.setData(pos=np.column_stack([Xs[-1], Ys[-1], Zs[-1]]))

            # Parent conic reference ring around vertex (0, 0, a)
            parent_r = min(0.95 * b, np.hypot(x_off, y_off) + R_sub * 1.15)
            p_ring_x = parent_r * np.cos(phi_ring)
            p_ring_y = parent_r * np.sin(phi_ring)
            p_ring_z = self.engine.eval_conic_zl(p_ring_x, p_ring_y, a, b, is_gregorian)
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

            # Center point on sliced subreflector surface
            z_off_center = float(self.engine.eval_conic_zl(np.array(x_off), np.array(y_off), a, b, is_gregorian))
            P_sub_center = center + x_off * u_x + y_off * u_y + z_off_center * u_z

            pts_scatter.extend([F2, P_sub_center])
            pts_colors.extend([
                (0.2, 1.0, 0.4, 1.0),   # Green: Secondary feed focus F2
                (1.0, 0.95, 0.2, 1.0),  # Yellow: Sliced subreflector center
            ])

            # Determine feed horn boresight vector from F2
            if self.params["auto_aim"]:
                boresight = P_sub_center - F2
                boresight /= np.linalg.norm(boresight)
            else:
                d_th = np.deg2rad(self.params["feed_aim_theta"])
                d_ph = np.deg2rad(self.params["feed_aim_phi"])
                boresight = (
                    np.cos(d_th) * u_z
                    + np.sin(d_th) * (np.cos(d_ph) * u_x + np.sin(d_ph) * u_y)
                )
                boresight /= np.linalg.norm(boresight)

            # Orthonormal transverse basis perpendicular to feed boresight
            ref_up = u_x if abs(np.dot(boresight, u_x)) < 0.9 else u_y
            e1 = np.cross(ref_up, boresight)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(boresight, e1)

            # Trace rays across all user-specified azimuthal planes
            for alpha in plane_angles:
                transverse_dir = np.cos(alpha) * e1 + np.sin(alpha) * e2
                for beta in cone_angles:
                    total_rays += 1
                    ray_dir = np.cos(beta) * boresight + np.sin(beta) * transverse_dir

                    hit_sub = self.engine.intersect_offset_subreflector(
                        F2, ray_dir, center, u_x, u_y, u_z, a, b, x_off, y_off, R_sub, is_gregorian
                    )
                    if hit_sub is not None:
                        # Conic reflection law: reflected ray travels along line connecting hit_sub and F1
                        dir_to_main = (F1 - hit_sub) if is_gregorian else (hit_sub - F1)
                        dir_to_main /= np.linalg.norm(dir_to_main)
                        hit_main = self.engine.intersect_paraboloid(hit_sub, dir_to_main, F)

                        if hit_main is not None and (((hit_main[0] - r0) ** 2 + hit_main[1] ** 2) <= R_main**2 + 1e-3):
                            valid_ray_segments.extend([
                                F2, hit_sub,
                                hit_sub, hit_main,
                                hit_main, hit_main + np.array([0.0, 0.0, 35.0]),
                            ])
                        else:
                            spillover_count += 1
                            end_pt = hit_main if hit_main is not None else (hit_sub + 95.0 * dir_to_main)
                            spill_ray_segments.extend([F2, hit_sub, hit_sub, end_pt])
                    else:
                        spillover_count += 1
                        spill_ray_segments.extend([F2, F2 + 45.0 * ray_dir])

        self.rays_valid.setData(pos=np.array(valid_ray_segments) if valid_ray_segments else np.zeros((0, 3)))
        self.rays_spillover.setData(pos=np.array(spill_ray_segments) if spill_ray_segments else np.zeros((0, 3)))
        self.focal_points.setData(pos=np.array(pts_scatter), color=np.array(pts_colors))

        # --- 4. Update Live Optical & Geometric Metrics Readout ---
        spill_pct = 100.0 * spillover_count / max(total_rays, 1)
        status_str = "CONTAINED (0% Spillover)" if spillover_count == 0 else f"SPILLOVER ({spill_pct:.1f}%)"
        self.lbl_metrics.setText(
            f"Inner Edge r1:          {r1:8.2f} m\n"
            f"Outer Edge r2:          {r2:8.2f} m\n"
            f"Center Offset r0:       {r0:8.2f} m\n"
            f"Parent F/D Ratio:       {F / D:8.3f}\n"
            f"--------------------------------------\n"
            f"Symmetry Arc Length L:  {arc_len:8.3f} m\n"
            f"3D Curved Surface Area: {surf_area:8.2f} m^2\n"
            f"Projected Aperture:     {proj_area:8.2f} m^2\n"
            f"Curvature Area Gain:    +{(surf_area / proj_area - 1) * 100:6.2f} %\n"
            f"--------------------------------------\n"
            f"Main Edge Angles:       {np.rad2deg(theta1):.2f} deg, {np.rad2deg(theta2):.2f} deg\n"
            f"Main Boresight theta_0: {np.rad2deg(theta0):.2f} deg\n"
            f"Traced Rays / Planes:   {total_rays} rays / {n_planes} planes\n"
            f"Beam Containment:       {status_str}"
        )


# %% [4] Application Entry Point
if __name__ == "__main__":
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    window = OffsetDualReflectorGUI()
    window.show()
    sys.exit(app.exec())
