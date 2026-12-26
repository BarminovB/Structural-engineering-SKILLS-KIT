"""Independent EN 1993-1-1 Table 5.2 classification reference.

No EurocodePy imports. Dimensions are mm; fy is MPa.
This deliberately implements only the two stress states in this benchmark.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class ISection:
    h: float
    b: float
    tw: float
    tf: float
    r: float


@dataclass(frozen=True)
class PartResult:
    c_over_t: float
    class_number: int


@dataclass(frozen=True)
class SectionResult:
    epsilon: float
    c_web: float
    c_flange: float
    web: PartResult
    flange: PartResult
    section_class: int


def class_from_limits(c_over_t: float, limits: tuple[float, float, float]) -> int:
    """Return the first class whose limit is not exceeded."""
    if c_over_t <= limits[0]:
        return 1
    if c_over_t <= limits[1]:
        return 2
    if c_over_t <= limits[2]:
        return 3
    return 4


def classify_ipe(i_section: ISection, fy: float, stress_state: str) -> SectionResult:
    if fy <= 0.0:
        raise ValueError("fy must be positive.")
    if min(i_section.h, i_section.b, i_section.tw, i_section.tf) <= 0.0:
        raise ValueError("Section dimensions must be positive.")
    if i_section.r < 0.0:
        raise ValueError("Root radius cannot be negative.")

    eps = sqrt(235.0 / fy)
    c_web = i_section.h - 2.0 * i_section.tf - 2.0 * i_section.r
    c_flange = (i_section.b - i_section.tw - 2.0 * i_section.r) / 2.0
    if c_web <= 0.0 or c_flange <= 0.0:
        raise ValueError("Invalid clear plate width.")

    web_ratio = c_web / i_section.tw
    flange_ratio = c_flange / i_section.tf

    if stress_state == "pure_major_axis_bending":
        web_limits = (72.0 * eps, 83.0 * eps, 124.0 * eps)
    elif stress_state == "uniform_compression":
        web_limits = (33.0 * eps, 38.0 * eps, 42.0 * eps)
    else:
        raise ValueError("Unsupported stress state for this benchmark.")

    flange_limits = (9.0 * eps, 10.0 * eps, 14.0 * eps)
    web = PartResult(web_ratio, class_from_limits(web_ratio, web_limits))
    flange = PartResult(flange_ratio, class_from_limits(flange_ratio, flange_limits))
    return SectionResult(
        epsilon=eps,
        c_web=c_web,
        c_flange=c_flange,
        web=web,
        flange=flange,
        section_class=max(web.class_number, flange.class_number),
    )
