"""Toolkit-free presenter for the desktop interface.

The presenter turns form text into the input model of the core, calls the
core, and turns the result into rows, drawing primitives and a report file.
It imports the core and the report function only: no toolkit, no display and
no engineering formula. The view (:mod:`sesk_pilot.ui_tk`) calls this module
and displays what it returns.

The interface adds no calculation. Every number shown comes from the core.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from typing import Mapping

from .check import SUPPORTED_GRADES, CheckResult, DesignActions, check_section
from .report import render_report
from .section import ISection

#: Verification status shown permanently in the interface. A test keeps this
#: text equal to the status recorded in ``verification/metadata.json``.
VERIFICATION_STATUS = "Draft - Engineering Verification Pending"
STATUS_NOTICE = "Not approved for design use."

#: Position of the limit line in the utilisation diagram (display only).
UTILISATION_LIMIT = 1.0

GRADES = {f"S{int(fy)}": fy for fy in SUPPORTED_GRADES}


@dataclass(frozen=True)
class Field:
    """One form field. ``choices`` makes it a selection list."""

    key: str
    label: str
    default: str
    choices: tuple[str, ...] = ()


FIELDS: tuple[Field, ...] = (
    Field("name", "Section name", "IPE300"),
    Field("h", "h [mm]", "300"),
    Field("b", "b [mm]", "150"),
    Field("tw", "tw [mm]", "7.1"),
    Field("tf", "tf [mm]", "10.7"),
    Field("r", "r [mm]", "15"),
    Field("grade", "Steel grade", "S235", tuple(GRADES)),
    Field("N_Ed_kN", "NEd, compression [kN]", "0"),
    Field("M_y_Ed_kNm", "My,Ed, sagging [kNm]", "0"),
    Field("V_z_Ed_kN", "Vz,Ed [kN]", "0"),
)


class InputError(ValueError):
    """The text of a field cannot be used; ``field`` names the field."""

    def __init__(self, field: str, message: str) -> None:
        super().__init__(f"{field} {message}")
        self.field = field
        self.message = message


class UnsupportedError(ValueError):
    """The input is outside the scope of the application."""


@dataclass(frozen=True)
class ResultRow:
    group: str
    quantity: str
    value: str
    unit: str
    clause: str


@dataclass(frozen=True)
class UtilisationRow:
    key: str
    check: str
    value: float
    text: str


@dataclass(frozen=True)
class Segment:
    x1: float
    y1: float
    x2: float
    y2: float


@dataclass(frozen=True)
class Label:
    """Text drawn at a point. ``side`` is where the text sits relative to
    the point: ``right``, ``left``, ``above`` or ``below``."""

    x: float
    y: float
    text: str
    side: str


@dataclass(frozen=True)
class Drawing:
    """Section outline in mm, origin at the centroid, y up; fillets not drawn."""

    outline: tuple[tuple[float, float], ...]
    width: float
    height: float
    segments: tuple[Segment, ...]
    labels: tuple[Label, ...]


@dataclass(frozen=True)
class ViewModel:
    result: CheckResult
    rows: tuple[ResultRow, ...]
    utilisations: tuple[UtilisationRow, ...]
    governing: str
    status: str
    notes: tuple[str, ...]
    drawing: Drawing


def default_fields() -> dict[str, str]:
    """Return the default text of every field."""
    return {field.key: field.default for field in FIELDS}


def parse_number(text: str, field: str) -> float:
    """Parse one field by the rule of the interface skill.

    Outer spaces are trimmed; ``.`` and ``,`` are accepted as the decimal
    separator; thousands separators and inner spaces are rejected.
    """
    raw = text.strip()
    if not raw:
        raise InputError(field, "is empty.")
    try:
        value = float(raw.replace(",", "."))
    except ValueError:
        raise InputError(field, f"is not a number: {text!r}.") from None
    if not isfinite(value):
        raise InputError(field, f"is not a finite number: {text!r}.")
    return value


def parse_fields(fields: Mapping[str, str]) -> tuple[ISection, float, DesignActions]:
    """Return the input model of the core for the given form text."""

    def number(key: str) -> float:
        return parse_number(fields.get(key, ""), key)

    grade = fields.get("grade", "").strip()
    if grade not in GRADES:
        raise InputError("grade", f"is not a supported steel grade: {grade!r}.")
    # Parse first: InputError is a ValueError and must not be turned into
    # UnsupportedError by the handler below.
    dimensions = {key: number(key) for key in ("h", "b", "tw", "tf", "r")}
    try:
        section = ISection(name=fields.get("name", "").strip() or "unnamed", **dimensions)
    except ValueError as error:
        raise UnsupportedError(str(error)) from error
    actions = DesignActions(
        N_Ed_kN=number("N_Ed_kN"),
        M_y_Ed_kNm=number("M_y_Ed_kNm"),
        V_z_Ed_kN=number("V_z_Ed_kN"),
    )
    return section, GRADES[grade], actions


def calculate(fields: Mapping[str, str]) -> ViewModel:
    """Check the section for the form text and return what the view shows."""
    section, fy, actions = parse_fields(fields)
    try:
        result = check_section(section, fy, actions)
    except ValueError as error:
        raise UnsupportedError(str(error)) from error
    return view_model(result)


def export_report(result: CheckResult, path: str | Path) -> Path:
    """Write the calculation report of the core to ``path`` as UTF-8."""
    target = Path(path)
    target.write_text(render_report(result), encoding="utf-8")
    return target


def fields_from_example(path: str | Path) -> dict[str, str]:
    """Return form text for an example input file of the command line."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    section = data["section"]
    actions = data.get("actions", {})
    fy = float(data["fy"])
    grade = next((name for name, value in GRADES.items() if value == fy), None)
    if grade is None:
        raise ValueError(f"the example uses an unsupported steel grade: {fy:g} MPa")

    def text(value: object) -> str:
        return f"{float(value):g}"

    fields = default_fields()
    fields.update(
        name=str(section.get("name", "unnamed")),
        h=text(section["h"]),
        b=text(section["b"]),
        tw=text(section["tw"]),
        tf=text(section["tf"]),
        r=text(section["r"]),
        grade=grade,
        N_Ed_kN=text(actions.get("N_Ed_kN", 0.0)),
        M_y_Ed_kNm=text(actions.get("M_y_Ed_kNm", 0.0)),
        V_z_Ed_kN=text(actions.get("V_z_Ed_kN", 0.0)),
    )
    return fields


