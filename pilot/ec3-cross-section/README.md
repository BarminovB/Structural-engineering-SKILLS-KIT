# SESK pilot: EC3 cross-section resistance

A small Python library and command-line tool that checks the cross-section
resistance of a rolled doubly symmetric I or H section to EN 1993-1-1:2005,
using CEN recommended values.

**Status: Draft - Engineering Verification Pending.** The pilot is a
validation vehicle for the Skills Kit. It is not approved for design use.
See [verification/verification_report.md](verification/verification_report.md).

## Scope

In scope:

- rolled I and H sections with equal flanges (IPE, HEA, HEB, HEM);
- steel grades S235, S275 and S355;
- axial compression, major-axis bending and vertical shear;
- cross-section classification and resistances of clauses 6.2.4 to 6.2.10;
- recommended partial factor gamma_M0 = 1.0, no National Annex.

Out of scope (rejected with an error): member buckling, lateral-torsional
buckling, shear buckling, Class 4 effective widths, tension, minor-axis and
biaxial bending, other steel grades.

## Run

```bash
python -m pytest -q pilot/ec3-cross-section
PYTHONPATH=pilot/ec3-cross-section/src python -m sesk_pilot.cli pilot/ec3-cross-section/examples/hem500-nmv.json
PYTHONPATH=pilot/ec3-cross-section/src python -m sesk_pilot.ui_tk
```

The CLI exits with 0 when the check passes, 1 when it fails and 2 for invalid
or unsupported input. Options: `--report FILE` writes the Markdown report,
`--json` prints the full result as JSON.

The last command opens the desktop interface: an input form with units, a
results table, a drawing of the section to scale, a utilisation diagram
and an export of the same calculation report. The interface uses Tkinter
from the standard library and shows the verification status at all times.

## Layout

```text
pilot/ec3-cross-section/
  pyproject.toml
  conftest.py                       test path configuration
  docs/design_specification.md      requirements, architecture, acceptance criteria
  src/sesk_pilot/
    section.py                      geometry and section properties
    classification.py               classification to clause 5.5 and Table 5.2
    resistance.py                   resistance formulas of clauses 6.2.4 to 6.2.10
    check.py                        scope control and utilisation checks
    report.py                       Markdown calculation report
    cli.py                          command-line interface
    ui_presenter.py                 toolkit-free presenter of the desktop interface
    ui_tk.py                        desktop interface (Tkinter)
  tests/                            tests of the package
  verification/
    metadata.json                   scope, sources, expected results, tolerances, limitations
    methodology.md                  formulas, assumptions and route decisions
    reference_geometry.py           independent reference by numerical integration
    build_references.py             generates the reference data of the EC3 skill
    verification_report.md          evidence, discrepancies and status
  examples/                         example input files
```

The package has no runtime dependencies; pytest is needed for the tests only.
The view tests are skipped when Tkinter cannot start a window, for example

## Reference data of the EC3 skill

`verification/build_references.py` writes the data files of
`skills/engineering/ec3-cross-section-resistance/references/`: section
properties of 18 IPE sections and HEM 500, the Table 5.2 limits as
expressions, and published comparison values with their sources. Do not edit
those files by hand; regenerate them with
`python pilot/ec3-cross-section/verification/build_references.py`.
on a machine without a display.
