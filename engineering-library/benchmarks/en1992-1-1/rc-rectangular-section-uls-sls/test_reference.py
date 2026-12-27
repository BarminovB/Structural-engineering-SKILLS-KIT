"""Independent verification tests for EN 1992-1-1 RC rectangular sections and skill references."""

from __future__ import annotations

import json
import sys
from math import isclose
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build_skill_references import REFERENCES_DIR, build_all  # noqa: E402
from reference_calculation import (  # noqa: E402
    concrete_properties,
    design_flexural_reinforcement_rect_block,
    detailing_limits,
    sls_crack_width_direct,
    uls_moment_resistance_parabola_rect,
    uls_shear_check,
)


def test_generated_skill_references_are_up_to_date():
    for filename, expected_payload in build_all().items():
        path = REFERENCES_DIR / filename
        assert path.is_file(), f"Missing reference file: {path}"
        assert json.loads(path.read_text(encoding="utf-8")) == expected_payload


@pytest.mark.parametrize("case", build_all()["worked_examples.json"]["uls_mn_cases"], ids=lambda c: c["id"])
def test_published_uls_mn_benchmarks(case):
    res = uls_moment_resistance_parabola_rect(**case["input"])
    for qty, target in case["expected"].items():
        assert isclose(res[qty], target["value"], rel_tol=target["rel_tol"]), (
            f"{case['id']} {qty}: got {res[qty]}, expected {target['value']}"
        )


def test_published_uls_flexure_design_dce_en2():
    case = build_all()["worked_examples.json"]["uls_flexure_design_cases"][0]
    res = design_flexural_reinforcement_rect_block(**case["input"])
    for qty, target in case["expected"].items():
        assert isclose(res[qty], target["value"], rel_tol=target["rel_tol"])


@pytest.mark.parametrize("case", build_all()["worked_examples.json"]["uls_shear_cases"], ids=lambda c: c["id"])
def test_published_uls_shear_dce_en6(case):
    res = uls_shear_check(**case["input"])
    for qty, target in case["expected"].items():
        assert isclose(res[qty], target["value"], rel_tol=target["rel_tol"])


def test_published_sls_crack_width_benchmark():
    case = build_all()["worked_examples.json"]["sls_crack_cases"][0]
    res = sls_crack_width_direct(**case["input"])
    for qty, target in case["expected"].items():
        assert isclose(res[qty], target["value"], rel_tol=target["rel_tol"]), (
            f"{qty}: got {res[qty]}, expected {target['value']}"
        )


# --------------------------------------------------- three-point boundary tests


def test_table_3_1_high_strength_transition_at_fck_50():
    c50 = concrete_properties(50.0)
    c55 = concrete_properties(55.0)
    assert c50.lambda_sb == 0.80 and c50.eta_sb == 1.00 and c50.eps_cu2 == 0.0035
    assert c55.lambda_sb < 0.80 and c55.eta_sb < 1.00 and c55.eps_cu2 < 0.0035


def test_shear_k_cap_rho_cap_and_web_crushing_boundaries():
    # k = min(2.0, 1 + sqrt(200/d)) -> cap reached at d = 200 mm
    shallow = uls_shear_check(300.0, 200.0, 150.0, 500.0, 30.0, 500.0, 20.0)
    at_200 = uls_shear_check(300.0, 250.0, 200.0, 500.0, 30.0, 500.0, 20.0)
    deep = uls_shear_check(300.0, 300.0, 250.0, 500.0, 30.0, 500.0, 20.0)
    assert shallow["k"] == 2.0
    assert at_200["k"] == 2.0
    assert deep["k"] < 2.0

    # rho_l capped at 0.02
    heavy_1 = uls_shear_check(300.0, 500.0, 450.0, 0.02 * 300 * 450, 30.0, 500.0, 50.0)
    heavy_2 = uls_shear_check(300.0, 500.0, 450.0, 0.04 * 300 * 450, 30.0, 500.0, 50.0)
    assert heavy_1["V_Rd_c_kN"] == heavy_2["V_Rd_c_kN"]

    # Web crushing boundary V_Ed <= V_Rd,max vs V_Ed > V_Rd,max
    vmax = heavy_1["V_Rd_max_kN"]
    assert uls_shear_check(300.0, 500.0, 450.0, 1500.0, 30.0, 500.0, vmax * 0.999)["status"] == "pass"
    assert uls_shear_check(300.0, 500.0, 450.0, 1500.0, 30.0, 500.0, vmax * 1.001)["status"] == "fail"


def test_detailing_and_sls_hc_ef_cap():
    det = detailing_limits(300.0, 500.0, 450.0, 12.0, 500.0)
    # For C12/15 (fctm = 1.57 MPa, fyk = 500): 0.26*1.57/500 = 0.000816 < 0.0013 floor!
    assert det["As_min_mm2"] == pytest.approx(0.0013 * 300.0 * 450.0)

    # Under pure bending with small cover (d = 980, h = 1000), 2.5*(h-d) = 50 mm governs over (h-x)/3
    res_shallow_cover = sls_crack_width_direct(
        b_mm=300.0, h_mm=1000.0, d_mm=980.0, d2_mm=40.0, cover_c_mm=10.0,
        phi_s_mm=20.0, As1_mm2=2500.0, As2_mm2=500.0, fck=30.0, fyk=500.0, M_SLS_kNm=300.0,
    )
    assert res_shallow_cover["hc_ef_mm"] == pytest.approx(50.0)


@pytest.mark.parametrize(
    "fn,args,match",
    [
        (concrete_properties, (10.0,), "outside"),
        (concrete_properties, (100.0,), "outside"),
        (uls_shear_check, (300.0, 500.0, 450.0, 1000.0, 30.0, 500.0, 100.0, 0.0, 0.9), "cot_theta"),
        (uls_shear_check, (300.0, 500.0, 450.0, 1000.0, 30.0, 500.0, 100.0, 0.0, 2.6), "cot_theta"),
        (uls_moment_resistance_parabola_rect, (300.0, 500.0, 450.0, 50.0, 1500.0, 500.0, 30.0, 500.0, -50.0), "tension"),
    ],
)
def test_out_of_scope_rejected(fn, args, match):
    with pytest.raises(ValueError, match=match):
        fn(*args)
