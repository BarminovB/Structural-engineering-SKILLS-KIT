"""Build the reference data of the EC1 wind actions skill.

Usage (from anywhere):

    python engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/build_skill_references.py

Writes three JSON files into ``skills/engineering/ec1-wind-actions/references/``:

    terrain_and_wall_tables.json   Table 4.1 terrain parameters, kr factors and Table 7.1 wall cpe tables
    qp_profiles.json               computed qp(z) profiles across terrain categories 0..IV
    worked_examples.json           published JRC and profile benchmark cases with sources and tolerances
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from reference_calculation import (  # noqa: E402
    K_I,
    RHO_AIR_KG_M3,
    TERRAIN_TABLE_4_1,
    WALL_CPE_TABLE_7_1,
    Z0_II_M,
    Z_MAX_M,
    compute_qp,
)

REPO_ROOT = HERE.parents[3]
SKILL_DIR = REPO_ROOT / "skills" / "engineering" / "ec1-wind-actions"
REFERENCES_DIR = SKILL_DIR / "references"
DATE = "2026-12-27"


def build_terrain_and_wall_tables() -> dict:
    terrains = []
    for cat, (z0, z_min) in TERRAIN_TABLE_4_1.items():
        kr = 0.19 * (z0 / Z0_II_M) ** 0.07
        terrains.append(
            {
                "category": cat,
                "z0_m": z0,
                "z_min_m": z_min,
                "kr": round(kr, 10),
            }
        )
    wall_rows = []
    for h_over_d, zones in WALL_CPE_TABLE_7_1:
        wall_rows.append(
            {
                "h_over_d": h_over_d,
                "zones": {z: {"cpe_10": v[0], "cpe_1": v[1]} for z, v in zones.items()},
            }
        )
    return {
        "title": "EN 1991-1-4:2005+A1:2010 terrain categories (Table 4.1) and vertical wall pressure coefficients (Table 7.1), CEN recommended",
        "status": "Draft - Engineering Verification Pending. Not for design use.",
        "generator": "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/build_skill_references.py",
        "date": DATE,
        "basis": {
            "standard": "EN 1991-1-4:2005+A1:2010",
            "national_annex": "CEN recommended values only",
            "rho_kg_m3": RHO_AIR_KG_M3,
            "k_I": K_I,
            "z0_II_m": Z0_II_M,
            "z_max_m": Z_MAX_M,
            "co_default": 1.0,
            "cs_cd_default": 1.0,
        },
        "terrain_table_4_1": terrains,
        "wall_cpe_table_7_1": wall_rows,
        "interpolation_rules": {
            "h_over_d_below_0_25": "clamp to h/d = 0.25 row",
            "h_over_d_between_0_25_and_1_0": "linear interpolation between 0.25 and 1.0",
            "h_over_d_between_1_0_and_5_0": "linear interpolation between 1.0 and 5.0",
            "h_over_d_above_5_0": "out of scope (raise ValueError)",
            "loaded_area_between_1_and_10_m2": "cpe = cpe_1 - (cpe_1 - cpe_10) * log10(A_m2)",
        },
    }


def build_qp_profiles() -> dict:
    heights = (1.0, 2.0, 5.0, 7.3, 10.0, 15.0, 20.0, 30.0, 50.0, 100.0, 200.0)
    profiles = []
    for cat in TERRAIN_TABLE_4_1:
        rows = []
        for z in heights:
            res = compute_qp(z, 26.0, cat)
            rows.append(
                {
                    "z_m": z,
                    "z_eff_m": res.z_eff_m,
                    "cr": round(res.cr, 8),
                    "vm_m_s": round(res.vm_m_s, 6),
                    "Iv": round(res.Iv, 8),
                    "ce": round(res.ce, 8),
                    "qp_Pa": round(res.qp_Pa, 4),
                    "qp_kPa": round(res.qp_kPa, 6),
                }
            )
        profiles.append({"terrain_category": cat, "vb_m_s": 26.0, "qb_Pa": 422.5, "points": rows})
    return {
        "title": "Computed peak velocity pressure profiles qp(z) for vb = 26 m/s across terrain categories 0 to IV",
        "status": "Computed values, pending engineering verification. Not for design use.",
        "generator": "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/build_skill_references.py",
        "date": DATE,
        "profiles": profiles,
    }


def build_worked_examples() -> dict:
    return {
        "title": "Published comparison examples for EN 1991-1-4:2005+A1:2010 wind velocity pressure and building walls",
        "status": "Published comparison targets; pending engineering verification against the licensed standard.",
        "generator": "engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/build_skill_references.py",
        "date": DATE,
        "sources": [
            {
                "id": "jrc_sx016a_en_eu",
                "title": "Worked Example: Determination of loads on a building envelope (SX016a-EN-EU)",
                "publisher": "European Commission Joint Research Centre (JRC)",
                "url": "https://eurocodes.jrc.ec.europa.eu/sites/default/files/2022-06/SX016a-EN-EU.pdf",
                "rights_status": "unresolved_link_and_cite",
            },
            {
                "id": "eurocodeapplied_verification_en1991",
                "title": "Quality Assurance & Verification for structural design calculations in eurocodeapplied.com (pp. 2-6)",
                "publisher": "eurocodeapplied.com",
                "date": "2026-11-10",
                "url": "https://eurocodeapplied.com/verification",
                "rights_status": "unresolved_link_and_cite",
            },
        ],
        "qp_cases": [
            {
                "id": "jrc_sx016a_cat_ii_z_7_3m",
                "source": "jrc_sx016a_en_eu",
                "input": {"z_m": 7.3, "vb_0_m_s": 26.0, "terrain_category": "II"},
                "expected": {"qb_kPa": {"value": 0.4225, "rel_tol": 1e-6}, "qp_kPa": {"value": 0.911, "rel_tol": 1.5e-3}},
            },
            {
                "id": "sesk_cat_iii_z_15m",
                "source": "jrc_sx016a_en_eu",
                "input": {"z_m": 15.0, "vb_0_m_s": 26.0, "terrain_category": "III"},
                "expected": {
                    "kr": {"value": 0.2153893316, "rel_tol": 1e-7},
                    "cr": {"value": 0.8426080202, "rel_tol": 1e-7},
                    "Iv": {"value": 0.2556222186, "rel_tol": 1e-7},
                    "qp_Pa": {"value": 836.7231081, "rel_tol": 1e-7},
                },
            },
        ],
        "profile_cat_iii_vb_30_cases": [
            {"z_m": 0.01, "qp_kPa": 0.720},
            {"z_m": 5.0, "qp_kPa": 0.720},
            {"z_m": 5.5, "qp_kPa": 0.752},
            {"z_m": 10.0, "qp_kPa": 0.961},
            {"z_m": 20.0, "qp_kPa": 1.227},
            {"z_m": 25.0, "qp_kPa": 1.318},
            {"z_m": 30.0, "qp_kPa": 1.395},
            {"z_m": 35.0, "qp_kPa": 1.460},
            {"z_m": 40.0, "qp_kPa": 1.519},
            {"z_m": 45.0, "qp_kPa": 1.570},
            {"z_m": 50.0, "qp_kPa": 1.618},
        ],
        "building_wall_cases": [
            {
                "id": "jrc_sx016a_hall_walls_D_and_E",
                "source": "jrc_sx016a_en_eu",
                "input": {
                    "vb_0_m_s": 26.0,
                    "terrain_category": "II",
                    "h_m": 7.3,
                    "d_m": 30.0,
                    "b_m": 12.0,
                    "area_m2": 10.0,
                    "cpi_values": [0.0, 0.2],
                },
                "expected": {
                    "cpe_D": {"value": 0.7, "rel_tol": 1e-6},
                    "cpe_E": {"value": -0.3, "rel_tol": 1e-6},
                    "we_D_kPa": {"value": 0.6375, "rel_tol": 2e-3},
                    "wnet_E_min_suction_kPa": {"value": -0.4556, "rel_tol": 2e-3},
                },
            }
        ],
    }


def build_all() -> dict[str, dict]:
    return {
        "terrain_and_wall_tables.json": build_terrain_and_wall_tables(),
        "qp_profiles.json": build_qp_profiles(),
        "worked_examples.json": build_worked_examples(),
    }


def main() -> int:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, payload in build_all().items():
        path = REFERENCES_DIR / filename
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print("wrote", path.relative_to(REPO_ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
