"""Independent verification tests for EN 1993-1-8 bolts, welds and column baseplates."""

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


def test_m20_8_8_bolt_exact_table_3_4():
    # M20 8.8 (As = 245 mm2, fub = 800 MPa): Fv,Rd = 0.6*800*245/1.25 = 94.08 kN; Ft,Rd = 0.9*800*245/1.25 = 141.12 kN
    r = rc.check_bolt_table_3_4("M20", "8.8", "S355", 12.0, 40.0, 40.0, 70.0, 70.0, 60.0, 50.0)
    assert r["Fv_Rd_kN"] == pytest.approx(94.08, rel=1e-12)
    assert r["Ft_Rd_kN"] == pytest.approx(141.12, rel=1e-12)
    assert r["util_interaction"] == pytest.approx(60.0 / 94.08 + 50.0 / (1.4 * 141.12), rel=1e-12)


def test_fillet_weld_s355_exact():
    # S355 (fu = 510, beta_w = 0.90, gamma_M2 = 1.25): fvw,d = (510/sqrt(3)) / (0.90*1.25) = 261.733 MPa
    r = rc.check_fillet_weld("S355", 6.0, 200.0, 80.0, 80.0, 60.0)
    assert r["fvw_d_MPa"] == pytest.approx((510.0 / math.sqrt(3.0)) / (0.90 * 1.25), rel=1e-12)
    assert r["util_directional"] < 1.0


def test_heb300_baseplate_compression():
    r = rc.check_baseplate_compression(300.0, 300.0, 19.0, 11.0, 450.0, 450.0, 25.0, "S355", 30.0, 1200.0)
    # fjd = (2/3) * (30/1.5) = 13.3333 MPa
    assert r["fjd_MPa"] == pytest.approx(40.0 / 3.0, rel=1e-12)
    assert r["util_compression"] < 1.0


def test_out_of_scope_rejections():
    with pytest.raises(ValueError, match="Table 3.3 minimum 1.2"):
        rc.check_bolt_table_3_4("M20", "8.8", "S355", 12.0, 20.0, 40.0)
    with pytest.raises(ValueError, match="throat a"):
        rc.check_fillet_weld("S355", 2.0, 100.0, 0.0, 0.0, 50.0)
    with pytest.raises(ValueError, match="invalid baseplate"):
        rc.check_baseplate_compression(300.0, 300.0, 19.0, 11.0, 250.0, 450.0, 25.0, "S355", 30.0, 500.0)
