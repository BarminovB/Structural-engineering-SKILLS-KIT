"""Independent 3D FEM reference calculation for a freestanding braced steel stair tower."""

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
    "sesk_st_fem3d",
)
WIND = _load_ref(
    "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/reference_calculation.py",
    "sesk_st_wind",
)
EC8 = _load_ref(
    "engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/reference_calculation.py",
    "sesk_st_ec8",
)
EC3M = _load_ref(
    "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/reference_calculation.py",
    "sesk_st_ec3m",
)

STEEL_FY = {"S235": 235.0, "S275": 275.0, "S355": 355.0}
RHO_STEEL = 7850.0
G_ACC = 9.81


@dataclass(frozen=True)
class StairTowerInput:
    plan_x_m: float
    plan_y_m: float
    storey_height_m: float
    n_storeys: int  # 2 to 8
    column_area_mm2: float
    column_i_mm4: float
    brace_area_mm2: float
    brace_i_mm4: float
    steel_grade: str
    landing_dead_kN_m2: float
    landing_live_kN_m2: float
    vb_0_m_s: float
    terrain_category: str
    agR_m_s2: float
    ground_type: str
    seismic_q: float = 2.0


def _validate(inp: StairTowerInput) -> None:
    if not (2.0 <= inp.plan_x_m <= 6.0) or not (2.0 <= inp.plan_y_m <= 6.0):
        raise ValueError("plan_x_m and plan_y_m must be within [2.0, 6.0] m")
    if not (2.4 <= inp.storey_height_m <= 4.5):
        raise ValueError("storey_height_m must be within [2.4, 4.5] m")
    if not (2 <= inp.n_storeys <= 8):
        raise ValueError("n_storeys must be within [2, 8]")
    if inp.steel_grade not in STEEL_FY:
        raise ValueError("unsupported steel_grade")


def _build_3d_tower(inp: StairTowerInput, nloads: dict | None = None, nmasses: dict | None = None) -> dict:
    Lx, Ly, hs, n = inp.plan_x_m, inp.plan_y_m, inp.storey_height_m, inp.n_storeys
    corners = [("00", 0.0, 0.0), ("10", Lx, 0.0), ("11", Lx, Ly), ("01", 0.0, Ly)]
    nodes = {}
    for lvl in range(n + 1):
        z = lvl * hs
        for cid, x, y in corners:
            nodes[f"N{lvl}_{cid}"] = [x, y, z]

    Ac = inp.column_area_mm2 * 1e-6
    Ic = inp.column_i_mm4 * 1e-12
    Ab = inp.brace_area_mm2 * 1e-6
    col_p = {"type": "frame", "E": 210e9, "G": 81e9, "A": Ac, "Iy": Ic, "Iz": Ic, "J": 1.5 * Ic, "mass_per_length": Ac * RHO_STEEL}
    br_p = {"type": "truss", "E": 210e9, "A": Ab, "mass_per_length": Ab * RHO_STEEL}

    members = []
    edges = [("00", "10"), ("10", "11"), ("11", "01"), ("01", "00")]
    for lvl in range(n):
        for cid, _, _ in corners:
            members.append({"id": f"COL_{lvl}_{cid}", "i": f"N{lvl}_{cid}", "j": f"N{lvl+1}_{cid}", **col_p})
        for a, b in edges:
            members.append({"id": f"BM_{lvl+1}_{a}_{b}", "i": f"N{lvl+1}_{a}", "j": f"N{lvl+1}_{b}", **br_p})
            members.append({"id": f"BR_{lvl}_{a}_{b}", "i": f"N{lvl}_{a}", "j": f"N{lvl+1}_{b}", **br_p})
        # Horizontal plan diaphragm brace at each landing
        members.append({"id": f"DIAG_{lvl+1}", "i": f"N{lvl+1}_00", "j": f"N{lvl+1}_11", **br_p})

    supports = {f"N0_{cid}": list(FEM.DOF_NAMES) for cid, _, _ in corners}
    m = {"nodes": nodes, "members": members, "supports": supports}
    if nloads:
        m["nodal_loads"] = nloads
    if nmasses:
        m["nodal_masses"] = nmasses
    return m


