"""Cross-section check for rolled I/H sections to EN 1993-1-1:2005.

Scope: doubly symmetric rolled I and H sections with equal flanges, steel
grades S235, S275 and S355, recommended partial factor gamma_M0 = 1.0, design
axial compression, major-axis bending and vertical shear. The check covers
the cross-section only; member buckling, lateral-torsional buckling, shear
buckling, Class 4 effective widths, tension, minor-axis bending and biaxial
bending are outside the scope and raise ``ValueError`` where they govern.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import inf

from .classification import Classification, classify, epsilon
from .resistance import (
    GAMMA_M0,
    m_c_rd,
    m_n_y_rd,
    m_y_v_rd,
    n_pl_rd,
    n_v_rd,
    shear_reduction,
    v_pl_rd,
)
from .section import ISection, SectionProperties, properties

SUPPORTED_GRADES = (235.0, 275.0, 355.0)
ETA = 1.2


@dataclass(frozen=True)
class DesignActions:
    """Design actions on the cross-section; compression and sagging positive."""

    N_Ed_kN: float = 0.0
    M_y_Ed_kNm: float = 0.0
    V_z_Ed_kN: float = 0.0


@dataclass(frozen=True)
class CheckResult:
    section: ISection
    fy: float
    actions: DesignActions
    properties: SectionProperties
    classification: Classification
    N_pl_Rd_kN: float
    M_c_y_Rd_kNm: float
    V_pl_z_Rd_kN: float
    rho: float
    M_res_Rd_kNm: float
    N_res_Rd_kN: float
    M_N_y_Rd_kNm: float
    n: float
    a: float | None
    axial_threshold_kN: float | None
    axial_reduction_applied: bool
    utilisation_N: float
    utilisation_V: float
    utilisation_M: float
    governing: str
    status: str
    notes: tuple[str, ...]


def _ratio(action: float, resistance: float) -> float:
    if resistance <= 0.0:
        return inf if action > 0.0 else 0.0
    return action / resistance


def check_section(section: ISection, fy: float, actions: DesignActions) -> CheckResult:
    """Check the cross-section for the given design actions.

    Raises ``ValueError`` when the input is outside the supported scope.
    """
    if fy not in SUPPORTED_GRADES:
        raise ValueError(
            f"Steel grade fy = {fy} MPa is not supported; "
            f"supported grades are {SUPPORTED_GRADES}."
        )
    if min(actions.N_Ed_kN, actions.M_y_Ed_kNm, actions.V_z_Ed_kN) < 0.0:
        raise ValueError(
            "Only non-negative actions are supported: axial compression, "
            "sagging major-axis moment and vertical shear."
        )

    props = properties(section, eta=ETA)
    if section.hw / section.tw > 72.0 * epsilon(fy) / ETA:
        raise ValueError(
            "The web is susceptible to shear buckling (EN 1993-1-5); out of scope."
        )

    cls = classify(
        section,
        props,
        fy,
        N_Ed_N=actions.N_Ed_kN * 1000.0,
        M_y_Ed_Nmm=actions.M_y_Ed_kNm * 1.0e6,
    )
    if cls.section_class == 4:
        raise ValueError(
            "Class 4 cross-section: effective widths to EN 1993-1-5 are out of scope."
        )

    N_pl = n_pl_rd(props.A, fy)
    V_pl = v_pl_rd(props.Av_z, fy)
    M_c = m_c_rd(cls.section_class, props.Wpl_y, props.Wel_y, fy)
    rho = shear_reduction(actions.V_z_Ed_kN, V_pl)

    notes: list[str] = []
    if rho > 0.0:
        M_res = min(M_c, m_y_v_rd(props.Wpl_y, props.Aw, section.tw, rho, fy))
        N_res = n_v_rd(N_pl, props.Av_z, props.A, rho)
        notes.append(
            f"VEd/Vpl,Rd = {actions.V_z_Ed_kN / V_pl:.3f} > 0.5: shear reduction "
            f"rho = {rho:.3f} applied to the moment and the axial resistance (6.2.8, 6.2.10)."
        )
    else:
        M_res = M_c
        N_res = N_pl

    utilisation_V = _ratio(actions.V_z_Ed_kN, V_pl)

    if cls.section_class <= 2:
        reduction = m_n_y_rd(
            M_res,
            actions.N_Ed_kN,
            N_res,
            props.A,
            section.b,
            section.tf,
            props.Aw,
            fy,
            rho,
        )
        M_N = reduction.M_N_y_Rd_kNm
        n = reduction.n
        a: float | None = reduction.a
        threshold: float | None = reduction.threshold_kN
        axial_applied = reduction.applied
        utilisation_N = _ratio(actions.N_Ed_kN, N_res)
        utilisation_M = _ratio(actions.M_y_Ed_kNm, M_N)
        if axial_applied:
            notes.append(
                f"NEd = {actions.N_Ed_kN:.1f} kN exceeds "
                f"{threshold:.1f} kN: the moment resistance is reduced for axial "
                f"force (6.2.9.1(5), n = {n:.3f}, a = {a:.3f})."
            )
    else:
        # Class 3: the maximum longitudinal stress must not exceed fy/gamma_M0
        # (6.2.9.2). With VEd above 0.5 Vpl,Rd the reduced strength is applied
        # to the whole section, which is conservative.
        fy_red = fy * (1.0 - rho)
        sigma = (
            actions.N_Ed_kN * 1000.0 / props.A
            + actions.M_y_Ed_kNm * 1.0e6 / props.Wel_y
        )
        M_N = M_c
        n = actions.N_Ed_kN / N_pl
        a = None
        threshold = None
        axial_applied = False
        utilisation_N = _ratio(actions.N_Ed_kN, N_pl)
        utilisation_M = sigma / (fy_red / GAMMA_M0)
        notes.append(
            "Class 3 cross-section: combined stress NEd/A + My,Ed/Wel,y checked "
            "against fy/gamma_M0 (6.2.9.2)."
        )
        if rho > 0.0:
            notes.append(
                "The shear reduction is applied to the whole Class 3 stress check; "
                "6.2.10(3) reduces the strength of the shear area only."
            )

    if cls.basis == "combined":
        notes.append(
            f"Web classification under bending and axial force uses the Table 5.2 "
            f"formulas for alpha = {cls.alpha:.3f} and psi = {cls.psi:.3f}; the "
            "standard does not prescribe a single route (see limitations)."
        )
    elif cls.basis == "combined_web_fully_compressed":
        notes.append(
            f"NEd exceeds fy c tw: the web is treated as fully compressed and the "
            f"pure-compression limits are used (alpha would be {cls.alpha:.3f})."
        )

    utilisations = {
        "N": utilisation_N,
        "V": utilisation_V,
        "M": utilisation_M,
    }
    governing = max(utilisations, key=lambda key: utilisations[key])
    status = "pass" if max(utilisations.values()) <= 1.0 else "fail"

    return CheckResult(
        section=section,
        fy=fy,
        actions=actions,
        properties=props,
        classification=cls,
        N_pl_Rd_kN=N_pl,
        M_c_y_Rd_kNm=M_c,
        V_pl_z_Rd_kN=V_pl,
        rho=rho,
        M_res_Rd_kNm=M_res,
        N_res_Rd_kN=N_res,
        M_N_y_Rd_kNm=M_N,
        n=n,
        a=a,
        axial_threshold_kN=threshold,
        axial_reduction_applied=axial_applied,
        utilisation_N=utilisation_N,
        utilisation_V=utilisation_V,
        utilisation_M=utilisation_M,
        governing=governing,
        status=status,
        notes=tuple(notes),
    )
