"""Independent verification tests for the hangar-portal-frame typical structure."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import reference_calculation as rc  # noqa: E402
from build_skill_references import REFERENCES_DIR, build_all  # noqa: E402


def _base_input(**overrides) -> rc.PortalHangarInput:
    kwargs = dict(
        span_m=18.0,
        eaves_height_m=6.0,
        roof_pitch_deg=10.0,
        frame_spacing_m=6.0,
        building_length_m=30.0,
        base_type="pinned",
        column_profile="IPE450",
        rafter_profile="IPE400",
        steel_grade="S355",
        roof_dead_kN_m2=0.45,
        snow_sk_kN_m2=1.20,
        vb_0_m_s=26.0,
        terrain_category="II",
        agR_m_s2=1.50,
        ground_type="B",
    )
    kwargs.update(overrides)
    return rc.PortalHangarInput(**kwargs)


def test_generated_skill_references_are_up_to_date():
    for filename, payload in build_all().items():
        path = REFERENCES_DIR / filename
        assert path.is_file()
        assert json.loads(path.read_text(encoding="utf-8")) == payload


def test_hangar_18m_equilibrium_and_lambda():
    res = rc.check_portal_hangar(_base_input())
    assert res["actions"]["lambda_ec8"] == 1.0
    for cname, cres in res["combinations"].items():
        assert cres["max_equilibrium_residual"] < 1e-6, f"Equilibrium residual failed for {cname}"
    assert 0.0 < res["governing_uls"]["column_utilisation"] < 1.5
    assert 0.0 < res["governing_uls"]["rafter_utilisation"] < 1.5


def test_fixed_base_stiffer_than_pinned_base():
    r_pin = rc.check_portal_hangar(_base_input(base_type="pinned"))
    r_fix = rc.check_portal_hangar(_base_input(base_type="fixed"))
    assert r_fix["actions"]["T1_rayleigh_s"] < r_pin["actions"]["T1_rayleigh_s"]
    assert r_fix["sls"]["eaves_sway_mm"] < r_pin["sls"]["eaves_sway_mm"]
    assert r_fix["sls"]["apex_deflection_mm"] < r_pin["sls"]["apex_deflection_mm"]


def test_out_of_scope_rejections():
    with pytest.raises(ValueError, match="span_m"):
        rc.check_portal_hangar(_base_input(span_m=45.0))
    with pytest.raises(ValueError, match="roof_pitch_deg"):
        rc.check_portal_hangar(_base_input(roof_pitch_deg=35.0))
    with pytest.raises(ValueError, match="base_type"):
        rc.check_portal_hangar(_base_input(base_type="semi_rigid"))
