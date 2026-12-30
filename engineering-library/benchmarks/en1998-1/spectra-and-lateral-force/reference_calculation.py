"""Independent EN 1998-1:2004 seismic actions and lateral force reference solver (SESK).

Standard library only. Implements CEN recommended values (no National Annex)
for horizontal and vertical elastic response spectra (3.2.2.2, 3.2.2.3),
horizontal design spectrum (3.2.2.5), fundamental period estimation (4.3.3.2.2),
Lateral Force Method base shear and storey distribution (4.3.3.2), accidental
torsion (4.3.2, 4.3.3.2.4) and non-structural appendage forces (4.3.5.2).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Sequence

G_DEFAULT = 9.81
BETA_CEN = 0.20

# EN 1998-1:2004 Table 3.2 (Type 1) and Table 3.3 (Type 2) — CEN recommended
HORIZONTAL_SPECTRUM_TABLES: Dict[str, Dict[str, Dict[str, float]]] = {
    "Type 1": {
        "A": {"S": 1.00, "TB": 0.15, "TC": 0.40, "TD": 2.00},
        "B": {"S": 1.20, "TB": 0.15, "TC": 0.50, "TD": 2.00},
        "C": {"S": 1.15, "TB": 0.20, "TC": 0.60, "TD": 2.00},
        "D": {"S": 1.35, "TB": 0.20, "TC": 0.80, "TD": 2.00},
        "E": {"S": 1.40, "TB": 0.15, "TC": 0.50, "TD": 2.00},
    },
    "Type 2": {
        "A": {"S": 1.00, "TB": 0.05, "TC": 0.25, "TD": 1.20},
        "B": {"S": 1.35, "TB": 0.05, "TC": 0.25, "TD": 1.20},
        "C": {"S": 1.50, "TB": 0.10, "TC": 0.25, "TD": 1.20},
        "D": {"S": 1.80, "TB": 0.10, "TC": 0.30, "TD": 1.20},
        "E": {"S": 1.60, "TB": 0.05, "TC": 0.25, "TD": 1.20},
    },
}

# EN 1998-1:2004 Table 3.4 — vertical elastic spectrum parameters (CEN recommended)
VERTICAL_SPECTRUM_TABLE: Dict[str, Dict[str, float]] = {
    "Type 1": {"avg_over_ag": 0.90, "TB": 0.05, "TC": 0.15, "TD": 1.00},
    "Type 2": {"avg_over_ag": 0.45, "TB": 0.05, "TC": 0.15, "TD": 1.00},
}

# EN 1998-1:2004 §4.2.5 — CEN recommended importance factors for buildings
IMPORTANCE_FACTORS_CEN: Dict[str, float] = {
    "I": 0.8,
    "II": 1.0,
    "III": 1.2,
    "IV": 1.4,
}

# EN 1998-1:2004 §4.3.3.2.2(3) — empirical period coefficients Ct (H <= 40 m)
PERIOD_CT_VALUES: Dict[str, float] = {
    "steel_moment_frame": 0.085,
    "concrete_moment_frame": 0.075,
    "eccentrically_braced_steel": 0.075,
    "other": 0.050,
}


def _check_finite(name: str, value: float, allow_zero: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    val = float(value)
    if allow_zero:
        if val < 0.0:
            raise ValueError(f"{name} must be non-negative")
    else:
        if val <= 0.0:
            raise ValueError(f"{name} must be strictly positive")
    return val


def get_horizontal_params(spectrum_type: str, ground_type: str) -> Dict[str, float]:
    if spectrum_type not in HORIZONTAL_SPECTRUM_TABLES:
        raise ValueError(f"unsupported spectrum_type: {spectrum_type!r} (expected 'Type 1' or 'Type 2')")
    table = HORIZONTAL_SPECTRUM_TABLES[spectrum_type]
    if ground_type not in table:
        raise ValueError(
            f"unsupported ground_type: {ground_type!r} (supported CEN classes: A, B, C, D, E; S1/S2 require site-specific study)"
        )
    return dict(table[ground_type])


def damping_correction_eta(xi_percent: float = 5.0) -> float:
    """EN 1998-1:2004 §3.2.2.2(3) eq. (3.6): eta = sqrt(10 / (5 + xi)) >= 0.55."""
    xi = _check_finite("xi_percent", xi_percent, allow_zero=True)
    return max(math.sqrt(10.0 / (5.0 + xi)), 0.55)


def horizontal_elastic_spectrum(
    T_s: float,
    ag_m_s2: float,
    ground_type: str,
    spectrum_type: str = "Type 1",
    xi_percent: float = 5.0,
) -> Dict[str, float]:
    """EN 1998-1:2004 §3.2.2.2 eqs. (3.2)-(3.5) and (3.7) for 0 <= T <= 4.0 s."""
    T = _check_finite("T_s", T_s, allow_zero=True)
    if T > 4.0:
        raise ValueError("T_s > 4.0 s is outside the standard EN 1998-1 §3.2.2.2(1)P / §3.2.2.2(5) range")
    ag = _check_finite("ag_m_s2", ag_m_s2, allow_zero=True)
    p = get_horizontal_params(spectrum_type, ground_type)
    S, TB, TC, TD = p["S"], p["TB"], p["TC"], p["TD"]
    eta = damping_correction_eta(xi_percent)

    if T <= TB:
        Se = ag * S * (1.0 + (T / TB) * (eta * 2.5 - 1.0))
        branch = "0_to_TB"
    elif T <= TC:
        Se = ag * S * eta * 2.5
        branch = "TB_to_TC"
    elif T <= TD:
        Se = ag * S * eta * 2.5 * (TC / T)
        branch = "TC_to_TD"
    else:
        Se = ag * S * eta * 2.5 * (TC * TD / (T * T))
        branch = "TD_to_4s"

    SDe = Se * (T / (2.0 * math.pi)) ** 2
    return {"Se_m_s2": Se, "SDe_m": SDe, "eta": eta, "branch": branch, **p}


def vertical_elastic_spectrum(
    T_s: float,
    ag_m_s2: float,
    spectrum_type: str = "Type 1",
    xi_percent: float = 5.0,
) -> Dict[str, float]:
    """EN 1998-1:2004 §3.2.2.3 eqs. (3.8)-(3.11) and Table 3.4."""
    T = _check_finite("T_s", T_s, allow_zero=True)
    if T > 4.0:
        raise ValueError("T_s > 4.0 s is outside EN 1998-1 §3.2.2.3 range")
    ag = _check_finite("ag_m_s2", ag_m_s2, allow_zero=True)
    if spectrum_type not in VERTICAL_SPECTRUM_TABLE:
        raise ValueError(f"unsupported spectrum_type: {spectrum_type!r}")
    p = VERTICAL_SPECTRUM_TABLE[spectrum_type]
    avg = ag * p["avg_over_ag"]
    TB, TC, TD = p["TB"], p["TC"], p["TD"]
    eta = damping_correction_eta(xi_percent)

    if T <= TB:
        Sve = avg * (1.0 + (T / TB) * (eta * 3.0 - 1.0))
        branch = "0_to_TB"
    elif T <= TC:
        Sve = avg * eta * 3.0
        branch = "TB_to_TC"
    elif T <= TD:
        Sve = avg * eta * 3.0 * (TC / T)
        branch = "TC_to_TD"
    else:
        Sve = avg * eta * 3.0 * (TC * TD / (T * T))
        branch = "TD_to_4s"

    return {"Sve_m_s2": Sve, "avg_m_s2": avg, "eta": eta, "branch": branch, **p}


def horizontal_design_spectrum(
    T_s: float,
    ag_m_s2: float,
    ground_type: str,
    q: float = 1.5,
    spectrum_type: str = "Type 1",
    beta: float = BETA_CEN,
) -> Dict[str, float]:
    """EN 1998-1:2004 §3.2.2.5(4)P eqs. (3.13)-(3.16)."""
    T = _check_finite("T_s", T_s, allow_zero=True)
    ag = _check_finite("ag_m_s2", ag_m_s2, allow_zero=True)
    q_val = _check_finite("q", q)
    if q_val < 1.0:
        raise ValueError("behaviour factor q must be >= 1.0")
    beta_val = _check_finite("beta", beta, allow_zero=True)
    p = get_horizontal_params(spectrum_type, ground_type)
    S, TB, TC, TD = p["S"], p["TB"], p["TC"], p["TD"]
    floor_val = beta_val * ag

    if T <= TB:
        Sd = ag * S * ((2.0 / 3.0) + (T / TB) * (2.5 / q_val - 2.0 / 3.0))
        branch = "0_to_TB"
        floor_governed = False
    elif T <= TC:
        Sd = ag * S * (2.5 / q_val)
        branch = "TB_to_TC"
        floor_governed = False
    elif T <= TD:
        raw = ag * S * (2.5 / q_val) * (TC / T)
        floor_governed = raw < floor_val
        Sd = max(raw, floor_val)
        branch = "TC_to_TD"
    else:
        raw = ag * S * (2.5 / q_val) * (TC * TD / (T * T))
        floor_governed = raw < floor_val
        Sd = max(raw, floor_val)
        branch = "TD_and_above"

    return {
        "Sd_m_s2": Sd,
        "floor_m_s2": floor_val,
        "floor_governed": floor_governed,
        "branch": branch,
        **p,
    }


def empirical_fundamental_period(H_m: float, structural_system: str) -> float:
    """EN 1998-1:2004 §4.3.3.2.2(3) eq. (4.6): T1 = Ct * H^(3/4) for H <= 40 m."""
    H = _check_finite("H_m", H_m)
    if H > 40.0:
        raise ValueError("empirical period eq. (4.6) is restricted to H <= 40 m")
    if structural_system not in PERIOD_CT_VALUES:
        raise ValueError(f"unsupported structural_system: {structural_system!r}")
    return PERIOD_CT_VALUES[structural_system] * (H ** 0.75)


def rayleigh_fundamental_period(
    masses_kg: Sequence[float],
    displacements_m: Sequence[float],
    g_m_s2: float = G_DEFAULT,
) -> float:
    """EN 1998-1:2004 §4.3.3.2.2(3) eq. (4.9): T1 = 2*pi*sqrt(sum(m*s^2)/(g*sum(m*s)))."""
    if len(masses_kg) != len(displacements_m) or not masses_kg:
        raise ValueError("masses_kg and displacements_m must be non-empty sequences of equal length")
    g = _check_finite("g_m_s2", g_m_s2)
    num = 0.0
    den = 0.0
    for m, s in zip(masses_kg, displacements_m):
        mv = _check_finite("mass_kg", m, allow_zero=True)
        sv = _check_finite("displacement_m", s, allow_zero=True)
        num += mv * sv * sv
        den += mv * g * sv
    if den <= 0.0:
        raise ValueError("positive mass-displacement product is required for Rayleigh period")
    return 2.0 * math.pi * math.sqrt(num / den)


@dataclass(frozen=True)
class LateralForceResult:
    T1_s: float
    T1_limit_s: float
    Sd_T1_m_s2: float
    lambda_factor: float
    total_mass_kg: float
    Fb_N: float
    storey_forces_N: List[float]
    storey_shears_N: List[float]
    storey_overturning_Nm: List[float]
    base_overturning_Nm: float
    accidental_eccentricities_m: List[float] | None


def lateral_force_method(
    storey_heights_m: Sequence[float],
    storey_masses_kg: Sequence[float],
    agR_m_s2: float,
    ground_type: str,
    q: float,
    T1_s: float,
    gamma_I: float = 1.0,
    spectrum_type: str = "Type 1",
    regular_in_elevation: bool = True,
    mode_displacements_m: Sequence[float] | None = None,
    plan_dimensions_L_m: Sequence[float] | None = None,
    beta: float = BETA_CEN,
) -> LateralForceResult:
    """EN 1998-1:2004 §4.3.3.2 Lateral Force Method of Analysis."""
    if not regular_in_elevation:
        raise ValueError("Lateral Force Method requires regularity in elevation (EN 1998-1 §4.3.3.2.1(2))")
    n = len(storey_heights_m)
    if n == 0 or len(storey_masses_kg) != n:
        raise ValueError("storey_heights_m and storey_masses_kg must be non-empty and equal length")
    heights = [_check_finite("storey_height_m", z) for z in storey_heights_m]
    if any(heights[i] >= heights[i + 1] for i in range(n - 1)):
        raise ValueError("storey_heights_m must be strictly increasing from base")
    masses = [_check_finite("storey_mass_kg", m) for m in storey_masses_kg]
    ag = _check_finite("agR_m_s2", agR_m_s2, allow_zero=True) * _check_finite("gamma_I", gamma_I)
    T1 = _check_finite("T1_s", T1_s, allow_zero=True)

    spec = horizontal_design_spectrum(T1, ag, ground_type, q=q, spectrum_type=spectrum_type, beta=beta)
    TC = spec["TC"]
    T1_limit = min(4.0 * TC, 2.0)
    if T1 > T1_limit:
        raise ValueError(
            f"T1 = {T1:.4f} s exceeds Lateral Force Method limit min(4*TC, 2.0 s) = {T1_limit:.4f} s (§4.3.3.2.1(2))"
        )

    # §4.3.3.2.2(1): lambda = 0.85 if T1 <= 2*TC and n > 2, else 1.0
    lam = 0.85 if (T1 <= 2.0 * TC and n > 2) else 1.0
    total_mass = sum(masses)
    Fb = spec["Sd_m_s2"] * total_mass * lam

    if mode_displacements_m is not None:
        if len(mode_displacements_m) != n:
            raise ValueError("mode_displacements_m length must match number of storeys")
        weights = [_check_finite("mode_displacement_m", s) * m for s, m in zip(mode_displacements_m, masses)]
    else:
        weights = [z * m for z, m in zip(heights, masses)]

    w_sum = sum(weights)
    forces = [Fb * w / w_sum for w in weights]

    # Cumulative shears and overturning moments at each storey level (top-down)
    shears = [0.0] * n
    otm = [0.0] * n
    running_v = 0.0
    for i in range(n - 1, -1, -1):
        running_v += forces[i]
        shears[i] = running_v
        otm[i] = sum(forces[j] * (heights[j] - heights[i]) for j in range(i + 1, n))
    base_otm = sum(f * z for f, z in zip(forces, heights))

    ecc = None
    if plan_dimensions_L_m is not None:
        if len(plan_dimensions_L_m) != n:
            raise ValueError("plan_dimensions_L_m length must match number of storeys")
        ecc = [0.05 * _check_finite("L_m", L) for L in plan_dimensions_L_m]

    return LateralForceResult(
        T1_s=T1,
        T1_limit_s=T1_limit,
        Sd_T1_m_s2=spec["Sd_m_s2"],
        lambda_factor=lam,
        total_mass_kg=total_mass,
        Fb_N=Fb,
        storey_forces_N=forces,
        storey_shears_N=shears,
        storey_overturning_Nm=otm,
        base_overturning_Nm=base_otm,
        accidental_eccentricities_m=ecc,
    )


def non_structural_element_force(
    ag_S_over_g: float,
    z_over_H: float,
    Ta_over_T1: float,
    Wa_kN: float,
    gamma_a: float = 1.0,
    qa: float = 1.0,
) -> Dict[str, float]:
    """EN 1998-1:2004 §4.3.5.2 eqs. (4.24)-(4.25) seismic force on appendages."""
    alpha_S = _check_finite("ag_S_over_g", ag_S_over_g, allow_zero=True)
    zh = _check_finite("z_over_H", z_over_H, allow_zero=True)
    if zh > 1.0:
        raise ValueError("z_over_H must be within [0, 1]")
    tt = _check_finite("Ta_over_T1", Ta_over_T1, allow_zero=True)
    Wa = _check_finite("Wa_kN", Wa_kN, allow_zero=True)
    ga = _check_finite("gamma_a", gamma_a)
    qv = _check_finite("qa", qa)

    raw_ratio = (3.0 * (1.0 + zh)) / (1.0 + (1.0 - tt) ** 2) - 0.5
    Sa_over_alpha_S = max(raw_ratio, 1.0)
    Sa = alpha_S * Sa_over_alpha_S
    Fa = Sa * Wa * ga / qv
    return {
        "Sa_over_alpha_S": Sa_over_alpha_S,
        "Sa": Sa,
        "Fa_kN": Fa,
        "lower_bound_governed": raw_ratio < 1.0,
    }
