"""Independent EN 1993-1-1 Table 5.2 classification reference tests.

No EurocodePy imports: this module must run where the package is not installed.
"""
from math import isclose

import pytest

from reference_calculation import ISection, classify_ipe, class_from_limits


SECTION = ISection(h=300.0, b=150.0, tw=7.1, tf=10.7, r=15.0)
FY = 235.0


def test_independent_geometry_and_major_axis_bending_reference():
    ref = classify_ipe(SECTION, FY, "pure_major_axis_bending")
    assert ref.epsilon == 1.0
    assert isclose(ref.c_web, 248.6, rel_tol=0.0, abs_tol=1e-12)
    assert isclose(ref.c_flange, 56.45, rel_tol=0.0, abs_tol=1e-12)
    assert isclose(ref.web.c_over_t, 35.014084507042256, rel_tol=1e-12)
    assert isclose(ref.flange.c_over_t, 5.27570093457944, rel_tol=1e-12)
    assert (ref.web.class_number, ref.flange.class_number, ref.section_class) == (1, 1, 1)


def test_independent_uniform_compression_reference():
    ref = classify_ipe(SECTION, FY, "uniform_compression")
    assert (ref.web.class_number, ref.flange.class_number, ref.section_class) == (2, 1, 2)


def test_independent_ipe500_pure_compression_reference_from_steel_alliance_example():
    """Steel Alliance / SteelConstruction.info Worked Example 4, IPE500 S235."""
    section = ISection(h=500.0, b=200.0, tw=10.2, tf=16.0, r=21.0)
    ref = classify_ipe(section, FY, "uniform_compression")
    assert isclose(ref.c_web, 426.0, abs_tol=1e-12)
    assert isclose(ref.web.c_over_t, 41.76470588235294, rel_tol=1e-12)
    assert isclose(ref.c_flange, 73.9, abs_tol=1e-12)
    assert isclose(ref.flange.c_over_t, 4.61875, rel_tol=1e-12)
    assert (ref.web.class_number, ref.flange.class_number, ref.section_class) == (3, 1, 3)


def test_reference_rejects_unsupported_stress_state():
    with pytest.raises(ValueError):
        classify_ipe(SECTION, FY, "combined_bending_and_compression")


@pytest.mark.parametrize(
    "ratio,limits,expected",
    [
        (33.0, (33.0, 38.0, 42.0), 1),
        (33.000001, (33.0, 38.0, 42.0), 2),
        (38.0, (33.0, 38.0, 42.0), 2),
        (38.000001, (33.0, 38.0, 42.0), 3),
        (42.0, (33.0, 38.0, 42.0), 3),
        (42.000001, (33.0, 38.0, 42.0), 4),
        (9.0, (9.0, 10.0, 14.0), 1),
        (9.000001, (9.0, 10.0, 14.0), 2),
        (10.0, (9.0, 10.0, 14.0), 2),
        (10.000001, (9.0, 10.0, 14.0), 3),
        (14.0, (9.0, 10.0, 14.0), 3),
        (14.000001, (9.0, 10.0, 14.0), 4),
    ],
)
def test_independent_class_boundary_logic(ratio, limits, expected):
    assert class_from_limits(ratio, limits) == expected
