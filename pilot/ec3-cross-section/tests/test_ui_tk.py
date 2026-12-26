"""Smoke test of the Tkinter view. Skipped when the toolkit or a display is
not available; the behaviour of the interface is tested in
``test_ui_presenter.py`` without a display."""

from pathlib import Path

import pytest

tk = pytest.importorskip("tkinter")

from sesk_pilot import ui_presenter as ui  # noqa: E402
from sesk_pilot.report import render_report  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app(capfd):
    # Tkinter reads its Tcl library files when the window is created. On the
    # development workstation this failed intermittently while pytest
    # captured output, so capture is suspended while the window is created.
    with capfd.disabled():
        try:
            root = tk.Tk()
        except tk.TclError as error:
            pytest.skip(f"Tkinter could not start: {error}")
        root.withdraw()
        from sesk_pilot.ui_tk import App

        application = App(root, examples_dir=ROOT / "examples")
    yield application
    root.destroy()


def test_window_starts_empty_with_the_status_banner(app):
    assert app.view is None
    assert app.table.get_children() == ()
    assert "Draft - Engineering Verification Pending" in app.banner.cget("text")
    assert "Not approved for design use" in app.banner.cget("text")
    assert str(app.export_button.cget("state")) == "disabled"


def test_full_cycle_calculate_read_export(app, tmp_path):
    app.load_example()
    assert app.view is not None
    assert app.view.status == "pass"
    assert len(app.table.get_children()) == len(app.view.rows)
    assert "PASS" in app.verdict_var.get()
    assert "My" in app.verdict_var.get()
    assert app.message_var.get() == ""
    assert str(app.export_button.cget("state")) == "normal"
    assert app.section_canvas.find_all()
    assert app.bars_canvas.find_all()

    target = tmp_path / "report.md"
    app.export_to(target)
    assert target.read_text(encoding="utf-8") == render_report(app.view.result)
    assert str(target) in app.message_var.get()


def test_invalid_input_clears_the_result_and_explains(app):
    app.load_example()
    app.vars["h"].set("abc")
    app.calculate()
    assert app.view is None
    assert app.table.get_children() == ()
    assert app.section_canvas.find_all() == ()
    assert app.bars_canvas.find_all() == ()
    assert app.message_var.get().startswith("Invalid input: h ")
    assert str(app.export_button.cget("state")) == "disabled"


def test_unsupported_case_clears_the_result_and_explains(app):
    app.load_example()
    app.vars["N_Ed_kN"].set("-10")
    app.calculate()
    assert app.view is None
    assert app.table.get_children() == ()
    assert app.message_var.get().startswith("Outside the supported scope: ")


def test_reset_restores_the_defaults(app):
    app.load_example()
    app.reset()
    assert app.vars["h"].get() == ui.default_fields()["h"]
    assert app.view is None
    assert app.message_var.get() == ""
