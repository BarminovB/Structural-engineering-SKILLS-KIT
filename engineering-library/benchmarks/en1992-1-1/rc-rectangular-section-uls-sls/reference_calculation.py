"""Independent reference calculation for EN 1992-1-1:2004 reinforced concrete rectangular sections.

Scope: Table 3.1 concrete properties (C12/15 to C90/105), ULS bending and axial
compression resistance M_Rd(N_Ed) by parabola-rectangle strain compatibility
(3.1.7(1), 6.1) and rectangular stress-block flexural reinforcement design
(3.1.7(3)), ULS shear without and with vertical stirrups (6.2.2, 6.2.3),
minimum/maximum reinforcement (9.2.1.1, 9.2.2), and SLS cracked-elastic stress
and direct crack-width calculation wk (7.2, 7.3.2(3), 7.3.4).

Standard library only; zero external or SESK package imports.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log, sqrt

GAMMA_C_DEFAULT = 1.5
GAMMA_S_DEFAULT = 1.15
ALPHA_CC_CEN = 1.0
ES_MPA = 200000.0

CONCRETE_CLASSES: tuple[tuple[str, float, float], ...] = (
    ("C12/15", 12.0, 15.0),
    ("C16/20", 16.0, 20.0),
    ("C20/25", 20.0, 25.0),
    ("C25/30", 25.0, 30.0),
    ("C30/37", 30.0, 37.0),
    ("C35/45", 35.0, 45.0),
    ("C40/50", 40.0, 50.0),
    ("C45/55", 45.0, 55.0),
    ("C50/60", 50.0, 60.0),
    ("C55/67", 55.0, 67.0),
    ("C60/75", 60.0, 75.0),
    ("C70/85", 70.0, 85.0),
    ("C80/95", 80.0, 95.0),
    ("C90/105", 90.0, 105.0),
)


def _check_finite(name: str, val: float, positive: bool = True) -> None:
    if isinstance(val, bool) or not isfinite(val):
        raise ValueError(f"{name} must be a finite number.")
    if positive and val <= 0.0:
        raise ValueError(f"{name} = {val} must be positive.")


@dataclass(frozen=True)
class ConcreteProperties:
    fck: float
    fcm: float
    fctm: float
    fctk_0_05: float
    Ecm: float
    fcd: float
    eps_c2: float
    eps_cu2: float
    n_exp: float
    lambda_sb: float
    eta_sb: float
    eps_c3: float
    eps_cu3: float


def concrete_properties(
    fck: float,
    alpha_cc: float = ALPHA_CC_CEN,
    gamma_c: float = GAMMA_C_DEFAULT,
) -> ConcreteProperties:
    """Compute EN 1992-1-1 Table 3.1 and clause 3.1.6 / 3.1.7 concrete properties."""
    _check_finite("fck", fck, positive=True)
    if not (12.0 <= fck <= 90.0):
        raise ValueError(f"Concrete cylinder strength fck = {fck} MPa is outside [12, 90] MPa (Table 3.1).")
    _check_finite("alpha_cc", alpha_cc, positive=True)
    _check_finite("gamma_c", gamma_c, positive=True)

    fcm = fck + 8.0
    if fck <= 50.0:
        fctm = 0.30 * (fck ** (2.0 / 3.0))
        eps_c2 = 0.0020
        eps_cu2 = 0.0035
        n_exp = 2.0
        lambda_sb = 0.80
        eta_sb = 1.00
        eps_c3 = 0.00175
        eps_cu3 = 0.0035
    else:
        fctm = 2.12 * log(1.0 + fcm / 10.0)
        eps_c2 = (2.0 + 0.085 * ((fck - 50.0) ** 0.53)) / 1000.0
        eps_cu2 = (2.6 + 35.0 * (((90.0 - fck) / 100.0) ** 4)) / 1000.0
        n_exp = 1.4 + 23.4 * (((90.0 - fck) / 100.0) ** 4)
        lambda_sb = 0.80 - (fck - 50.0) / 400.0
        eta_sb = 1.00 - (fck - 50.0) / 200.0
        eps_c3 = (1.75 + 0.55 * ((fck - 50.0) / 40.0)) / 1000.0
        eps_cu3 = eps_cu2

    fctk_0_05 = 0.7 * fctm
    ecm = 22000.0 * ((fcm / 10.0) ** 0.3)
    fcd = alpha_cc * fck / gamma_c

    return ConcreteProperties(
        fck=fck,
        fcm=fcm,
        fctm=fctm,
        fctk_0_05=fctk_0_05,
        Ecm=ecm,
        fcd=fcd,
        eps_c2=eps_c2,
        eps_cu2=eps_cu2,
        n_exp=n_exp,
        lambda_sb=lambda_sb,
        eta_sb=eta_sb,
        eps_c3=eps_c3,
        eps_cu3=eps_cu3,
    )


def uls_moment_resistance_parabola_rect(
    b_mm: float,
    h_mm: float,
    d_mm: float,
    d2_mm: float,
    As1_mm2: float,
    As2_mm2: float,
    fck: float,
    fyk: float,
    N_Ed_kN: float = 0.0,
    alpha_cc: float = ALPHA_CC_CEN,
    gamma_c: float = GAMMA_C_DEFAULT,
    gamma_s: float = GAMMA_S_DEFAULT,
    n_strips: int = 400,
) -> dict[str, float]:
    """ULS uniaxial bending resistance M_Rd(N_Ed) about mid-height h/2 using §3.1.7(1)."""
    _check_finite("b_mm", b_mm)
    _check_finite("h_mm", h_mm)
    _check_finite("d_mm", d_mm)
    _check_finite("d2_mm", d2_mm)
    if not (0.0 < d2_mm < d_mm < h_mm):
        raise ValueError("Require 0 < d2 < d < h for rectangular cross-section.")
    if not (400.0 <= fyk <= 600.0):
        raise ValueError(f"Steel fyk = {fyk} MPa is outside [400, 600] MPa.")
    if N_Ed_kN < 0.0:
        raise ValueError("Axial tension (N_Ed_kN < 0) is out of scope.")

    cp = concrete_properties(fck, alpha_cc=alpha_cc, gamma_c=gamma_c)
    fyd = fyk / gamma_s
    n_target_n = N_Ed_kN * 1000.0
    n_max_n = cp.fcd * b_mm * h_mm + fyd * (As1_mm2 + As2_mm2)
    if n_target_n > n_max_n:
        raise ValueError(f"N_Ed = {N_Ed_kN} kN exceeds pure compression capacity {n_max_n / 1000.0:.1f} kN.")

    def sigma_c(eps: float) -> float:
        if eps <= 0.0:
            return 0.0
        if eps >= cp.eps_c2:
            return cp.fcd
        return cp.fcd * (1.0 - ((1.0 - eps / cp.eps_c2) ** cp.n_exp))

    def sigma_s(eps: float) -> float:
        return max(-fyd, min(fyd, ES_MPA * eps))

    def section_forces(x: float) -> tuple[float, float]:
        if x <= h_mm:
            def eps_at(z: float) -> float:
                return cp.eps_cu2 * (1.0 - z / x)
        else:
            z_pivot_c = (1.0 - cp.eps_c2 / cp.eps_cu2) * h_mm
            def eps_at(z: float) -> float:
                return cp.eps_c2 * (x - z) / (x - z_pivot_c)

        dz = h_mm / n_strips
        fc = 0.0
        mc = 0.0
        for i in range(n_strips):
            z = (i + 0.5) * dz
            df = sigma_c(eps_at(z)) * b_mm * dz
            fc += df
            mc += df * (0.5 * h_mm - z)
        fs2 = As2_mm2 * sigma_s(eps_at(d2_mm))
        fs1 = As1_mm2 * sigma_s(eps_at(d_mm))
        return fc + fs2 + fs1, mc + fs2 * (0.5 * h_mm - d2_mm) + fs1 * (0.5 * h_mm - d_mm)

    lo, hi = 0.5, 50.0 * h_mm
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        fn, _ = section_forces(mid)
        if fn < n_target_n:
            lo = mid
        else:
            hi = mid
    x_mm = 0.5 * (lo + hi)
    _, m_nmm = section_forces(x_mm)
    return {"x_mm": x_mm, "M_Rd_kNm": m_nmm / 1.0e6, "fcd_MPa": cp.fcd, "fyd_MPa": fyd}


def design_flexural_reinforcement_rect_block(
    b_mm: float,
    h_mm: float,
    d_mm: float,
    d2_mm: float,
    fck: float,
    fyk: float,
    M_Ed_kNm: float,
    alpha_cc: float = ALPHA_CC_CEN,
    gamma_c: float = GAMMA_C_DEFAULT,
    gamma_s: float = GAMMA_S_DEFAULT,
) -> dict[str, float]:
    """Design As1,req and As2,req for pure bending (N_Ed = 0) with §3.1.7(3) stress block."""
    _check_finite("M_Ed_kNm", M_Ed_kNm, positive=False)
    if M_Ed_kNm < 0.0:
        raise ValueError("M_Ed_kNm must be non-negative.")
    cp = concrete_properties(fck, alpha_cc=alpha_cc, gamma_c=gamma_c)
    fyd = fyk / gamma_s
    fcd_eff = cp.eta_sb * cp.fcd
    xi_lim = 0.45 if fck <= 50.0 else 0.35
    x_lim = xi_lim * d_mm
    a_lim = cp.lambda_sb * x_lim
    m_lim_nmm = fcd_eff * b_mm * a_lim * (d_mm - 0.5 * a_lim)
    m_ed_nmm = M_Ed_kNm * 1.0e6

    if m_ed_nmm <= m_lim_nmm:
        mu = m_ed_nmm / (b_mm * (d_mm ** 2) * fcd_eff)
        z = d_mm * (0.5 + sqrt(max(0.0, 0.25 - 0.5 * mu)))
        as1 = m_ed_nmm / (fyd * z) if m_ed_nmm > 0.0 else 0.0
        return {"M_Rd_lim_kNm": m_lim_nmm / 1.0e6, "As1_req_mm2": as1, "As2_req_mm2": 0.0}

    eps_s2 = cp.eps_cu3 * (1.0 - d2_mm / x_lim)
    if eps_s2 <= 0.0:
        raise ValueError("Compression reinforcement d2 lies below neutral axis x_lim.")
    sigma_s2 = min(fyd, ES_MPA * eps_s2)
    delta_m = m_ed_nmm - m_lim_nmm
    as2 = delta_m / (sigma_s2 * (d_mm - d2_mm))
    as1 = m_lim_nmm / (fyd * (d_mm - 0.5 * a_lim)) + delta_m / (fyd * (d_mm - d2_mm))
    return {"M_Rd_lim_kNm": m_lim_nmm / 1.0e6, "As1_req_mm2": as1, "As2_req_mm2": as2}


def uls_shear_check(
    bw_mm: float,
    h_mm: float,
    d_mm: float,
    Asl_mm2: float,
    fck: float,
    fyk: float,
    V_Ed_kN: float,
    N_Ed_kN: float = 0.0,
    cot_theta: float = 2.5,
    alpha_cc: float = ALPHA_CC_CEN,
    gamma_c: float = GAMMA_C_DEFAULT,
    gamma_s: float = GAMMA_S_DEFAULT,
) -> dict[str, float | bool | str]:
    """EN 1992-1-1 §6.2.2 VRd,c and §6.2.3 vertical stirrup design (Asw/s and VRd,max)."""
    _check_finite("bw_mm", bw_mm)
    _check_finite("h_mm", h_mm)
    _check_finite("d_mm", d_mm)
    if V_Ed_kN < 0.0 or N_Ed_kN < 0.0:
        raise ValueError("V_Ed_kN and compressive N_Ed_kN must be non-negative.")
    if not (1.0 <= cot_theta <= 2.5):
        raise ValueError(f"cot_theta = {cot_theta} must satisfy 1.0 <= cot_theta <= 2.5 (§6.2.3(2)).")

    cp = concrete_properties(fck, alpha_cc=alpha_cc, gamma_c=gamma_c)
    fywd = fyk / gamma_s
    c_rd_c = 0.18 / gamma_c
    k = min(2.0, 1.0 + sqrt(200.0 / d_mm))
    rho_l = min(0.02, max(0.0, Asl_mm2) / (bw_mm * d_mm))
    sigma_cp = min(0.2 * cp.fcd, (N_Ed_kN * 1000.0) / (bw_mm * h_mm))
    v_min = 0.035 * (k ** 1.5) * sqrt(fck)

    v_rd_c_1 = (c_rd_c * k * ((100.0 * rho_l * fck) ** (1.0 / 3.0)) + 0.15 * sigma_cp) * bw_mm * d_mm
    v_rd_c_2 = (v_min + 0.15 * sigma_cp) * bw_mm * d_mm
    v_rd_c_kN = max(v_rd_c_1, v_rd_c_2) / 1000.0

    z = 0.9 * d_mm
    nu_1 = 0.6 * (1.0 - fck / 250.0)
    v_rd_max_kN = (bw_mm * z * nu_1 * cp.fcd / (cot_theta + 1.0 / cot_theta)) / 1000.0
    asw_over_s_min = (0.08 * sqrt(fck) / fyk) * bw_mm

    if V_Ed_kN > v_rd_max_kN:
        status = "fail"
    else:
        status = "pass"

    asw_over_s_req = (V_Ed_kN * 1000.0) / (fywd * z * cot_theta) if V_Ed_kN > v_rd_c_kN else 0.0
    return {
        "status": status,
        "k": k,
        "rho_l": rho_l,
        "v_min_MPa": v_min,
        "V_Rd_c_kN": v_rd_c_kN,
        "z_mm": z,
        "nu_1": nu_1,
        "V_Rd_max_kN": v_rd_max_kN,
        "shear_reinforcement_required": V_Ed_kN > v_rd_c_kN,
        "Asw_over_s_calc_mm2_per_mm": (V_Ed_kN * 1000.0) / (fywd * z * cot_theta),
        "Asw_over_s_req_mm2_per_mm": asw_over_s_req,
        "Asw_over_s_min_mm2_per_mm": asw_over_s_min,
    }


def detailing_limits(b_mm: float, h_mm: float, d_mm: float, fck: float, fyk: float) -> dict[str, float]:
    """EN 1992-1-1 §9.2.1.1 longitudinal reinforcement limits."""
    cp = concrete_properties(fck)
    as_min = max(0.26 * (cp.fctm / fyk) * b_mm * d_mm, 0.0013 * b_mm * d_mm)
    as_max = 0.04 * b_mm * h_mm
    return {"As_min_mm2": as_min, "As_max_mm2": as_max}


def sls_crack_width_direct(
    b_mm: float,
    h_mm: float,
    d_mm: float,
    d2_mm: float,
    cover_c_mm: float,
    phi_s_mm: float,
    As1_mm2: float,
    As2_mm2: float,
    fck: float,
    fyk: float,
    M_SLS_kNm: float,
    N_SLS_kN: float = 0.0,
    Ec_eff_MPa: float | None = None,
    kt: float = 0.4,
    w_max_mm: float = 0.3,
) -> dict[str, float | str]:
    """EN 1992-1-1 §7.2 & §7.3.4 cracked-elastic stresses and direct crack width wk."""
    _check_finite("b_mm", b_mm)
    _check_finite("h_mm", h_mm)
    _check_finite("d_mm", d_mm)
    _check_finite("cover_c_mm", cover_c_mm)
    _check_finite("phi_s_mm", phi_s_mm)
    _check_finite("As1_mm2", As1_mm2)
    if M_SLS_kNm <= 0.0 or N_SLS_kN < 0.0:
        raise ValueError("Require M_SLS_kNm > 0 and N_SLS_kN >= 0 for cracked flexure/beam-column check.")

    cp = concrete_properties(fck)
    ec = Ec_eff_MPa if Ec_eff_MPa is not None else cp.Ecm
    _check_finite("Ec_eff_MPa", ec)
    ae = ES_MPA / ec

    m_nmm = M_SLS_kNm * 1.0e6
    n_n = N_SLS_kN * 1000.0

    def section_norm(xm: float) -> tuple[float, float]:
        f_norm = 0.5 * b_mm * (xm ** 2) + ae * As2_mm2 * (xm - d2_mm) + ae * As1_mm2 * (xm - d_mm)
        m_norm = (
            0.5 * b_mm * (xm ** 2) * (0.5 * h_mm - xm / 3.0)
            + ae * As2_mm2 * (xm - d2_mm) * (0.5 * h_mm - d2_mm)
            + ae * As1_mm2 * (xm - d_mm) * (0.5 * h_mm - d_mm)
        )
        return f_norm, m_norm

    # First find pure-bending neutral axis x0 where f_norm(x0) == 0
    lo, hi = 0.5, d_mm
    for _ in range(80):
        xm = 0.5 * (lo + hi)
        fn, _ = section_norm(xm)
        if fn < 0.0:
            lo = xm
        else:
            hi = xm
    x0 = 0.5 * (lo + hi)

    if n_n == 0.0:
        x_sls = x0
        _, mn = section_norm(x_sls)
        kappa = m_nmm / (ec * mn)
    else:
        e_mm = m_nmm / n_n
        lo, hi = x0 + 1.0e-5, d_mm - 1.0e-3
        fn_hi, mn_hi = section_norm(hi)
        if mn_hi / fn_hi > e_mm:
            raise ValueError("Entire tension reinforcement layer is in compression under N_SLS; no tension crack.")
        for _ in range(80):
            xm = 0.5 * (lo + hi)
            fn, mn = section_norm(xm)
            if mn / fn > e_mm:
                lo = xm
            else:
                hi = xm
        x_sls = 0.5 * (lo + hi)
        fn, _ = section_norm(x_sls)
        kappa = n_n / (ec * fn)

    sigma_c = ec * kappa * x_sls
    sigma_s2 = ES_MPA * kappa * (x_sls - d2_mm)
    sigma_s1 = ES_MPA * kappa * (d_mm - x_sls)

    hc_ef = min(2.5 * (h_mm - d_mm), (h_mm - x_sls) / 3.0, 0.5 * h_mm)
    rho_p_eff = As1_mm2 / (b_mm * hc_ef)
    eps_diff = max(
        0.6 * sigma_s1 / ES_MPA,
        (sigma_s1 - kt * (cp.fctm / rho_p_eff) * (1.0 + ae * rho_p_eff)) / ES_MPA,
    )
    sr_max = 3.4 * cover_c_mm + 0.8 * 0.5 * 0.425 * phi_s_mm / rho_p_eff
    wk = sr_max * eps_diff

    status = "pass" if (wk <= w_max_mm and sigma_c <= 0.6 * fck and sigma_s1 <= 0.8 * fyk) else "fail"
    return {
        "status": status,
        "alpha_e": ae,
        "x_sls_mm": x_sls,
        "sigma_c_MPa": sigma_c,
        "sigma_s2_MPa": sigma_s2,
        "sigma_s1_MPa": sigma_s1,
        "hc_ef_mm": hc_ef,
        "rho_p_eff": rho_p_eff,
        "sr_max_mm": sr_max,
        "eps_sm_minus_eps_cm": eps_diff,
        "wk_mm": wk,
    }
