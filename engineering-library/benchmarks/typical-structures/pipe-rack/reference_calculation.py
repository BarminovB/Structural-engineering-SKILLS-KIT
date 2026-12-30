"""Independent reference calculation for a two-tier steel process pipe rack bent."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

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
    "sesk_pr_fem3d",
)
WIND = _load_ref(
    "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/reference_calculation.py",
    "sesk_pr_wind",
)
EC8 = _load_ref(
    "engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/reference_calculation.py",
    "sesk_pr_ec8",
)
EC3M = _load_ref(
    "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/reference_calculation.py",
    "sesk_pr_ec3m",
)

STEEL_FY_MPA = {"S235": 235.0, "S275": 275.0, "S355": 355.0}
RHO_STEEL = 7850.0
G_ACC = 9.81

PROFILES_MM = {
    "IPE240": (240.0, 120.0, 6.2, 9.8, 15.0),
    "IPE300": (300.0, 150.0, 7.1, 10.7, 15.0),
    "IPE360": (360.0, 170.0, 8.0, 12.7, 18.0),
    "HEA240": (230.0, 240.0, 7.5, 12.0, 21.0),
    "HEB240": (240.0, 240.0, 10.0, 17.0, 21.0),
    "HEB300": (300.0, 300.0, 11.0, 19.0, 27.0),
}


@dataclass(frozen=True)
class PipeRackInput:
    width_m: float
    tier1_height_m: float
    tier2_height_m: float
    bay_spacing_m: float
    column_profile: str
    beam_profile: str
    steel_grade: str
    pipe_operating_tier1_kN_m: float
    pipe_operating_tier2_kN_m: float
    pipe_hydrotest_extra_kN_m: float
    friction_coeff_mu: float
    wind_pipe_height_m: float
    wind_cf: float
    vb_0_m_s: float
    terrain_category: str
    agR_m_s2: float
    ground_type: str
    seismic_q: float = 2.0


def _validate(inp: PipeRackInput) -> None:
    if not (3.0 <= inp.width_m <= 12.0):
        raise ValueError("width_m must be within [3, 12] m")
    if not (2.5 <= inp.tier1_height_m < inp.tier2_height_m <= 14.0):
        raise ValueError("tier heights must satisfy 2.5 <= tier1 < tier2 <= 14 m")
    if not (0.0 <= inp.friction_coeff_mu <= 0.5):
        raise ValueError("friction_coeff_mu must be within [0, 0.5]")
    if inp.column_profile not in PROFILES_MM or inp.beam_profile not in PROFILES_MM:
        raise ValueError("unsupported profile")
    if inp.steel_grade not in STEEL_FY_MPA:
        raise ValueError("unsupported steel grade")


def _sec_si(name: str):
    h, b, tw, tf, r = PROFILES_MM[name]
    sec = EC3M.RolledIHSection(name, h, b, tw, tf, r)
    p = EC3M.compute_member_properties(sec)
    return sec, {
        "E": 210e9, "G": 81e9,
        "A": p.A * 1e-6, "Iy": p.Iy * 1e-12, "Iz": p.Iz * 1e-12, "J": p.It * 1e-12,
        "mass_per_length": p.A * 1e-6 * RHO_STEEL,
    }


def _build_model(inp: PipeRackInput, col_si: dict, bm_si: dict, mloads: Dict[str, list], nloads: dict | None = None, nmasses: dict | None = None) -> dict:
    W, h1, h2 = inp.width_m, inp.tier1_height_m, inp.tier2_height_m
    nodes = {"BL": [0, 0, 0], "BR": [W, 0, 0], "T1L": [0, 0, h1], "T1R": [W, 0, h1], "T2L": [0, 0, h2], "T2R": [W, 0, h2]}
    members = [
        {"id": "C1L", "i": "BL", "j": "T1L", **col_si, "loads": mloads.get("C1L", [])},
        {"id": "C1R", "i": "BR", "j": "T1R", **col_si, "loads": mloads.get("C1R", [])},
        {"id": "C2L", "i": "T1L", "j": "T2L", **col_si, "loads": mloads.get("C2L", [])},
        {"id": "C2R", "i": "T1R", "j": "T2R", **col_si, "loads": mloads.get("C2R", [])},
        {"id": "B1", "i": "T1L", "j": "T1R", **bm_si, "loads": mloads.get("B1", [])},
        {"id": "B2", "i": "T2L", "j": "T2R", **bm_si, "loads": mloads.get("B2", [])},
    ]
    supports = {
        "BL": list(FEM.DOF_NAMES), "BR": list(FEM.DOF_NAMES),
        "T1L": ["uy", "rx", "rz"], "T1R": ["uy", "rx", "rz"],
        "T2L": ["uy", "rx", "rz"], "T2R": ["uy", "rx", "rz"],
    }
    m = {"nodes": nodes, "members": members, "supports": supports}
    if nloads:
        m["nodal_loads"] = nloads
    if nmasses:
        m["nodal_masses"] = nmasses
    return m


def check_pipe_rack(inp: PipeRackInput) -> dict:
    _validate(inp)
    W, h1, h2 = inp.width_m, inp.tier1_height_m, inp.tier2_height_m
    col_sec, col_si = _sec_si(inp.column_profile)
    bm_sec, bm_si = _sec_si(inp.beam_profile)
    fy = STEEL_FY_MPA[inp.steel_grade]

    # Operating pipe line loads on transverse beams (N/m) + beam self-weight
    q1_op = inp.pipe_operating_tier1_kN_m * 1000.0 + bm_si["mass_per_length"] * G_ACC
    q2_op = inp.pipe_operating_tier2_kN_m * 1000.0 + bm_si["mass_per_length"] * G_ACC
    q1_hy = q1_op + inp.pipe_hydrotest_extra_kN_m * 1000.0
    q2_hy = q2_op + inp.pipe_hydrotest_extra_kN_m * 1000.0

    # Transverse thermal friction force at each tier (N)
    F_fric1 = inp.friction_coeff_mu * (inp.pipe_operating_tier1_kN_m * 1000.0 * W)
    F_fric2 = inp.friction_coeff_mu * (inp.pipe_operating_tier2_kN_m * 1000.0 * W)

    # Transverse wind force on pipe bundles at each tier (EN 1991-1-4 qp(z))
    qp1_Pa = WIND.compute_qp(h1, inp.vb_0_m_s, inp.terrain_category).qp_kPa * 1000.0
    qp2_Pa = WIND.compute_qp(h2, inp.vb_0_m_s, inp.terrain_category).qp_kPa * 1000.0
    F_wind1 = qp1_Pa * inp.wind_cf * inp.wind_pipe_height_m * inp.bay_spacing_m
    F_wind2 = qp2_Pa * inp.wind_cf * inp.wind_pipe_height_m * inp.bay_spacing_m

    # Seismic masses & Rayleigh fundamental period T1 (2 storeys => lambda = 1.0)
    m1 = q1_op * W / G_ACC
    m2 = q2_op * W / G_ACC
    mass_model = _build_model(
        inp, col_si, bm_si, {},
        nmasses={"T1L": [m1 / 2, 0, 0], "T1R": [m1 / 2, 0, 0], "T2L": [m2 / 2, 0, 0], "T2R": [m2 / 2, 0, 0]},
    )
    ray = FEM.rayleigh_period(mass_model, "X", g=G_ACC)
    T1_s = ray["period_s"]
    lfm = EC8.lateral_force_method(
        storey_heights_m=[h1, h2],
        storey_masses_kg=[m1, m2],
        agR_m_s2=inp.agR_m_s2,
        ground_type=inp.ground_type,
        q=inp.seismic_q,
        T1_s=T1_s,
        mode_displacements_m=[ray["displacements"]["T1L"], ray["displacements"]["T2L"]],
    )
    # Non-structural pipe-anchor appendage seismic coefficient at Tier 2 (z/H = 1.0, stiff anchor Ta/T1 = 0)
    p_ground = EC8.get_horizontal_params("Type 1", inp.ground_type)
    pipe_anchor = EC8.non_structural_element_force(
        ag_S_over_g=(inp.agR_m_s2 / G_ACC) * p_ground["S"], z_over_H=1.0, Ta_over_T1=0.0, Wa_kN=m2 * G_ACC / 1000.0, gamma_a=1.0, qa=2.0
    )

    combos = {
        "ULS_OPER_WIND": (1.35, 0.0, 1.50, 1.50 * 0.6, 0.0),
        "ULS_HYDROTEST": (1.20, 1.20, 0.0, 0.0, 0.0),
        "ULS_SEISMIC": (1.00, 0.0, 0.0, 0.0, 1.00),
        "SLS_WIND": (1.00, 0.0, 1.00, 0.0, 0.0),
    }

    out = {}
    max_col_u = max_bm_u = 0.0
    for cname, (fG, fHy, fW, fFr, fE) in combos.items():
        q1 = fG * q1_op + fHy * (q1_hy - q1_op)
        q2 = fG * q2_op + fHy * (q2_hy - q2_op)
        F1 = fW * F_wind1 + fFr * F_fric1 + fE * lfm.storey_forces_N[0]
        F2 = fW * F_wind2 + fFr * F_fric2 + fE * lfm.storey_forces_N[1]
        mloads = {
            "B1": [{"w": [0, 0, -q1], "system": "global"}],
            "B2": [{"w": [0, 0, -q2], "system": "global"}],
        }
        nloads = {"T1L": [F1, 0, 0, 0, 0, 0], "T2L": [F2, 0, 0, 0, 0, 0]}
        res = FEM.analyse_static(_build_model(inp, col_si, bm_si, mloads, nloads))
        ef = res["member_end_forces"]
        col_N = max(max(ef[m][0], -ef[m][6], 0.0) for m in ("C1L", "C1R", "C2L", "C2R")) / 1000.0
        col_M = max(max(abs(ef[m][4]), abs(ef[m][10])) for m in ("C1L", "C1R", "C2L", "C2R")) / 1000.0
        bm_M = max(
            max(abs(ef["B1"][4]), abs(ef["B1"][10]), abs(0.5 * (ef["B1"][4] - ef["B1"][10]) + q1 * W**2 / 8.0)),
            max(abs(ef["B2"][4]), abs(ef["B2"][10]), abs(0.5 * (ef["B2"][4] - ef["B2"][10]) + q2 * W**2 / 8.0)),
        ) / 1000.0

        cu = bu = None
        if cname.startswith("ULS"):
            cc = EC3M.check_member(col_sec, fy, 1, 1.5 * h1 * 1000.0, h1 * 1000.0, h1 * 1000.0, col_N, col_M, psi=-0.5)
            bc = EC3M.check_member(bm_sec, fy, 1, W * 1000.0, W * 1000.0, W * 1000.0, 0.0, bm_M, psi=-0.5)
            cu = max(cc["utilisations"]["eq_6_61"], cc["utilisations"]["eq_6_62"])
            bu = max(bc["utilisations"]["eq_6_61"], bc["utilisations"]["eq_6_62"])
            max_col_u = max(max_col_u, cu)
            max_bm_u = max(max_bm_u, bu)
        out[cname] = {
            "top_drift_mm": abs(res["displacements"]["T2L"][0]) * 1000.0,
            "col_util": cu, "beam_util": bu,
            "max_equilibrium_residual": max(abs(x) for x in res["equilibrium_residual"]),
        }

    return {
        "T1_rayleigh_s": T1_s,
        "lambda_ec8": lfm.lambda_factor,
        "seismic_Fb_kN": lfm.Fb_N / 1000.0,
        "tier2_pipe_anchor_Fa_kN": pipe_anchor["Fa_kN"],
        "max_column_util": max_col_u,
        "max_beam_util": max_bm_u,
        "sls_top_drift_mm": out["SLS_WIND"]["top_drift_mm"],
        "sls_drift_limit_mm": h2 * 1000.0 / 150.0,
        "combinations": out,
    }
