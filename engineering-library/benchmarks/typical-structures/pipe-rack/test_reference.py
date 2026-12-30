"""Independent verification tests for the pipe-rack typical structure."""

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
        width_m=6.0, tier1_height_m=4.5, tier2_height_m=7.5, bay_spacing_m=6.0,
        column_profile="HEB240", beam_profile="IPE300", steel_grade="S355",
        pipe_operating_tier1_kN_m=18.0, pipe_operating_tier2_kN_m=12.0,
        pipe_hydrotest_extra_kN_m=6.0, friction_coeff_mu=0.20,
        wind_pipe_height_m=1.2, wind_cf=1.2, vb_0_m_s=26.0, terrain_category="II",
        agR_m_s2=1.50, ground_type="C", seismic_q=2.0,
    )
    d.update(kw)
    return rc.PipeRackInput(**d)


def test_generated_skill_references_are_up_to_date():
    for fn, payload in build_all().items():
        assert json.loads((REFERENCES_DIR / fn).read_text(encoding="utf-8")) == payload


def test_pipe_rack_equilibrium_and_lambda():
    res = rc.check_pipe_rack(_inp())
    assert res["lambda_ec8"] == 1.0  # 2 tiers => lambda = 1.0
    for c, v in res["combinations"].items():
        assert v["max_equilibrium_residual"] < 1e-6, c
    assert res["tier2_pipe_anchor_Fa_kN"] > 0.0
    assert res["sls_top_drift_mm"] < res["sls_drift_limit_mm"]


def test_out_of_scope_rejections():
    with pytest.raises(ValueError, match="tier heights"):
        rc.check_pipe_rack(_inp(tier1_height_m=8.0, tier2_height_m=7.0))
    with pytest.raises(ValueError, match="friction_coeff_mu"):
        rc.check_pipe_rack(_inp(friction_coeff_mu=0.8))
