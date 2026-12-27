"""Build the reference data of the EC2 reinforced concrete beam and section skill.

Usage (from anywhere):

    python engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/build_skill_references.py

Writes three JSON files into ``skills/engineering/ec2-reinforced-concrete-beam-and-section/references/``:

    concrete_classes_table_3_1.json   computed Table 3.1 concrete properties (C12/15 to C90/105)
    design_parameters_cen.json        CEN recommended partial factors, shear and crack-control constants
    worked_examples.json              published ULS M-N, ULS shear and SLS crack-width benchmarks
"""

from __future__ import annotations

import json
import sys
from math import pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from reference_calculation import (  # noqa: E402
    ALPHA_CC_CEN,
    CONCRETE_CLASSES,
    ES_MPA,
    GAMMA_C_DEFAULT,
    GAMMA_S_DEFAULT,
    concrete_properties,
)

REPO_ROOT = HERE.parents[3]
SKILL_DIR = REPO_ROOT / "skills" / "engineering" / "ec2-reinforced-concrete-beam-and-section"
REFERENCES_DIR = SKILL_DIR / "references"
DATE = "2026-12-27"


def build_concrete_classes_table() -> dict:
    rows = []
    for name, fck, fck_cube in CONCRETE_CLASSES:
        cp = concrete_properties(fck, alpha_cc=ALPHA_CC_CEN, gamma_c=GAMMA_C_DEFAULT)
        rows.append(
            {
                "class": name,
                "fck_MPa": fck,
                "fck_cube_MPa": fck_cube,
                "fcm_MPa": cp.fcm,
                "fctm_MPa": round(cp.fctm, 4),
                "fctk_0_05_MPa": round(cp.fctk_0_05, 4),
                "Ecm_MPa": round(cp.Ecm, 1),
                "fcd_CEN_alpha_1_0_MPa": round(cp.fcd, 4),
                "fcd_alpha_0_85_MPa": round(0.85 * fck / GAMMA_C_DEFAULT, 4),
                "eps_c2": round(cp.eps_c2, 6),
                "eps_cu2": round(cp.eps_cu2, 6),
                "n_exp": round(cp.n_exp, 6),
                "lambda_sb": round(cp.lambda_sb, 6),
                "eta_sb": round(cp.eta_sb, 6),
            }
        )
    return {
        "title": "EN 1992-1-1:2004 Table 3.1 concrete strength and deformation properties (analytical evaluation)",
        "status": "Computed values, pending engineering verification. Not for design use.",
        "generator": "engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/build_skill_references.py",
        "date": DATE,
        "classes": rows,
    }


def build_design_parameters_cen() -> dict:
    return {
        "title": "EN 1992-1-1:2004 CEN recommended design parameters",
        "status": "Draft - Engineering Verification Pending. Not for design use.",
        "generator": "engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/build_skill_references.py",
        "date": DATE,
        "partial_factors": {
            "gamma_c": GAMMA_C_DEFAULT,
            "gamma_s": GAMMA_S_DEFAULT,
            "alpha_cc": ALPHA_CC_CEN,
            "alpha_ct": 1.0,
        },
        "reinforcing_steel": {
            "Es_MPa": ES_MPA,
            "supported_fyk_range_MPa": [400.0, 600.0],
        },
        "uls_flexure": {
            "xi_lim_fck_le_50": 0.45,
            "xi_lim_fck_gt_50": 0.35,
        },
        "uls_shear": {
            "C_Rd_c": 0.18 / GAMMA_C_DEFAULT,
            "k1_axial": 0.15,
            "k_max": 2.0,
            "rho_l_max": 0.02,
            "sigma_cp_max_over_fcd": 0.2,
            "cot_theta_range": [1.0, 2.5],
            "z_over_d": 0.9,
            "alpha_cw": 1.0,
            "nu_1_expression": "0.6 * (1 - fck / 250)",
        },
        "sls_crack_control_7_3_4": {
            "k1_high_bond": 0.8,
            "k2_flexure": 0.5,
            "k3_CEN": 3.4,
            "k4_CEN": 0.425,
            "kt_long_term": 0.4,
            "kt_short_term": 0.6,
            "sigma_c_char_limit_over_fck": 0.6,
            "sigma_s_char_limit_over_fyk": 0.8,
        },
        "detailing_9_2": {
            "As_min_factor": 0.26,
            "As_min_floor_ratio": 0.0013,
            "As_max_over_Ac": 0.04,
            "rho_w_min_factor": 0.08,
        },
    }


