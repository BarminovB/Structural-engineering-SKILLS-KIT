"""Build the reference data of the EC3 cross-section resistance skill.

Usage (from anywhere):

    python pilot/ec3-cross-section/verification/build_references.py

Writes three files into ``skills/engineering/ec3-cross-section-resistance/references/``:

    rolled_sections.json    nominal dimensions and computed section properties
    table_5_2_limits.json   classification limits of Table 5.2 as expressions
    worked_examples.json    published comparison values with their sources

The section properties and the S235 classes are computed by this pilot from
the nominal dimensions and the transcribed Table 5.2 limits; they are not
copied from a catalogue. The published values in ``worked_examples.json`` are
the comparison values of the pilot's tests, each with its source record taken
from ``verification/metadata.json``.

``tests/test_references.py`` regenerates the data and compares it with the
files, so a change in the pilot that is not regenerated is a failing test.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sesk_pilot.check import ETA  # noqa: E402
from sesk_pilot.classification import classify, epsilon  # noqa: E402
from sesk_pilot.section import ISection, properties  # noqa: E402

PILOT_DIR = ROOT
REPO_ROOT = ROOT.parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "engineering" / "ec3-cross-section-resistance"
REFERENCES_DIR = SKILL_DIR / "references"

DATE = "2026-12-27"
FY_S235 = 235.0

# Nominal dimensions (mm) of rolled sections with equal flanges: EN 10365.
# The IPE dimensions were compared with the published profile table of
# eurocodeapplied.com on 2026-12-27 (18 of 18 identical); the HEM 500
# dimensions are those of the published benchmark DCE-EN20.
NOMINAL_DIMENSIONS = (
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
    ("HEM500", 524.0, 306.0, 21.0, 40.0, 27.0),
)

CLASS_LIMIT_3 = {
    "psi > -1": "42 * epsilon / (0.67 + 0.33 * psi)",
    "psi <= -1": "62 * epsilon * (1 - psi) * sqrt(-psi)",
}

ROUTE_DECISIONS = (
    "Web with NEd >= fy * c_web * tw: treat the web as fully compressed and use the pure-compression limits. The standard does not define this case.",
    "alpha = 0.5: use the alpha >= 0.5 expressions, so that zero axial force gives exactly the pure-bending limits.",
    "Bending with shear and axial force: the standard gives no explicit expression for the axial resistance reduced for shear. The form used is NV,Rd = Npl,Rd (1 - (Av,z / A) rho).",
    "Class 3 with VEd above 0.5 Vpl,Rd: state whether the reduced strength is applied to the shear area only or to the whole section.",
)

GEOMETRY = {
    "hw": "h - 2 * tf",
    "c_web": "h - 2 * tf - 2 * r",
    "c_flange": "(b - tw - 2 * r) / 2",
}

FORMULA_CHECKS = (
    {
        "id": "Npl-IPE500-WE4",
        "function": "n_pl_rd",
        "reference": "Worked Example 4, IPE 500, S235, with the example's own area",
        "source": "steel_alliance_msb_part8",
        "inputs": {"A_mm2": 11600.0, "fy_MPa": 235.0},
        "expected": 2726.0,
        "unit": "kN",
        "tolerance_relative": 1.0e-3,
    },
    {
        "id": "Npl-WE6.6",
        "function": "n_pl_rd",
        "reference": "Worked Example 6.6 of the Designers' Guide to EN 1993-1-1, as reported on page 41",
        "source": "eurocodeapplied_verification_document",
        "inputs": {"A_mm2": 12500.0, "fy_MPa": 235.0},
        "expected": 2937.5,
        "unit": "kN",
        "tolerance_relative": 1.0e-3,
    },
    {
        "id": "Npl-WE6.2",
        "function": "n_pl_rd",
        "reference": "Worked Example 6.2 of the Designers' Guide to EN 1993-1-1, as reported on pages 39 and 40 (listed as NRk)",
        "source": "eurocodeapplied_verification_document",
        "inputs": {"A_mm2": 9310.0, "fy_MPa": 355.0},
        "expected": 3305.0,
        "unit": "kN",
        "tolerance_relative": 1.0e-3,
    },
    {
        "id": "Mc-WE6.6",
        "function": "m_c_rd",
        "reference": "Worked Example 6.6 of the Designers' Guide to EN 1993-1-1, as reported on page 41 (plastic, Class 1 or 2)",
        "source": "eurocodeapplied_verification_document",
        "inputs": {
            "section_class": 1,
            "Wpl_y_mm3": 2232.0e3,
            "Wel_y_mm3": 0.0,
            "fy_MPa": 235.0,
        },
        "expected": 524.5,
        "unit": "kNm",
        "tolerance_relative": 1.0e-3,
    },
    {
        "id": "Mc-WE6.5",
        "function": "m_c_rd",
        "reference": "Worked Example 6.5 of the Designers' Guide to EN 1993-1-1, as reported on pages 40 and 41 (plastic, Class 1 or 2)",
        "source": "eurocodeapplied_verification_document",
        "inputs": {
            "section_class": 1,
            "Wpl_y_mm3": 1501.0e3,
            "Wel_y_mm3": 0.0,
            "fy_MPa": 275.0,
        },
        "expected": 412.0,
        "unit": "kNm",
        "tolerance_relative": 2.0e-3,
    },
    {
        "id": "Mc-WE6.3",
        "function": "m_c_rd",
        "reference": "Worked Example 6.3 of the Designers' Guide to EN 1993-1-1, as reported on page 40 (elastic, welded Class 3 section)",
        "source": "eurocodeapplied_verification_document",
        "inputs": {
            "section_class": 3,
            "Wpl_y_mm3": 0.0,
            "Wel_y_mm3": 2536249.0,
            "fy_MPa": 275.0,
        },
        "expected": 697.5,
        "unit": "kNm",
        "tolerance_relative": 1.0e-3,
    },
    {
        "id": "Vpl-IPE500-WE5",
        "function": "v_pl_rd",
        "reference": "Worked Example 5, IPE 500, S355, with the example's own shear area",
        "source": "steel_alliance_msb_part8",
        "inputs": {"Av_z_mm2": 6035.0, "fy_MPa": 355.0},
        "expected": 1237.0,
        "unit": "kN",
        "tolerance_relative": 1.0e-3,
    },
    {
        "id": "Vpl-WE6.5",
        "function": "v_pl_rd",
        "reference": "Worked Example 6.5 of the Designers' Guide to EN 1993-1-1, as reported on page 41",
        "source": "eurocodeapplied_verification_document",
        "inputs": {"Av_z_mm2": 4341.0, "fy_MPa": 275.0},
        "expected": 689.2,
        "unit": "kN",
        "tolerance_relative": 1.0e-3,
    },
)

SECTION_CHECKS = (
    {
        "id": "HEM500-S235-NMV",
        "description": "Bending, shear and axial force on one cross-section.",
        "reference": "Benchmark DCE-EN20",
        "source": "sofistik_dce_en20",
        "section": "HEM500",
        "fy_MPa": 235.0,
        "actions": {"N_Ed_kN": 5000.0, "M_y_Ed_kNm": 450.0, "V_z_Ed_kN": 1400.0},
        "tolerance_relative": 2.0e-3,
        "expected": {
            "section_class": 1,
            "N_pl_Rd_kN": 8091.0,
            "M_c_y_Rd_kNm": 1667.0,
            "V_pl_z_Rd_kN": 1757.0,
            "rho": 0.352,
            "M_y_V_Rd_kNm": 1581.0,
            "N_V_Rd_kN": 7018.6,
            "M_N_y_Rd_kNm": 531.0,
            "utilisation_N": 0.712,
            "utilisation_V": 0.797,
            "utilisation_M": 0.846,
            "governing": "M",
            "status": "pass",
        },
    },
    {
        "id": "IPE500-S235-compression",
        "description": "Pure compression: classification only. Any positive NEd gives the same classes.",
        "reference": "Worked Example 4",
        "source": "steel_alliance_msb_part8",
        "section": "IPE500",
        "fy_MPa": 235.0,
        "actions": {"N_Ed_kN": 100.0, "M_y_Ed_kNm": 0.0, "V_z_Ed_kN": 0.0},
        "tolerance_relative": None,
        "expected": {"web_class": 3, "flange_class": 1, "section_class": 3},
    },
    {
        "id": "IPE500-S355-bending",
        "description": "Pure bending: classification only.",
        "reference": "Worked Example 1",
        "source": "steel_alliance_msb_part8",
        "section": "IPE500",
        "fy_MPa": 355.0,
        "actions": {"N_Ed_kN": 0.0, "M_y_Ed_kNm": 0.0, "V_z_Ed_kN": 0.0},
        "tolerance_relative": None,
        "expected": {"web_class": 1, "flange_class": 1, "section_class": 1},
    },
    {
        "id": "IPE450-S355-N127-M356",
        "description": "Bending with axial force: classification only.",
        "reference": "Worked Example 2",
        "source": "steel_alliance_msb_part8",
        "section": "IPE450",
        "fy_MPa": 355.0,
        "actions": {"N_Ed_kN": 127.0, "M_y_Ed_kNm": 356.0, "V_z_Ed_kN": 0.0},
        "tolerance_relative": None,
        "expected": {"web_class": 1, "flange_class": 1, "section_class": 1},
    },
)


def round7(value: float) -> float:
    """Round to seven significant digits for storage."""
    return float(f"{value:.7g}")


def sections() -> list[ISection]:
    return [ISection(name, h=h, b=b, tw=tw, tf=tf, r=r) for name, h, b, tw, tf, r in NOMINAL_DIMENSIONS]


def build_rolled_sections() -> dict:
    records = []
    for section in sections():
        props = properties(section, eta=ETA)
        bending = classify(section, props, FY_S235)
        compression = classify(section, props, FY_S235, N_Ed_N=1.0)
        records.append(
            {
                "name": section.name,
                "h": section.h,
                "b": section.b,
                "tw": section.tw,
                "tf": section.tf,
                "r": section.r,
                "hw": round7(section.hw),
                "c_web": round7(section.c_web),
                "c_flange": round7(section.c_flange),
                "A": round7(props.A),
                "Iy": round7(props.Iy),
                "Iz": round7(props.Iz),
                "Wel_y": round7(props.Wel_y),
                "Wpl_y": round7(props.Wpl_y),
                "Wel_z": round7(props.Wel_z),
                "Wpl_z": round7(props.Wpl_z),
                "Av_z": round7(props.Av_z),
                "Aw": round7(props.Aw),
                "class_S235": {
                    "web_pure_bending": bending.web_class,
                    "web_pure_compression": compression.web_class,
                    "flange": bending.flange_class,
                },
            }
        )
    return {
        "title": "Nominal dimensions and computed section properties of rolled I and H sections",
        "status": "Computed values, pending engineering verification. Not for design use.",
        "what_the_values_are": (
            "Properties computed by the SESK pilot from the nominal dimensions with "
            "two flange rectangles, one web rectangle and four root fillets, and "
            "the shear area of EN 1993-1-1 6.2.6(3) with eta = 1.2. They are not "
            "copied from a catalogue."
        ),
        "how_to_check": (
            "Compute the properties of every section and compare: the relative "
            "difference must be 1e-4 or less. A model without root fillets gives A "
            "about 3.6 percent too low for IPE300; that is a modelling "
            "difference, not a pass."
        ),
        "generator": "pilot/ec3-cross-section/verification/build_references.py",
        "date": DATE,
        "basis": {
            "standard": "EN 1993-1-1:2005",
            "product_standard": "EN 10365",
            "national_annex": "CEN recommended values only; gamma_M0 = 1.0; eta = 1.2",
            "sources": ["en_1993_1_1_2005"],
            "dimension_cross_check": ["eurocodeapplied_profile_table"],
        },
        "units": {
            "length": "mm",
            "area": "mm2",
            "second_moment_of_area": "mm4",
            "section_modulus": "mm3",
        },
        "sections": records,
    }


def build_table_5_2_limits() -> dict:
    return {
        "title": "EN 1993-1-1:2005, Table 5.2 - maximum width-to-thickness ratios",
        "status": (
            "Transcribed from secondary sources; pending confirmation against the "
            "licensed standard. Not for design use."
        ),
        "generator": "pilot/ec3-cross-section/verification/build_references.py",
        "date": DATE,
        "transcription_sources": ["sci_p362"],
        "epsilon": {"expression": "sqrt(235 / fy)", "fy_unit": "MPa"},
        "rule": (
            "The class is the lowest class number whose limit is not exceeded by "
            "c/t. A c/t above the Class 3 limit is Class 4. The section class is "
            "the highest class of its parts."
        ),
        "geometry": GEOMETRY,
        "parts": {
            "web_pure_bending": {
                "applies_when": "NEd = 0",
                "c_over_t": "c_web / tw",
                "limits": {
                    "1": "72 * epsilon",
                    "2": "83 * epsilon",
                    "3": "124 * epsilon",
                },
            },
            "web_pure_compression": {
                "applies_when": "My,Ed = 0 and NEd > 0",
                "c_over_t": "c_web / tw",
                "limits": {
                    "1": "33 * epsilon",
                    "2": "38 * epsilon",
                    "3": "42 * epsilon",
                },
            },
            "flange_compression": {
                "applies_when": "always for major-axis bending and axial compression",
                "c_over_t": "c_flange / tf",
                "limits": {
                    "1": "9 * epsilon",
                    "2": "10 * epsilon",
                    "3": "14 * epsilon",
                },
            },
            "web_bending_and_compression": {
                "applies_when": "NEd > 0 and My,Ed > 0, and alpha < 1",
                "c_over_t": "c_web / tw",
                "parameters": {
                    "alpha": "(1 + NEd / (fy * c_web * tw)) / 2",
                    "psi": "2 * NEd / (A * fy) - 1",
                },
                "limits": {
                    "alpha >= 0.5": {
                        "1": "36 * epsilon / alpha",
                        "2": "41.5 * epsilon / alpha",
                    },
                    "alpha < 0.5": {
                        "1": "396 * epsilon / (13 * alpha - 1)",
                        "2": "456 * epsilon / (13 * alpha - 1)",
                    },
                },
                "limit_3": CLASS_LIMIT_3,
                "valid_range": (
                    "1/13 < alpha < 1. For alpha >= 1 see route decision 1; for "
                    "alpha <= 1/13 the Table 5.2 formulas do not apply."
                ),
            },
        },
        "route_decisions": list(ROUTE_DECISIONS),
    }


def _source_records(metadata: dict) -> dict:
    records = {}
    for source in metadata["sources"]:
        record = {
            key: source[key]
            for key in ("title", "publisher", "url", "date", "rights_status")
            if key in source
        }
        records[source["id"]] = record
    return records


def build_worked_examples() -> dict:
    metadata = json.loads((PILOT_DIR / "verification" / "metadata.json").read_text(encoding="utf-8"))
    by_name = {section.name: section for section in sections()}
    checks = []
    for check in SECTION_CHECKS:
        section = by_name[check["section"]]
        record = {key: value for key, value in check.items() if key != "section"}
        record["section"] = {
            "name": section.name,
            "h": section.h,
            "b": section.b,
            "tw": section.tw,
            "tf": section.tf,
            "r": section.r,
        }
        checks.append(record)
    return {
        "title": "Published values for checking an implementation",
        "status": (
            "Published comparison values with their sources. They are not SESK "
            "reference values and are not approved for design use."
        ),
        "generator": "pilot/ec3-cross-section/verification/build_references.py",
        "date": DATE,
        "how_to_check": (
            "Reproduce every value within the tolerance stated for it. A tolerance "
            "of null means the value is a class or a label and must be equal."
        ),
        "sources": _source_records(metadata),
        "section_checks": checks,
        "formula_checks": [dict(check) for check in FORMULA_CHECKS],
    }


#: The worked example printed in the skill: HEM 500, S235, with shear and axial force.
WORKED_EXAMPLE = {
    "section": "HEM500",
    "fy_MPa": 235.0,
    "actions": {"N_Ed_kN": 5000.0, "M_y_Ed_kNm": 450.0, "V_z_Ed_kN": 1400.0},
}


def worked_example_rows() -> list[str]:
    """Return the rows of the worked example table printed in the skill.

    Each row is a Markdown table row ``| step | quantity | value |``. The
    skill text must contain every row (checked by ``tests/test_references.py``).
    """
    from sesk_pilot.check import DesignActions, check_section

    by_name = {section.name: section for section in sections()}
    section = by_name[WORKED_EXAMPLE["section"]]
    actions = WORKED_EXAMPLE["actions"]
    result = check_section(
        section,
        WORKED_EXAMPLE["fy_MPa"],
        DesignActions(
            N_Ed_kN=actions["N_Ed_kN"],
            M_y_Ed_kNm=actions["M_y_Ed_kNm"],
            V_z_Ed_kN=actions["V_z_Ed_kN"],
        ),
    )
    props = result.properties
    cls = result.classification
    rows = [
        (1, "A", f"{props.A:.1f} mm2"),
        (1, "Av,z", f"{props.Av_z:.1f} mm2"),
        (1, "Wpl,y", f"{props.Wpl_y:.0f} mm3"),
        (1, "Aw", f"{props.Aw:.0f} mm2"),
        (2, "c_web / tw", f"{cls.web_c_over_t:.2f}"),
        (2, "c_flange / tf", f"{cls.flange_c_over_t:.2f}"),
        (2, "epsilon", f"{cls.epsilon:.4f}"),
        (2, "Web class", str(cls.web_class)),
        (2, "Flange class", str(cls.flange_class)),
        (2, "Section class", str(cls.section_class)),
        (3, "Npl,Rd", f"{result.N_pl_Rd_kN:.1f} kN"),
        (3, "Mc,y,Rd", f"{result.M_c_y_Rd_kNm:.1f} kNm"),
        (3, "Vpl,z,Rd", f"{result.V_pl_z_Rd_kN:.1f} kN"),
        (4, "rho", f"{result.rho:.3f}"),
        (4, "My,V,Rd", f"{result.M_res_Rd_kNm:.1f} kNm"),
        (4, "NV,Rd", f"{result.N_res_Rd_kN:.1f} kN"),
        (5, "MN,y,Rd", f"{result.M_N_y_Rd_kNm:.1f} kNm"),
        (6, "NEd / NV,Rd", f"{result.utilisation_N:.3f}"),
        (6, "Vz,Ed / Vpl,z,Rd", f"{result.utilisation_V:.3f}"),
        (6, "My,Ed / MN,y,Rd", f"{result.utilisation_M:.3f}"),
        (7, "fy c_web tw", f"{result.fy * section.c_web * section.tw / 1000.0:.2f} kN"),
        (7, "Axial threshold", f"{result.axial_threshold_kN:.1f} kN"),
        (7, "n", f"{result.n:.3f}"),
        (7, "a", f"{result.a:.3f}"),
    ]
    return [f"| {step} | {quantity} | {value} |" for step, quantity, value in rows]


def build_all() -> dict[str, dict]:
    """Return the content of the three reference files, keyed by file name."""
    return {
        "rolled_sections.json": build_rolled_sections(),
        "table_5_2_limits.json": build_table_5_2_limits(),
        "worked_examples.json": build_worked_examples(),
    }


def write_all(target: Path = REFERENCES_DIR) -> list[Path]:
    """Write the reference files and return the paths written."""
    target.mkdir(parents=True, exist_ok=True)
    written = []
    for name, data in build_all().items():
        path = target / name
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        written.append(path)
    return written


if __name__ == "__main__":
    for path in write_all():
        print("written", path)
