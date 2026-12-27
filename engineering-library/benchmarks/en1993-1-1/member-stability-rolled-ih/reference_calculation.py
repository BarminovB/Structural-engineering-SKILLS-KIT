"""Independent reference calculation for EN 1993-1-1:2005 member stability.

Scope: doubly symmetric rolled I/H sections with equal flanges, steel grades
S235/S275/S355, CEN recommended values (gamma_M1 = 1.0, E = 210000 MPa,
G = 81000 MPa), flexural/torsional buckling (6.3.1), lateral-torsional buckling
(6.3.2.2 and 6.3.2.3), and combined axial compression with major-axis bending
(6.3.3 and Annex B / Method 2).

Uses the Python standard library only and imports no SESK application or
third-party package.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, pi, sqrt

E_MPA = 210000.0
G_MPA = 81000.0
GAMMA_M1 = 1.0
SUPPORTED_GRADES = (235.0, 275.0, 355.0)

IMPERFECTION_ALPHA = {
    "a0": 0.13,
    "a": 0.21,
    "b": 0.34,
    "c": 0.49,
    "d": 0.76,
}

# Linear end-moment C1 table (SCI P362 Table 6.4 / NCCI SN003a-EN-EU).
C1_END_MOMENT_TABLE = (
    (-1.00, 2.76),
    (-0.75, 2.49),
    (-0.50, 2.24),
    (-0.25, 2.00),
    (0.00, 1.77),
    (0.25, 1.56),
    (0.50, 1.36),
    (0.75, 1.17),
    (1.00, 1.00),
)


@dataclass(frozen=True)
class RolledIHSection:
    """Nominal dimensions of a doubly symmetric rolled I or H section in mm."""

    name: str
    h: float
    b: float
    tw: float
    tf: float
    r: float

    def __post_init__(self) -> None:
        for field_name, val in (("h", self.h), ("b", self.b), ("tw", self.tw), ("tf", self.tf), ("r", self.r)):
            if isinstance(val, bool) or not isfinite(val):
                raise ValueError(f"{field_name} must be a finite number.")
        if self.h <= 0 or self.b <= 0 or self.tw <= 0 or self.tf <= 0 or self.r < 0:
            raise ValueError("Dimensions h, b, tw, tf must be positive and r non-negative.")
        if self.tf > 100.0:
            raise ValueError("Flange thickness tf > 100 mm is outside Table 6.2 rolled-section scope.")
        if self.h <= 2.0 * self.tf + 2.0 * self.r or self.b <= self.tw + 2.0 * self.r:
            raise ValueError("Invalid rolled I/H geometry: fillets overlap web or flange edges.")


@dataclass(frozen=True)
class MemberSectionProperties:
    A: float
    Iy: float
    Iz: float
    Wel_y: float
    Wpl_y: float
    iy: float
    iz: float
    It: float
    Iw: float


def compute_member_properties(sec: RolledIHSection) -> MemberSectionProperties:
    """Compute cross-sectional, torsional and warping properties in mm units."""
    hw = sec.h - 2.0 * sec.tf
    af = (1.0 - pi / 4.0) * sec.r ** 2
    k = (1.0 - 1.0 / (6.0 * (1.0 - pi / 4.0))) * sec.r  # exact centroid offset ~ 0.223370055 * r
    # Match exact analytical fillet second moment about its own centroid:
    # I_square(0) - I_quarter_circle(0) - af * (r - k)^2
    # Wait: keep exact analytical constants consistent with closed-form fillet geometry:
    k_exact = (1.0 - 1.0 / (6.0 * (1.0 - pi / 4.0))) * sec.r  # 1/6 / (1 - pi/4) is wrong; check!
    # Exact centroid of (square [0,r]^2 minus quarter disc centred at (r,r)):
    # Area of square = r^2, centroid (r/2, r/2).
    # Quarter disc centred at (r,r): x_c = r - 4*r/(3*pi).
    # So fillet centroid from (0,0) (the web-flange corner):
    k_fillet = (sec.r ** 3 / 2.0 - (pi * sec.r ** 2 / 4.0) * (sec.r - 4.0 * sec.r / (3.0 * pi))) / af if sec.r > 0 else 0.0
    i_square_origin = sec.r ** 4 / 3.0
    # Quarter disc about (r,r) has I_center = pi * r^4 / 16. Parallel axis to (0,0):
    d_disc_to_center = 4.0 * sec.r / (3.0 * pi)
    i_disc_center = pi * sec.r ** 4 / 16.0 - (pi * sec.r ** 2 / 4.0) * d_disc_to_center ** 2
    x_disc_origin = sec.r - d_disc_to_center
    i_disc_origin = i_disc_center + (pi * sec.r ** 2 / 4.0) * x_disc_origin ** 2
    i_fillet = (i_square_origin - i_disc_origin) - af * k_fillet ** 2 if sec.r > 0 else 0.0

    yf = hw / 2.0 - k_fillet
    zf = sec.tw / 2.0 + k_fillet
    area = 2.0 * sec.b * sec.tf + hw * sec.tw + 4.0 * af
    iy_2 = (sec.b * sec.h ** 3 - (sec.b - sec.tw) * hw ** 3) / 12.0 + 4.0 * (af * yf ** 2 + i_fillet)
    iz_2 = (2.0 * sec.tf * sec.b ** 3 + hw * sec.tw ** 3) / 12.0 + 4.0 * (af * zf ** 2 + i_fillet)
    wel_y = 2.0 * iy_2 / sec.h
    wpl_y = (sec.b * sec.h ** 2 - (sec.b - sec.tw) * hw ** 2) / 4.0 + 4.0 * af * yf
    iy = sqrt(iy_2 / area)
    iz = sqrt(iz_2 / area)

    # St. Venant torsion constant It with root-fillet junction factor (SCI P363 / Kindmann)
    alpha_t = (
        -0.042
        + 0.2204 * (sec.tw / sec.tf)
        + 0.1355 * (sec.r / sec.tf)
        - 0.0865 * (sec.r * sec.tw / (sec.tf ** 2))
        - 0.0725 * (sec.tw / sec.tf) ** 2
    )
    d_j = ((sec.tf + sec.r) ** 2 + (sec.r + 0.25 * sec.tw) * sec.tw) / (2.0 * sec.r + sec.tf)
    it = (2.0 / 3.0) * sec.b * sec.tf ** 3 + (1.0 / 3.0) * hw * sec.tw ** 3 + 2.0 * alpha_t * d_j ** 4 - 0.420 * sec.tf ** 4
    iw = iz_2 * (sec.h - sec.tf) ** 2 / 4.0

    return MemberSectionProperties(
        A=area,
        Iy=iy_2,
        Iz=iz_2,
        Wel_y=wel_y,
        Wpl_y=wpl_y,
        iy=iy,
        iz=iz,
        It=it,
        Iw=iw,
    )


def select_flexural_curves(h: float, b: float, tf: float) -> tuple[str, str]:
    """EN 1993-1-1:2005 Table 6.2 for rolled I/H sections (S235..S355)."""
    if tf > 100.0:
        raise ValueError("Flange thickness tf > 100 mm is outside scope.")
    if h / b > 1.2:
        if tf <= 40.0:
            return "a", "b"
        return "b", "c"
    return "b", "c"


def select_ltb_curve(h: float, b: float, method: str = "rolled_6_3_2_3") -> str:
    """EN 1993-1-1:2005 Table 6.5 (6.3.2.3) or Table 6.4 (6.3.2.2), CEN recommended."""
    if method == "rolled_6_3_2_3":
        return "b" if (h / b) <= 2.0 else "c"
    if method == "general_6_3_2_2":
        return "a" if (h / b) <= 2.0 else "b"
    raise ValueError(f"Unknown LTB method: {method}")


def lambda_1(fy: float) -> float:
    return pi * sqrt(E_MPA / fy)


def flexural_reduction_chi(lambda_bar: float, curve: str) -> tuple[float, float]:
    """Return (Phi, chi) to EN 1993-1-1:2005, 6.3.1.2(1)."""
    if lambda_bar < 0.0:
        raise ValueError("Non-dimensional slenderness must be non-negative.")
    alpha = IMPERFECTION_ALPHA[curve]
    phi = 0.5 * (1.0 + alpha * (lambda_bar - 0.2) + lambda_bar ** 2)
    if lambda_bar <= 0.2:
        return phi, 1.0
    chi = 1.0 / (phi + sqrt(max(0.0, phi ** 2 - lambda_bar ** 2)))
    return phi, min(1.0, chi)


def interpolate_c1(psi: float) -> float:
    """Piecewise-linear interpolation of C1 from SCI P362 Table 6.4 for -1 <= psi <= 1."""
    if not (-1.0 <= psi <= 1.0):
        raise ValueError(f"End-moment ratio psi = {psi} must lie in [-1, 1].")
    for idx in range(len(C1_END_MOMENT_TABLE) - 1):
        p0, c0 = C1_END_MOMENT_TABLE[idx]
        p1, c1 = C1_END_MOMENT_TABLE[idx + 1]
        if p0 <= psi <= p1:
            t = (psi - p0) / (p1 - p0)
            return c0 + t * (c1 - c0)
    return 1.0


def elastic_critical_moment_nmm(l_lt_mm: float, iz_mm4: float, it_mm4: float, iw_mm6: float, c1: float) -> float:
    """Elastic critical moment Mcr in Nmm for doubly symmetric section with fork supports."""
    if l_lt_mm <= 0.0:
        raise ValueError("Unbraced length L_LT must be positive when computing Mcr.")
    euler_z = (pi ** 2 * E_MPA * iz_mm4) / (l_lt_mm ** 2)
    torsion_term = (l_lt_mm ** 2 * G_MPA * it_mm4) / (pi ** 2 * E_MPA * iz_mm4)
    return c1 * euler_z * sqrt(iw_mm6 / iz_mm4 + torsion_term)


def ltb_reduction(
    lambda_bar_lt: float,
    curve: str,
    method: str = "rolled_6_3_2_3",
    psi: float | None = None,
    use_f: bool = True,
) -> dict[str, float]:
    """Compute Phi_LT, chi_LT, kc, f, chi_LT_mod to EN 1993-1-1 6.3.2.2 or 6.3.2.3."""
    alpha_lt = IMPERFECTION_ALPHA[curve]
    if method == "rolled_6_3_2_3":
        lam_0 = 0.4
        beta = 0.75
    elif method == "general_6_3_2_2":
        lam_0 = 0.2
        beta = 1.0
        use_f = False
    else:
        raise ValueError(f"Unknown LTB method: {method}")

    phi_lt = 0.5 * (1.0 + alpha_lt * (lambda_bar_lt - lam_0) + beta * lambda_bar_lt ** 2)
    if lambda_bar_lt <= lam_0:
        return {"Phi_LT": phi_lt, "chi_LT": 1.0, "kc": 1.0, "f": 1.0, "chi_LT_mod": 1.0}

    chi_lt = min(1.0, 1.0 / (phi_lt + sqrt(max(0.0, phi_lt ** 2 - beta * lambda_bar_lt ** 2))))
    if method == "rolled_6_3_2_3":
        chi_lt = min(chi_lt, 1.0 / (lambda_bar_lt ** 2))

    if not use_f or psi is None:
        return {"Phi_LT": phi_lt, "chi_LT": chi_lt, "kc": 1.0, "f": 1.0, "chi_LT_mod": chi_lt}

    if not (-1.0 <= psi <= 1.0):
        raise ValueError("psi must lie in [-1, 1].")
    kc = 1.0 / (1.33 - 0.33 * psi)
    f = min(1.0, 1.0 - 0.5 * (1.0 - kc) * (1.0 - 2.0 * (lambda_bar_lt - 0.8) ** 2))
    chi_lt_mod = min(1.0, chi_lt / f, 1.0 / (lambda_bar_lt ** 2))
    return {"Phi_LT": phi_lt, "chi_LT": chi_lt, "kc": kc, "f": f, "chi_LT_mod": chi_lt_mod}


def c_m_linear(psi: float, sway: bool = False) -> float:
    """EN 1993-1-1 Annex B Table B.3 equivalent uniform moment factor for linear end moments."""
    if sway:
        return 0.9
    if not (-1.0 <= psi <= 1.0):
        raise ValueError("psi must lie in [-1, 1].")
    return max(0.4, 0.6 + 0.4 * psi)


def annex_b_kyy(section_class: int, c_my: float, lambda_bar_y: float, n_ed_over_nb_y_rd: float) -> float:
    """EN 1993-1-1 Annex B Table B.1 / B.2 interaction factor kyy."""
    if section_class in (1, 2):
        return c_my * (1.0 + min(lambda_bar_y - 0.2, 0.8) * n_ed_over_nb_y_rd)
    if section_class == 3:
        return c_my * (1.0 + min(0.6 * lambda_bar_y, 0.6) * n_ed_over_nb_y_rd)
    raise ValueError(f"Unsupported section class {section_class}; Class 4 is out of scope.")


def annex_b_kzy_torsional(section_class: int, c_m_lt: float, lambda_bar_z: float, n_ed_over_nb_z_rd: float) -> float:
    """EN 1993-1-1 Annex B Table B.2 interaction factor kzy for torsional-susceptible I/H members."""
    if section_class in (1, 2):
        floor_term = 1.0 - (0.1 / (c_m_lt - 0.25)) * n_ed_over_nb_z_rd
        if lambda_bar_z < 0.4:
            return min(0.6 + lambda_bar_z, floor_term)
        branch_term = 1.0 - (0.1 * lambda_bar_z / (c_m_lt - 0.25)) * n_ed_over_nb_z_rd
        return max(branch_term, floor_term)
    if section_class == 3:
        floor_term = 1.0 - (0.05 / (c_m_lt - 0.25)) * n_ed_over_nb_z_rd
        branch_term = 1.0 - (0.05 * lambda_bar_z / (c_m_lt - 0.25)) * n_ed_over_nb_z_rd
        return max(branch_term, floor_term)
    raise ValueError(f"Unsupported section class {section_class}; Class 4 is out of scope.")


def check_member(
    section: RolledIHSection,
    fy: float,
    section_class: int,
    Lcr_y_mm: float,
    Lcr_z_mm: float,
    LLT_mm: float,
    N_Ed_kN: float = 0.0,
    M_y_Ed_kNm: float = 0.0,
    psi: float = 1.0,
    c1_override: float | None = None,
    ltb_method: str = "rolled_6_3_2_3",
    use_f: bool = True,
    Lcr_T_mm: float | None = None,
    props_override: dict[str, float] | None = None,
) -> dict:
    """Run the full EN 1993-1-1 member stability check and return all intermediate and final quantities."""
    if fy not in SUPPORTED_GRADES:
        raise ValueError(f"Unsupported steel grade fy = {fy} MPa; supported grades: {SUPPORTED_GRADES}.")
    if section_class not in (1, 2, 3):
        raise ValueError(f"Section class {section_class} is out of scope (only Classes 1, 2 and 3 supported).")
    if N_Ed_kN < 0.0 or M_y_Ed_kNm < 0.0:
        raise ValueError("Only non-negative N_Ed_kN (compression) and M_y_Ed_kNm are supported.")
    if Lcr_y_mm <= 0.0 or Lcr_z_mm <= 0.0 or LLT_mm < 0.0:
        raise ValueError("Lcr_y and Lcr_z must be positive and LLT non-negative.")
    if not (-1.0 <= psi <= 1.0):
        raise ValueError("End-moment ratio psi must lie in [-1, 1].")

    p = compute_member_properties(section)
    A = props_override.get("A", p.A) if props_override else p.A
    Iz = props_override.get("Iz", p.Iz) if props_override else p.Iz
    Wy = (
        props_override.get("Wy", p.Wpl_y if section_class <= 2 else p.Wel_y)
        if props_override
        else (p.Wpl_y if section_class <= 2 else p.Wel_y)
    )
    iy = props_override.get("iy", p.iy) if props_override else p.iy
    iz = props_override.get("iz", p.iz) if props_override else p.iz
    It = props_override.get("It", p.It) if props_override else p.It
    Iw = props_override.get("Iw", p.Iw) if props_override else p.Iw

    curve_y, curve_z = select_flexural_curves(section.h, section.b, section.tf)
    lam1 = lambda_1(fy)
    lam_y = (Lcr_y_mm / iy) / lam1
    lam_z = (Lcr_z_mm / iz) / lam1
    phi_y, chi_y = flexural_reduction_chi(lam_y, curve_y)
    phi_z, chi_z = flexural_reduction_chi(lam_z, curve_z)

    nb_y_rd = chi_y * A * fy / (1000.0 * GAMMA_M1)
    nb_z_rd = chi_z * A * fy / (1000.0 * GAMMA_M1)

    l_t = Lcr_T_mm if Lcr_T_mm is not None else Lcr_z_mm
    i0_sq = iy ** 2 + iz ** 2
    ncr_t_kN = (1.0 / i0_sq) * (G_MPA * It + pi ** 2 * E_MPA * Iw / (l_t ** 2)) / 1000.0
    lam_t = sqrt(A * fy / (ncr_t_kN * 1000.0))
    phi_t, chi_t = flexural_reduction_chi(lam_t, curve_z)
    nb_t_rd = chi_t * A * fy / (1000.0 * GAMMA_M1)

    curve_lt = select_ltb_curve(section.h, section.b, method=ltb_method)
    c1 = c1_override if c1_override is not None else interpolate_c1(psi)
    if LLT_mm == 0.0:
        mcr_kNm = None
        lam_lt = 0.0
        lt_data = {"Phi_LT": 0.5, "chi_LT": 1.0, "kc": 1.0, "f": 1.0, "chi_LT_mod": 1.0}
    else:
        mcr_nmm = elastic_critical_moment_nmm(LLT_mm, Iz, It, Iw, c1)
        mcr_kNm = mcr_nmm / 1.0e6
        lam_lt = sqrt(Wy * fy / mcr_nmm)
        lt_data = ltb_reduction(lam_lt, curve_lt, method=ltb_method, psi=psi, use_f=use_f)

    mb_rd = lt_data["chi_LT_mod"] * Wy * fy / (1.0e6 * GAMMA_M1)

    c_my = c_m_linear(psi)
    c_m_lt = c_my
    n_ratio_y = N_Ed_kN / nb_y_rd
    n_ratio_z = N_Ed_kN / nb_z_rd
    kyy = annex_b_kyy(section_class, c_my, lam_y, n_ratio_y)
    kzy = annex_b_kzy_torsional(section_class, c_m_lt, lam_z, n_ratio_z)

    u_ny = n_ratio_y
    u_nz = n_ratio_z
    u_ltb = M_y_Ed_kNm / mb_rd
    u_661 = u_ny + kyy * u_ltb
    u_662 = u_nz + kzy * u_ltb

    checks = {
        "flexural_y": u_ny,
        "flexural_z": u_nz,
        "ltb": u_ltb,
        "eq_6_61": u_661,
        "eq_6_62": u_662,
    }
    governing = max(checks, key=lambda k: checks[k])
    status = "pass" if checks[governing] <= 1.0 else "fail"

    return {
        "status": status,
        "governing": governing,
        "curves": {"y": curve_y, "z": curve_z, "LT": curve_lt},
        "lambda_1": lam1,
        "lambda_bar_y": lam_y,
        "Phi_y": phi_y,
        "chi_y": chi_y,
        "N_b_y_Rd_kN": nb_y_rd,
        "lambda_bar_z": lam_z,
        "Phi_z": phi_z,
        "chi_z": chi_z,
        "N_b_z_Rd_kN": nb_z_rd,
        "N_cr_T_kN": ncr_t_kN,
        "lambda_bar_T": lam_t,
        "Phi_T": phi_t,
        "chi_T": chi_t,
        "N_b_T_Rd_kN": nb_t_rd,
        "C1": c1,
        "M_cr_kNm": mcr_kNm,
        "lambda_bar_LT": lam_lt,
        **lt_data,
        "M_b_Rd_kNm": mb_rd,
        "C_my": c_my,
        "C_mLT": c_m_lt,
        "k_yy": kyy,
        "k_zy": kzy,
        "utilisations": checks,
    }