def build_worked_examples() -> dict:
    return {
        "title": "Published comparison examples for EN 1992-1-1:2004 ULS M-N, ULS flexure/shear and SLS crack width",
        "status": "Published comparison targets; pending engineering verification against the licensed standard.",
        "generator": "engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/build_skill_references.py",
        "date": DATE,
        "sources": [
            {
                "id": "ecp_worked_examples_2008",
                "title": "Eurocode 2 Worked Examples (Worked Example 6.1, reported in eurocodeapplied.com verification manual pp. 26-27)",
                "publisher": "European Concrete Platform ASBL",
                "date": "2008-05",
                "url": "https://eurocodeapplied.com/verification",
                "rights_status": "unresolved_link_and_cite",
            },
            {
                "id": "sofistik_dce_en6_2023",
                "title": "Verification Manual, DCE-EN6: Design of a Rectangular CS for Shear Force (EN 1992-1-1:2004 section, pp. 4 & 6)",
                "publisher": "SOFiSTiK AG",
                "date": "2023",
                "url": "https://docs.sofistik.com/2023/en/verification/_static/verification/pdf/dce-en6.pdf",
                "rights_status": "permission_required_for_reproduction",
            },
            {
                "id": "sofistik_dce_en2_2023",
                "title": "Verification Manual, DCE-EN2: Design of a Rectangular CS for Bending",
                "publisher": "SOFiSTiK AG",
                "date": "2023",
                "url": "https://docs.sofistik.com/2023/en/verification/_static/verification/pdf/dce-en2.pdf",
                "rights_status": "permission_required_for_reproduction",
            },
            {
                "id": "eurocodeapplied_sls_crack_2026",
                "title": "Quality Assurance & Verification for structural design calculations in eurocodeapplied.com (p. 21, Case 2 linear cracked SLS check)",
                "publisher": "eurocodeapplied.com",
                "date": "2026-11-10",
                "url": "https://eurocodeapplied.com/verification",
                "rights_status": "unresolved_link_and_cite",
            },
        ],
        "uls_mn_cases": [
            {
                "id": "ecp_ex6_1_c30_n600",
                "source": "ecp_worked_examples_2008",
                "input": {"b_mm": 500.0, "h_mm": 1000.0, "d_mm": 950.0, "d2_mm": 50.0, "As1_mm2": 5000.0, "As2_mm2": 5000.0, "fck": 30.0, "fyk": 450.0, "N_Ed_kN": 600.0, "alpha_cc": 0.85},
                "expected": {"x_mm": {"value": 105.0, "rel_tol": 5e-3}, "M_Rd_kNm": {"value": 2035.0, "rel_tol": 3e-3}},
            },
            {
                "id": "ecp_ex6_1_c30_n2000",
                "source": "ecp_worked_examples_2008",
                "input": {"b_mm": 500.0, "h_mm": 1000.0, "d_mm": 950.0, "d2_mm": 50.0, "As1_mm2": 5000.0, "As2_mm2": 5000.0, "fck": 30.0, "fyk": 450.0, "N_Ed_kN": 2000.0, "alpha_cc": 0.85},
                "expected": {"x_mm": {"value": 291.0, "rel_tol": 5e-3}, "M_Rd_kNm": {"value": 2519.0, "rel_tol": 3e-3}},
            },
            {
                "id": "ecp_ex6_1_c30_n5000",
                "source": "ecp_worked_examples_2008",
                "input": {"b_mm": 500.0, "h_mm": 1000.0, "d_mm": 950.0, "d2_mm": 50.0, "As1_mm2": 5000.0, "As2_mm2": 5000.0, "fck": 30.0, "fyk": 450.0, "N_Ed_kN": 5000.0, "alpha_cc": 0.85},
                "expected": {"x_mm": {"value": 663.0, "rel_tol": 5e-3}, "M_Rd_kNm": {"value": 2586.0, "rel_tol": 8e-3}},
            },
            {
                "id": "ecp_ex6_1_c30_n10000",
                "source": "ecp_worked_examples_2008",
                "input": {"b_mm": 500.0, "h_mm": 1000.0, "d_mm": 950.0, "d2_mm": 50.0, "As1_mm2": 5000.0, "As2_mm2": 5000.0, "fck": 30.0, "fyk": 450.0, "N_Ed_kN": 10000.0, "alpha_cc": 0.85},
                "expected": {"M_Rd_kNm": {"value": 992.0, "rel_tol": 8e-3}},
            },
        ],
        "uls_flexure_design_cases": [
            {
                "id": "sofistik_dce_en2_doubly_reinforced_c20",
                "source": "sofistik_dce_en2_2023",
                "input": {"b_mm": 250.0, "h_mm": 400.0, "d_mm": 350.0, "d2_mm": 50.0, "fck": 20.0, "fyk": 500.0, "M_Ed_kNm": 135.0, "alpha_cc": 0.85},
                "expected": {"As1_req_mm2": {"value": 1077.0, "rel_tol": 1e-2}, "As2_req_mm2": {"value": 247.0, "rel_tol": 2e-2}},
            }
        ],
        "uls_shear_cases": [
            {
                "id": "sofistik_dce_en6_en1992_cot_1_60",
                "source": "sofistik_dce_en6_2023",
                "input": {"bw_mm": 300.0, "h_mm": 500.0, "d_mm": 450.0, "Asl_mm2": 1933.5, "fck": 30.0, "fyk": 500.0, "V_Ed_kN": 343.25, "cot_theta": 1.60},
                "expected": {"z_mm": {"value": 405.0, "rel_tol": 1e-6}, "Asw_over_s_req_mm2_per_mm": {"value": 1.218, "rel_tol": 2e-3}},
            },
            {
                "id": "sofistik_dce_en6_en1992_cot_2_50",
                "source": "sofistik_dce_en6_2023",
                "input": {"bw_mm": 300.0, "h_mm": 500.0, "d_mm": 450.0, "Asl_mm2": 1933.5, "fck": 30.0, "fyk": 500.0, "V_Ed_kN": 343.25, "cot_theta": 2.50},
                "expected": {"Asw_over_s_req_mm2_per_mm": {"value": 0.780, "rel_tol": 2e-3}},
            },
        ],
        "sls_crack_cases": [
            {
                "id": "eurocodeapplied_p21_case2_linear_cracked_c30",
                "source": "eurocodeapplied_sls_crack_2026",
                "input": {
                    "b_mm": 500.0,
                    "h_mm": 1000.0,
                    "d_mm": 925.0,
                    "d2_mm": 75.0,
                    "cover_c_mm": 62.5,
                    "phi_s_mm": 25.0,
                    "As1_mm2": 3470.0,
                    "As2_mm2": round(4.0 * pi * (10.0 ** 2), 4),
                    "fck": 30.0,
                    "fyk": 500.0,
                    "M_SLS_kNm": 1000.0,
                    "N_SLS_kN": 1000.0,
                    "Ec_eff_MPa": 10000.0,
                    "kt": 0.4,
                    "w_max_mm": 0.3,
                },
                "expected": {
                    "x_sls_mm": {"value": 481.0, "rel_tol": 3e-3},
                    "sigma_c_MPa": {"value": 12.97, "rel_tol": 3e-3},
                    "sigma_s1_MPa": {"value": 239.9, "rel_tol": 3e-3},
                    "hc_ef_mm": {"value": 173.0, "rel_tol": 3e-3},
                    "sr_max_mm": {"value": 318.5, "rel_tol": 3e-3},
                    "eps_sm_minus_eps_cm": {"value": 0.000939, "rel_tol": 5e-3},
                    "wk_mm": {"value": 0.300, "rel_tol": 8e-3},
                },
            }
        ],
    }


def build_all() -> dict[str, dict]:
    return {
        "concrete_classes_table_3_1.json": build_concrete_classes_table(),
        "design_parameters_cen.json": build_design_parameters_cen(),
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
