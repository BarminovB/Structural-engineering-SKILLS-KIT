"""Independent end-to-end reference calculation for a single-span steel portal frame hangar.

Standard library only. Composes the SESK 3D frame FEM solver, EN 1991-1-4 wind
actions, EN 1991-1-3 snow load, EN 1998-1 Rayleigh seismic lateral force,
EN 1990 load combinations, and EN 1993-1-1 cross-section / stability checks.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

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
    "sesk_ref_fem3d",
)
WIND = _load_ref(
    "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/reference_calculation.py",
    "sesk_ref_wind",
)
EC8 = _load_ref(
    "engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/reference_calculation.py",
    "sesk_ref_ec8",
)
EC3M = _load_ref(
    "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/reference_calculation.py",
    "sesk_ref_ec3m",
)

STEEL_FY_MPA = {"S235": 235.0, "S275": 275.0, "S355": 355.0}
RHO_STEEL_KG_M3 = 7850.0
G_ACC = 9.81

# Nominal dimensions (h, b, tw, tf, r) in mm for standard IPE/HEA portal sections
PORTAL_SECTIONS_MM: Dict[str, tuple[float, float, float, float, float]] = {
    "IPE300": (300.0, 150.0, 7.1, 10.7, 15.0),
    "IPE360": (360.0, 170.0, 8.0, 12.7, 18.0),
    "IPE400": (400.0, 180.0, 8.6, 13.5, 21.0),
    "IPE450": (450.0, 190.0, 9.4, 14.6, 21.0),
    "IPE500": (500.0, 200.0, 10.2, 16.0, 21.0),
    "HEA300": (290.0, 300.0, 8.5, 14.0, 27.0),
    "HEB300": (300.0, 300.0, 11.0, 19.0, 27.0),
}


@dataclass(frozen=True)
class PortalHangarInput:
    span_m: float
    eaves_height_m: float
    roof_pitch_deg: float
    frame_spacing_m: float
    building_length_m: float
    base_type: str  # "pinned" or "fixed"
    column_profile: str
    rafter_profile: str
    steel_grade: str
    roof_dead_kN_m2: float
    snow_sk_kN_m2: float
    vb_0_m_s: float
    terrain_category: str
    agR_m_s2: float
    ground_type: str
    seismic_q: float = 2.0
    rafter_restraint_spacing_m: float = 2.0
    column_restraint_spacing_m: float = 2.0
    psi_2_snow: float = 0.0
    cpe_roof_windward: float = -0.7
    cpe_roof_leeward: float = -0.4


def _validate(inp: PortalHangarInput) -> None:
    if not (6.0 <= inp.span_m <= 40.0):
        raise ValueError("span_m must be within [6, 40] m")
    if not (3.0 <= inp.eaves_height_m <= 15.0):
        raise ValueError("eaves_height_m must be within [3, 15] m")
    if not (5.0 <= inp.roof_pitch_deg <= 30.0):
        raise ValueError("roof_pitch_deg must be within [5, 30] deg (EN 1991-1-3 mu1 = 0.8 range)")
    if inp.base_type not in ("pinned", "fixed"):
        raise ValueError("base_type must be 'pinned' or 'fixed'")
    if inp.column_profile not in PORTAL_SECTIONS_MM or inp.rafter_profile not in PORTAL_SECTIONS_MM:
        raise ValueError("unsupported rolled I/H profile")
    if inp.steel_grade not in STEEL_FY_MPA:
        raise ValueError("steel_grade must be S235, S275 or S355")
    if inp.frame_spacing_m <= 0 or inp.building_length_m <= 0:
        raise ValueError("frame_spacing_m and building_length_m must be positive")


def _section_to_si(name: str):
    h, b, tw, tf, r = PORTAL_SECTIONS_MM[name]
    sec = EC3M.RolledIHSection(name, h, b, tw, tf, r)
    p = EC3M.compute_member_properties(sec)
    return sec, p, {
        "E": 210e9,
        "G": 81e9,
        "A": p.A * 1e-6,
        "Iy": p.Iy * 1e-12,
        "Iz": p.Iz * 1e-12,
        "J": p.It * 1e-12,
        "mass_per_length": p.A * 1e-6 * RHO_STEEL_KG_M3,
    }


def _build_frame_model(
    inp: PortalHangarInput,
    col_si: dict,
    raf_si: dict,
    member_loads: Dict[str, List[dict]],
    nodal_loads: Dict[str, List[float]] | None = None,
    nodal_masses: Dict[str, List[float]] | None = None,
) -> dict:
    L = inp.span_m
    he = inp.eaves_height_m
    rise = 0.5 * L * math.tan(math.radians(inp.roof_pitch_deg))
    ha = he + rise

    nodes = {
        "BL": [0.0, 0.0, 0.0],
        "EL": [0.0, 0.0, he],
        "A": [0.5 * L, 0.0, ha],
        "ER": [L, 0.0, he],
        "BR": [L, 0.0, 0.0],
    }
    members = [
        {"id": "COL_L", "i": "BL", "j": "EL", **col_si, "loads": member_loads.get("COL_L", [])},
        {"id": "RAF_L", "i": "EL", "j": "A", **raf_si, "loads": member_loads.get("RAF_L", [])},
        {"id": "RAF_R", "i": "A", "j": "ER", **raf_si, "loads": member_loads.get("RAF_R", [])},
        {"id": "COL_R", "i": "BR", "j": "ER", **col_si, "loads": member_loads.get("COL_R", [])},
    ]
    base_dofs = ["ux", "uy", "uz", "rx", "rz"] if inp.base_type == "pinned" else list(FEM.DOF_NAMES)
    supports = {
        "BL": base_dofs,
        "BR": base_dofs,
        "EL": ["uy", "rx", "rz"],
        "A": ["uy", "rx", "rz"],
        "ER": ["uy", "rx", "rz"],
    }
    model = {"nodes": nodes, "members": members, "supports": supports}
    if nodal_loads:
        model["nodal_loads"] = nodal_loads
    if nodal_masses:
        model["nodal_masses"] = nodal_masses
    return model


def _member_peak_forces(mem_id: str, end_forces: List[float], L_m: float, w_local_z_N_m: float) -> dict:
    # End forces on member from nodes: [Fx_i, Fy_i, Fz_i, Mx_i, My_i, Mz_i, Fx_j, ...]
    N_comp = max(end_forces[0], -end_forces[6], 0.0)
    V_max = max(abs(end_forces[2]), abs(end_forces[8]))
    M_i = abs(end_forces[4])
    M_j = abs(end_forces[10])
    # Midspan parabolic moment check for uniform transverse load w_local_z
    M_mid = abs(0.5 * (end_forces[4] - end_forces[10]) + abs(w_local_z_N_m) * L_m**2 / 8.0)
    M_max = max(M_i, M_j, M_mid)
    return {"N_Ed_kN": N_comp / 1000.0, "V_Ed_kN": V_max / 1000.0, "M_Ed_kNm": M_max / 1000.0}


def check_portal_hangar(inp: PortalHangarInput) -> dict:
    _validate(inp)
    L = inp.span_m
    he = inp.eaves_height_m
    alpha = math.radians(inp.roof_pitch_deg)
    rise = 0.5 * L * math.tan(alpha)
    ha = he + rise
    L_raf = math.hypot(0.5 * L, rise)

    col_sec, col_p, col_si = _section_to_si(inp.column_profile)
    raf_sec, raf_p, raf_si = _section_to_si(inp.rafter_profile)
    fy = STEEL_FY_MPA[inp.steel_grade]

    # 1. Characteristic line loads on frame (N/m along member length)
    g_roof_N_m = (inp.roof_dead_kN_m2 * 1000.0) * inp.frame_spacing_m + raf_si["mass_per_length"] * G_ACC
    g_col_N_m = col_si["mass_per_length"] * G_ACC
    # EN 1991-1-3 §5.3.3: mu_1 = 0.8 for 0 <= alpha <= 30 deg; snow on horizontal projection -> cos(alpha) per sloped metre
    s_roof_N_m = 0.8 * (inp.snow_sk_kN_m2 * 1000.0) * inp.frame_spacing_m * math.cos(alpha)

    # 2. EN 1991-1-4 wind pressures at apex reference height ha
    wind_walls = WIND.check_rectangular_building_walls(
        vb_0_m_s=inp.vb_0_m_s,
        terrain_category=inp.terrain_category,
        h_m=ha,
        d_m=L,
        b_m=inp.building_length_m,
        area_m2=max(10.0, inp.frame_spacing_m * he),
    )
    qp_kPa = wind_walls["top_wind"].qp_kPa
    qp_Pa = qp_kPa * 1000.0
    cpe_D = wind_walls["zones_at_ze_h"]["D"]["cpe"]
    cpe_E = wind_walls["zones_at_ze_h"]["E"]["cpe"]
    w_col_L_N_m = (cpe_D - (-0.3)) * qp_Pa * inp.frame_spacing_m  # positive +X push (cpi = -0.3)
    w_col_R_N_m = -(cpe_E - (-0.3)) * qp_Pa * inp.frame_spacing_m  # leeward suction pulls +X
    # Roof net pressures normal to roof slope (local +z is outward-upward normal):
    # positive net suction (uplift) with cpi = +0.2
    w_raf_L_uplift_local_z = -(inp.cpe_roof_windward - 0.2) * qp_Pa * inp.frame_spacing_m
    w_raf_R_uplift_local_z = -(inp.cpe_roof_leeward - 0.2) * qp_Pa * inp.frame_spacing_m

    # 3. Seismic Rayleigh fundamental period T1 and EN 1998-1 base shear Fb (1-storey => lambda = 1.0)
    roof_seismic_mass_kg = (
        (inp.roof_dead_kN_m2 + inp.psi_2_snow * 0.8 * inp.snow_sk_kN_m2) * 1000.0 * L * inp.frame_spacing_m / G_ACC
    )
    mass_model = _build_frame_model(
        inp,
        col_si,
        raf_si,
        member_loads={},
        nodal_masses={"EL": [roof_seismic_mass_kg * 0.25, 0, 0], "A": [roof_seismic_mass_kg * 0.50, 0, 0], "ER": [roof_seismic_mass_kg * 0.25, 0, 0]},
    )
    ray = FEM.rayleigh_period(mass_model, "X", g=G_ACC)
    T1_s = ray["period_s"]
    total_seismic_mass_kg = sum(ray["masses"].values())
    lfm = EC8.lateral_force_method(
        storey_heights_m=[he],
        storey_masses_kg=[total_seismic_mass_kg],
        agR_m_s2=inp.agR_m_s2,
        ground_type=inp.ground_type,
        q=inp.seismic_q,
        T1_s=T1_s,
    )
    Fb_N = lfm.Fb_N

    # 4. Solve EN 1990 load combinations
    combos = {
        "ULS_GRAV": (1.35, 1.50, 0.0, 0.0),
        "ULS_GRAV_WIND": (1.35, 1.50, 1.50 * 0.6, 0.0),
        "ULS_WIND_DOM": (1.35, 1.50 * 0.5, 1.50, 0.0),
        "ULS_UPLIFT": (1.00, 0.0, 1.50, 0.0),
        "ULS_SEISMIC": (1.00, inp.psi_2_snow, 0.0, 1.0),
        "SLS_GRAV": (1.00, 1.00, 0.0, 0.0),
        "SLS_WIND": (1.00, 0.0, 1.00, 0.0),
    }

    combo_results = {}
    max_col_util = 0.0
    max_raf_util = 0.0
    gov_col_combo = ""
    gov_raf_combo = ""

    for cname, (fG, fS, fW, fE) in combos.items():
        mloads = {
            "COL_L": [{"w": [fW * w_col_L_N_m, 0.0, -fG * g_col_N_m], "system": "global"}],
            "COL_R": [{"w": [fW * w_col_R_N_m, 0.0, -fG * g_col_N_m], "system": "global"}],
            "RAF_L": [
                {"w": [0.0, 0.0, -(fG * g_roof_N_m + fS * s_roof_N_m)], "system": "global"},
                {"w": [0.0, 0.0, fW * w_raf_L_uplift_local_z], "system": "local"},
            ],
            "RAF_R": [
                {"w": [0.0, 0.0, -(fG * g_roof_N_m + fS * s_roof_N_m)], "system": "global"},
                {"w": [0.0, 0.0, fW * w_raf_R_uplift_local_z], "system": "local"},
            ],
        }
        nloads = {"EL": [0.5 * fE * Fb_N, 0, 0, 0, 0, 0], "ER": [0.5 * fE * Fb_N, 0, 0, 0, 0, 0]} if fE > 0 else None
        res = FEM.analyse_static(_build_frame_model(inp, col_si, raf_si, mloads, nodal_loads=nloads))

        w_raf_L_z = -(fG * g_roof_N_m + fS * s_roof_N_m) * math.cos(alpha) + fW * w_raf_L_uplift_local_z
        w_raf_R_z = -(fG * g_roof_N_m + fS * s_roof_N_m) * math.cos(alpha) + fW * w_raf_R_uplift_local_z
        col_L = _member_peak_forces("COL_L", res["member_end_forces"]["COL_L"], he, fW * w_col_L_N_m)
        col_R = _member_peak_forces("COL_R", res["member_end_forces"]["COL_R"], he, fW * w_col_R_N_m)
        raf_L = _member_peak_forces("RAF_L", res["member_end_forces"]["RAF_L"], L_raf, w_raf_L_z)
        raf_R = _member_peak_forces("RAF_R", res["member_end_forces"]["RAF_R"], L_raf, w_raf_R_z)

        col_peak = {k: max(col_L[k], col_R[k]) for k in col_L}
        raf_peak = {k: max(raf_L[k], raf_R[k]) for k in raf_L}

        # EC3 member stability checks for ULS combinations
        col_util = raf_util = None
        if cname.startswith("ULS"):
            Lcr_y_col = (2.0 if inp.base_type == "pinned" else 1.5) * he * 1000.0
            c_chk = EC3M.check_member(
                section=col_sec,
                fy=fy,
                section_class=1,
                Lcr_y_mm=Lcr_y_col,
                Lcr_z_mm=inp.column_restraint_spacing_m * 1000.0,
                LLT_mm=inp.column_restraint_spacing_m * 1000.0,
                N_Ed_kN=col_peak["N_Ed_kN"],
                M_y_Ed_kNm=col_peak["M_Ed_kNm"],
                psi=0.0 if inp.base_type == "pinned" else -0.5,
            )
            r_chk = EC3M.check_member(
                section=raf_sec,
                fy=fy,
                section_class=1,
                Lcr_y_mm=L_raf * 1000.0,
                Lcr_z_mm=inp.rafter_restraint_spacing_m * 1000.0,
                LLT_mm=inp.rafter_restraint_spacing_m * 1000.0,
                N_Ed_kN=raf_peak["N_Ed_kN"],
                M_y_Ed_kNm=raf_peak["M_Ed_kNm"],
                psi=-0.5,
            )
            col_util = max(c_chk["utilisations"]["eq_6_61"], c_chk["utilisations"]["eq_6_62"])
            raf_util = max(r_chk["utilisations"]["eq_6_61"], r_chk["utilisations"]["eq_6_62"])
            if col_util > max_col_util:
                max_col_util, gov_col_combo = col_util, cname
            if raf_util > max_raf_util:
                max_raf_util, gov_raf_combo = raf_util, cname

        combo_results[cname] = {
            "col_peak": col_peak,
            "raf_peak": raf_peak,
            "col_util": col_util,
            "raf_util": raf_util,
            "eaves_sway_mm": max(abs(res["displacements"]["EL"][0]), abs(res["displacements"]["ER"][0])) * 1000.0,
            "apex_deflection_mm": abs(res["displacements"]["A"][2]) * 1000.0,
            "max_equilibrium_residual": max(abs(v) for v in res["equilibrium_residual"]),
        }

    sls_apex_mm = combo_results["SLS_GRAV"]["apex_deflection_mm"]
    sls_sway_mm = combo_results["SLS_WIND"]["eaves_sway_mm"]
    apex_limit_mm = (L * 1000.0) / 200.0
    sway_limit_mm = (he * 1000.0) / 150.0

    return {
        "geometry": {"span_m": L, "eaves_height_m": he, "apex_height_m": ha, "rafter_length_m": L_raf},
        "actions": {"qp_max_kPa": qp_kPa, "T1_rayleigh_s": T1_s, "seismic_Fb_kN": Fb_N / 1000.0, "lambda_ec8": lfm.lambda_factor},
        "governing_uls": {
            "column_utilisation": max_col_util,
            "column_combo": gov_col_combo,
            "rafter_utilisation": max_raf_util,
            "rafter_combo": gov_raf_combo,
        },
        "sls": {
            "apex_deflection_mm": sls_apex_mm,
            "apex_limit_mm": apex_limit_mm,
            "apex_ratio": sls_apex_mm / apex_limit_mm,
            "eaves_sway_mm": sls_sway_mm,
            "sway_limit_mm": sway_limit_mm,
            "sway_ratio": sls_sway_mm / sway_limit_mm,
        },
        "combinations": combo_results,
    }
