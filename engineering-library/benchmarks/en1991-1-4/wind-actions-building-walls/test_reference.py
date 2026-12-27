"""Independent verification tests for EN 1991-1-4 wind actions and skill references."""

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
    TERRAIN_TABLE_4_1,
    check_rectangular_building_walls,
    compute_qp,
    dominant_face_cpi,
    interpolate_area_cpe,
    side_wall_zones,
    wall_external_cpe,
    windward_ze_strips,
)


def test_generated_skill_references_are_up_to_date():
    for filename, expected_payload in build_all().items():
        path = REFERENCES_DIR / filename
        assert path.is_file(), f"Missing reference file: {path}"
        assert json.loads(path.read_text(encoding="utf-8")) == expected_payload


def test_published_qp_benchmarks():
    examples = build_all()["worked_examples.json"]
    for case in examples["qp_cases"]:
        res = compute_qp(**case["input"])
        for qty, target in case["expected"].items():
            assert isclose(getattr(res, qty), target["value"], rel_tol=target["rel_tol"]), (
                f"{case['id']} {qty}"
            )


def test_11_height_category_iii_profile():
    examples = build_all()["worked_examples.json"]
    for row in examples["profile_cat_iii_vb_30_cases"]:
        res = compute_qp(row["z_m"], 30.0, "III")
        assert round(res.qp_kPa, 3) == pytest.approx(row["qp_kPa"], abs=1e-3)


def test_jrc_sx016a_building_walls_benchmark():
    case = build_all()["worked_examples.json"]["building_wall_cases"][0]
    inp = case["input"]
    res = check_rectangular_building_walls(
        vb_0_m_s=inp["vb_0_m_s"],
        terrain_category=inp["terrain_category"],
        h_m=inp["h_m"],
        d_m=inp["d_m"],
        b_m=inp["b_m"],
        area_m2=inp["area_m2"],
        cpi_values=tuple(inp["cpi_values"]),
    )
    exp = case["expected"]
    assert isclose(res["zones_at_ze_h"]["D"]["cpe"], exp["cpe_D"]["value"], rel_tol=exp["cpe_D"]["rel_tol"])
    assert isclose(res["zones_at_ze_h"]["E"]["cpe"], exp["cpe_E"]["value"], rel_tol=exp["cpe_E"]["rel_tol"])
    assert isclose(res["zones_at_ze_h"]["D"]["we_kPa"], exp["we_D_kPa"]["value"], rel_tol=exp["we_D_kPa"]["rel_tol"])
    assert isclose(
        res["zones_at_ze_h"]["E"]["wnet_min_suction_kPa"],
        exp["wnet_E_min_suction_kPa"]["value"],
        rel_tol=exp["wnet_E_min_suction_kPa"]["rel_tol"],
    )


@pytest.mark.parametrize("cat,params", list(TERRAIN_TABLE_4_1.items()))
def test_z_min_plateau_three_point_boundary(cat, params):
    _, z_min = params
    below = compute_qp(z_min * 0.5, 26.0, cat)
    at = compute_qp(z_min, 26.0, cat)
    above = compute_qp(z_min * 1.01, 26.0, cat)
    assert below.qp_Pa == at.qp_Pa
    assert above.qp_Pa > at.qp_Pa


def test_ze_strips_and_side_wall_zone_boundaries():
    # h <= b -> 1 strip; b < h <= 2b -> 2 strips; h > 2b -> >= 3 strips
    assert len(windward_ze_strips(10.0, 10.0)) == 1
    assert len(windward_ze_strips(10.01, 10.0)) == 2
    assert len(windward_ze_strips(20.0, 10.0)) == 2
    strips_tall = windward_ze_strips(35.0, 10.0)
    assert len(strips_tall) == 4
    assert strips_tall[0]["ze_m"] == 10.0 and strips_tall[-1]["ze_m"] == 35.0

    # Side-wall zones at e < d, e == d, e >= 5d (take h = 20 so e = min(b, 40) = b)
    z1 = side_wall_zones(b_m=10.0, h_m=20.0, d_m=15.0)
    assert z1["A_m"] == 2.0 and z1["B_m"] == 8.0 and z1["C_m"] == 5.0
    z2 = side_wall_zones(b_m=15.0, h_m=20.0, d_m=15.0)
    assert z2["C_m"] == 0.0 and z2["A_m"] == 3.0 and z2["B_m"] == 12.0
    z3 = side_wall_zones(b_m=40.0, h_m=25.0, d_m=8.0)  # e = 40 = 5 * d
    assert z3["A_m"] == 8.0 and z3["B_m"] == 0.0 and z3["C_m"] == 0.0


def test_table_7_1_and_area_interpolation_boundaries():
    # Clamping below h/d = 0.25
    assert wall_external_cpe(1.0, 10.0, 10.0) == wall_external_cpe(2.5, 10.0, 10.0)
    # Midpoint between h/d = 0.25 and 1.0 (h/d = 0.625): D_10 = 0.75, E_10 = -0.40
    mid_hd = wall_external_cpe(6.25, 10.0, 10.0)
    assert mid_hd["D"] == pytest.approx(0.75)
    assert mid_hd["E"] == pytest.approx(-0.40)
    # Area interpolation at 10^0.5 m2 gives exact arithmetic mean of cpe_1 and cpe_10
    assert interpolate_area_cpe(-0.8, -1.1, 0.5) == -1.1
    assert interpolate_area_cpe(-0.8, -1.1, 10.0 ** 0.5) == pytest.approx(-0.95)
    assert interpolate_area_cpe(-0.8, -1.1, 12.0) == -0.8

    # Dominant face interpolation 2.0 .. 3.0
    assert dominant_face_cpi(2.0, 0.8) == pytest.approx(0.60)
    assert dominant_face_cpi(2.5, 0.8) == pytest.approx(0.66)
    assert dominant_face_cpi(3.5, 0.8) == pytest.approx(0.72)


@pytest.mark.parametrize(
    "fn,args,match",
    [
        (compute_qp, (0.0, 26.0, "II"), "positive"),
        (compute_qp, (200.1, 26.0, "II"), "exceeds"),
        (compute_qp, (10.0, 26.0, "V"), "Unsupported terrain"),
        (wall_external_cpe, (50.1, 10.0, 10.0), "outside Table 7.1 scope"),
        (dominant_face_cpi, (1.9, 0.8), "dominant"),
    ],
)
def test_out_of_scope_rejected(fn, args, match):
    with pytest.raises(ValueError, match=match):
        fn(*args)
