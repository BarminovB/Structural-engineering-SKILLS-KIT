"""Independent 3D FEM reference calculation for a simply supported steel truss pipe bridge."""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]


def _load_ref(rel_path: str, module_name: str):
    path = REPO_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


FEM = _load_ref(
    "engineering-library/benchmarks/structural-analysis/frame-truss-3d-and-rayleigh/reference_calculation.py",
    "sesk_pb_fem3d",
)
WIND = _load_ref(
    "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/reference_calculation.py",
    "sesk_pb_wind",
)
EC8 = _load_ref(
    "engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/reference_calculation.py",
    "sesk_pb_ec8",
)
EC3M = _load_ref(
    "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/reference_calculation.py",
    "sesk_pb_ec3m",
)

STEEL_FY = {"S235": 235.0, "S275": 275.0, "S355": 355.0}
RHO_STEEL = 7850.0
G_ACC = 9.81


@dataclass(frozen=True)
class PipeBridgeInput:
    span_m: float
    width_m: float
    depth_m: float
    n_panels: int  # even integer in [6, 12]
    elevation_m: float
    chord_area_mm2: float
    chord_i_mm4: float
    web_area_mm2: float
    web_i_mm4: float
    steel_grade: str
    pipe_operating_kN_m: float
    wind_area_per_m_m2_m: float
    vb_0_m_s: float
    terrain_category: str
    agR_m_s2: float
    ground_type: str
    seismic_q: float = 1.5


def _validate(inp: PipeBridgeInput) -> None:
    if not (10.0 <= inp.span_m <= 40.0):
        raise ValueError("span_m must be within [10, 40] m")
    if not (1.5 <= inp.width_m <= 6.0) or not (1.2 <= inp.depth_m <= 4.0):
        raise ValueError("width_m must be in [1.5, 6.0] m and depth_m in [1.2, 4.0] m")
    if inp.n_panels not in (6, 8, 10, 12):
        raise ValueError("n_panels must be an even integer in {6, 8, 10, 12}")
    if inp.steel_grade not in STEEL_FY:
        raise ValueError("unsupported steel_grade")
    if inp.chord_area_mm2 <= 0 or inp.web_area_mm2 <= 0:
        raise ValueError("member areas must be positive")


def _build_3d_truss(inp: PipeBridgeInput, nloads: dict | None = None, nmasses: dict | None = None) -> dict:
    L, W, H, n = inp.span_m, inp.width_m, inp.depth_m, inp.n_panels
    dx = L / n
    nodes = {}
    for side, y in (("L", 0.0), ("R", W)):
        for i in range(n + 1):
            nodes[f"B{side}{i}"] = [i * dx, y, 0.0]
            nodes[f"T{side}{i}"] = [i * dx, y, H]

    Ac = inp.chord_area_mm2 * 1e-6
    Aw = inp.web_area_mm2 * 1e-6
    chord_p = {"type": "truss", "E": 210e9, "A": Ac, "mass_per_length": Ac * RHO_STEEL}
    web_p = {"type": "truss", "E": 210e9, "A": Aw, "mass_per_length": Aw * RHO_STEEL}

    members = []
    # 1. Two vertical Pratt trusses (L and R)
    for side in ("L", "R"):
        for i in range(n):
            members.append({"id": f"BC_{side}{i}", "i": f"B{side}{i}", "j": f"B{side}{i+1}", **chord_p})
            members.append({"id": f"TC_{side}{i}", "i": f"T{side}{i}", "j": f"T{side}{i+1}", **chord_p})
            if i < n // 2:
                members.append({"id": f"DG_{side}{i}", "i": f"T{side}{i}", "j": f"B{side}{i+1}", **web_p})
            else:
                members.append({"id": f"DG_{side}{i}", "i": f"B{side}{i}", "j": f"T{side}{i+1}", **web_p})
        for i in range(n + 1):
            members.append({"id": f"VT_{side}{i}", "i": f"B{side}{i}", "j": f"T{side}{i}", **web_p})

    # 2. Transverse struts + top/bottom plan wind bracing + end portal diagonals
    for i in range(n + 1):
        members.append({"id": f"XB_{i}", "i": f"BL{i}", "j": f"BR{i}", **web_p})
        members.append({"id": f"XT_{i}", "i": f"TL{i}", "j": f"TR{i}", **web_p})
    for i in range(n):
        members.append({"id": f"LB_{i}", "i": f"BL{i}", "j": f"BR{i+1}", **web_p})
        members.append({"id": f"LT_{i}", "i": f"TL{i}", "j": f"TR{i+1}", **web_p})
    # End cross-bracing to transfer top wind to bottom bearings
    members.append({"id": "EB_0", "i": "BL0", "j": "TR0", **web_p})
    members.append({"id": "EB_N", "i": f"BL{n}", "j": f"TR{n}", **web_p})

    # Simply supported bearings at bottom corners (X-pinned at 0, X-roller at n)
    supports = {
        "BL0": ["ux", "uy", "uz"],
        "BR0": ["ux", "uz"],
        f"BL{n}": ["uy", "uz"],
        f"BR{n}": ["uz"],
    }
    m = {"nodes": nodes, "members": members, "supports": supports}
    if nloads:
        m["nodal_loads"] = nloads
    if nmasses:
        m["nodal_masses"] = nmasses
    return m


