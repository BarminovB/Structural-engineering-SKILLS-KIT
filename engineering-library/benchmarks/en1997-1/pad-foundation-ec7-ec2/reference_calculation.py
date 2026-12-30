"""Independent EN 1997-1:2004 (Annex D) + EN 1992-1-1:2004 (§6.4.4) pad foundation reference solver."""

from __future__ import annotations

import math
from dataclasses import dataclass

GAMMA_C = 1.50
GAMMA_S = 1.15
GAMMA_CONCRETE_KN_M3 = 25.0


@dataclass(frozen=True)
class PadFoundationInput:
    B_m: float
    L_m: float
    h_m: float
    embedment_D_m: float
    cx_m: float
    cy_m: float
    V_col_Ed_kN: float
    H_Ed_kN: float
    M_B_Ed_kNm: float
    M_L_Ed_kNm: float
    soil_mode: str  # "drained" or "undrained"
    gamma_soil_kN_m3: float
    phi_k_deg: float = 30.0
    c_k_kPa: float = 0.0
    cu_k_kPa: float = 0.0
    gamma_phi: float = 1.0
    gamma_c_soil: float = 1.0
    gamma_cu: float = 1.0
    gamma_Rv: float = 1.40
    gamma_Rh: float = 1.10
    fck_MPa: float = 30.0
    fyk_MPa: float = 500.0
    cover_mm: float = 50.0
    bar_dia_mm: float = 16.0
    rho_l_provided: float = 0.0025


def _validate(inp: PadFoundationInput) -> None:
    for name in ("B_m", "L_m", "h_m", "cx_m", "cy_m", "V_col_Ed_kN", "gamma_soil_kN_m3"):
        val = getattr(inp, name)
        if isinstance(val, bool) or not math.isfinite(val) or val <= 0.0:
            raise ValueError(f"{name} must be positive")
    if inp.B_m > inp.L_m:
        raise ValueError("B_m must be <= L_m (B is the shorter footing side)")
    if inp.cx_m >= inp.B_m or inp.cy_m >= inp.L_m:
        raise ValueError("column dimensions must be smaller than footing plan dimensions")
    if inp.embedment_D_m < 0.0:
        raise ValueError("embedment_D_m must be non-negative")
    if inp.soil_mode not in ("drained", "undrained"):
        raise ValueError("soil_mode must be 'drained' or 'undrained'")
    if inp.soil_mode == "drained" and not (0.0 < inp.phi_k_deg <= 45.0):
        raise ValueError("phi_k_deg must be within (0, 45] deg for drained analysis")
    if inp.soil_mode == "undrained" and inp.cu_k_kPa <= 0.0:
        raise ValueError("cu_k_kPa must be positive for undrained analysis")
    if inp.H_Ed_kN < 0.0:
        raise ValueError("H_Ed_kN must be non-negative")


def drained_bearing_factors(phi_d_rad: float) -> dict[str, float]:
    """EN 1997-1:2004 Annex D.4 bearing capacity factors Nq, Nc, Ngamma."""
    t = math.tan(phi_d_rad)
    Nq = math.exp(math.pi * t) * (math.tan(math.pi / 4.0 + phi_d_rad / 2.0) ** 2)
    Nc = (Nq - 1.0) / t if phi_d_rad > 1e-12 else math.pi + 2.0
    Ngamma = 2.0 * (Nq - 1.0) * t
    return {"Nq": Nq, "Nc": Nc, "Ngamma": Ngamma}


