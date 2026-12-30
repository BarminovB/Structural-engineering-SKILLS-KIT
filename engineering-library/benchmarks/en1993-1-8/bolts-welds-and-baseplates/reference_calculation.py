"""Independent EN 1993-1-8:2005 steel connections reference solver (SESK).

Covers Table 3.4 bolt shear/bearing/tension/interaction, §4.5.3 fillet welds
(directional and simplified methods), and §6.2.5 column baseplate compression
using CEN recommended partial factors (gamma_M0 = 1.0, gamma_M2 = 1.25).
"""

from __future__ import annotations

import math

GAMMA_M0 = 1.00
GAMMA_M2 = 1.25
GAMMA_C = 1.50

# EN 1993-1-8 Table 3.1: bolt grades (fyb, fub in MPa) and alpha_v (shear plane through threads)
BOLT_GRADES = {
    "4.6": {"fyb": 240.0, "fub": 400.0, "alpha_v": 0.6},
    "5.6": {"fyb": 300.0, "fub": 500.0, "alpha_v": 0.6},
    "8.8": {"fyb": 640.0, "fub": 800.0, "alpha_v": 0.6},
    "10.9": {"fyb": 900.0, "fub": 1000.0, "alpha_v": 0.5},
}

# Standard ISO metric bolts: nominal d (mm), tensile stress area As (mm2), standard hole d0 (mm)
METRIC_BOLTS = {
    "M12": {"d": 12.0, "As": 84.3, "d0": 13.0},
    "M16": {"d": 16.0, "As": 157.0, "d0": 18.0},
    "M20": {"d": 20.0, "As": 245.0, "d0": 22.0},
    "M24": {"d": 24.0, "As": 353.0, "d0": 26.0},
    "M27": {"d": 27.0, "As": 459.0, "d0": 30.0},
    "M30": {"d": 30.0, "As": 561.0, "d0": 33.0},
}

# EN 1993-1-8 Table 4.1: steel grades (fy, fu in MPa, weld correlation beta_w)
STEEL_WELD_DATA = {
    "S235": {"fy": 235.0, "fu": 360.0, "beta_w": 0.80},
    "S275": {"fy": 275.0, "fu": 430.0, "beta_w": 0.85},
    "S355": {"fy": 355.0, "fu": 510.0, "beta_w": 0.90},
}


def check_bolt_table_3_4(
    bolt_size: str,
    bolt_grade: str,
    plate_grade: str,
    t_plate_mm: float,
    e1_mm: float,
    e2_mm: float,
    p1_mm: float | None = None,
    p2_mm: float | None = None,
    Fv_Ed_kN: float = 0.0,
    Ft_Ed_kN: float = 0.0,
    n_shear_planes: int = 1,
    shear_in_shank: bool = False,
) -> dict:
    """EN 1993-1-8:2005 Table 3.4 single-bolt shear, bearing, tension and interaction check."""
    if bolt_size not in METRIC_BOLTS:
        raise ValueError(f"unsupported bolt_size: {bolt_size}")
    if bolt_grade not in BOLT_GRADES:
        raise ValueError(f"unsupported bolt_grade: {bolt_grade}")
    if plate_grade not in STEEL_WELD_DATA:
        raise ValueError(f"unsupported plate_grade: {plate_grade}")
    if t_plate_mm <= 0 or n_shear_planes < 1 or Fv_Ed_kN < 0 or Ft_Ed_kN < 0:
        raise ValueError("invalid geometry or negative bolt forces")

    b = METRIC_BOLTS[bolt_size]
    g = BOLT_GRADES[bolt_grade]
    st = STEEL_WELD_DATA[plate_grade]
    d, As, d0 = b["d"], b["As"], b["d0"]

    # Minimum spacing / edge distance checks (Table 3.3)
    if e1_mm < 1.2 * d0 or e2_mm < 1.2 * d0:
        raise ValueError("edge distance e1 or e2 violates Table 3.3 minimum 1.2 * d0")
    if p1_mm is not None and p1_mm < 2.2 * d0:
        raise ValueError("pitch p1 violates Table 3.3 minimum 2.2 * d0")
    if p2_mm is not None and p2_mm < 2.4 * d0:
        raise ValueError("gauge p2 violates Table 3.3 minimum 2.4 * d0")

    # 1. Shear resistance Fv,Rd (per bolt across n_shear_planes)
    A_shear = (math.pi * d**2 / 4.0) if shear_in_shank else As
    alpha_v = 0.6 if shear_in_shank else g["alpha_v"]
    Fv_Rd_kN = n_shear_planes * alpha_v * g["fub"] * A_shear / (GAMMA_M2 * 1000.0)

    # 2. Bearing resistance Fb,Rd
    alpha_d_list = [e1_mm / (3.0 * d0)]
    if p1_mm is not None:
        alpha_d_list.append(p1_mm / (3.0 * d0) - 0.25)
    alpha_b = min(*alpha_d_list, g["fub"] / st["fu"], 1.0)
    k1_list = [2.8 * e2_mm / d0 - 1.7, 2.5]
    if p2_mm is not None:
        k1_list.append(1.4 * p2_mm / d0 - 1.7)
    k1 = min(k1_list)
    if k1 <= 0 or alpha_b <= 0:
        raise ValueError("invalid bearing geometry producing non-positive k1 or alpha_b")
    Fb_Rd_kN = k1 * alpha_b * st["fu"] * d * t_plate_mm / (GAMMA_M2 * 1000.0)

    # 3. Tension resistance Ft,Rd (k2 = 0.9 for non-countersunk bolts)
    Ft_Rd_kN = 0.9 * g["fub"] * As / (GAMMA_M2 * 1000.0)

    u_shear = Fv_Ed_kN / Fv_Rd_kN
    u_bearing = Fv_Ed_kN / Fb_Rd_kN
    u_tension = Ft_Ed_kN / Ft_Rd_kN
    u_interaction = (Fv_Ed_kN / Fv_Rd_kN) + (Ft_Ed_kN / (1.4 * Ft_Rd_kN)) if (Fv_Ed_kN > 0 and Ft_Ed_kN > 0) else max(u_shear, u_tension)

    return {
        "Fv_Rd_kN": Fv_Rd_kN,
        "Fb_Rd_kN": Fb_Rd_kN,
        "Ft_Rd_kN": Ft_Rd_kN,
        "alpha_b": alpha_b,
        "k1": k1,
        "util_shear": u_shear,
        "util_bearing": u_bearing,
        "util_tension": u_tension,
        "util_interaction": u_interaction,
        "governing_util": max(u_shear, u_bearing, u_tension, u_interaction),
    }


