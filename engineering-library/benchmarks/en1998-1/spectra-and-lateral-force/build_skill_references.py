"""Generate script-verified reference data for the ec8-seismic-actions-and-lateral-force skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "ec8-seismic-actions-and-lateral-force" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_spectrum_parameters() -> dict:
    return {
        "schema_version": "1.0",
        "generated_by": "engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/build_skill_references.py",
        "standard": "EN 1998-1:2004 (CEN recommended values, no National Annex)",
        "g_default_m_s2": rc.G_DEFAULT,
        "beta_cen": rc.BETA_CEN,
        "horizontal_tables_3_2_and_3_3": rc.HORIZONTAL_SPECTRUM_TABLES,
        "vertical_table_3_4": rc.VERTICAL_SPECTRUM_TABLE,
        "importance_factors_buildings_4_2_5": rc.IMPORTANCE_FACTORS_CEN,
        "empirical_period_Ct_4_3_3_2_2": rc.PERIOD_CT_VALUES,
    }


def build_worked_examples() -> dict:
    # 1. 4-storey RC frame lateral force benchmark (Ground B, Type 1, agR = 0.20 g, q = 3.0, H = 14 m)
    ag_1 = 0.20 * 9.81
    T1_1 = rc.empirical_fundamental_period(14.0, "concrete_moment_frame")
    m_total = 7973e3 / 9.81
    lfm_4 = rc.lateral_force_method(
        storey_heights_m=[3.5, 7.0, 10.5, 14.0],
        storey_masses_kg=[m_total / 4.0] * 4,
        agR_m_s2=ag_1,
        ground_type="B",
        q=3.0,
        T1_s=T1_1,
        gamma_I=1.0,
        spectrum_type="Type 1",
        plan_dimensions_L_m=[20.0] * 4,
    )

    # 2. Spectrum branch & floor checks (Type 1 Ground C, ag = 2.5 m/s2, q = 4.0)
    spec_points = {}
    for label, T in [("T0", 0.0), ("TB", 0.20), ("TC", 0.60), ("T1_2", 1.20), ("TD", 2.00), ("T3_5_floor", 3.50)]:
        el = rc.horizontal_elastic_spectrum(T, 2.5, "C", "Type 1", 5.0)
        ds = rc.horizontal_design_spectrum(T, 2.5, "C", q=4.0, spectrum_type="Type 1")
        spec_points[label] = {
            "T_s": T,
            "Se_m_s2": round(el["Se_m_s2"], 6),
            "SDe_m": round(el["SDe_m"], 6),
            "Sd_m_s2": round(ds["Sd_m_s2"], 6),
            "floor_governed": ds["floor_governed"],
        }

    # 3. Non-structural appendage unit-test matrix (eurocodeapplied verification p. 73)
    appendage_matrix = []
    for zh in (0.0, 0.5, 1.0):
        for tt in (0.0, 1.0, 100.0):
            r = rc.non_structural_element_force(1.0, zh, tt, Wa_kN=10.0, gamma_a=1.0, qa=1.0)
            appendage_matrix.append(
                {
                    "z_over_H": zh,
                    "Ta_over_T1": tt,
                    "Sa_over_alpha_S": round(r["Sa_over_alpha_S"], 6),
                    "lower_bound_governed": r["lower_bound_governed"],
                }
            )

    return {
        "schema_version": "1.0",
        "generated_by": "engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/build_skill_references.py",
        "four_storey_rc_frame_lfm": {
            "input": {
                "storey_heights_m": [3.5, 7.0, 10.5, 14.0],
                "total_weight_kN": 7973.0,
                "ag_over_g": 0.20,
                "ground_type": "B",
                "spectrum_type": "Type 1",
                "q": 3.0,
                "gamma_I": 1.0,
            },
            "expected": {
                "T1_s": round(T1_1, 6),
                "Sd_T1_m_s2": round(lfm_4.Sd_T1_m_s2, 6),
                "lambda_factor": lfm_4.lambda_factor,
                "Fb_kN": round(lfm_4.Fb_N / 1000.0, 4),
                "storey_forces_kN": [round(f / 1000.0, 4) for f in lfm_4.storey_forces_N],
                "base_overturning_kNm": round(lfm_4.base_overturning_Nm / 1000.0, 4),
            },
        },
        "type1_ground_c_spectrum_points": spec_points,
        "non_structural_appendage_p73_matrix": appendage_matrix,
    }


def build_all() -> dict[str, dict]:
    return {
        "spectrum_parameters_cen.json": build_spectrum_parameters(),
        "worked_examples.json": build_worked_examples(),
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, payload in build_all().items():
        (REFERENCES_DIR / filename).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    readme = (
        "# EC8 Seismic Actions and Lateral Force — Generated Reference Data\n\n"
        "Status: **Draft - Seismic Analysis Verification Pending**.\n\n"
        "Generated automatically by "
        "`engineering-library/benchmarks/en1998-1/spectra-and-lateral-force/build_skill_references.py`. "
        "Do not edit these JSON files by hand.\n\n"
        "- `spectrum_parameters_cen.json` — EN 1998-1:2004 CEN recommended Tables 3.2, 3.3, 3.4, importance factors and empirical period coefficients.\n"
        "- `worked_examples.json` — response spectrum checkpoints, 4-storey Lateral Force Method example and non-structural appendage matrix.\n"
    )
    (REFERENCES_DIR / "README.md").write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    write_all()
    print(f"Wrote reference files to {REFERENCES_DIR}")