def check_pad_foundation(inp: PadFoundationInput) -> dict:
    _validate(inp)
    # Include footing self-weight (1.35 * gamma_c * B * L * h) in geotechnical V_Ed
    W_footing_kN = GAMMA_CONCRETE_KN_M3 * inp.B_m * inp.L_m * inp.h_m
    V_geo_kN = inp.V_col_Ed_kN + 1.35 * W_footing_kN

    # Eccentricity & Meyerhof effective area (EN 1997-1 §6.5.4)
    eB = abs(inp.M_B_Ed_kNm) / V_geo_kN
    eL = abs(inp.M_L_Ed_kNm) / V_geo_kN
    if eB >= inp.B_m / 3.0 or eL >= inp.L_m / 3.0:
        raise ValueError(f"eccentricity exceeds B/3 or L/3 limit (eB={eB:.3f} m, eL={eL:.3f} m)")
    B_eff = inp.B_m - 2.0 * eB
    L_eff = inp.L_m - 2.0 * eL
    A_eff = B_eff * L_eff
    q_Ed_kPa = V_geo_kN / A_eff
    q_overburden_kPa = inp.gamma_soil_kN_m3 * inp.embedment_D_m

    if inp.soil_mode == "drained":
        phi_d = math.atan(math.tan(math.radians(inp.phi_k_deg)) / inp.gamma_phi)
        c_d = inp.c_k_kPa / inp.gamma_c_soil
        fac = drained_bearing_factors(phi_d)
        Nq, Nc, Ngamma = fac["Nq"], fac["Nc"], fac["Ngamma"]
        ratio = B_eff / L_eff
        sq = 1.0 + ratio * math.sin(phi_d)
        sgamma = 1.0 - 0.3 * ratio
        sc = (sq * Nq - 1.0) / (Nq - 1.0)
        # Inclination factors for H parallel to B' (Annex D.4)
        m_B = (2.0 + ratio) / (1.0 + ratio)
        denom = V_geo_kN + A_eff * c_d / math.tan(phi_d)
        if inp.H_Ed_kN >= denom:
            raise ValueError("horizontal load H_Ed exceeds drained inclination denominator")
        base_i = 1.0 - inp.H_Ed_kN / denom
        iq = base_i ** m_B
        igamma = base_i ** (m_B + 1.0)
        ic = iq - (1.0 - iq) / (Nc * math.tan(phi_d))
        r_over_A = c_d * Nc * sc * ic + q_overburden_kPa * Nq * sq * iq + 0.5 * inp.gamma_soil_kN_m3 * B_eff * Ngamma * sgamma * igamma
        R_v_d_kN = (r_over_A * A_eff) / inp.gamma_Rv
        # Sliding resistance (EN 1997-1 §6.5.3, cast-in-situ delta_d = phi_d)
        R_h_d_kN = (V_geo_kN * math.tan(phi_d)) / inp.gamma_Rh
    else:
        cu_d = inp.cu_k_kPa / inp.gamma_cu
        if inp.H_Ed_kN > A_eff * cu_d:
            raise ValueError("horizontal load H_Ed exceeds A' * cu_d")
        sc = 1.0 + 0.2 * (B_eff / L_eff)
        ic = 0.5 * (1.0 + math.sqrt(1.0 - inp.H_Ed_kN / (A_eff * cu_d)))
        r_over_A = (math.pi + 2.0) * cu_d * sc * ic + q_overburden_kPa
        R_v_d_kN = (r_over_A * A_eff) / inp.gamma_Rv
        R_h_d_kN = min((A_eff * cu_d) / inp.gamma_Rh, 0.4 * V_geo_kN)

    util_bearing = V_geo_kN / R_v_d_kN
    util_sliding = inp.H_Ed_kN / R_h_d_kN if R_h_d_kN > 0 else float("inf")

    # Structural RC checks (EN 1992-1-1): net bearing pressure from column ULS load
    q_net_kPa = inp.V_col_Ed_kN / A_eff
    d_mm = inp.h_m * 1000.0 - inp.cover_mm - inp.bar_dia_mm
    if d_mm <= 100.0:
        raise ValueError("effective depth d_mm must exceed 100 mm")
    d_m = d_mm / 1000.0

    # 1. Cantilever bending at column face (governing direction)
    a_cant = max((inp.B_m - inp.cx_m) / 2.0, (inp.L_m - inp.cy_m) / 2.0)
    b_strip_mm = (inp.L_m if (inp.B_m - inp.cx_m) >= (inp.L_m - inp.cy_m) else inp.B_m) * 1000.0
    M_cant_kNm = 0.5 * q_net_kPa * (b_strip_mm / 1000.0) * a_cant**2
    fcd = inp.fck_MPa / GAMMA_C
    fyd = inp.fyk_MPa / GAMMA_S
    K_flex = (M_cant_kNm * 1e6) / (b_strip_mm * d_mm**2 * fcd)
    if K_flex > 0.25:
        raise ValueError("footing flexural compression block exceeds balanced limit; increase thickness h_m")
    z_mm = min(0.5 * d_mm * (1.0 + math.sqrt(1.0 - 2.0 * K_flex)), 0.95 * d_mm)
    As_req_mm2 = (M_cant_kNm * 1e6) / (fyd * z_mm)
    As_prov_mm2 = inp.rho_l_provided * b_strip_mm * d_mm
    util_flexure = As_req_mm2 / As_prov_mm2

    # 2. Punching shear search across control perimeters a in [0.25d, 2.0d] (EN 1992-1-1 §6.4.4(2), eq. 6.50)
    k_size = min(1.0 + math.sqrt(200.0 / d_mm), 2.0)
    rho_eff = min(inp.rho_l_provided, 0.02)
    v_min = 0.035 * (k_size ** 1.5) * math.sqrt(inp.fck_MPa)
    v_rdc_base = max((0.18 / GAMMA_C) * k_size * ((100.0 * rho_eff * inp.fck_MPa) ** (1.0 / 3.0)), v_min)

    max_punch_util = 0.0
    gov_a_over_d = 2.0
    max_a_avail = min((inp.B_m - inp.cx_m) / 2.0, (inp.L_m - inp.cy_m) / 2.0)
    for step in range(5, 41):
        a_m = (step / 20.0) * d_m
        if a_m > max_a_avail:
            break
        u_m = 2.0 * (inp.cx_m + inp.cy_m) + 2.0 * math.pi * a_m
        A_in_m2 = inp.cx_m * inp.cy_m + 2.0 * (inp.cx_m + inp.cy_m) * a_m + math.pi * a_m**2
        V_red_kN = max(inp.V_col_Ed_kN - q_net_kPa * A_in_m2, 0.0)
        v_Ed_MPa = (V_red_kN * 1000.0) / (u_m * 1000.0 * d_mm)
        v_Rd_MPa = v_rdc_base * (2.0 * d_m / a_m)
        u_ratio = v_Ed_MPa / v_Rd_MPa
        if u_ratio > max_punch_util:
            max_punch_util = u_ratio
            gov_a_over_d = a_m / d_m

    return {
        "V_geo_kN": V_geo_kN,
        "eB_m": eB,
        "eL_m": eL,
        "B_eff_m": B_eff,
        "L_eff_m": L_eff,
        "q_Ed_kPa": q_Ed_kPa,
        "R_v_d_kN": R_v_d_kN,
        "R_h_d_kN": R_h_d_kN,
        "util_bearing": util_bearing,
        "util_sliding": util_sliding,
        "M_cant_kNm": M_cant_kNm,
        "As_req_mm2": As_req_mm2,
        "util_flexure": util_flexure,
        "util_punching": max_punch_util,
        "governing_punch_a_over_d": gov_a_over_d,
    }