def check_fillet_weld(
    steel_grade: str,
    throat_a_mm: float,
    length_l_mm: float,
    sigma_perp_MPa: float,
    tau_perp_MPa: float,
    tau_par_MPa: float,
) -> dict:
    """EN 1993-1-8:2005 §4.5.3.2 directional method + §4.5.3.3 simplified design strength."""
    if steel_grade not in STEEL_WELD_DATA:
        raise ValueError(f"unsupported steel_grade: {steel_grade}")
    if throat_a_mm < 3.0 or length_l_mm <= 0.0:
        raise ValueError("fillet weld throat a must be >= 3.0 mm (§4.5.2) and length positive")
    st = STEEL_WELD_DATA[steel_grade]
    fu, bw = st["fu"], st["beta_w"]
    fvw_d = (fu / math.sqrt(3.0)) / (bw * GAMMA_M2)
    Fw_Rd_per_mm_N = fvw_d * throat_a_mm

    vm_stress = math.sqrt(sigma_perp_MPa**2 + 3.0 * (tau_perp_MPa**2 + tau_par_MPa**2))
    limit_vm = fu / (bw * GAMMA_M2)
    limit_norm = 0.9 * fu / GAMMA_M2
    u_vm = vm_stress / limit_vm
    u_norm = abs(sigma_perp_MPa) / limit_norm
    return {
        "fvw_d_MPa": fvw_d,
        "Fw_Rd_kN_per_m": Fw_Rd_per_mm_N,
        "total_simplified_Rd_kN": Fw_Rd_per_mm_N * length_l_mm / 1000.0,
        "directional_vm_MPa": vm_stress,
        "limit_vm_MPa": limit_vm,
        "limit_norm_MPa": limit_norm,
        "util_directional": max(u_vm, u_norm),
    }


def check_baseplate_compression(
    h_col_mm: float,
    b_col_mm: float,
    tf_mm: float,
    tw_mm: float,
    plate_hp_mm: float,
    plate_bp_mm: float,
    tp_mm: float,
    plate_grade: str,
    fck_MPa: float,
    N_Ed_kN: float,
    alpha_cc: float = 1.0,
    beta_j: float = 2.0 / 3.0,
) -> dict:
    """EN 1993-1-8:2005 §6.2.5 equivalent rigid-plate concentric compression check."""
    if plate_grade not in STEEL_WELD_DATA:
        raise ValueError(f"unsupported plate_grade: {plate_grade}")
    if plate_hp_mm < h_col_mm or plate_bp_mm < b_col_mm or tp_mm <= 0 or N_Ed_kN < 0 or fck_MPa <= 0:
        raise ValueError("invalid baseplate geometry or negative load")
    fy = STEEL_WELD_DATA[plate_grade]["fy"]
    fcd = alpha_cc * fck_MPa / GAMMA_C
    fjd = beta_j * fcd
    c_mm = tp_mm * math.sqrt(fy / (3.0 * fjd * GAMMA_M0))

    # Effective bearing strips bounded by actual plate edges (no overlap double-counting)
    cx_out = min(c_mm, (plate_hp_mm - h_col_mm) / 2.0)
    cy_out = min(c_mm, (plate_bp_mm - b_col_mm) / 2.0)
    flange_w = b_col_mm + 2.0 * cy_out
    flange_h_eff = min(tf_mm + cx_out + c_mm, plate_hp_mm / 2.0)
    A_flanges = 2.0 * flange_w * flange_h_eff
    clear_web_h = max(h_col_mm - 2.0 * tf_mm - 2.0 * c_mm, 0.0)
    web_w_eff = min(tw_mm + 2.0 * c_mm, flange_w)
    A_eff_mm2 = min(A_flanges + clear_web_h * web_w_eff, plate_hp_mm * plate_bp_mm)

    Nj_Rd_kN = fjd * A_eff_mm2 / 1000.0
    return {
        "fjd_MPa": fjd,
        "c_eff_mm": c_mm,
        "A_eff_mm2": A_eff_mm2,
        "Nj_Rd_kN": Nj_Rd_kN,
        "util_compression": N_Ed_kN / Nj_Rd_kN,
    }
