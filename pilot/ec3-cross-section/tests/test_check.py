"""End-to-end cross-section check, scope limits and command-line interface."""

import json
from math import isclose

import pytest

from sesk_pilot.check import DesignActions, check_section
from sesk_pilot.cli import main
from sesk_pilot.report import render_report
from sesk_pilot.section import ISection

IPE300 = ISection("IPE300", h=300.0, b=150.0, tw=7.1, tf=10.7, r=15.0)
IPE500 = ISection("IPE500", h=500.0, b=200.0, tw=10.2, tf=16.0, r=21.0)
HEM500 = ISection("HEM500", h=524.0, b=306.0, tw=21.0, tf=40.0, r=27.0)
S235 = 235.0


def test_bending_shear_and_axial_force_matches_published_benchmark():
    """SOFiSTiK benchmark DCE-EN20: HEM 500, S235, N = 5000 kN, My = 450 kNm, Vz = 1400 kN."""
    result = check_section(HEM500, S235, DesignActions(5000.0, 450.0, 1400.0))
    assert result.classification.section_class == 1
    assert result.status == "pass"
    assert isclose(result.utilisation_V, 0.797, rel_tol=2e-3)
    assert isclose(result.utilisation_N, 0.712, rel_tol=2e-3)
    assert isclose(result.utilisation_M, 0.846, rel_tol=2e-3)
    assert result.governing == "M"
    assert result.axial_reduction_applied is True
    assert result.rho > 0.0


def test_bending_only_ipe300_s235():
    result = check_section(IPE300, S235, DesignActions(M_y_Ed_kNm=100.0))
    assert result.classification.section_class == 1
    assert isclose(result.M_c_y_Rd_kNm, 147.7, rel_tol=2e-3)
    assert isclose(result.utilisation_M, 100.0 / result.M_c_y_Rd_kNm, rel_tol=1e-12)
    assert result.status == "pass"


def test_class3_combined_stress_check():
    result = check_section(IPE500, S235, DesignActions(N_Ed_kN=2000.0, M_y_Ed_kNm=100.0))
    assert result.classification.section_class == 3
    expected = (
        2000.0e3 / result.properties.A + 100.0e6 / result.properties.Wel_y
    ) / S235
    assert isclose(result.utilisation_M, expected, rel_tol=1e-12)
    assert result.status == "pass"
    failing = check_section(IPE500, S235, DesignActions(N_Ed_kN=2600.0, M_y_Ed_kNm=100.0))
    assert failing.status == "fail"


def test_pure_compression_at_full_resistance():
    result = check_section(IPE500, S235, DesignActions(N_Ed_kN=2714.7))
    assert result.classification.section_class == 3
    assert isclose(result.utilisation_N, 1.0, rel_tol=1e-3)
    assert result.status == "pass"


@pytest.mark.parametrize(
    "section,fy,actions",
    [
        (IPE500, 275.0, DesignActions(N_Ed_kN=100.0)),          # Class 4 web
        (IPE300, 500.0, DesignActions(M_y_Ed_kNm=10.0)),        # unsupported grade
        (IPE300, S235, DesignActions(N_Ed_kN=-10.0)),           # tension
        (IPE300, S235, DesignActions(M_y_Ed_kNm=-10.0)),        # hogging
        (IPE300, S235, DesignActions(V_z_Ed_kN=-10.0)),         # negative shear
    ],
)
def test_out_of_scope_input_is_rejected(section, fy, actions):
    with pytest.raises(ValueError):
        check_section(section, fy, actions)


def test_report_contains_result_and_limitations():
    result = check_section(IPE300, S235, DesignActions(M_y_Ed_kNm=100.0))
    report = render_report(result)
    assert "PASS" in report
    assert "## 7. Limitations" in report
    assert "not approved for design use" in report


def test_report_states_the_verification_status():
    from sesk_pilot import ui_presenter

    result = check_section(IPE300, S235, DesignActions(M_y_Ed_kNm=100.0))
    report = render_report(result)
    status_line = next(line for line in report.splitlines() if line.startswith("Status:"))
    assert ui_presenter.VERIFICATION_STATUS in status_line
    assert "Not approved for design use." in status_line
    # The status comes before the first section, so it is seen first.
    assert report.index("Status:") < report.index("## 1. Input")


def _write_input(tmp_path, name, fy, actions):
    path = tmp_path / f"{name}.json"
    path.write_text(
        json.dumps(
            {
                "section": {
                    "name": name,
                    "h": 300.0, "b": 150.0, "tw": 7.1, "tf": 10.7, "r": 15.0,
                },
                "fy": fy,
                "actions": actions,
            }
        ),
        encoding="utf-8",
    )
    return path


def test_cli_pass_and_fail(tmp_path, capsys):
    passing = _write_input(tmp_path, "IPE300-pass", S235, {"M_y_Ed_kNm": 100.0})
    assert main([str(passing)]) == 0
    assert "PASS" in capsys.readouterr().out

    failing = _write_input(tmp_path, "IPE300-fail", S235, {"M_y_Ed_kNm": 200.0})
    assert main([str(failing)]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_cli_writes_report_and_json(tmp_path, capsys):
    path = _write_input(tmp_path, "IPE300", S235, {"M_y_Ed_kNm": 100.0})
    report_path = tmp_path / "report.md"
    assert main([str(path), "--report", str(report_path), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "pass"
    assert payload["section"]["name"] == "IPE300"
    assert "Calculation report" in report_path.read_text(encoding="utf-8")


def test_cli_rejects_invalid_input(tmp_path, capsys):
    path = _write_input(tmp_path, "IPE300", 500.0, {"M_y_Ed_kNm": 10.0})
    assert main([str(path)]) == 2
    assert "error" in capsys.readouterr().err
    assert main([str(tmp_path / "missing.json")]) == 2


def test_architecture_import_boundaries():
    import ast
    from pathlib import Path

    pilot_root = Path(__file__).resolve().parents[1]
    pkg = pilot_root / "src" / "sesk_pilot"

    def imported_names(py_file: Path) -> set[str]:
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    names.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module.split(".")[0])
                for alias in node.names:
                    names.add(alias.name)
        return names

    forbidden_in_core = {
        "cli", "report", "ui_presenter", "ui_tk", "tkinter", "tests", "verification"
    }
    for core_module in ("section.py", "classification.py", "resistance.py", "check.py"):
        assert not (imported_names(pkg / core_module) & forbidden_in_core), core_module

    forbidden_in_view = {"section", "classification", "resistance", "check", "report"}
    assert not (imported_names(pkg / "ui_tk.py") & forbidden_in_view)

    ref_geo = pilot_root / "verification" / "reference_geometry.py"
    assert "sesk_pilot" not in imported_names(ref_geo)

