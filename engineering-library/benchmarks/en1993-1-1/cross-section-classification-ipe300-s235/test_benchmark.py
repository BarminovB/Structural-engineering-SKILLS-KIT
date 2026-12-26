"""Comparison tests against pinned EurocodePy 2027.1.0.

Skipped when EurocodePy is not installed.
"""
from math import isclose

import pytest

pytest.importorskip(
    "eurocodepy.ec3.classification",
    reason="EurocodePy is not installed; package comparison is skipped.",
)
from eurocodepy import ec3
from eurocodepy.ec3 import classification as cl
from eurocodepy.ec3.classification import SectionClass

from reference_calculation import ISection, classify_ipe


SECTION = ISection(h=300.0, b=150.0, tw=7.1, tf=10.7, r=15.0)
FY = 235.0


@pytest.mark.xfail(
    strict=True,
    reason="Pinned release applies a partial plastic web compression fraction to a pure uniform-compression case; expected IPE500 web/section Class 3."
)
def test_eurocodepy_ipe500_pure_compression_matches_published_example():
    """Independent pure-compression check using published IPE500 S235 classification."""
    result = cl.classify_section(ec3.ProfilesI["IPE500"], FY, n_ed=100.0, m_ed=0.0, axis="y")
    web = next(p for p in result.parts if p.name == "web")
    assert web.psi == pytest.approx(1.0)
    assert web.alpha == pytest.approx(1.0)
    assert int(web.part_class) == 3
    assert int(result.section_class) == 3


def test_capture_current_ipe500_low_force_compression_signature():
    result = cl.classify_section(ec3.ProfilesI["IPE500"], FY, n_ed=100.0, m_ed=0.0, axis="y")
    web = next(p for p in result.parts if p.name == "web")
    assert web.alpha == pytest.approx(0.5489657455230619, rel=1e-12)
    assert web.psi == pytest.approx(1.0)
    assert int(web.part_class) == 1
    assert int(result.section_class) == 1


def test_eurocodepy_profile_dimensions_match_manufacturer_input():
    sec = ec3.ProfilesI["IPE300"]
    assert isclose(sec.h * 10.0, SECTION.h, abs_tol=1e-12)
    assert isclose(sec.b * 10.0, SECTION.b, abs_tol=1e-12)
    assert isclose(sec.tw * 10.0, SECTION.tw, abs_tol=1e-12)
    assert isclose(sec.tf * 10.0, SECTION.tf, abs_tol=1e-12)
    assert isclose(sec.r * 10.0, SECTION.r, abs_tol=1e-12)


def test_eurocodepy_matches_independent_pure_major_axis_bending():
    ref = classify_ipe(SECTION, FY, "pure_major_axis_bending")
    result = cl.classify_section(ec3.ProfilesI["IPE300"], FY, n_ed=0.0, m_ed=100.0, axis="y")
    assert int(result.section_class) == ref.section_class
    parts = {p.name: p for p in result.parts}
    assert int(parts["web"].part_class) == ref.web.class_number
    assert int(parts["flange"].part_class) == ref.flange.class_number
    assert isclose(parts["web"].c_over_t, ref.web.c_over_t, rel_tol=1e-12)
    assert isclose(parts["flange"].c_over_t, ref.flange.c_over_t, rel_tol=1e-12)


def test_eurocodepy_matches_uniform_compression_at_high_force_control():
    ref = classify_ipe(SECTION, FY, "uniform_compression")
    result = cl.classify_section(ec3.ProfilesI["IPE300"], FY, n_ed=800.0, m_ed=0.0, axis="y")
    assert int(result.section_class) == ref.section_class
    parts = {p.name: p for p in result.parts}
    assert int(parts["web"].part_class) == ref.web.class_number
    assert int(parts["flange"].part_class) == ref.flange.class_number
    assert parts["web"].psi == pytest.approx(1.0)
    assert parts["web"].alpha == pytest.approx(1.0)


@pytest.mark.parametrize(
    "n_ed,expected_to_xfail",
    [
        pytest.param(1.0, True, marks=pytest.mark.xfail(
            strict=True, reason="Pure-compression alpha should be 1.0; pinned release returns a load-dependent value"
        )),
        pytest.param(10.0, True, marks=pytest.mark.xfail(
            strict=True, reason="Pure-compression alpha should be 1.0; pinned release returns a load-dependent value"
        )),
        pytest.param(100.0, True, marks=pytest.mark.xfail(
            strict=True, reason="Pure-compression alpha should be 1.0; pinned release returns a load-dependent value"
        )),
        pytest.param(300.0, True, marks=pytest.mark.xfail(
            strict=True, reason="Pure-compression alpha should be 1.0; pinned release returns a load-dependent value"
        )),
        pytest.param(800.0, False),
        pytest.param(1500.0, False),
    ],
)
def test_eurocodepy_uniform_compression_alpha_is_invariant_to_force_magnitude(
    n_ed, expected_to_xfail
):
    """For MEd=0, uniform compression requires alpha=1 and Class 2 at every positive NEd."""
    ref = classify_ipe(SECTION, FY, "uniform_compression")
    result = cl.classify_section(
        ec3.ProfilesI["IPE300"], FY, n_ed=n_ed, m_ed=0.0, axis="y"
    )
    web = next(p for p in result.parts if p.name == "web")
    assert web.psi == pytest.approx(1.0)
    assert web.alpha == pytest.approx(1.0)
    assert int(web.part_class) == ref.web.class_number
    assert int(result.section_class) == ref.section_class


def test_capture_current_low_force_compression_defect_signature():
    result = cl.classify_section(ec3.ProfilesI["IPE300"], FY, n_ed=100.0, m_ed=0.0, axis="y")
    web = next(p for p in result.parts if p.name == "web")
    assert web.alpha == pytest.approx(0.6205431868870228, rel=1e-12)
    assert web.psi == pytest.approx(1.0)
    assert web.part_class == SectionClass.CLASS_1
    assert result.section_class == SectionClass.CLASS_1


def test_eurocodepy_internal_part_uniform_compression_limits():
    eps = cl.epsilon(FY)
    assert cl.classify_internal_part(33.0, eps, psi=1.0, alpha=1.0) == SectionClass.CLASS_1
    assert cl.classify_internal_part(33.000001, eps, psi=1.0, alpha=1.0) == SectionClass.CLASS_2
    assert cl.classify_internal_part(38.0, eps, psi=1.0, alpha=1.0) == SectionClass.CLASS_2
    assert cl.classify_internal_part(38.000001, eps, psi=1.0, alpha=1.0) == SectionClass.CLASS_3
    assert cl.classify_internal_part(42.0, eps, psi=1.0, alpha=1.0) == SectionClass.CLASS_3
    assert cl.classify_internal_part(42.000001, eps, psi=1.0, alpha=1.0) == SectionClass.CLASS_4


def test_eurocodepy_outstand_uniform_compression_limits():
    eps = cl.epsilon(FY)
    assert cl.classify_outstand_part(9.0, eps) == SectionClass.CLASS_1
    assert cl.classify_outstand_part(9.000001, eps) == SectionClass.CLASS_2
    assert cl.classify_outstand_part(10.0, eps) == SectionClass.CLASS_2
    assert cl.classify_outstand_part(10.000001, eps) == SectionClass.CLASS_3
    assert cl.classify_outstand_part(14.0, eps) == SectionClass.CLASS_3
    assert cl.classify_outstand_part(14.000001, eps) == SectionClass.CLASS_4
