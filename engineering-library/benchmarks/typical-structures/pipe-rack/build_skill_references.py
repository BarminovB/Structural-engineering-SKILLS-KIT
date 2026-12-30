"""Generate script-verified reference data for the pipe-rack skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "pipe-rack" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_all() -> dict[str, dict]:
    inp = rc.PipeRackInput(
        width_m=6.0, tier1_height_m=4.5, tier2_height_m=7.5, bay_spacing_m=6.0,
        column_profile="HEB240", beam_profile="IPE300", steel_grade="S355",
        pipe_operating_tier1_kN_m=18.0, pipe_operating_tier2_kN_m=12.0,
        pipe_hydrotest_extra_kN_m=6.0, friction_coeff_mu=0.20,
        wind_pipe_height_m=1.2, wind_cf=1.2, vb_0_m_s=26.0, terrain_category="II",
        agR_m_s2=1.50, ground_type="C", seismic_q=2.0,
    )
    res = rc.check_pipe_rack(inp)
    return {
        "worked_example_pipe_rack_2tier.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/typical-structures/pipe-rack/build_skill_references.py",
            "input": inp.__dict__,
            "expected": {
                "T1_rayleigh_s": round(res["T1_rayleigh_s"], 6),
                "lambda_ec8": res["lambda_ec8"],
                "seismic_Fb_kN": round(res["seismic_Fb_kN"], 4),
                "tier2_pipe_anchor_Fa_kN": round(res["tier2_pipe_anchor_Fa_kN"], 4),
                "max_column_util": round(res["max_column_util"], 4),
                "max_beam_util": round(res["max_beam_util"], 4),
                "sls_top_drift_mm": round(res["sls_top_drift_mm"], 3),
            },
        }
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for fn, payload in build_all().items():
        (REFERENCES_DIR / fn).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (REFERENCES_DIR / "README.md").write_text(
        "# Pipe Rack — Generated Reference Data\n\nStatus: **Draft - Pipe Rack Verification Pending**.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_all()
