"""Independent verification tests for the 3D braced steel stair tower."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import reference_calculation as rc  # noqa: E402
from build_skill_references import REFERENCES_DIR, build_all  # noqa: E402


def _inp(**kw):
    d = dict(
        plan_x_m=3.5, plan_y_m=3.0, storey_height_m=3.2, n_storeys=4,
        column_area_mm2=5380.0, column_i_mm4=3.69e7, brace_area_mm2=1400.0, brace_i_mm4=1.8e6,
        steel_grade="S355", landing_dead_kN_m2=2.5, landing_live_kN_m2=4.0,
        vb_0_m_s=26.0, terrain_category="II", agR_m_s2=1.50, ground_type="B", seismic_q=2.0,
    )
    d.update(kw)
    return rc.StairTowerInput(**d)


def test_generated_skill_references_are_up_to_date():
    for fn, payload in build_all().items():
        assert json.loads((REFERENCES_DIR / fn).read_text(encoding="utf-8")) == payload


def test_stair_tower_4lvl_equilibrium_and_lambda_085():
    res = rc.check_stair_tower(_inp())
    assert res["max_equilibrium_residual"] < 1e-6
    assert res["lambda_ec8"] == 0.85  # 4 storeys (> 2) with stiff braced T1 <= 2*TC
    assert res["sls_top_drift_mm"] < res["sls_drift_limit_mm"]


def test_stair_tower_2lvl_lambda_10():
    res = rc.check_stair_tower(_inp(n_storeys=2))
    assert res["lambda_ec8"] == 1.0  # 2 storeys => lambda = 1.0


def test_out_of_scope_rejections():
    with pytest.raises(ValueError, match="n_storeys"):
        rc.check_stair_tower(_inp(n_storeys=10))
    with pytest.raises(ValueError, match="plan_x_m"):
        rc.check_stair_tower(_inp(plan_x_m=1.0))
