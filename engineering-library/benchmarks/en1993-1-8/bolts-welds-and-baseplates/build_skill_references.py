"""Generate script-verified reference data for the ec3-steel-connections skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
REFERENCES_DIR = REPO_ROOT / "skills" / "engineering" / "ec3-steel-connections" / "references"

sys.path.insert(0, str(HERE))
import reference_calculation as rc  # noqa: E402


def build_all() -> dict[str, dict]:
    bolt_table = {}
    for grade in ("4.6", "8.8", "10.9"):
        bolt_table[grade] = {}
        for size in ("M16", "M20", "M24"):
            r = rc.check_bolt_table_3_4(size, grade, "S355", 12.0, 40.0, 40.0, 70.0, 70.0, 50.0, 40.0)
            bolt_table[grade][size] = {
                "Fv_Rd_kN": round(r["Fv_Rd_kN"], 3),
                "Ft_Rd_kN": round(r["Ft_Rd_kN"], 3),
                "Fb_Rd_12mm_S355_kN": round(r["Fb_Rd_kN"], 3),
            }
    weld_ex = rc.check_fillet_weld("S355", 6.0, 200.0, 80.0, 80.0, 60.0)
    bp_ex = rc.check_baseplate_compression(300.0, 300.0, 19.0, 11.0, 450.0, 450.0, 25.0, "S355", 30.0, 1200.0)
    return {
        "bolt_and_weld_tables_cen.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/en1993-1-8/bolts-welds-and-baseplates/build_skill_references.py",
            "bolt_grades": rc.BOLT_GRADES,
            "metric_bolts": rc.METRIC_BOLTS,
            "steel_weld_data": rc.STEEL_WELD_DATA,
            "sample_bolt_resistances_1plane": bolt_table,
        },
        "worked_examples.json": {
            "schema_version": "1.0",
            "generated_by": "engineering-library/benchmarks/en1993-1-8/bolts-welds-and-baseplates/build_skill_references.py",
            "m20_8_8_combined_shear_tension": {
                k: round(v, 5)
                for k, v in rc.check_bolt_table_3_4("M20", "8.8", "S355", 12.0, 40.0, 40.0, 70.0, 70.0, 60.0, 50.0).items()
            },
            "fillet_weld_a6_s355": {k: round(v, 5) for k, v in weld_ex.items()},
            "heb300_baseplate_c30": {k: round(v, 5) for k, v in bp_ex.items()},
        },
    }


def write_all() -> None:
    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    for fn, payload in build_all().items():
        (REFERENCES_DIR / fn).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (REFERENCES_DIR / "README.md").write_text(
        "# EC3 Steel Connections — Generated Reference Data\n\n"
        "Status: **Draft - Steel Connections Verification Pending**.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    write_all()
