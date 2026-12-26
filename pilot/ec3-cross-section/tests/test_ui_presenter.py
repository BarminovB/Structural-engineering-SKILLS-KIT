"""Presenter of the desktop interface: parsing, scope, equivalence, drawing, export."""

import ast
import json
from math import isclose
from pathlib import Path

import pytest

from sesk_pilot import ui_presenter as ui
from sesk_pilot.cli import main
from sesk_pilot.report import render_report

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SOURCE = ROOT / "src" / "sesk_pilot"
CORE_MODULES = ("section.py", "classification.py", "resistance.py", "check.py", "report.py", "cli.py")


def example_fields(name: str) -> dict[str, str]:
    return ui.fields_from_example(EXAMPLES / name)


def cli_json(name: str, capsys) -> dict:
    code = main([str(EXAMPLES / name), "--json"])
    return {"exit_code": code, "data": json.loads(capsys.readouterr().out)}


# --------------------------------------------------------------- status and layers


def test_verification_status_text_matches_the_verification_record():
    metadata = json.loads((ROOT / "verification" / "metadata.json").read_text(encoding="utf-8"))
    normalised = ui.VERIFICATION_STATUS.lower().replace(" - ", "_").replace(" ", "_")
    assert normalised == metadata["status"]
    assert "not approved" in ui.STATUS_NOTICE.lower()


def test_view_imports_only_the_presenter_and_the_toolkit():
    tree = ast.parse((SOURCE / "ui_tk.py").read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add("." * node.level + (node.module or ""))
    assert imported <= {"__future__", "tkinter", "pathlib", "tkinter.filedialog", "tkinter.ttk", ".ui_presenter"}


def test_core_does_not_import_the_interface():
    for name in CORE_MODULES:
        tree = ast.parse((SOURCE / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                assert "ui" not in (node.module or "").split("."), name
            elif isinstance(node, ast.Import):
                assert all("ui" not in alias.name.split(".") for alias in node.names), name


# ------------------------------------------------------------------------ parsing


def test_default_fields_give_a_valid_result():
    view = ui.calculate(ui.default_fields())
    assert view.status == "pass"
    assert view.result.section.name == "IPE300"


@pytest.mark.parametrize(
    ("text", "expected"),
    [("300", 300.0), (" 300 ", 300.0), ("7.1", 7.1), ("7,1", 7.1), ("-0", 0.0)],
)
def test_parse_number_accepts_the_documented_forms(text, expected):
    assert ui.parse_number(text, "h") == expected


@pytest.mark.parametrize(
    "text", ["", "   ", "abc", "1 234", "1,234,5", "1.2.3", "nan", "inf", "1e400"]
)
def test_parse_number_rejects_everything_else(text):
    with pytest.raises(ui.InputError) as error:
        ui.parse_number(text, "h")
    assert error.value.field == "h"


def test_invalid_input_names_the_field():
    fields = ui.default_fields()
    fields["tw"] = "seven"
    with pytest.raises(ui.InputError) as error:
        ui.calculate(fields)
    assert error.value.field == "tw"


def test_unknown_grade_is_invalid_input():
    fields = ui.default_fields()
    fields["grade"] = "S420"
    with pytest.raises(ui.InputError) as error:
        ui.calculate(fields)
    assert error.value.field == "grade"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"N_Ed_kN": "-10"}, "non-negative actions"),
        ({"h": "1000", "b": "300", "tw": "20", "tf": "10", "r": "0", "N_Ed_kN": "5000"}, "Class 4"),
        ({"h": "3000", "b": "150", "tw": "2", "tf": "10", "r": "0"}, "shear buckling"),
        ({"tw": "200", "b": "150"}, "web thickness exceeds the flange width"),
    ],
)
def test_unsupported_cases_carry_the_message_of_the_core(changes, message):
    fields = ui.default_fields()
    fields.update(changes)
    with pytest.raises(ui.UnsupportedError) as error:
        ui.calculate(fields)
    assert message in str(error.value)


def test_fields_from_example_fills_missing_actions_with_zero():
    fields = example_fields("ipe300-bending.json")
    assert fields["M_y_Ed_kNm"] == "100"
    assert fields["N_Ed_kN"] == "0"
    assert fields["V_z_Ed_kN"] == "0"
    assert fields["grade"] == "S235"


