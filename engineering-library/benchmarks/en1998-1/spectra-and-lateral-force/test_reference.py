"""Independent verification tests for EN 1998-1 spectra, LFM and appendages."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import reference_calculation as rc  # noqa: E402
from build_skill_references import REFERENCES_DIR, build_all  # noqa: E402


def test_generated_skill_references_are_up_to_date():
    for filename, expected_payload in build_all().items():
        path = REFERENCES_DIR / filename
        assert path.is_file(), f"Missing reference file: {path}"
        assert json.loads(path.read_text(encoding="utf-8")) == expected_payload


def test_elastic_spectrum_continuity_and_displacement():
    for stype in ("Type 1", "Type 2"):
        for gtype in ("A", "B", "C", "D", "E"):
            p = rc.get_horizontal_params(stype, gtype)
            for T_b in (p["TB"], p["TC"], p["TD"]):
                left = rc.horizontal_elastic_spectrum(T_b - 1e-9, 2.0, gtype, stype)
                right = rc.horizontal_elastic_spectrum(T_b + 1e-9, 2.0, gtype, stype)
                assert left["Se_m_s2"] == pytest.approx(right["Se_m_s2"], rel=1e-7)
            s0 = rc.horizontal_elastic_spectrum(0.0, 2.0, gtype, stype)
            assert s0["Se_m_s2"] == pytest.approx(2.0 * p["S"], rel=1e-12)
            assert s0["SDe_m"] == 0.0
            s_td = rc.horizontal_elastic_spectrum(p["TD"], 2.0, gtype, stype)
            # Constant displacement plateau on [TD, 4.0]: SDe(TD) == SDe(4.0)
            s_4 = rc.horizontal_elastic_spectrum(4.0, 2.0, gtype, stype)
            assert s_td["SDe_m"] == pytest.approx(s_4["SDe_m"], rel=1e-12)


def test_damping_correction_eta_boundaries():
    assert rc.damping_correction_eta(5.0) == pytest.approx(1.0, rel=1e-12)
    xi_clamp = 10.0 / (0.55**2) - 5.0  # 28.05785... %
    assert rc.damping_correction_eta(xi_clamp - 0.1) > 0.55
    assert rc.damping_correction_eta(xi_clamp) == pytest.approx(0.55, rel=1e-12)
    assert rc.damping_correction_eta(xi_clamp + 5.0) == pytest.approx(0.55, rel=1e-12)


def test_design_spectrum_t0_and_beta_floor():
    # At T = 0, Sd(0) = (2/3) * ag * S (NOT ag * S!)
    s0 = rc.horizontal_design_spectrum(0.0, 2.5, "C", q=4.0, spectrum_type="Type 1")
    assert s0["Sd_m_s2"] == pytest.approx((2.0 / 3.0) * 2.5 * 1.15, rel=1e-12)
    # At plateau [TB, TC], Sd = ag * S * 2.5 / q
    sp = rc.horizontal_design_spectrum(0.4, 2.5, "C", q=4.0, spectrum_type="Type 1")
    assert sp["Sd_m_s2"] == pytest.approx(2.5 * 1.15 * 2.5 / 4.0, rel=1e-12)
    # At long period T = 3.5 s with q = 4.0, beta * ag = 0.2 * 2.5 = 0.50 m/s2 governs
    sf = rc.horizontal_design_spectrum(3.5, 2.5, "C", q=4.0, spectrum_type="Type 1")
    assert sf["floor_governed"] is True
    assert sf["Sd_m_s2"] == pytest.approx(0.50, rel=1e-12)


def test_vertical_elastic_spectrum():
    v1 = rc.vertical_elastic_spectrum(0.10, 2.0, "Type 1")
    assert v1["avg_m_s2"] == pytest.approx(1.8, rel=1e-12)
    assert v1["Sve_m_s2"] == pytest.approx(1.8 * 3.0, rel=1e-12)
    v2 = rc.vertical_elastic_spectrum(0.10, 2.0, "Type 2")
    assert v2["avg_m_s2"] == pytest.approx(0.9, rel=1e-12)
    assert v2["Sve_m_s2"] == pytest.approx(0.9 * 3.0, rel=1e-12)


def test_four_storey_rc_frame_lateral_force_method():
    T1 = rc.empirical_fundamental_period(14.0, "concrete_moment_frame")
    assert T1 == pytest.approx(0.075 * 14.0**0.75, rel=1e-12)
    m_total = 7973e3 / 9.81
    res = rc.lateral_force_method(
        storey_heights_m=[3.5, 7.0, 10.5, 14.0],
        storey_masses_kg=[m_total / 4.0] * 4,
        agR_m_s2=0.20 * 9.81,
        ground_type="B",
        q=3.0,
        T1_s=T1,
        plan_dimensions_L_m=[20.0] * 4,
    )
    # T1 = 0.075 * 14^0.75 = 0.542830 s > TC (0.50 s) => descending TC/T1 branch
    assert res.lambda_factor == 0.85
    expected_sd = (0.20 * 9.81 * 1.2 * 2.5 / 3.0) * (0.50 / T1)
    assert res.Sd_T1_m_s2 == pytest.approx(expected_sd, rel=1e-12)
    assert res.Fb_N / 1000.0 == pytest.approx((expected_sd / 9.81) * 7973.0 * 0.85, rel=1e-10)
    assert sum(res.storey_forces_N) == pytest.approx(res.Fb_N, rel=1e-12)
    assert res.storey_shears_N[0] == pytest.approx(res.Fb_N, rel=1e-12)
    # Linear height distribution with equal masses => forces in ratio 1 : 2 : 3 : 4
    assert res.storey_forces_N[3] == pytest.approx(4.0 * res.storey_forces_N[0], rel=1e-12)
    assert res.accidental_eccentricities_m == [1.0, 1.0, 1.0, 1.0]


def test_lambda_factor_storey_and_period_boundaries():
    # Ground B Type 1: TC = 0.50 s => 2 * TC = 1.00 s
    # 2 storeys always gives lambda = 1.0 even when T1 <= 2*TC
    r_2st = rc.lateral_force_method([3.5, 7.0], [100e3, 100e3], 2.0, "B", q=2.0, T1_s=0.40)
    assert r_2st.lambda_factor == 1.0
    # 3 storeys: at 2*TC => 0.85; just above 2*TC => 1.0
    r_3st_at = rc.lateral_force_method([3.5, 7.0, 10.5], [100e3] * 3, 2.0, "B", q=2.0, T1_s=1.00)
    r_3st_above = rc.lateral_force_method([3.5, 7.0, 10.5], [100e3] * 3, 2.0, "B", q=2.0, T1_s=1.001)
    assert r_3st_at.lambda_factor == 0.85
    assert r_3st_above.lambda_factor == 1.0


def test_non_structural_appendage_p73_matrix():
    # eurocodeapplied verification manual p. 73: 9 exact combinations
    cases = [
        (0.0, 0.0, 1.0),
        (0.5, 0.0, 1.75),
        (1.0, 0.0, 2.5),
        (0.0, 1.0, 2.5),
        (0.5, 1.0, 4.0),
        (1.0, 1.0, 5.5),
        (0.0, 100.0, 1.0),
        (0.5, 100.0, 1.0),
        (1.0, 100.0, 1.0),
    ]
    for zh, tt, expected in cases:
        res = rc.non_structural_element_force(0.24, zh, tt, Wa_kN=50.0, gamma_a=1.0, qa=1.0)
        assert res["Sa_over_alpha_S"] == pytest.approx(expected, rel=1e-12)
        assert res["Fa_kN"] == pytest.approx(0.24 * expected * 50.0, rel=1e-12)


def test_rayleigh_period_formula_and_mode_shape_distribution():
    # SDOF exact check: m = 10000 kg, u = 0.02 m under F = m*g => T = 2*pi*sqrt(0.02 / 9.81)
    T = rc.rayleigh_fundamental_period([10000.0], [0.02], g_m_s2=9.81)
    assert T == pytest.approx(2.0 * math.pi * math.sqrt(0.02 / 9.81), rel=1e-12)
    res = rc.lateral_force_method(
        [3.5, 7.0], [25000.0, 25000.0], 2.0, "C", q=2.0, T1_s=0.74, mode_displacements_m=[0.01, 0.025]
    )
    assert res.storey_forces_N[1] / res.storey_forces_N[0] == pytest.approx(2.5, rel=1e-12)


def test_out_of_scope_rejections():
    with pytest.raises(ValueError, match="ground_type"):
        rc.horizontal_elastic_spectrum(0.5, 2.0, "S1")
    with pytest.raises(ValueError, match="H <= 40"):
        rc.empirical_fundamental_period(40.1, "steel_moment_frame")
    with pytest.raises(ValueError, match="regularity in elevation"):
        rc.lateral_force_method([3.5, 7.0], [100e3, 100e3], 2.0, "B", 2.0, 0.5, regular_in_elevation=False)
    with pytest.raises(ValueError, match="Lateral Force Method limit"):
        # Ground A Type 1: TC = 0.40 => limit = min(1.60, 2.0) = 1.60 s
        rc.lateral_force_method([3.5, 7.0], [100e3, 100e3], 2.0, "A", 2.0, 1.61)
    with pytest.raises(ValueError, match="behaviour factor q"):
        rc.horizontal_design_spectrum(0.5, 2.0, "B", q=0.9)
