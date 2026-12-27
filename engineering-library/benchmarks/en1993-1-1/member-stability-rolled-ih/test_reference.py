"""Independent verification tests for EN 1993-1-1 member stability and skill references."""

from __future__ import annotations

import json
import sys
from math import isclose
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from build_skill_references import (  # noqa: E402
    NOMINAL_PROFILES,
    REFERENCES_DIR,
    build_all,
)
from reference_calculation import (  # noqa: E402
    RolledIHSection,
    annex_b_kyy,
    annex_b_kzy_torsional,
    c_m_linear,
    check_member,
    compute_member_properties,
    flexural_reduction_chi,
    ltb_reduction,
    select_flexural_curves,
    select_ltb_curve,
)

PROFILE_MAP = {row[0]: RolledIHSection(*row) for row in NOMINAL_PROFILES}


def test_generated_skill_references_are_up_to_date():
    expected_files = build_all()
    for filename, expected_payload in expected_files.items():
        path = REFERENCES_DIR / filename
        assert path.is_file(), f"Missing generated reference file: {path}"
        committed = json.loads(path.read_text(encoding="utf-8"))
        assert committed == expected_payload, f"{filename} is out of sync with build_skill_references.py"


def test_cross_section_properties_agree_with_ec3_cross_section_skill():
    xs_ref = (
        HERE.parents[3]
        / "skills"
        / "engineering"
        / "ec3-cross-section-resistance"
        / "references"
        / "rolled_sections.json"
    )
    xs_sections = {s["name"]: s for s in json.loads(xs_ref.read_text(encoding="utf-8"))["sections"]}
    for name, xs in xs_sections.items():
        props = compute_member_properties(PROFILE_MAP[name])
        for key in ("A", "Iy", "Iz", "Wel_y", "Wpl_y"):
            assert isclose(getattr(props, key), xs[key], rel_tol=1e-5), f"{name}.{key}"


@pytest.mark.parametrize(
    "case",
    json.loads((REFERENCES_DIR / "worked_examples.json").read_text(encoding="utf-8"))["cases"]
    if (REFERENCES_DIR / "worked_examples.json").is_file()
    else build_all()["worked_examples.json"]["cases"],
    ids=lambda c: c["id"],
)
def test_published_worked_examples(case):
    inp = case["input"]
    sec = PROFILE_MAP[inp["profile"]]
    res = check_member(
        section=sec,
        fy=inp["fy"],
        section_class=inp["section_class"],
        Lcr_y_mm=inp["Lcr_y_mm"],
        Lcr_z_mm=inp["Lcr_z_mm"],
        LLT_mm=inp["LLT_mm"],
        N_Ed_kN=inp["N_Ed_kN"],
        M_y_Ed_kNm=inp["M_y_Ed_kNm"],
        psi=inp["psi"],
        c1_override=inp.get("c1_override"),
        ltb_method=inp.get("ltb_method", "rolled_6_3_2_3"),
        use_f=inp.get("use_f", True),
        Lcr_T_mm=inp.get("Lcr_T_mm"),
        props_override=inp.get("source_section_properties"),
    )
    flat = {**res, **res["utilisations"]}
    for qty, target in case["expected"].items():
        assert isclose(flat[qty], target["value"], rel_tol=target["rel_tol"]), (
            f"{case['id']} {qty}: got {flat[qty]}, expected {target['value']} (tol {target['rel_tol']})"
        )


# --------------------------------------------------- three-point boundary tests


def test_flexural_plateau_boundary_at_0_2():
    _, chi_below = flexural_reduction_chi(0.2 * (1.0 - 1e-4), "c")
    _, chi_at = flexural_reduction_chi(0.2, "c")
    _, chi_above = flexural_reduction_chi(0.2 * (1.0 + 1e-4), "c")
    assert chi_below == 1.0
    assert chi_at == 1.0
    assert chi_above < 1.0