# ------------------------------------------------------------------- equivalence


@pytest.mark.parametrize(
    "name",
    ["hem500-nmv.json", "ipe300-bending.json", "ipe500-compression-bending.json"],
)
def test_interface_and_command_line_give_the_same_result(name, capsys):
    view = ui.calculate(example_fields(name))
    reference = cli_json(name, capsys)
    data = reference["data"]

    assert reference["exit_code"] == (0 if view.status == "pass" else 1)
    for key in (
        "N_pl_Rd_kN",
        "M_c_y_Rd_kNm",
        "V_pl_z_Rd_kN",
        "M_N_y_Rd_kNm",
        "utilisation_N",
        "utilisation_V",
        "utilisation_M",
    ):
        assert isclose(getattr(view.result, key), data[key], rel_tol=1e-12)
    assert view.status == data["status"]
    assert view.governing == {"N": "N", "V": "V", "M": view.governing}[data["governing"]]

    rows = {row.quantity: row for row in view.rows}
    assert rows["Npl,Rd"].value == f"{data['N_pl_Rd_kN']:.1f}"
    assert rows["Mc,y,Rd"].value == f"{data['M_c_y_Rd_kNm']:.1f}"
    assert rows["Vpl,z,Rd"].value == f"{data['V_pl_z_Rd_kN']:.1f}"
    assert rows["Section class"].value == str(data["classification"]["section_class"])
    assert [row.text for row in view.utilisations] == [
        f"{data['utilisation_N']:.3f}",
        f"{data['utilisation_V']:.3f}",
        f"{data['utilisation_M']:.3f}",
    ]


def test_same_fields_give_the_same_view_model():
    fields = example_fields("hem500-nmv.json")
    assert ui.calculate(fields) == ui.calculate(fields)


# ------------------------------------------------------------------------ drawing


def test_drawing_is_to_scale_and_symmetric():
    view = ui.calculate(example_fields("hem500-nmv.json"))
    drawing = view.drawing
    section = view.result.section
    xs = [point[0] for point in drawing.outline]
    ys = [point[1] for point in drawing.outline]

    assert len(drawing.outline) == 12
    assert isclose(max(xs) - min(xs), section.b, rel_tol=1e-12)
    assert isclose(max(ys) - min(ys), section.h, rel_tol=1e-12)
    assert drawing.width == section.b
    assert drawing.height == section.h
    assert isclose(max(xs), -min(xs), rel_tol=1e-12)
    assert isclose(max(ys), -min(ys), rel_tol=1e-12)
    points = {(round(x, 9), round(y, 9)) for x, y in drawing.outline}
    assert {(-x, y) for x, y in points} == points
    assert {(x, -y) for x, y in points} == points


def test_drawing_labels_carry_the_classes_and_the_dimensions():
    view = ui.calculate(example_fields("hem500-nmv.json"))
    texts = [label.text for label in view.drawing.labels]
    classification = view.result.classification
    assert f"h = {view.result.section.h:g} mm" in texts
    assert f"b = {view.result.section.b:g} mm" in texts
    assert f"Web: Class {classification.web_class}" in texts
    assert f"Flange: Class {classification.flange_class}" in texts


# -------------------------------------------------------------------------- export


def test_export_writes_exactly_the_report_of_the_core(tmp_path):
    view = ui.calculate(example_fields("hem500-nmv.json"))
    target = ui.export_report(view.result, tmp_path / "report.md")
    text = target.read_text(encoding="utf-8")
    assert text == render_report(view.result)
    assert "not approved for design use" in text


def test_exported_report_equals_the_command_line_report(tmp_path, capsys):
    view = ui.calculate(example_fields("hem500-nmv.json"))
    ui.export_report(view.result, tmp_path / "interface.md")
    main([str(EXAMPLES / "hem500-nmv.json"), "--report", str(tmp_path / "cli.md")])
    capsys.readouterr()
    assert (tmp_path / "interface.md").read_text(encoding="utf-8") == (
        tmp_path / "cli.md"
    ).read_text(encoding="utf-8")
