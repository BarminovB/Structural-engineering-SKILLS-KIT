"""Build the reference data of the EC3 member stability skill.

Usage (from anywhere):

    python engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/build_skill_references.py

Writes three JSON files into ``skills/engineering/ec3-member-stability/references/``:

    buckling_curves_and_factors.json      Table 6.1/6.2/6.5 parameters, C1 table and Annex B formulas
    torsional_and_warping_properties.json iy, iz, It, Iw and buckling curves of rolled I/H sections
    worked_examples.json                  published member stability comparison targets with sources

``test_reference.py`` regenerates the data in memory and asserts equality with
the committed files as well as reproduction of all worked examples.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from reference_calculation import (  # noqa: E402
    C1_END_MOMENT_TABLE,
    E_MPA,
    GAMMA_M1,
    G_MPA,
    IMPERFECTION_ALPHA,
    RolledIHSection,
    compute_member_properties,
    select_flexural_curves,
    select_ltb_curve,
)

REPO_ROOT = HERE.parents[3]
SKILL_DIR = REPO_ROOT / "skills" / "engineering" / "ec3-member-stability"
REFERENCES_DIR = SKILL_DIR / "references"
DATE = "2026-12-27"

NOMINAL_PROFILES = (
    ("IPE80", 80.0, 46.0, 3.8, 5.2, 5.0),
    ("IPE100", 100.0, 55.0, 4.1, 5.7, 7.0),
    ("IPE120", 120.0, 64.0, 4.4, 6.3, 7.0),
    ("IPE140", 140.0, 73.0, 4.7, 6.9, 7.0),
    ("IPE160", 160.0, 82.0, 5.0, 7.4, 9.0),
    ("IPE180", 180.0, 91.0, 5.3, 8.0, 9.0),
    ("IPE200", 200.0, 100.0, 5.6, 8.5, 12.0),
    ("IPE220", 220.0, 110.0, 5.9, 9.2, 12.0),
    ("IPE240", 240.0, 120.0, 6.2, 9.8, 15.0),
    ("IPE270", 270.0, 135.0, 6.6, 10.2, 15.0),
    ("IPE300", 300.0, 150.0, 7.1, 10.7, 15.0),
    ("IPE330", 330.0, 160.0, 7.5, 11.5, 18.0),
    ("IPE360", 360.0, 170.0, 8.0, 12.7, 18.0),
    ("IPE400", 400.0, 180.0, 8.6, 13.5, 21.0),
    ("IPE450", 450.0, 190.0, 9.4, 14.6, 21.0),
    ("IPE500", 500.0, 200.0, 10.2, 16.0, 21.0),
    ("IPE550", 550.0, 210.0, 11.1, 17.2, 24.0),
    ("IPE600", 600.0, 220.0, 12.0, 19.0, 24.0),
    ("HEB320", 320.0, 300.0, 11.5, 20.5, 27.0),
    ("HEM500", 524.0, 306.0, 21.0, 40.0, 27.0),
)


def build_buckling_curves_and_factors() -> dict:
    return {
        "title": "EN 1993-1-1:2005 member buckling parameters and Annex B expressions (CEN recommended)",
        "status": "Draft - Engineering Verification Pending. Transcribed from secondary sources; not for design use.",
        "generator": "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/build_skill_references.py",
        "date": DATE,
        "basis": {
            "standard": "EN 1993-1-1:2005",
            "national_annex": "CEN recommended values only; gamma_M1 = 1.0",
            "E_MPa": E_MPA,
            "G_MPa": G_MPA,
            "gamma_M1": GAMMA_M1,
        },
        "imperfection_factors_table_6_1": IMPERFECTION_ALPHA,
        "flexural_curves_rolled_ih_table_6_2": [
            {"condition": "h/b > 1.2 and tf <= 40", "axis_y": "a", "axis_z": "b"},
            {"condition": "h/b > 1.2 and 40 < tf <= 100", "axis_y": "b", "axis_z": "c"},
            {"condition": "h/b <= 1.2 and tf <= 100", "axis_y": "b", "axis_z": "c"},
        ],
        "ltb_methods": {
            "rolled_6_3_2_3": {
                "clause": "6.3.2.3",
                "lambda_bar_LT_0": 0.4,
                "beta": 0.75,
                "curves_rolled_ih": [
                    {"condition": "h/b <= 2.0", "curve": "b"},
                    {"condition": "h/b > 2.0", "curve": "c"},
                ],
                "kc_linear_end_moments": "1 / (1.33 - 0.33 * psi)",
                "f_expression": "min(1.0, 1.0 - 0.5 * (1.0 - kc) * (1.0 - 2.0 * (lambda_bar_LT - 0.8) ** 2))",
            },
            "general_6_3_2_2": {
                "clause": "6.3.2.2",
                "lambda_bar_LT_0": 0.2,
                "beta": 1.0,
                "curves_rolled_ih": [
                    {"condition": "h/b <= 2.0", "curve": "a"},
                    {"condition": "h/b > 2.0", "curve": "b"},
                ],
            },
        },
        "c1_linear_end_moments_table": [
            {"psi": psi, "C1": c1} for psi, c1 in C1_END_MOMENT_TABLE
        ],
        "annex_b_method_2": {
            "C_my_linear_non_sway": "max(0.4, 0.6 + 0.4 * psi)",
            "C_my_sway": 0.9,
            "class_1_2": {
                "k_yy": "C_my * (1.0 + min(lambda_bar_y - 0.2, 0.8) * (N_Ed / N_b_y_Rd))",
                "k_zy_lambda_z_lt_0_4": "min(0.6 + lambda_bar_z, 1.0 - (0.1 / (C_mLT - 0.25)) * (N_Ed / N_b_z_Rd))",
                "k_zy_lambda_z_ge_0_4": "max(1.0 - (0.1 * lambda_bar_z / (C_mLT - 0.25)) * (N_Ed / N_b_z_Rd), 1.0 - (0.1 / (C_mLT - 0.25)) * (N_Ed / N_b_z_Rd))",
            },
            "class_3": {
                "k_yy": "C_my * (1.0 + min(0.6 * lambda_bar_y, 0.6) * (N_Ed / N_b_y_Rd))",
                "k_zy": "max(1.0 - (0.05 * lambda_bar_z / (C_mLT - 0.25)) * (N_Ed / N_b_z_Rd), 1.0 - (0.05 / (C_mLT - 0.25)) * (N_Ed / N_b_z_Rd))",
            },
        },
    }


def build_torsional_and_warping_properties() -> dict:
    rows = []
    for name, h, b, tw, tf, r in NOMINAL_PROFILES:
        sec = RolledIHSection(name, h, b, tw, tf, r)
        props = compute_member_properties(sec)
        cy, cz = select_flexural_curves(h, b, tf)
        clt_rolled = select_ltb_curve(h, b, "rolled_6_3_2_3")
        clt_general = select_ltb_curve(h, b, "general_6_3_2_2")
        rows.append(
            {
                "name": name,
                "h": h,
                "b": b,
                "tw": tw,
                "tf": tf,
                "r": r,
                "h_over_b": round(h / b, 6),
                "A": round(props.A, 4),
                "Iy": round(props.Iy, 1),
                "Iz": round(props.Iz, 1),
                "Wel_y": round(props.Wel_y, 2),
                "Wpl_y": round(props.Wpl_y, 2),
                "iy": round(props.iy, 4),
                "iz": round(props.iz, 4),
                "It": round(props.It, 2),
                "Iw": round(props.Iw, 1),
                "curves_CEN": {
                    "flexural_y": cy,
                    "flexural_z": cz,
                    "ltb_rolled_6_3_2_3": clt_rolled,
                    "ltb_general_6_3_2_2": clt_general,
                },
            }
        )
    return {
        "title": "Computed radii of gyration, torsion constants, warping constants and CEN buckling curves for rolled I/H sections",
        "status": "Computed values, pending engineering verification. Not for design use.",
        "generator": "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/build_skill_references.py",
        "date": DATE,
        "units": {
            "length": "mm",
            "area": "mm2",
            "second_moment_and_torsion_It": "mm4",
            "warping_constant_Iw": "mm6",
            "section_modulus": "mm3",
        },
        "sections": rows,
    }


def build_worked_examples() -> dict:
    return {
        "title": "Published member stability comparison examples for EN 1993-1-1:2005 (CEN recommended values)",
        "status": "Published comparison targets; pending engineering verification against the licensed standard.",
        "generator": "engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/build_skill_references.py",
        "date": DATE,
        "sources": [
            {
                "id": "steel_alliance_msb_part8",
                "title": "Steel Buildings in Europe. Multi-Storey Steel Buildings. Part 8: Design software - Section Capacity",
                "publisher": "Steel Alliance (CTICM and SCI)",
                "date": "2010-02",
                "url": "https://steelconstruction.info/upload/Wiki-Files/8/8f/SBE_MS8.pdf",
                "rights_status": "unresolved_link_and_cite",
            },
            {
                "id": "eurocodeapplied_verification_coimbra_2014",
                "title": "Quality Assurance & Verification for structural design calculations in eurocodeapplied.com (pp. 56-59, citing R. Simoes, Design of Members, Brussels Eurocodes workshop, 2014)",
                "publisher": "eurocodeapplied.com",
                "date": "2026-11-10",
                "url": "https://eurocodeapplied.com/verification",
                "rights_status": "unresolved_link_and_cite",
            },
        ],
        "cases": [
            {
                "id": "sbe_ms8_ex1_ipe500_s355_ltb",
                "source": "steel_alliance_msb_part8",
                "description": "Worked Example 1: IPE 500 S355 LTB resistance over L = 3.8 m with triangular end-moment diagram (psi = 0, C1 = 1.77), rolled LTB method 6.3.2.3 with modification factor f.",
                "input": {
                    "profile": "IPE500",
                    "fy": 355.0,
                    "section_class": 1,
                    "Lcr_y_mm": 3800.0,
                    "Lcr_z_mm": 3800.0,
                    "LLT_mm": 3800.0,
                    "N_Ed_kN": 0.0,
                    "M_y_Ed_kNm": 444.0,
                    "psi": 0.0,
                    "c1_override": 1.77,
                    "ltb_method": "rolled_6_3_2_3",
                    "use_f": True,
                    "source_section_properties": {
                        "Wy": 2194.0e3,
                        "Iz": 2142.0e4,
                        "It": 89.3e4,
                        "Iw": 1249.0e9,
                    },
                },
                "expected": {
                    "M_cr_kNm": {"value": 1556.0, "rel_tol": 3e-3},
                    "lambda_bar_LT": {"value": 0.708, "rel_tol": 3e-3},
                    "chi_LT": {"value": 0.822, "rel_tol": 3e-3},
                    "f": {"value": 0.877, "rel_tol": 3e-3},
                    "chi_LT_mod": {"value": 0.937, "rel_tol": 3e-3},
                    "M_b_Rd_kNm": {"value": 730.0, "rel_tol": 3e-3},
                },
            },
            {
                "id": "sbe_ms8_ex2_ipe450_s355_nm_interaction",
                "source": "steel_alliance_msb_part8",
                "description": "Worked Example 2: IPE 450 S355 under N_Ed = 127 kN and uniform M_y,Ed = 356 kNm (psi = 1.0, C1 = 1.0), L = 1.7 m, Class 1, Annex B interaction.",
                "input": {
                    "profile": "IPE450",
                    "fy": 355.0,
                    "section_class": 1,
                    "Lcr_y_mm": 1700.0,
                    "Lcr_z_mm": 1700.0,
                    "LLT_mm": 1700.0,
                    "N_Ed_kN": 127.0,
                    "M_y_Ed_kNm": 356.0,
                    "psi": 1.0,
                    "c1_override": 1.0,
                    "ltb_method": "rolled_6_3_2_3",
                    "use_f": True,
                },
                "expected": {
                    "N_b_y_Rd_kN": {"value": 3507.0, "rel_tol": 2e-3},
                    "N_b_z_Rd_kN": {"value": 3034.0, "rel_tol": 2e-3},
                    "M_cr_kNm": {"value": 2733.0, "rel_tol": 3e-3},
                    "lambda_bar_LT": {"value": 0.470, "rel_tol": 3e-3},
                    "chi_LT": {"value": 0.961, "rel_tol": 2e-3},
                    "M_b_Rd_kNm": {"value": 581.0, "rel_tol": 2e-3},
                    "k_yy": {"value": 0.997, "rel_tol": 2e-3},
                    "k_zy": {"value": 0.997, "rel_tol": 2e-3},
                    "eq_6_61": {"value": 0.647, "rel_tol": 3e-3},
                    "eq_6_62": {"value": 0.653, "rel_tol": 3e-3},
                },
            },
            {
                "id": "sbe_ms8_ex4_ipe500_s235_compression_and_torsion",
                "source": "steel_alliance_msb_part8",
                "description": "Worked Example 4: IPE 500 S235 pure compression (Class 3), L_y = L_z = L_T = 3.8 m, flexural and torsional buckling.",
                "input": {
                    "profile": "IPE500",
                    "fy": 235.0,
                    "section_class": 3,
                    "Lcr_y_mm": 3800.0,
                    "Lcr_z_mm": 3800.0,
                    "Lcr_T_mm": 3800.0,
                    "LLT_mm": 3800.0,
                    "N_Ed_kN": 1500.0,
                    "M_y_Ed_kNm": 0.0,
                    "psi": 1.0,
                    "source_section_properties": {
                        "A": 11600.0,
                        "iy": 204.0,
                        "iz": 43.1,
                        "It": 89.3e4,
                        "Iw": 1249.0e9,
                    },
                },
                "expected": {
                    "N_b_y_Rd_kN": {"value": 2726.0, "rel_tol": 2e-3},
                    "chi_z": {"value": 0.632, "rel_tol": 8e-3},
                    "N_b_z_Rd_kN": {"value": 1723.0, "rel_tol": 8e-3},
                    "N_cr_T_kN": {"value": 5787.0, "rel_tol": 2e-3},
                    "lambda_bar_T": {"value": 0.686, "rel_tol": 2e-3},
                    "chi_T": {"value": 0.791, "rel_tol": 2e-3},
                    "N_b_T_Rd_kN": {"value": 2156.0, "rel_tol": 2e-3},
                },
            },
            {
                "id": "coimbra_ex3_heb320_s355_beam_column_double_curvature",
                "source": "eurocodeapplied_verification_coimbra_2014",
                "description": "Example 3 (HEB 320, S355, h/b = 1.067 <= 1.2 -> curves b/c): L = 4.335 m, N_Ed = 1704 kN, M_y,Ed = 24.8 kNm, linear double-curvature psi = -0.43, Method 2 (Annex B).",
                "input": {
                    "profile": "HEB320",
                    "fy": 355.0,
                    "section_class": 1,
                    "Lcr_y_mm": 4335.0,
                    "Lcr_z_mm": 4335.0,
                    "LLT_mm": 4335.0,
                    "N_Ed_kN": 1704.0,
                    "M_y_Ed_kNm": 24.8,
                    "psi": -0.43,
                    "ltb_method": "rolled_6_3_2_3",
                    "use_f": True,
                },
                "expected": {
                    "lambda_bar_y": {"value": 0.410, "rel_tol": 5e-3},
                    "chi_y": {"value": 0.922, "rel_tol": 3e-3},
                    "lambda_bar_z": {"value": 0.750, "rel_tol": 5e-3},
                    "chi_z": {"value": 0.694, "rel_tol": 5e-3},
                    "chi_LT_mod": {"value": 1.000, "rel_tol": 1e-3},
                    "C_my": {"value": 0.428, "rel_tol": 3e-3},
                    "k_yy": {"value": 0.457, "rel_tol": 5e-3},
                    "k_zy": {"value": 0.819, "rel_tol": 5e-3},
                    "eq_6_61": {"value": 0.338, "rel_tol": 8e-3},
                    "eq_6_62": {"value": 0.456, "rel_tol": 8e-3},
                },
            },
        ],
    }


def build_all() -> dict[str, dict]:
    return {
        "buckling_curves_and_factors.json": build_buckling_curves_and_factors(),
        "torsional_and_warping_properties.json": build_torsional_and_warping_properties(),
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
