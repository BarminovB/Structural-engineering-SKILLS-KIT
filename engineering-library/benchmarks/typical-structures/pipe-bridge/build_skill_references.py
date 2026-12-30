"""Generate script-verified reference data for the pipe-bridge skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "pipe-bridge" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_all() -> dict[str, dict]:
    inp = rc.PipeBridgeInput(
        span_m=24.0, width_m=3.0, depth_m=2.5, n_panels=8, elevation_m=8.0,
        chord_area_mm2=4500.0, chord_i_mm4=2.2e7, web_area_mm2=2200.0, web_i_mm4=5.5e6,
        steel_grade="S355", pipe_operating_kN_m=20.0, wind_area_per_m_m2_m=1.5,
        vb_0_m_s=26.0, terrain_category="II", agR_m_s2=1.20, ground_type="B", seismic_q=1.5,
    )
    res = rc.check_pipe_bridge(inp)
    return {
        "worked_example_pipe_bridge_24m.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/typical-structures/pipe-bridge/build_skill_references.py",
            "input": inp.__dict__,
            "expected": {k: round(v, 5) for k, v in res.items()},
        }
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for fn, payload in build_all().items():
        (REFERENCES_DIR / fn).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (REFERENCES_DIR / "README.md").write_text(
        "# Pipe Bridge — Generated Reference Data\n\nStatus: **Draft - Pipe Bridge Verification Pending**.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_all()
