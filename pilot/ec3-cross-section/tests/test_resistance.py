"""Resistance formulas against published worked examples.

The published values are quoted from the sources recorded in
``verification/metadata.json``: the Steel Alliance worked examples and the
eurocodeapplied.com verification document, which reports Worked Examples 6.2,
6.3, 6.5 and 6.6 of the Designers' Guide to EN 1993-1-1. Where a source states
its own section property (for example a shear area), that value is passed to
the formula so that the formula itself is checked, not the geometry model.
"""

from math import isclose, sqrt

import pytest

from sesk_pilot.resistance import (
    m_c_rd,
    m_n_y_rd,
    m_y_v_rd,
    n_pl_rd,
    n_v_rd,
    shear_reduction,
    v_pl_rd,
)

S235, S275, S355 = 235.0, 275.0, 355.0


def test_normal_force_resistance_published_values():
    # Steel Alliance, Part 8, Worked Example 4 (IPE 500, S235, A = 11600 mm2)
    assert isclose(n_pl_rd(11600.0, S235), 2726.0, rel_tol=1e-3)
    # Designers' Guide Worked Example 6.6 as reported by eurocodeapplied.com
    assert isclose(n_pl_rd(12500.0, S235), 2937.5, rel_tol=1e-3)
    # Designers' Guide Worked Example 6.2 as reported by eurocodeapplied.com
    assert isclose(n_pl_rd(9310.0, S355), 3305.0, rel_tol=1e-3)


def test_bending_resistance_published_values():
    # Designers' Guide Worked Example 6.6: Wpl,y = 2232e3 mm3, S235
    assert isclose(m_c_rd(1, 2232.0e3, 0.0, S235), 524.5, rel_tol=1e-3)
    # Designers' Guide Worked Example 6.5: Wpl,y = 1501e3 mm3, S275
    assert isclose(m_c_rd(1, 1501.0e3, 0.0, S275), 412.0, rel_tol=2e-3)
    # Designers' Guide Worked Example 6.3: welded Class 3 section, Wel,y = 2536249 mm3
    assert isclose(m_c_rd(3, 0.0, 2536249.0, S275), 697.5, rel_tol=1e-3)


def test_shear_resistance_published_values():
    # Steel Alliance, Part 8, Worked Example 5 (IPE 500, S355, Av = 6035 mm2)
    assert isclose(v_pl_rd(6035.0, S355), 1237.0, rel_tol=1e-3)
    # Designers' Guide Worked Example 6.5: Av,z = 4341 mm2, S275
    assert isclose(v_pl_rd(4341.0, S275), 689.2, rel_tol=1e-3)


def test_shear_reduction_factor():
    assert shear_reduction(0.5 * 100.0, 100.0) == 0.0
    assert shear_reduction(40.0, 100.0) == 0.0
    assert isclose(shear_reduction(75.0, 100.0), 0.25, rel_tol=1e-12)
    assert isclose(shear_reduction(100.0, 100.0), 1.0, rel_tol=1e-12)


def test_bending_shear_and_axial_interaction_matches_published_benchmark():
    """SOFiSTiK benchmark DCE-EN20: HEM 500, S235, N = 5000 kN, My = 450 kNm, Vz = 1400 kN."""
    A = 344.298e2
    Wpl_y = 7094.2e3
    Av = 129.498e2
    hw = 444.0
    tw = 21.0
    Aw = hw * tw
    N_Ed, M_Ed, V_Ed = 5000.0, 450.0, 1400.0

    V_pl = v_pl_rd(Av, S235)
    assert isclose(V_pl, 1757.0, rel_tol=1e-3)

    rho = shear_reduction(V_Ed, V_pl)
    assert isclose(rho, 0.352, rel_tol=2e-3)

    M_v = m_y_v_rd(Wpl_y, Aw, tw, rho, S235)
    assert isclose(M_v, 1581.0, rel_tol=1e-3)

    N_pl = n_pl_rd(A, S235)
    assert isclose(N_pl, 8091.0, rel_tol=1e-3)

    N_v = n_v_rd(N_pl, Av, A, rho)
    assert isclose(N_v, 7018.6, rel_tol=1e-3)

    reduction = m_n_y_rd(M_v, N_Ed, N_v, A, 306.0, 40.0, Aw, S235, rho)
    assert isclose(reduction.threshold_kN, 709.5, rel_tol=1e-3)
    assert reduction.applied is True
    assert isclose(reduction.a, 0.289, rel_tol=2e-3)
    assert isclose(reduction.n, 0.712, rel_tol=1e-3)
    assert isclose(reduction.M_N_y_Rd_kNm, 531.0, rel_tol=2e-3)
    assert isclose(M_Ed / reduction.M_N_y_Rd_kNm, 0.846, rel_tol=2e-3)


def test_axial_reduction_is_not_applied_below_the_threshold():
    # NEd below both conditions of 6.2.9.1(4)
    M_pl = 100.0
    N_pl = 400.0
    Aw = 1000.0
    reduction = m_n_y_rd(M_pl, 90.0, N_pl, 4000.0, 100.0, 10.0, Aw, S235, 0.0)
    assert reduction.threshold_kN == pytest.approx(min(100.0, 0.5 * Aw * S235 / 1000.0))
    assert reduction.applied is False
    assert reduction.M_N_y_Rd_kNm == M_pl


def test_axial_reduction_formula():
    # 6.2.9.1(5): MN,y,Rd = Mpl (1 - n) / (1 - 0.5 a), limited to Mpl
    M_pl = 100.0
    N_pl = 400.0
    A, b, tf, Aw, fy = 4000.0, 100.0, 10.0, 1000.0, 235.0
    n = 200.0 / N_pl
    a = (A - 2.0 * b * tf) / A
    reduction = m_n_y_rd(M_pl, 200.0, N_pl, A, b, tf, Aw, fy, 0.0)
    assert reduction.applied is True
    assert reduction.M_N_y_Rd_kNm == pytest.approx(M_pl * (1.0 - n) / (1.0 - 0.5 * a))


def test_axial_reduction_parameter_a_is_limited_to_half():
    # A - 2 b tf exceeds A/2 for a thick-web section
    reduction = m_n_y_rd(100.0, 200.0, 400.0, 4000.0, 100.0, 5.0, 1000.0, 235.0, 0.0)
    assert reduction.a == 0.5


def test_shear_formula_uses_root_three():
    assert isclose(v_pl_rd(1000.0, 235.0), 235.0 / sqrt(3.0), rel_tol=1e-12)
