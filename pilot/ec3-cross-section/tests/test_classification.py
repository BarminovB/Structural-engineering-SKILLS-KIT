"""Cross-section classification to Table 5.2."""

from math import isclose, sqrt

import pytest

from sesk_pilot.classification import (
    _web_limits_combined,
    class_from_limits,
    classify,
    epsilon,
)
from sesk_pilot.section import ISection, properties

IPE300 = ISection("IPE300", h=300.0, b=150.0, tw=7.1, tf=10.7, r=15.0)
IPE450 = ISection("IPE450", h=450.0, b=190.0, tw=9.4, tf=14.6, r=21.0)
IPE500 = ISection("IPE500", h=500.0, b=200.0, tw=10.2, tf=16.0, r=21.0)
S235, S355 = 235.0, 355.0


def test_epsilon():
    assert epsilon(S235) == 1.0
    assert isclose(epsilon(S355), sqrt(235.0 / 355.0), rel_tol=1e-12)
    with pytest.raises(ValueError):
        epsilon(0.0)


@pytest.mark.parametrize(
    "ratio,limits,expected",
    [
        (32.999999, (33.0, 38.0, 42.0), 1),
        (33.0, (33.0, 38.0, 42.0), 1),
        (33.000001, (33.0, 38.0, 42.0), 2),
        (37.999999, (33.0, 38.0, 42.0), 2),
        (38.0, (33.0, 38.0, 42.0), 2),
        (38.000001, (33.0, 38.0, 42.0), 3),
        (41.999999, (33.0, 38.0, 42.0), 3),
        (42.0, (33.0, 38.0, 42.0), 3),
        (42.000001, (33.0, 38.0, 42.0), 4),
    ],
)
def test_class_from_limits(ratio, limits, expected):
    assert class_from_limits(ratio, limits) == expected


@pytest.mark.parametrize(
    "ratio,expected",
    [
        (8.999999, 1),
        (9.0, 1),
        (9.000001, 2),
        (9.999999, 2),
        (10.0, 2),
        (10.000001, 3),
        (13.999999, 3),
        (14.0, 3),
        (14.000001, 4),
    ],
)
def test_flange_limits_at_boundaries(ratio, expected):
    """Flange outstand limits of Table 5.2 at epsilon = 1, at each boundary."""
    cls = classify(IPE300, properties(IPE300), S235, N_Ed_N=1.0)
    assert cls.flange_limits == (9.0, 10.0, 14.0)
    assert class_from_limits(ratio, cls.flange_limits) == expected


def test_pure_bending_classes():
    cls = classify(IPE300, properties(IPE300), S235)
    assert cls.basis == "pure_bending"
    assert (cls.web_class, cls.flange_class, cls.section_class) == (1, 1, 1)
    assert cls.web_limits == (72.0, 83.0, 124.0)
    assert cls.flange_limits == (9.0, 10.0, 14.0)


def test_pure_compression_classes_ipe300_s235():
    cls = classify(IPE300, properties(IPE300), S235, N_Ed_N=100.0e3)
    assert cls.basis == "pure_compression"
    assert (cls.web_class, cls.flange_class, cls.section_class) == (2, 1, 2)


def test_pure_compression_classes_ipe500_s235():
    cls = classify(IPE500, properties(IPE500), S235, N_Ed_N=100.0e3)
    assert (cls.web_class, cls.flange_class, cls.section_class) == (3, 1, 3)


def test_pure_bending_classes_ipe500_s355():
    """Published classification: web and flange Class 1 (Steel Alliance, Part 8, Worked Example 1)."""
    cls = classify(IPE500, properties(IPE500), S355)
    assert (cls.web_class, cls.flange_class, cls.section_class) == (1, 1, 1)


def test_pure_compression_ipe500_s275_is_class_4():
    cls = classify(IPE500, properties(IPE500), 275.0, N_Ed_N=100.0e3)
    assert cls.web_class == 4
    assert cls.section_class == 4


def test_combined_limits_are_continuous_at_alpha_half():
    eps = epsilon(S355)
    assert isclose(_web_limits_combined(eps, 0.5, -1.0)[0], 72.0 * eps, rel_tol=1e-12)
    assert isclose(_web_limits_combined(eps, 0.5, -1.0)[1], 83.0 * eps, rel_tol=1e-12)
    assert isclose(_web_limits_combined(eps, 0.5, -1.0)[2], 124.0 * eps, rel_tol=1e-12)


def test_combined_class3_limit_formula():
    eps = 1.0
    # psi = 1 (NEd = Npl): the pure-compression limit
    assert isclose(_web_limits_combined(eps, 1.0, 1.0)[2], 42.0, rel_tol=1e-12)
    # psi = 0 (NEd = Npl/2)
    assert isclose(_web_limits_combined(eps, 0.75, 0.0)[2], 42.0 / 0.67, rel_tol=1e-12)
    # psi below -1 uses the second Table 5.2 expression
    assert isclose(_web_limits_combined(eps, 0.5, -1.5)[2], 62.0 * 2.5 * sqrt(1.5), rel_tol=1e-12)


def test_combined_web_ipe450_s355_matches_published_example():
    """Steel Alliance, Part 8, Worked Example 2: NEd = 127 kN, My,Ed = 356 kNm."""
    props = properties(IPE450)
    cls = classify(IPE450, props, S355, N_Ed_N=127.0e3, M_y_Ed_Nmm=356.0e6)
    assert isclose(cls.alpha, 0.55, abs_tol=5e-3)
    assert isclose(cls.web_c_over_t, 40.3, abs_tol=5e-2)
    assert isclose(cls.flange_c_over_t, 4.7, abs_tol=5e-2)
    assert cls.web_class == 1
    assert cls.flange_class == 1
    assert cls.section_class == 1
    # The published sheet rounds epsilon to 0.81 and alpha to 0.55 and obtains
    # 396 eps / (13 alpha - 1) = 52.1; the Table 5.2 expression for alpha > 0.5
    # is less restrictive, and both reach the same class.
    sheet_limit = 396.0 * 0.81 / (13.0 * 0.55 - 1.0)
    assert isclose(sheet_limit, 52.1, abs_tol=0.1)
    assert cls.web_limits[0] > sheet_limit > cls.web_c_over_t


def test_combined_web_fully_compressed_uses_compression_limits():
    props = properties(IPE300)
    N_full = S235 * IPE300.c_web * IPE300.tw  # fy c tw: alpha = 1
    cls = classify(IPE300, props, S235, N_Ed_N=N_full, M_y_Ed_Nmm=1.0e6)
    assert cls.basis == "combined_web_fully_compressed"
    assert cls.alpha >= 1.0
    assert cls.web_limits == (33.0, 38.0, 42.0)
    assert cls.web_class == 2


def test_negative_actions_are_rejected():
    with pytest.raises(ValueError):
        classify(IPE300, properties(IPE300), S235, N_Ed_N=-1.0)
    with pytest.raises(ValueError):
        classify(IPE300, properties(IPE300), S235, M_y_Ed_Nmm=-1.0)
