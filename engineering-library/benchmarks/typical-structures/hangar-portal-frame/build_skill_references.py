"""Generate script-verified reference data for the hangar-portal-frame skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "hangar-portal-frame" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_reference_case() -> dict:
    inp = rc.PortalHangarInput(
        span_m=18.0,
        eaves_height_m=6.0,
        roof_pitch_deg=10.0,
        frame_spacing_m=6.0,
        building_length_m=30.0,
        base_type="pinned",
        column_profile="IPE450",
        rafter_profile="IPE400",
        steel_grade="S355",
        roof_dead_kN_m2=0.45,
        snow_sk_kN_m2=1.20,
        vb_0_m_s=26.0,
        terrain_category="II",
        agR_m_s2=1.50,
        ground_type="B",
        seismic_q=2.0,
        rafter_restraint_spacing_m=2.0,
        column_restraint_spacing_m=2.0,
    )
    res = rc.check_portal_hangar(inp)
    return {
        "schema_version": "1.0",
        "generated_by": "engineering-library/benchmarks/typical-structures/hangar-portal-frame/build_skill_references.py",
        "case_id": "industrial_hangar_18m_ipe450_ipe400_s355",
        "input": inp.__dict__,
        "expected": {
            "apex_height_m": round(res["geometry"]["apex_height_m"], 6),
            "qp_max_kPa": round(res["actions"]["qp_max_kPa"], 6),
            "T1_rayleigh_s": round(res["actions"]["T1_rayleigh_s"], 6),
            "seismic_Fb_kN": round(res["actions"]["seismic_Fb_kN"], 4),
            "lambda_ec8": res["actions"]["lambda_ec8"],
            "column_utilisation": round(res["governing_uls"]["column_utilisation"], 4),
            "column_combo": res["governing_uls"]["column_combo"],
            "rafter_utilisation": round(res["governing_uls"]["rafter_utilisation"], 4),
            "rafter_combo": res["governing_uls"]["rafter_combo"],
            "sls_apex_deflection_mm": round(res["sls"]["apex_deflection_mm"], 3),
            "sls_eaves_sway_mm": round(res["sls"]["eaves_sway_mm"], 3),
        },
    }


def build_all() -> dict[str, dict]:
    return {"worked_example_hangar_18m.json": build_reference_case()}


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, payload in build_all().items():
        (REFERENCES_DIR / filename).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    readme = (
        "# Hangar Portal Frame — Generated Reference Data\n\n"
        "Status: **Draft - Portal Frame Verification Pending**.\n\n"
        "Generated automatically by "
        "`engineering-library/benchmarks/typical-structures/hangar-portal-frame/build_skill_references.py`.\n"
    )
    (REFERENCES_DIR / "README.md").write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    write_all()
    print(f"Wrote reference files to {REFERENCES_DIR}")
