"""Independent reference tests for the EN 1991-1-4 qp(z) benchmark.

No EurocodePy imports: this module must run where the package is not installed.
"""
from math import isclose
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference_calculation import WindInputs, calculate


CASE = WindInputs(
    z=15.0, z_min=5.0, z_0=0.3, z_0_II=0.05, v_b=26.0,
    c_o=1.0, k_I=1.0, rho=1.25,
)

EXPECTED = {
    "k_r": 0.21538933156341294,
    "c_r": 0.8426080201998621,
    "v_m": 21.907808525196415,
    "I_v": 0.25562221863533147,
    "q_b": 422.5,
    "v_p": 36.58902804137088,
    "q_p": 836.7231081326404,
}

# Expected values when the minimum height governs, z_eff = z_min = 5 m.
EXPECTED_AT_Z_MIN = {
    "k_r": 0.21538933156341294,
    "c_r": 0.6059786536962868,
    "v_m": 15.755444996103456,
    "I_v": 0.35544046023668174,
    "q_b": 422.5,
    "v_p": 29.425516384129995,
    "q_p": 541.1631340454392,
}


def assert_rel(actual: float, expected: float, rel: float = 1e-10) -> None:
    assert isclose(actual, expected, rel_tol=rel, abs_tol=1e-12)


def test_independent_hand_calculation_reference_values():
    result = calculate(CASE)
    for field, expected in EXPECTED.items():
        assert_rel(getattr(result, field), expected)


@pytest.mark.parametrize("z", [1.0, 4.999, 5.0])
def test_reference_uses_zmin_below_and_at_minimum_height(z: float):
    result = calculate(WindInputs(**{**CASE.__dict__, "z": z}))
    for field, expected in EXPECTED_AT_Z_MIN.items():
        assert_rel(getattr(result, field), expected)


def test_reference_rejects_height_above_scope():
    with pytest.raises(ValueError):
        calculate(WindInputs(**{**CASE.__dict__, "z": 201.0}))
