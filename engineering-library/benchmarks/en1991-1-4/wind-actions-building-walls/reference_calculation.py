"""Independent reference calculation for EN 1991-1-4:2005+A1:2010 wind actions.

Scope: basic velocity and velocity pressure (4.2, 4.5), terrain categories 0..IV
(4.3.2 Table 4.1), mean wind velocity, turbulence intensity and peak velocity
pressure qp(z) (4.3.1, 4.4, 4.5), windward reference height strips (7.2.2 Fig. 7.4),
side-wall zones A/B/C and external pressure coefficients cpe (Table 7.1, Fig. 7.2),
and internal / net wall pressures (7.2.9, 5.2) with CEN recommended parameters.

Standard library only; zero external or SESK package imports.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, isfinite, log, log10

RHO_AIR_KG_M3 = 1.25
K_I = 1.0
Z0_II_M = 0.05
Z_MAX_M = 200.0

TERRAIN_TABLE_4_1: dict[str, tuple[float, float]] = {
    "0": (0.003, 1.0),
    "I": (0.01, 1.0),
    "II": (0.05, 2.0),
    "III": (0.3, 5.0),
    "IV": (1.0, 10.0),
}

# EN 1991-1-4 Table 7.1: h/d -> {zone: (cpe_10, cpe_1)}
WALL_CPE_TABLE_7_1: tuple[tuple[float, dict[str, tuple[float, float]]], ...] = (
    (
        0.25,
        {
            "A": (-1.2, -1.4),
            "B": (-0.8, -1.1),
            "C": (-0.5, -0.5),
            "D": (0.7, 1.0),
            "E": (-0.3, -0.3),
        },
    ),
    (
        1.0,
        {
            "A": (-1.2, -1.4),
            "B": (-0.8, -1.1),
            "C": (-0.5, -0.5),
            "D": (0.8, 1.0),
            "E": (-0.5, -0.5),
        },
    ),
    (
        5.0,
        {
            "A": (-1.2, -1.4),
            "B": (-0.8, -1.1),
            "C": (-0.5, -0.5),
            "D": (0.8, 1.0),
            "E": (-0.7, -0.7),
        },
    ),
)


def _check_num(name: str, val: float, positive: bool = True) -> None:
    if isinstance(val, bool) or not isfinite(val):
        raise ValueError(f"{name} must be a finite number.")
    if positive and val <= 0.0:
        raise ValueError(f"{name} = {val} must be positive.")


@dataclass(frozen=True)
class PeakVelocityPressureResult:
    terrain_category: str
    z_m: float
    z_eff_m: float
    z0_m: float
    z_min_m: float
    vb_m_s: float
    qb_Pa: float
    qb_kPa: float
    kr: float
    cr: float
    co: float
    vm_m_s: float
    Iv: float
    ce: float
    qp_Pa: float
    qp_kPa: float


def compute_qp(
    z_m: float,
    vb_0_m_s: float,
    terrain_category: str,
    c_dir: float = 1.0,
    c_season: float = 1.0,
    co: float = 1.0,
    k_i: float = K_I,
    rho: float = RHO_AIR_KG_M3,
) -> PeakVelocityPressureResult:
    """Compute wind velocity, turbulence and peak velocity pressure qp(z) to EN 1991-1-4 §4.2-4.5."""
    if terrain_category not in TERRAIN_TABLE_4_1:
        raise ValueError(f"Unsupported terrain category {terrain_category!r}; allowed: {tuple(TERRAIN_TABLE_4_1)}.")
    _check_num("z_m", z_m, positive=True)
    if z_m > Z_MAX_M:
        raise ValueError(f"Height z = {z_m} m exceeds EN 1991-1-4 maximum height z_max = {Z_MAX_M} m.")
    _check_num("vb_0_m_s", vb_0_m_s, positive=True)
    _check_num("c_dir", c_dir, positive=True)
    _check_num("c_season", c_season, positive=True)
    _check_num("co", co, positive=True)
    if co < 1.0:
        raise ValueError(f"Orography factor co = {co} must not be less than 1.0.")

    z0, z_min = TERRAIN_TABLE_4_1[terrain_category]
    z_eff = max(z_m, z_min)
    vb = c_dir * c_season * vb_0_m_s
    qb = 0.5 * rho * vb ** 2
    kr = 0.19 * (z0 / Z0_II_M) ** 0.07
    ln_ratio = log(z_eff / z0)
    cr = kr * ln_ratio
    vm = cr * co * vb
    iv = k_i / (co * ln_ratio)
    qp = (1.0 + 7.0 * iv) * 0.5 * rho * vm ** 2
    ce = qp / qb

    return PeakVelocityPressureResult(
        terrain_category=terrain_category,
        z_m=z_m,
        z_eff_m=z_eff,
        z0_m=z0,
        z_min_m=z_min,
        vb_m_s=vb,
        qb_Pa=qb,
        qb_kPa=qb / 1000.0,
        kr=kr,
        cr=cr,
        co=co,
        vm_m_s=vm,
        Iv=iv,
        ce=ce,
        qp_Pa=qp,
        qp_kPa=qp / 1000.0,
    )


def windward_ze_strips(h_m: float, b_m: float) -> list[dict[str, float]]:
    """Partition windward wall D into reference-height strips per EN 1991-1-4 Figure 7.4."""
    _check_num("h_m", h_m, positive=True)
    _check_num("b_m", b_m, positive=True)
    if h_m > Z_MAX_M:
        raise ValueError(f"Building height h = {h_m} m exceeds {Z_MAX_M} m.")
    if h_m <= b_m:
        return [{"z_bottom_m": 0.0, "z_top_m": h_m, "ze_m": h_m}]
    if h_m <= 2.0 * b_m:
        return [
            {"z_bottom_m": 0.0, "z_top_m": b_m, "ze_m": b_m},
            {"z_bottom_m": b_m, "z_top_m": h_m, "ze_m": h_m},
        ]
    # h > 2b: lower strip [0, b] at ze = b, upper strip [h-b, h] at ze = h, middle divided into strips <= b
    mid_height = h_m - 2.0 * b_m
    n_mid = max(1, int(ceil(mid_height / b_m)))
    dz = mid_height / n_mid
    strips = [{"z_bottom_m": 0.0, "z_top_m": b_m, "ze_m": b_m}]
    for i in range(n_mid):
        z_bot = b_m + i * dz
        z_top = b_m + (i + 1) * dz
        strips.append({"z_bottom_m": z_bot, "z_top_m": z_top, "ze_m": z_top})
    strips.append({"z_bottom_m": h_m - b_m, "z_top_m": h_m, "ze_m": h_m})
    return strips


def side_wall_zones(b_m: float, h_m: float, d_m: float) -> dict[str, float]:
    """Compute horizontal lengths (m) of side-wall zones A, B, C along depth d per Figure 7.5."""
    _check_num("b_m", b_m, positive=True)
    _check_num("h_m", h_m, positive=True)
    _check_num("d_m", d_m, positive=True)
    e = min(b_m, 2.0 * h_m)
    if e < d_m:
        return {"e_m": e, "A_m": e / 5.0, "B_m": 4.0 * e / 5.0, "C_m": d_m - e}
    if e < 5.0 * d_m:
        return {"e_m": e, "A_m": e / 5.0, "B_m": d_m - e / 5.0, "C_m": 0.0}
    return {"e_m": e, "A_m": d_m, "B_m": 0.0, "C_m": 0.0}


def interpolate_area_cpe(cpe_10: float, cpe_1: float, area_m2: float) -> float:
    """EN 1991-1-4 Figure 7.2 logarithmic interpolation between 1 m2 and 10 m2."""
    _check_num("area_m2", area_m2, positive=True)
    if area_m2 <= 1.0:
        return cpe_1
    if area_m2 >= 10.0:
        return cpe_10
    return cpe_1 - (cpe_1 - cpe_10) * log10(area_m2)


def wall_external_cpe(h_m: float, d_m: float, area_m2: float = 10.0) -> dict[str, float]:
    """EN 1991-1-4 Table 7.1 external pressure coefficients cpe for zones A, B, C, D, E."""
    _check_num("h_m", h_m, positive=True)
    _check_num("d_m", d_m, positive=True)
    _check_num("area_m2", area_m2, positive=True)
    ratio = h_m / d_m
    if ratio > 5.0:
        raise ValueError(f"Building height-to-depth ratio h/d = {ratio:.3f} > 5.0 is outside Table 7.1 scope.")

    if ratio <= 0.25:
        base = WALL_CPE_TABLE_7_1[0][1]
    elif ratio <= 1.0:
        t = (ratio - 0.25) / (1.0 - 0.25)
        low, high = WALL_CPE_TABLE_7_1[0][1], WALL_CPE_TABLE_7_1[1][1]
        base = {
            z: (low[z][0] + t * (high[z][0] - low[z][0]), low[z][1] + t * (high[z][1] - low[z][1]))
            for z in low
        }
    else:
        t = (ratio - 1.0) / (5.0 - 1.0)
        low, high = WALL_CPE_TABLE_7_1[1][1], WALL_CPE_TABLE_7_1[2][1]
        base = {
            z: (low[z][0] + t * (high[z][0] - low[z][0]), low[z][1] + t * (high[z][1] - low[z][1]))
            for z in low
        }

    return {zone: interpolate_area_cpe(c10, c1, area_m2) for zone, (c10, c1) in base.items()}


def dominant_face_cpi(opening_ratio_dom_over_rest: float, cpe_dom: float) -> float:
    """EN 1991-1-4 §7.2.9(4)-(5) internal pressure coefficient for a building with a dominant face."""
    _check_num("opening_ratio_dom_over_rest", opening_ratio_dom_over_rest, positive=True)
    if opening_ratio_dom_over_rest < 2.0:
        raise ValueError("A face is dominant only when Ao_dom / Ao_rest >= 2.0 (§7.2.9(4)).")
    if opening_ratio_dom_over_rest >= 3.0:
        return 0.90 * cpe_dom
    factor = 0.75 + 0.15 * (opening_ratio_dom_over_rest - 2.0)
    return factor * cpe_dom


def check_rectangular_building_walls(
    vb_0_m_s: float,
    terrain_category: str,
    h_m: float,
    d_m: float,
    b_m: float,
    area_m2: float = 10.0,
    cpi_values: tuple[float, ...] = (-0.3, 0.2),
    c_dir: float = 1.0,
    c_season: float = 1.0,
    co: float = 1.0,
) -> dict:
    """Complete EN 1991-1-4 rectangular building wall wind-pressure check (cs*cd = 1.0)."""
    top_qp = compute_qp(h_m, vb_0_m_s, terrain_category, c_dir=c_dir, c_season=c_season, co=co)
    strips = windward_ze_strips(h_m, b_m)
    zones_plan = side_wall_zones(b_m, h_m, d_m)
    cpe = wall_external_cpe(h_m, d_m, area_m2=area_m2)

    # Evaluate pressures at ze = h (top strip for D, full height for A, B, C, E per Route Decision 1)
    zones_result = {}
    for zone, cpe_val in cpe.items():
        if zone in ("B", "C") and zones_plan[f"{zone}_m"] == 0.0:
            continue
        we_kpa = top_qp.qp_kPa * cpe_val
        wnet_candidates = [we_kpa - top_qp.qp_kPa * cpi for cpi in cpi_values]
        zones_result[zone] = {
            "cpe": cpe_val,
            "we_kPa": we_kpa,
            "wnet_max_pressure_kPa": max(wnet_candidates),
            "wnet_min_suction_kPa": min(wnet_candidates),
        }

    windward_strips = []
    for st in strips:
        qp_st = compute_qp(st["ze_m"], vb_0_m_s, terrain_category, c_dir=c_dir, c_season=c_season, co=co)
        we_st = qp_st.qp_kPa * cpe["D"]
        wnet_st = [we_st - qp_st.qp_kPa * cpi for cpi in cpi_values]
        windward_strips.append(
            {
                **st,
                "qp_kPa": qp_st.qp_kPa,
                "we_D_kPa": we_st,
                "wnet_D_max_kPa": max(wnet_st),
                "wnet_D_min_kPa": min(wnet_st),
            }
        )

    return {
        "top_wind": top_qp,
        "h_over_d": h_m / d_m,
        "side_wall_zones_m": zones_plan,
        "cpi_values": list(cpi_values),
        "zones_at_ze_h": zones_result,
        "windward_D_strips": windward_strips,
    }