def test_ltb_plateau_boundaries_rolled_and_general():
    assert ltb_reduction(0.4 * (1.0 - 1e-4), "b", "rolled_6_3_2_3")["chi_LT"] == 1.0
    assert ltb_reduction(0.4, "b", "rolled_6_3_2_3")["chi_LT"] == 1.0
    assert ltb_reduction(0.4 * (1.0 + 1e-3), "b", "rolled_6_3_2_3")["chi_LT"] < 1.0

    assert ltb_reduction(0.2, "a", "general_6_3_2_2")["chi_LT"] == 1.0
    assert ltb_reduction(0.2 * (1.0 + 1e-3), "a", "general_6_3_2_2")["chi_LT"] < 1.0


def test_table_6_2_and_ltb_curve_selection_boundaries():
    # h/b = 1.2 boundary (b = 100 -> h = 120)
    assert select_flexural_curves(120.0 * (1.0 - 1e-4), 100.0, 20.0) == ("b", "c")
    assert select_flexural_curves(120.0, 100.0, 20.0) == ("b", "c")
    assert select_flexural_curves(120.0 * (1.0 + 1e-4), 100.0, 20.0) == ("a", "b")

    # tf = 40 mm boundary for h/b > 1.2
    assert select_flexural_curves(300.0, 150.0, 40.0) == ("a", "b")
    assert select_flexural_curves(300.0, 150.0, 40.001) == ("b", "c")

    # h/b = 2.0 boundary for LTB
    assert select_ltb_curve(200.0, 100.0, "rolled_6_3_2_3") == "b"
    assert select_ltb_curve(200.01, 100.0, "rolled_6_3_2_3") == "c"


def test_annex_b_cmy_floor_and_kzy_branch_at_0_4():
    # C_my = 0.6 + 0.4 * psi >= 0.4 -> floor reached at psi = -0.5
    assert c_m_linear(-0.5 + 1e-3) > 0.4
    assert c_m_linear(-0.5) == 0.4
    assert c_m_linear(-0.9) == 0.4

    # k_yy cap at lambda_bar_y = 1.0 (Class 1/2: lambda_bar_y - 0.2 <= 0.8)
    assert annex_b_kyy(1, 1.0, 1.0, 0.5) == pytest.approx(1.4)
    assert annex_b_kyy(1, 1.0, 1.5, 0.5) == pytest.approx(1.4)

    # k_zy branch switch at lambda_bar_z = 0.4 and floor cap at lambda_bar_z = 1.0 (Table B.2)
    floor_val = 1.0 - (0.1 / 0.75) * 0.5  # 0.933333...
    k_below = annex_b_kzy_torsional(1, 1.0, 0.3999, 0.5)
    k_at = annex_b_kzy_torsional(1, 1.0, 0.4, 0.5)
    k_above_1 = annex_b_kzy_torsional(1, 1.0, 1.2, 0.5)
    assert isclose(k_below, min(0.6 + 0.3999, floor_val), rel_tol=1e-6)
    assert isclose(k_at, 1.0 - (0.1 * 0.4 / 0.75) * 0.5, rel_tol=1e-6)
    assert isclose(k_above_1, floor_val, rel_tol=1e-6)


@pytest.mark.parametrize(
    "kwargs,match",
    [
        ({"fy": 460.0}, "Unsupported steel grade"),
        ({"section_class": 4}, "Section class 4 is out of scope"),
        ({"N_Ed_kN": -10.0}, "non-negative"),
        ({"M_y_Ed_kNm": -5.0}, "non-negative"),
        ({"Lcr_y_mm": 0.0}, "positive"),
        ({"psi": -1.2}, "psi"),
    ],
)
def test_out_of_scope_inputs_rejected(kwargs, match):
    sec = PROFILE_MAP["IPE300"]
    defaults = {
        "section": sec,
        "fy": 235.0,
        "section_class": 1,
        "Lcr_y_mm": 3000.0,
        "Lcr_z_mm": 3000.0,
        "LLT_mm": 3000.0,
    }
    defaults.update(kwargs)
    with pytest.raises(ValueError, match=match):
        check_member(**defaults)
