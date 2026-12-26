"""Cross-section classification to EN 1993-1-1:2005, clause 5.5 and Table 5.2.

Units: mm, MPa, N and Nmm. Compression and sagging moment are positive.

The limit values are transcribed from the reproduction of Table 5.2 in SCI
P362 (see ``verification/metadata.json``). The transcription is not yet
confirmed against the licensed standard.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

from .section import ISection, SectionProperties

EPSILON_BASE = 235.0

WEB_BENDING = (72.0, 83.0, 124.0)
WEB_COMPRESSION = (33.0, 38.0, 42.0)
# The flange of a doubly symmetric section under major-axis bending and
# axial compression carries a uniform stress across its width.
FLANGE_COMPRESSION = (9.0, 10.0, 14.0)


def epsilon(fy: float) -> float:
    """Return the classification factor sqrt(235 / fy)."""
    if fy <= 0.0:
        raise ValueError("fy must be positive.")
    return sqrt(EPSILON_BASE / fy)


def class_from_limits(c_over_t: float, limits: tuple[float, float, float]) -> int:
    """Return the first class whose c/t limit is not exceeded."""
    for number, limit in enumerate(limits, start=1):
        if c_over_t <= limit:
            return number
    return 4


@dataclass(frozen=True)
class Classification:
    web_class: int
    flange_class: int
    section_class: int
    web_c_over_t: float
    flange_c_over_t: float
    web_limits: tuple[float, float, float]
    flange_limits: tuple[float, float, float]
    epsilon: float
    basis: str
    alpha: float | None = None
    psi: float | None = None


def _web_limits_combined(
    eps: float, alpha: float, psi: float
) -> tuple[float, float, float]:
    """Class 1 to 3 c/t limits of a web in bending and compression."""
    if alpha < 0.5:
        denominator = 13.0 * alpha - 1.0
        if denominator <= 0.0:
            raise ValueError(
                "Web alpha below 1/13 is outside the Table 5.2 formulas; out of scope."
            )
        limit_1 = 396.0 * eps / denominator
        limit_2 = 456.0 * eps / denominator
    else:
        limit_1 = 36.0 * eps / alpha
        limit_2 = 41.5 * eps / alpha
    if psi > -1.0:
        limit_3 = 42.0 * eps / (0.67 + 0.33 * psi)
    else:
        limit_3 = 62.0 * eps * (1.0 - psi) * sqrt(-psi)
    return (limit_1, limit_2, limit_3)


def classify(
    section: ISection,
    props: SectionProperties,
    fy: float,
    N_Ed_N: float = 0.0,
    M_y_Ed_Nmm: float = 0.0,
) -> Classification:
    """Classify the web, the compression flange and the section.

    ``N_Ed_N`` is the design axial force (compression positive) and
    ``M_y_Ed_Nmm`` the design major-axis moment. The web is classified for
    pure bending, pure compression or bending with axial force, depending on
    which actions are present.
    """
    if N_Ed_N < 0.0 or M_y_Ed_Nmm < 0.0:
        raise ValueError("Only non-negative NEd (compression) and My,Ed are supported.")

    eps = epsilon(fy)
    web_ratio = section.c_web / section.tw
    flange_ratio = section.c_flange / section.tf
    flange_limits = tuple(limit * eps for limit in FLANGE_COMPRESSION)

    alpha = psi = None
    if N_Ed_N == 0.0:
        web_limits = tuple(limit * eps for limit in WEB_BENDING)
        basis = "pure_bending"
    elif M_y_Ed_Nmm == 0.0:
        web_limits = tuple(limit * eps for limit in WEB_COMPRESSION)
        basis = "pure_compression"
    else:
        alpha = 0.5 * (1.0 + N_Ed_N / (fy * section.c_web * section.tw))
        psi = 2.0 * N_Ed_N / (props.A * fy) - 1.0
        if alpha >= 1.0:
            # The web is compressed over its full depth in the plastic state.
            web_limits = tuple(limit * eps for limit in WEB_COMPRESSION)
            basis = "combined_web_fully_compressed"
        else:
            web_limits = _web_limits_combined(eps, alpha, psi)
            basis = "combined"

    web_class = class_from_limits(web_ratio, web_limits)
    flange_class = class_from_limits(flange_ratio, flange_limits)
    return Classification(
        web_class=web_class,
        flange_class=flange_class,
        section_class=max(web_class, flange_class),
        web_c_over_t=web_ratio,
        flange_c_over_t=flange_ratio,
        web_limits=web_limits,
        flange_limits=flange_limits,
        epsilon=eps,
        basis=basis,
        alpha=alpha,
        psi=psi,
    )
