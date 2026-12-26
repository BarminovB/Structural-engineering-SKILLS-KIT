"""Independent EN 1991-1-4:2005+A1:2010 qp(z) reference calculation.

No EurocodePy imports. Units: m, m/s, kg/m3, N/m2.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import log, sqrt


@dataclass(frozen=True)
class WindInputs:
    z: float
    z_min: float
    z_0: float
    z_0_II: float
    v_b: float
    c_o: float = 1.0
    k_I: float = 1.0
    rho: float = 1.25


@dataclass(frozen=True)
class WindResults:
    k_r: float
    c_r: float
    v_m: float
    I_v: float
    q_b: float
    v_p: float
    q_p: float


def calculate(inputs: WindInputs) -> WindResults:
    """CEN recommended first-generation procedure for z <= 200 m."""
    if inputs.z <= 0 or inputs.z_min <= 0 or inputs.z_0 <= 0 or inputs.z_0_II <= 0:
        raise ValueError("Heights and roughness lengths must be positive.")
    if inputs.z_0 >= inputs.z_min:
        raise ValueError("z_0 must be smaller than z_min.")
    if inputs.v_b < 0 or inputs.rho <= 0 or inputs.c_o <= 0 or inputs.k_I < 0:
        raise ValueError("Invalid wind speed, density, or coefficient.")
    if inputs.z > 200.0:
        raise ValueError("This benchmark implementation is limited to z <= 200 m.")

    z_eff = max(inputs.z, inputs.z_min)
    k_r = 0.19 * (inputs.z_0 / inputs.z_0_II) ** 0.07
    c_r = k_r * log(z_eff / inputs.z_0)
    v_m = c_r * inputs.c_o * inputs.v_b
    I_v = inputs.k_I / (inputs.c_o * log(z_eff / inputs.z_0))
    q_b = 0.5 * inputs.rho * inputs.v_b**2
    v_p = sqrt(1.0 + 7.0 * I_v) * v_m
    q_p = (1.0 + 7.0 * I_v) * 0.5 * inputs.rho * v_m**2

    return WindResults(k_r, c_r, v_m, I_v, q_b, v_p, q_p)
