"""Section properties against numerical integration and published tables."""

from math import isclose, pi, sqrt

import pytest

from reference_geometry import integrate
from sesk_pilot.section import FILLET_CENTROID, FILLET_INERTIA, ISection, properties

IPE300 = ISection("IPE300", h=300.0, b=150.0, tw=7.1, tf=10.7, r=15.0)
IPE450 = ISection("IPE450", h=450.0, b=190.0, tw=9.4, tf=14.6, r=21.0)
IPE500 = ISection("IPE500", h=500.0, b=200.0, tw=10.2, tf=16.0, r=21.0)
HEM500 = ISection("HEM500", h=524.0, b=306.0, tw=21.0, tf=40.0, r=27.0)

# Tabulated design properties for S235 from the eurocodeapplied.com profile
# table; see verification/metadata.json for the source record.
PUBLISHED = {
    IPE300: dict(
        A=5381.0, Iy=83.56e6, Iz=6.038e6, Wel_y=557.1e3, Wpl_y=628.4e3,
        Wel_z=80.50e3, Wpl_z=125.2e3, Av_z=2568.0,
    ),
    IPE450: dict(A=9882.0, Wpl_y=1702e3, Av_z=5085.0),
    IPE500: dict(
        A=11552.0, Iy=482.0e6, Iz=21.42e6, Wel_y=1928e3, Wpl_y=2194e3,
        Wel_z=214.2e3, Wpl_z=335.9e3, Av_z=5987.0,
    ),
}


@pytest.mark.parametrize("section", [IPE300, IPE450, IPE500, HEM500])
def test_properties_match_numerical_integration(section: ISection):
    computed = properties(section)
    ref = integrate(section.h, section.b, section.tw, section.tf, section.r)
    assert isclose(computed.A, ref.A, rel_tol=1e-4)
    assert isclose(computed.Iy, ref.Iy, rel_tol=1e-4)
    assert isclose(computed.Iz, ref.Iz, rel_tol=1e-4)
    assert isclose(computed.Wpl_y, ref.Wpl_y, rel_tol=1e-4)
    assert isclose(computed.Wpl_z, ref.Wpl_z, rel_tol=1e-4)


@pytest.mark.parametrize("section", list(PUBLISHED))
def test_properties_match_published_table(section: ISection):
    computed = properties(section)
    for key, published in PUBLISHED[section].items():
        assert isclose(getattr(computed, key), published, rel_tol=1e-3), key


def test_hem500_properties_match_published_benchmark():
    """HEM 500 values quoted in the SOFiSTiK benchmark DCE-EN20."""
    computed = properties(HEM500)
    assert isclose(computed.A, 344.298e2, rel_tol=1e-4)
    assert isclose(computed.Wpl_y, 7094.2e3, rel_tol=2e-4)
    assert isclose(computed.Av_z, 129.498e2, rel_tol=1e-4)


def test_clear_widths():
    assert isclose(IPE300.c_web, 248.6, abs_tol=1e-9)
    assert isclose(IPE300.c_flange, 56.45, abs_tol=1e-9)
    assert isclose(IPE500.c_web, 426.0, abs_tol=1e-9)
    assert isclose(IPE500.c_flange, 73.9, abs_tol=1e-9)
    assert isclose(IPE450.c_web, 378.8, abs_tol=1e-9)
    assert isclose(IPE450.c_flange, 69.3, abs_tol=1e-9)


def test_web_area_is_depth_between_flanges_times_thickness():
    assert isclose(properties(IPE300).Aw, 278.6 * 7.1, rel_tol=1e-12)
    assert isclose(properties(HEM500).Aw, 444.0 * 21.0, rel_tol=1e-12)


def test_fillet_constants_by_integration():
    """Fillet centroid and centroidal inertia from a square less a quarter disc.

    For unit radius and v measured from the flange underside, the fillet width
    is 1 - sqrt(1 - (1 - v)**2). The constants must match the integrals of
    that shape.
    """
    n = 100_000
    dv = 1.0 / n
    widths = [
        1.0 - sqrt(1.0 - (1.0 - (i + 0.5) * dv) ** 2) for i in range(n)
    ]
    area = sum(widths) * dv
    centroid = sum(w * (i + 0.5) * dv for i, w in enumerate(widths)) * dv / area
    inertia = sum(w * ((i + 0.5) * dv - centroid) ** 2 for i, w in enumerate(widths)) * dv
    assert isclose(area, 1.0 - pi / 4.0, abs_tol=1e-6)
    assert isclose(FILLET_CENTROID, centroid, abs_tol=1e-6)
    assert isclose(FILLET_INERTIA, inertia, abs_tol=1e-6)


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(h=-300.0, b=150.0, tw=7.1, tf=10.7, r=15.0),
        dict(h=300.0, b=150.0, tw=7.1, tf=10.7, r=-1.0),
        dict(h=300.0, b=150.0, tw=7.1, tf=160.0, r=15.0),
        dict(h=300.0, b=5.0, tw=7.1, tf=10.7, r=15.0),
    ],
)
def test_invalid_dimensions_are_rejected(kwargs):
    with pytest.raises(ValueError):
        ISection("invalid", **kwargs)
