"""Cross-section resistances to EN 1993-1-1:2005, clauses 6.2.3 to 6.2.10.

Resistances are returned in kN and kNm from inputs in mm, mm2, mm3 and MPa.
The partial factor gamma_M0 is the recommended value 1.0.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

GAMMA_M0 = 1.0


def n_pl_rd(A_mm2: float, fy_MPa: float) -> float:
    """Design plastic resistance to normal forces, 6.2.4(2). kN."""
    return A_mm2 * fy_MPa / GAMMA_M0 / 1000.0


def m_c_rd(
    section_class: int, Wpl_y_mm3: float, Wel_y_mm3: float, fy_MPa: float
) -> float:
    """Design resistance for bending about the major axis, 6.2.5(2). kNm.

    The plastic modulus applies to Class 1 and 2, the elastic modulus to
    Class 3.
    """
    modulus = Wpl_y_mm3 if section_class <= 2 else Wel_y_mm3
    return modulus * fy_MPa / GAMMA_M0 / 1.0e6


def v_pl_rd(Av_z_mm2: float, fy_MPa: float) -> float:
    """Design plastic shear resistance, 6.2.6(2). kN."""
    return Av_z_mm2 * fy_MPa / (sqrt(3.0) * GAMMA_M0) / 1000.0


def shear_reduction(V_Ed_kN: float, V_pl_Rd_kN: float) -> float:
    """Reduction factor rho of 6.2.8(3); zero when VEd does not exceed 0.5 Vpl,Rd."""
    if V_Ed_kN <= 0.5 * V_pl_Rd_kN:
        return 0.0
    return (2.0 * V_Ed_kN / V_pl_Rd_kN - 1.0) ** 2


def m_y_v_rd(
    Wpl_y_mm3: float, Aw_mm2: float, tw_mm: float, rho: float, fy_MPa: float
) -> float:
    """Reduced plastic moment resistance allowing for shear, 6.2.8(5). kNm."""
    return (
        Wpl_y_mm3 - rho * Aw_mm2**2 / (4.0 * tw_mm)
    ) * fy_MPa / GAMMA_M0 / 1.0e6


def n_v_rd(N_pl_Rd_kN: float, Av_z_mm2: float, A_mm2: float, rho: float) -> float:
    """Normal force resistance with the shear area at reduced strength, 6.2.10(3). kN.

    The yield strength of the shear area is (1 - rho) fy, so the resistance is
    (A - Av) fy + Av (1 - rho) fy. The standard gives no explicit expression;
    this form is the one used in the published reference example recorded in
    ``verification/metadata.json``.
    """
    return N_pl_Rd_kN * (1.0 - Av_z_mm2 / A_mm2 * rho)


@dataclass(frozen=True)
class AxialReduction:
    M_N_y_Rd_kNm: float
    n: float
    a: float
    threshold_kN: float
    applied: bool


def m_n_y_rd(
    M_res_kNm: float,
    N_Ed_kN: float,
    N_res_Rd_kN: float,
    A_mm2: float,
    b_mm: float,
    tf_mm: float,
    Aw_mm2: float,
    fy_MPa: float,
    rho: float,
) -> AxialReduction:
    """Moment resistance reduced for axial force, 6.2.9.1(4) and (5). kNm.

    ``M_res_kNm`` and ``N_res_Rd_kN`` are the resistances before the axial
    force is considered: the plastic values, or the values reduced for shear
    when rho is not zero.
    """
    n = N_Ed_kN / N_res_Rd_kN
    a = min((A_mm2 - 2.0 * b_mm * tf_mm) / A_mm2, 0.5)
    threshold = min(
        0.25 * N_res_Rd_kN,
        0.5 * Aw_mm2 * (1.0 - rho) * fy_MPa / GAMMA_M0 / 1000.0,
    )
    if N_Ed_kN <= threshold:
        return AxialReduction(M_res_kNm, n, a, threshold, False)
    reduced = M_res_kNm * (1.0 - n) / (1.0 - 0.5 * a)
    return AxialReduction(min(M_res_kNm, reduced), n, a, threshold, True)