def view_model(result: CheckResult) -> ViewModel:
    """Return the rows, the diagram data and the drawing for a result."""
    utilisations = _utilisations(result)
    governing = next(row.check for row in utilisations if row.key == result.governing)
    return ViewModel(
        result=result,
        rows=_rows(result),
        utilisations=utilisations,
        governing=governing,
        status=result.status,
        notes=result.notes,
        drawing=_drawing(result),
    )


def _rows(result: CheckResult) -> tuple[ResultRow, ...]:
    props = result.properties
    cls = result.classification
    rows = [
        ResultRow("Properties", "A", f"{props.A:.1f}", "mm2", ""),
        ResultRow("Properties", "Iy", f"{props.Iy:.0f}", "mm4", ""),
        ResultRow("Properties", "Iz", f"{props.Iz:.0f}", "mm4", ""),
        ResultRow("Properties", "Wel,y", f"{props.Wel_y:.0f}", "mm3", ""),
        ResultRow("Properties", "Wpl,y", f"{props.Wpl_y:.0f}", "mm3", ""),
        ResultRow("Properties", "Wel,z", f"{props.Wel_z:.0f}", "mm3", ""),
        ResultRow("Properties", "Wpl,z", f"{props.Wpl_z:.0f}", "mm3", ""),
        ResultRow("Properties", "Av,z", f"{props.Av_z:.1f}", "mm2", ""),
        ResultRow("Classification", "Web c/t", f"{cls.web_c_over_t:.2f}", "", "5.5, Table 5.2"),
        ResultRow(
            "Classification",
            "Web limits",
            " / ".join(f"{limit:.2f}" for limit in cls.web_limits),
            "",
            "5.5, Table 5.2",
        ),
        ResultRow("Classification", "Web class", str(cls.web_class), "", "5.5, Table 5.2"),
        ResultRow("Classification", "Flange c/t", f"{cls.flange_c_over_t:.2f}", "", "5.5, Table 5.2"),
        ResultRow(
            "Classification",
            "Flange limits",
            " / ".join(f"{limit:.2f}" for limit in cls.flange_limits),
            "",
            "5.5, Table 5.2",
        ),
        ResultRow("Classification", "Flange class", str(cls.flange_class), "", "5.5, Table 5.2"),
        ResultRow("Classification", "Section class", str(cls.section_class), "", "5.5, Table 5.2"),
        ResultRow("Classification", "epsilon", f"{cls.epsilon:.4f}", "", "5.5, Table 5.2"),
        ResultRow("Resistances", "Npl,Rd", f"{result.N_pl_Rd_kN:.1f}", "kN", "6.2.4(2)"),
        ResultRow("Resistances", "Mc,y,Rd", f"{result.M_c_y_Rd_kNm:.1f}", "kNm", "6.2.5(2)"),
        ResultRow("Resistances", "Vpl,z,Rd", f"{result.V_pl_z_Rd_kN:.1f}", "kN", "6.2.6(2)"),
    ]
    if result.rho > 0.0:
        rows.append(ResultRow("Resistances", "My,V,Rd", f"{result.M_res_Rd_kNm:.1f}", "kNm", "6.2.8(5)"))
        rows.append(ResultRow("Resistances", "NV,Rd", f"{result.N_res_Rd_kN:.1f}", "kN", "6.2.10(3)"))
    if result.classification.section_class <= 2:
        rows.append(ResultRow("Resistances", "MN,y,Rd", f"{result.M_N_y_Rd_kNm:.1f}", "kNm", "6.2.9.1"))
    return tuple(rows)


