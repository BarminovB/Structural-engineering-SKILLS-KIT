"""Comparison tests against pinned EurocodePy 2027.1.0.

Skipped when EurocodePy is not installed.
"""
from math import isclose
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference_calculation import WindInputs, calculate

pytest.importorskip(
    "eurocodepy.ec1.wind",
    reason="EurocodePy is not installed; package comparison is skipped.",
)
from eurocodepy.ec1.wind import I_v, c_r, q_p, v_m


CASE = WindInputs(
    z=15.0, z_min=5.0, z_0=0.3, z_0_II=0.05, v_b=26.0,
    c_o=1.0, k_I=1.0, rho=1.25,
)


def assert_rel(actual: float, expected: float, rel: float = 1e-10) -> None:
    assert isclose(actual, expected, rel_tol=rel, abs_tol=1e-12)


def test_eurocodepy_matches_independent_reference_at_15m():
    ref = calculate(CASE)
    package_cr = c_r(CASE.z, CASE.z_min, CASE.z_0, CASE.z_0_II)
    package_iv = I_v(CASE.z, CASE.z_min, CASE.z_0, CASE.c_o, CASE.k_I)
    package_vm = v_m(CASE.z, CASE.v_b, package_cr, CASE.c_o)
    package_qp = q_p(
        CASE.z, CASE.v_b, CASE.z_min, CASE.z_0, package_cr, CASE.c_o,
        CASE.rho, CASE.k_I,
    )
    assert_rel(package_cr, ref.c_r, 1e-9)
    assert_rel(package_iv, ref.I_v, 1e-9)
    assert_rel(package_vm, ref.v_m, 1e-9)
    assert_rel(package_qp, ref.q_p, 1e-9)


@pytest.mark.parametrize("z", [1.0, 4.999, 5.0])
def test_below_and_at_minimum_height_uses_zmin(z: float):
    case = WindInputs(**{**CASE.__dict__, "z": z})
    ref = calculate(case)
    package_cr = c_r(z, case.z_min, case.z_0, case.z_0_II)
    package_iv = I_v(z, case.z_min, case.z_0, case.c_o, case.k_I)
    package_qp = q_p(
        z, case.v_b, case.z_min, case.z_0, package_cr, case.c_o,
        case.rho, case.k_I,
    )
    assert_rel(package_cr, ref.c_r, 1e-9)
    assert_rel(package_iv, ref.I_v, 1e-9)
    assert_rel(package_qp, ref.q_p, 1e-9)
