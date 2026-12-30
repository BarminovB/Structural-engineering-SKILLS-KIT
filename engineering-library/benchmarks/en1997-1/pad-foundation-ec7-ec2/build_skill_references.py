"""Generate script-verified reference data for the ec7-and-ec2-pad-foundation skill."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "ec7-and-ec2-pad-foundation" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_all() -> dict[str, dict]:
    factors_table = {
        str(phi): {k: round(v, 5) for k, v in rc.drained_bearing_factors(math.radians(phi)).items()}
        for phi in (20, 25, 30, 35, 40)
    }
    drained_inp = rc.PadFoundationInput(
        B_m=2.4, L_m=2.8, h_m=0.60, embedment_D_m=1.2, cx_m=0.45, cy_m=0.45,
        V_col_Ed_kN=950.0, H_Ed_kN=85.0, M_B_Ed_kNm=110.0, M_L_Ed_kNm=0.0,
        soil_mode="drained", gamma_soil_kN_m3=19.0, phi_k_deg=32.0, c_k_kPa=5.0,
        rho_l_provided=0.0030,
    )
    undrained_inp = rc.PadFoundationInput(
        B_m=2.5, L_m=2.5, h_m=0.60, embedment_D_m=1.0, cx_m=0.40, cy_m=0.40,
        V_col_Ed_kN=800.0, H_Ed_kN=60.0, M_B_Ed_kNm=50.0, M_L_Ed_kNm=0.0,
        soil_mode="undrained", gamma_soil_kN_m3=18.5, cu_k_kPa=80.0,
        rho_l_provided=0.0030,
    )
    return {
        "bearing_factors_annex_d.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/en1997-1/pad-foundation-ec7-ec2/build_skill_references.py",
            "drained_factors_by_phi_deg": factors_table,
        },
        "worked_examples.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/en1997-1/pad-foundation-ec7-ec2/build_skill_references.py",
            "drained_portal_column_pad": {
                "input": drained_inp.__dict__,
                "expected": {k: round(v, 5) for k, v in rc.check_pad_foundation(drained_inp).items()},
            },
            "undrained_clay_pad": {
                "input": undrained_inp.__dict__,
                "expected": {k: round(v, 5) for k, v in rc.check_pad_foundation(undrained_inp).items()},
            },
        },
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for fn, payload in build_all().items():
        (REFERENCES_DIR / fn).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (REFERENCES_DIR / "README.md").write_text(
        "# EC7 + EC2 Pad Foundation — Generated Reference Data\n\n"
        "Status: **Draft - Pad Foundation Verification Pending**.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_all()
