"""Independent verification tests for the 3D steel truss pipe bridge."""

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
        span_m=24.0, width_m=3.0, depth_m=2.5, n_panels=8, elevation_m=8.0,
        chord_area_mm2=4500.0, chord_i_mm4=2.2e7, web_area_mm2=2200.0, web_i_mm4=5.5e6,
        steel_grade="S355", pipe_operating_kN_m=20.0, wind_area_per_m_m2_m=1.5,
        vb_0_m_s=26.0, terrain_category="II", agR_m_s2=1.20, ground_type="B", seismic_q=1.5,
    )
    d.update(kw)
    return rc.PipeBridgeInput(**d)


def test_generated_skill_references_are_up_to_date():
    for fn, payload in build_all().items():
        assert json.loads((REFERENCES_DIR / fn).read_text(encoding="utf-8")) == payload


def test_pipe_bridge_3d_equilibrium_and_analytical_chord_force():
    res = rc.check_pipe_bridge(_inp())
    assert res["max_equilibrium_residual_uls"] < 1e-6
    # Discrete 8-panel nodal loading matches continuous w*L^2/(8*H) within ~3% (exact discrete moment = (n^2 - 1)/n^2 or exact at center)
    assert res["sls_mid_chord_fem_kN"] == pytest.approx(res["sls_mid_chord_analytical_kN"], rel=0.04)
    assert res["sls_deflection_mm"] < res["sls_deflection_limit_mm"]


def test_out_of_scope_rejections():
    with pytest.raises(ValueError, match="n_panels"):
        rc.check_pipe_bridge(_inp(n_panels=7))
    with pytest.raises(ValueError, match="span_m"):
        rc.check_pipe_bridge(_inp(span_m=50.0))