def check_stair_tower(inp: StairTowerInput) -> dict:
    _validate(inp)
    Lx, Ly, hs, n = inp.plan_x_m, inp.plan_y_m, inp.storey_height_m, inp.n_storeys
    H = n * hs
    fy = STEEL_FY[inp.steel_grade]
    area_plan = Lx * Ly

    # Storey gravity & seismic masses (EN 1998-1 psi_E = 0.3 for stairs/access category C)
    G_storey_N = inp.landing_dead_kN_m2 * 1000.0 * area_plan
    Q_storey_N = inp.landing_live_kN_m2 * 1000.0 * area_plan
    m_storey_kg = (G_storey_N + 0.3 * Q_storey_N) / G_ACC

    nmasses = {}
    for lvl in range(1, n + 1):
        for cid in ("00", "10", "11", "01"):
            nmasses[f"N{lvl}_{cid}"] = [m_storey_kg / 4.0] * 3

    ray_x = FEM.rayleigh_period(_build_3d_tower(inp, nmasses=nmasses), "X", g=G_ACC)
    T1_x = ray_x["period_s"]
    heights = [lvl * hs for lvl in range(1, n + 1)]
    storey_masses = [m_storey_kg] * n
    mode_disp = [ray_x["displacements"][f"N{lvl}_00"] for lvl in range(1, n + 1)]
    lfm_x = EC8.lateral_force_method(
        heights, storey_masses, inp.agR_m_s2, inp.ground_type, inp.seismic_q, T1_x,
        mode_displacements_m=mode_disp, plan_dimensions_L_m=[Ly] * n,
    )

    # Wind in +X direction using EN 1991-1-4 enclosed-tower wall envelope
    wind = WIND.check_rectangular_building_walls(inp.vb_0_m_s, inp.terrain_category, H, Lx, Ly)
    qp_Pa = wind["top_wind"].qp_kPa * 1000.0
    cf_net = wind["zones_at_ze_h"]["D"]["cpe"] - wind["zones_at_ze_h"]["E"]["cpe"]
    F_wind_storey_N = qp_Pa * cf_net * Ly * hs

    # Solve ULS_WIND (1.35 G + 1.50 W + 1.50*0.7 Q), ULS_SEISMIC (1.0 G + 0.3 Q + 1.0 E), SLS_WIND
    def _solve(fG: float, fQ: float, fW: float, fE: float):
        nl = {}
        for lvl in range(1, n + 1):
            Fz = -(fG * G_storey_N + fQ * Q_storey_N) / 4.0
            Fx = (fW * F_wind_storey_N + fE * lfm_x.storey_forces_N[lvl - 1]) / 4.0
            for cid in ("00", "10", "11", "01"):
                nl[f"N{lvl}_{cid}"] = [Fx, 0.0, Fz, 0.0, 0.0, 0.0]
        return FEM.analyse_static(_build_3d_tower(inp, nloads=nl))

    r_wind = _solve(1.35, 1.50 * 0.7, 1.50, 0.0)
    r_seis = _solve(1.00, 0.30, 0.0, 1.00)
    r_sls = _solve(1.00, 0.0, 1.00, 0.0)

    def _buckling(N_N: float, A_mm2: float, I_mm4: float, L_m: float) -> float:
        if N_N <= 0.0:
            return 0.0
        lam = (L_m * 1000.0 / math.sqrt(I_mm4 / A_mm2)) / EC3M.lambda_1(fy)
        _, chi = EC3M.flexural_reduction_chi(lam, "b")
        return N_N / (chi * A_mm2 * fy)

    L_br = math.hypot(max(Lx, Ly), hs)
    max_col_N = max(max(r["member_end_forces"][m][0], 0.0) for r in (r_wind, r_seis) for m in r["member_end_forces"] if m.startswith("COL_"))
    max_br_N = max(max(r["member_end_forces"][m][0], 0.0) for r in (r_wind, r_seis) for m in r["member_end_forces"] if m.startswith("BR_"))
    max_uplift_kN = max(max(r["reactions"][s][2], 0.0) for r in (r_wind, r_seis) for s in r["reactions"])  # upward +Z reaction = compression; downward -Z = uplift
    min_vert_reaction_kN = min(r["reactions"][s][2] for r in (r_wind, r_seis) for s in r["reactions"]) / 1000.0

    return {
        "total_height_m": H,
        "T1_rayleigh_x_s": T1_x,
        "lambda_ec8": lfm_x.lambda_factor,
        "seismic_Fb_kN": lfm_x.Fb_N / 1000.0,
        "wind_base_shear_kN": (n * F_wind_storey_N) / 1000.0,
        "column_buckling_util": _buckling(max_col_N, inp.column_area_mm2, inp.column_i_mm4, hs),
        "brace_buckling_util": _buckling(max_br_N, inp.brace_area_mm2, inp.brace_i_mm4, L_br),
        "min_base_reaction_z_kN": min_vert_reaction_kN,
        "sls_top_drift_mm": abs(r_sls["displacements"][f"N{n}_00"][0]) * 1000.0,
        "sls_drift_limit_mm": H * 1000.0 / 200.0,
        "max_equilibrium_residual": max(
            max(abs(x) for x in r["equilibrium_residual"]) for r in (r_wind, r_seis, r_sls)
        ),
    }
