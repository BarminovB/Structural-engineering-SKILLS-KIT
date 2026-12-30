"""Generate script-verified reference data for the stair-tower skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "stair-tower" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_all() -> dict[str, dict]:
    inp = rc.StairTowerInput(
        plan_x_m=3.5, plan_y_m=3.0, storey_height_m=3.2, n_storeys=4,
        column_area_mm2=5380.0, column_i_mm4=3.69e7, brace_area_mm2=1400.0, brace_i_mm4=1.8e6,
        steel_grade="S355", landing_dead_kN_m2=2.5, landing_live_kN_m2=4.0,
        vb_0_m_s=26.0, terrain_category="II", agR_m_s2=1.50, ground_type="B", seismic_q=2.0,
    )
    res = rc.check_stair_tower(inp)
    return {
        "worked_example_stair_tower_4lvl.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/typical-structures/stair-tower/build_skill_references.py",
            "input": inp.__dict__,
            "expected": {k: round(v, 5) for k, v in res.items()},
        }
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for fn, payload in build_all().items():
        (REFERENCES_DIR / fn).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (REFERENCES_DIR / "README.md").write_text(
        "# Stair Tower — Generated Reference Data\n\nStatus: **Draft - Stair Tower Verification Pending**.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_all()