def _utilisations(result: CheckResult) -> tuple[UtilisationRow, ...]:
    moment_check = (
        "My" if result.classification.section_class <= 2 else "N/A + My/Wel,y"
    )
    return (
        UtilisationRow("N", "N", result.utilisation_N, f"{result.utilisation_N:.3f}"),
        UtilisationRow("V", "V", result.utilisation_V, f"{result.utilisation_V:.3f}"),
        UtilisationRow("M", moment_check, result.utilisation_M, f"{result.utilisation_M:.3f}"),
    )


def _drawing(result: CheckResult) -> Drawing:
    """Map the nominal dimensions to an outline and to labelled dimensions.

    Display mapping only: no engineering quantity is computed here.
    """
    section = result.section
    cls = result.classification
    half_b = section.b / 2.0
    half_h = section.h / 2.0
    half_tw = section.tw / 2.0
    inner = half_h - section.tf
    outline = (
        (-half_b, -half_h),
        (half_b, -half_h),
        (half_b, -inner),
        (half_tw, -inner),
        (half_tw, inner),
        (half_b, inner),
        (half_b, half_h),
        (-half_b, half_h),
        (-half_b, inner),
        (-half_tw, inner),
        (-half_tw, -inner),
        (-half_b, -inner),
    )
    gap = max(section.h, section.b) * 0.08
    segments = (
        Segment(-half_b - gap, -half_h, -half_b - gap, half_h),
        Segment(-half_b, half_h + gap, half_b, half_h + gap),
    )
    labels = (
        Label(-half_b - gap, 0.0, f"h = {section.h:g} mm", "left"),
        Label(0.0, half_h + gap, f"b = {section.b:g} mm", "below"),
        Label(half_b + gap, half_h - section.tf / 2.0, f"Flange: Class {cls.flange_class}", "right"),
        Label(half_b + gap, 0.0, f"Web: Class {cls.web_class}", "right"),
    )
    return Drawing(
        outline=outline,
        width=section.b,
        height=section.h,
        segments=segments,
        labels=labels,
    )
