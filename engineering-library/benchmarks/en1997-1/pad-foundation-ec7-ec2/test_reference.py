"""Independent verification tests for EN 1997-1 + EN 1992-1-1 pad foundation checks."""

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
    for fn, payload in build_all().items():
        assert json.loads((REFERENCES_DIR / fn).read_text(encoding="utf-8")) == payload


def test_annex_d_bearing_factors_exact_phi30():
    # Classic closed-form check at phi = 30 deg: Nq = 18.4011, Nc = 30.1396, Ngamma = 20.0931
    f = rc.drained_bearing_factors(math.radians(30.0))
    assert f["Nq"] == pytest.approx(18.40112, rel=1e-4)
    assert f["Nc"] == pytest.approx(30.13962, rel=1e-4)
    assert f["Ngamma"] == pytest.approx(20.09308, rel=1e-4)


def test_drained_and_undrained_pad_examples():
    ex = build_all()["worked_examples.json"]
    for key in ("drained_portal_column_pad", "undrained_clay_pad"):
        res = rc.check_pad_foundation(rc.PadFoundationInput(**ex[key]["input"]))
        assert 0.0 < res["util_bearing"] < 1.0
        assert 0.0 < res["util_sliding"] < 1.0
        assert 0.0 < res["util_flexure"] < 1.0
        assert 0.0 < res["util_punching"] < 1.0


def test_out_of_scope_rejections():
    base = dict(
        B_m=2.4, L_m=2.8, h_m=0.6, embedment_D_m=1.2, cx_m=0.45, cy_m=0.45,
        V_col_Ed_kN=500.0, H_Ed_kN=40.0, M_B_Ed_kNm=0.0, M_L_Ed_kNm=0.0,
        soil_mode="drained", gamma_soil_kN_m3=19.0, phi_k_deg=30.0,
    )
    with pytest.raises(ValueError, match="eccentricity"):
        rc.check_pad_foundation(rc.PadFoundationInput(**{**base, "M_B_Ed_kNm": 600.0}))
    with pytest.raises(ValueError, match="B_m must be <= L_m"):
        rc.check_pad_foundation(rc.PadFoundationInput(**{**base, "B_m": 3.0, "L_m": 2.4}))
    with pytest.raises(ValueError, match="phi_k_deg"):
        rc.check_pad_foundation(rc.PadFoundationInput(**{**base, "phi_k_deg": 50.0}))