def _axial_buckling_util(N_comp_N: float, A_mm2: float, I_mm4: float, L_m: float, fy_MPa: float) -> float:
    if N_comp_N <= 0.0:
        return 0.0
    i_mm = math.sqrt(I_mm4 / A_mm2)
    lam1 = EC3M.lambda_1(fy_MPa)
    lam_bar = (L_m * 1000.0 / i_mm) / lam1
    _, chi = EC3M.flexural_reduction_chi(lam_bar, "b")
    Nb_Rd_N = chi * A_mm2 * fy_MPa
    return N_comp_N / Nb_Rd_N


def check_pipe_bridge(inp: PipeBridgeInput) -> dict:
    _validate(inp)
    L, H, n = inp.span_m, inp.depth_m, inp.n_panels
    dx = L / n
    fy = STEEL_FY[inp.steel_grade]

    # Nodal vertical pipe load + transverse wind load on lower chord
    qp_Pa = WIND.compute_qp(inp.elevation_m, inp.vb_0_m_s, inp.terrain_category).qp_kPa * 1000.0
    w_wind_N_m = qp_Pa * 1.4 * inp.wind_area_per_m_m2_m
    w_pipe_N_m = inp.pipe_operating_kN_m * 1000.0

    # Build mass model for transverse (Y) Rayleigh fundamental period
    nmasses = {}
    for i in range(1, n):
        m_node = (w_pipe_N_m * dx / G_ACC) * 0.5
        nmasses[f"BL{i}"] = [m_node, m_node, m_node]
        nmasses[f"BR{i}"] = [m_node, m_node, m_node]
    ray_y = FEM.rayleigh_period(_build_3d_truss(inp, nmasses=nmasses), "Y", g=G_ACC)
    T1_y = ray_y["period_s"]
    tot_mass = sum(ray_y["masses"].values())
    lfm_y = EC8.lateral_force_method([inp.elevation_m], [tot_mass], inp.agR_m_s2, inp.ground_type, inp.seismic_q, T1_y)

    # ULS gravity + wind combination (1.35 G + 1.50 W) and SLS gravity (1.0 G)
    uls_loads = {}
    sls_loads = {}
    for i in range(1, n):
        Fz_sls = -0.5 * w_pipe_N_m * dx
        Fz_uls = 1.35 * Fz_sls
        Fy_uls = 1.50 * 0.5 * w_wind_N_m * dx
        uls_loads[f"BL{i}"] = [0, Fy_uls, Fz_uls, 0, 0, 0]
        uls_loads[f"BR{i}"] = [0, Fy_uls, Fz_uls, 0, 0, 0]
        sls_loads[f"BL{i}"] = [0, 0, Fz_sls, 0, 0, 0]
        sls_loads[f"BR{i}"] = [0, 0, Fz_sls, 0, 0, 0]

    res_uls = FEM.analyse_static(_build_3d_truss(inp, nloads=uls_loads))
    res_sls = FEM.analyse_static(_build_3d_truss(inp, nloads=sls_loads))

    ef = res_uls["member_end_forces"]
    # Max chord compression (top chords) and tension (bottom chords)
    max_top_comp = max(max(ef[m][0], 0.0) for m in ef if m.startswith("TC_"))
    max_bot_tens = max(max(-ef[m][0], 0.0) for m in ef if m.startswith("BC_"))
    max_web_comp = max(max(ef[m][0], 0.0) for m in ef if m.startswith(("DG_", "VT_")))
    L_diag = math.hypot(dx, H)

    u_chord_comp = _axial_buckling_util(max_top_comp, inp.chord_area_mm2, inp.chord_i_mm4, dx, fy)
    u_chord_tens = max_bot_tens / (inp.chord_area_mm2 * fy)
    u_web_comp = _axial_buckling_util(max_web_comp, inp.web_area_mm2, inp.web_i_mm4, L_diag, fy)

    # Analytical midspan chord force under SLS vertical load (for two parallel trusses: 0.5 * w * L^2 / (8 * H))
    mid_idx = n // 2
    ef_sls = res_sls["member_end_forces"]
    mid_top_sls_kN = ef_sls[f"TC_L{mid_idx - 1}"][0] / 1000.0
    analytical_mid_chord_kN = (0.5 * w_pipe_N_m * L**2 / (8.0 * H)) / 1000.0
    sls_deflection_mm = abs(res_sls["displacements"][f"BL{mid_idx}"][2]) * 1000.0

    return {
        "T1_lateral_rayleigh_s": T1_y,
        "seismic_Fb_kN": lfm_y.Fb_N / 1000.0,
        "max_chord_comp_kN": max_top_comp / 1000.0,
        "max_chord_tens_kN": max_bot_tens / 1000.0,
        "chord_comp_util": u_chord_comp,
        "chord_tens_util": u_chord_tens,
        "web_comp_util": u_web_comp,
        "sls_mid_chord_fem_kN": mid_top_sls_kN,
        "sls_mid_chord_analytical_kN": analytical_mid_chord_kN,
        "sls_deflection_mm": sls_deflection_mm,
        "sls_deflection_limit_mm": L * 1000.0 / 300.0,
        "max_equilibrium_residual_uls": max(abs(x) for x in res_uls["equilibrium_residual"]),
    }
