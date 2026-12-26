"""Geometry and section properties of rolled doubly symmetric I/H sections.

Lengths are in mm, areas in mm2, second moments in mm4 and section moduli
in mm3. The model is two flange rectangles, one web rectangle and four root
fillets, built from the nominal dimensions h, b, tw, tf and r of the product
standard (EN 10365).

The closed-form expressions are derived in ``verification/methodology.md`` and
checked against numerical integration in ``tests/test_section.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import pi

# Centroid of one root fillet, as a fraction of r, measured from the
# web/flange junction towards the section centroid. It follows from the
# fillet area being a square of side r less a quarter disc of radius r.
FILLET_CENTROID = (10.0 - 3.0 * pi) / (3.0 * (4.0 - pi))

# Second moment of one root fillet about its own centroid, as a fraction of
# r**4. The fillet is a square of side r less a quarter disc of radius r, so
# its inertia is that of the square plus the parallel-axis term, less the same
# two terms for the quarter disc. By symmetry the value is the same about both
# centroidal axes.
FILLET_INERTIA = (
    1.0 / 12.0
    + (0.5 - FILLET_CENTROID) ** 2
    - (pi / 16.0 - 4.0 / (9.0 * pi))
    - (pi / 4.0) * (1.0 - 4.0 / (3.0 * pi) - FILLET_CENTROID) ** 2
)


@dataclass(frozen=True)
class ISection:
    """Nominal dimensions of a rolled I or H section with equal flanges."""

    name: str
    h: float
    b: float
    tw: float
    tf: float
    r: float

    def __post_init__(self) -> None:
        if min(self.h, self.b, self.tw, self.tf) <= 0.0:
            raise ValueError("h, b, tw and tf must be positive.")
        if self.r < 0.0:
            raise ValueError("The root radius r cannot be negative.")
        if 2.0 * self.tf >= self.h:
            raise ValueError("The flange thickness leaves no web depth.")
        if self.tw >= self.b:
            raise ValueError("The web thickness exceeds the flange width.")
        if self.c_web <= 0.0 or self.c_flange <= 0.0:
            raise ValueError("The root radius leaves no clear plate width.")

    @property
    def hw(self) -> float:
        """Depth of the web between the flanges."""
        return self.h - 2.0 * self.tf

    @property
    def c_web(self) -> float:
        """Clear width of the web between the root fillets (Table 5.2)."""
        return self.h - 2.0 * self.tf - 2.0 * self.r

    @property
    def c_flange(self) -> float:
        """Clear outstand of one flange beyond the root fillet (Table 5.2)."""
        return (self.b - self.tw - 2.0 * self.r) / 2.0


@dataclass(frozen=True)
class SectionProperties:
    A: float
    Iy: float
    Iz: float
    Wel_y: float
    Wpl_y: float
    Wel_z: float
    Wpl_z: float
    Av_z: float
    Aw: float


def properties(section: ISection, eta: float = 1.2) -> SectionProperties:
    """Return the section properties of ``section``.

    ``eta`` is the shear-area factor of EN 1993-1-1, 6.2.6(3); 1.2 applies for
    steel grades up to S460.
    """
    hw = section.hw
    fillet = (1.0 - pi / 4.0) * section.r**2
    fillet_inertia = FILLET_INERTIA * section.r**4
    y_f = hw / 2.0 - FILLET_CENTROID * section.r
    z_f = section.tw / 2.0 + FILLET_CENTROID * section.r

    area = 2.0 * section.b * section.tf + hw * section.tw + 4.0 * fillet
    iy = (
        section.b * section.h**3 - (section.b - section.tw) * hw**3
    ) / 12.0 + 4.0 * (fillet * y_f**2 + fillet_inertia)
    iz = (
        2.0 * section.tf * section.b**3 + hw * section.tw**3
    ) / 12.0 + 4.0 * (fillet * z_f**2 + fillet_inertia)
    wpl_y = (
        section.b * section.h**2 - (section.b - section.tw) * hw**2
    ) / 4.0 + 4.0 * fillet * y_f
    wpl_z = (
        2.0 * section.tf * section.b**2 + hw * section.tw**2
    ) / 4.0 + 4.0 * fillet * z_f
    av_z = max(
        area - 2.0 * section.b * section.tf + (section.tw + 2.0 * section.r) * section.tf,
        eta * hw * section.tw,
    )
    return SectionProperties(
        A=area,
        Iy=iy,
        Iz=iz,
        Wel_y=2.0 * iy / section.h,
        Wpl_y=wpl_y,
        Wel_z=2.0 * iz / section.b,
        Wpl_z=wpl_z,
        Av_z=av_z,
        Aw=hw * section.tw,
    )
