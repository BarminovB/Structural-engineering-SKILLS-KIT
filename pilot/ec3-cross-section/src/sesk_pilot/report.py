"""Markdown calculation report for a cross-section check."""

from __future__ import annotations

from .check import CheckResult

#: Verification status stated in the report and shown permanently in the
#: interface. A test keeps this text equal to the status recorded in
#: ``verification/metadata.json``.
VERIFICATION_STATUS = "Draft - Engineering Verification Pending"
STATUS_NOTICE = "Not approved for design use."

LIMITATIONS = (
    "Cross-section resistance only. Member buckling, lateral-torsional "
    "buckling, shear buckling and web crippling are not checked.",
    "Class 4 cross-sections, tension, minor-axis and biaxial bending, and "
    "steel grades other than S235, S275 and S355 are not supported.",
    "Recommended partial factor gamma_M0 = 1.0; no National Annex is applied.",
    "The limit values of Table 5.2 and the formulas of clauses 6.2.3 to 6.2.10 "
    "are transcribed from secondary sources and are pending confirmation "
    "against the licensed standard.",
    "The result is not approved for design use until the verification report "
    "records engineering verification.",
)


def render_report(result: CheckResult) -> str:
    """Return a calculation report in Markdown."""
    section = result.section
    props = result.properties
    cls = result.classification
    acts = result.actions
    lines: list[str] = []
    add = lines.append

    add(f"# Calculation report: {section.name}, fy = {result.fy:.0f} MPa")
    add("")
    add(f"**Result: {result.status.upper()}** "
        f"(governing utilisation {result.governing} = "
        f"{max(result.utilisation_N, result.utilisation_V, result.utilisation_M):.3f})")
    add("")
    add("Basis: EN 1993-1-1:2005, recommended values, cross-section check.")
    add("")
    add(f"Status: **{VERIFICATION_STATUS}**. {STATUS_NOTICE}")
    add("")

    add("## 1. Input")
    add("")
    add("| Quantity | Value | Unit |")
    add("|---|---:|---|")
    add(f"| h | {section.h:g} | mm |")
    add(f"| b | {section.b:g} | mm |")
    add(f"| tw | {section.tw:g} | mm |")
    add(f"| tf | {section.tf:g} | mm |")
    add(f"| r | {section.r:g} | mm |")
    add(f"| fy | {result.fy:g} | MPa |")
    add(f"| NEd (compression) | {acts.N_Ed_kN:g} | kN |")
    add(f"| My,Ed | {acts.M_y_Ed_kNm:g} | kNm |")
    add(f"| Vz,Ed | {acts.V_z_Ed_kN:g} | kN |")
    add("")

    add("## 2. Section properties")
    add("")
    add("| Quantity | Value | Unit |")
    add("|---|---:|---|")
    add(f"| A | {props.A:.1f} | mm2 |")
    add(f"| Iy | {props.Iy:.0f} | mm4 |")
    add(f"| Iz | {props.Iz:.0f} | mm4 |")
    add(f"| Wel,y | {props.Wel_y:.0f} | mm3 |")
    add(f"| Wpl,y | {props.Wpl_y:.0f} | mm3 |")
    add(f"| Wel,z | {props.Wel_z:.0f} | mm3 |")
    add(f"| Wpl,z | {props.Wpl_z:.0f} | mm3 |")
    add(f"| Av,z | {props.Av_z:.1f} | mm2 |")
    add("")

    add("## 3. Classification (5.5, Table 5.2)")
    add("")
    add(f"Web: c/t = {cls.web_c_over_t:.2f}; limits "
        f"{cls.web_limits[0]:.2f} / {cls.web_limits[1]:.2f} / "
        f"{cls.web_limits[2]:.2f}; Class {cls.web_class} ({cls.basis}).")
    add("")
    add(f"Flange: c/t = {cls.flange_c_over_t:.2f}; limits "
        f"{cls.flange_limits[0]:.2f} / {cls.flange_limits[1]:.2f} / "
        f"{cls.flange_limits[2]:.2f}; Class {cls.flange_class}.")
    add("")
    add(f"Section class: **{cls.section_class}**; epsilon = {cls.epsilon:.4f}.")
    add("")

    add("## 4. Resistances")
    add("")
    add("| Quantity | Value | Unit | Clause |")
    add("|---|---:|---|---|")
    add(f"| Npl,Rd | {result.N_pl_Rd_kN:.1f} | kN | 6.2.4(2) |")
    add(f"| Mc,y,Rd | {result.M_c_y_Rd_kNm:.1f} | kNm | 6.2.5(2) |")
    add(f"| Vpl,z,Rd | {result.V_pl_z_Rd_kN:.1f} | kN | 6.2.6(2) |")
    if result.rho > 0.0:
        add(f"| My,V,Rd | {result.M_res_Rd_kNm:.1f} | kNm | 6.2.8(5) |")
        add(f"| NV,Rd | {result.N_res_Rd_kN:.1f} | kN | 6.2.10(3) |")
    if cls.section_class <= 2:
        add(f"| MN,y,Rd | {result.M_N_y_Rd_kNm:.1f} | kNm | 6.2.9.1 |")
    add("")

    add("## 5. Utilisation")
    add("")
    add("| Check | Utilisation |")
    add("|---|---:|")
    add(f"| N | {result.utilisation_N:.3f} |")
    add(f"| V | {result.utilisation_V:.3f} |")
    if cls.section_class <= 2:
        add(f"| My | {result.utilisation_M:.3f} |")
    else:
        add(f"| N/A + My/Wel,y | {result.utilisation_M:.3f} |")
    add("")

    add("## 6. Notes")
    add("")
    if result.notes:
        for note in result.notes:
            add(f"- {note}")
    else:
        add("- No reduction for shear or axial force is required.")
    add("")

    add("## 7. Limitations")
    add("")
    for limitation in LIMITATIONS:
        add(f"- {limitation}")
    add("")
    return "\n".join(lines)
