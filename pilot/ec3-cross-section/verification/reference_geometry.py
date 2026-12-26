"""Independent reference for section properties by numerical integration.

The cross-section is cut into horizontal strips of constant width and the
properties are summed over the strips. Nothing here uses the closed-form
expressions of the package under test.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class IntegratedProperties:
    A: float
    Iy: float
    Iz: float
    Wpl_y: float
    Wpl_z: float


def strip_width(h: float, b: float, tw: float, tf: float, r: float, y: float) -> float:
    """Total material width of the section at height ``y`` from the centroid."""
    hw = h - 2.0 * tf
    ay = abs(y)
    if ay >= hw / 2.0:
        return b
    dy = ay - (hw / 2.0 - r)
    if dy <= 0.0:
        return tw
    return tw + 2.0 * (r - sqrt(r * r - dy * dy))


def integrate(
    h: float, b: float, tw: float, tf: float, r: float, strips: int = 200_000
) -> IntegratedProperties:
    """Integrate the section properties with the midpoint rule."""
    dz = h / strips
    area = iy = iz = wpl_y = wpl_z = 0.0
    for i in range(strips):
        y = -h / 2.0 + (i + 0.5) * dz
        w = strip_width(h, b, tw, tf, r, y)
        area += w * dz
        iy += w * y * y * dz
        iz += w**3 / 12.0 * dz
        wpl_y += w * abs(y) * dz
        wpl_z += w * w / 4.0 * dz
    return IntegratedProperties(A=area, Iy=iy, Iz=iz, Wpl_y=wpl_y, Wpl_z=wpl_z)
