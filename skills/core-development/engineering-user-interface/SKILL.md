---
name: engineering-user-interface
description: Use when an engineering application with a tested core needs a user interface for entering inputs, reading results and exporting the calculation report. Produces a toolkit-free presenter and a thin desktop view, with tests that run without a display.
---

# Engineering User Interface

## 1. Purpose and scope

Add a user interface to an engineering application without putting
engineering logic into it. The skill covers input forms with units and
validation, rejection of unsupported cases, presentation of results and
utilisation, drawing of the section and of diagrams, and export of the
calculation report.

The interface has two layers:

- **Presenter** - pure Python, no toolkit import, no display: field
  definitions, parsing, validation, calls to the core, result rows, drawing
  primitives, report export.
- **View** - the toolkit: widgets, layout, events. It calls the presenter and
  displays what the presenter returns.

The view never imports the core and never computes an engineering quantity.
The core stays testable without a display.

Not covered: the calculation itself, the content of the report, the
command-line interface, browser or multi-user interfaces, packaging and
installation.

## 2. When to use and when not to use

Use when:

- the application has a tested core and an accepted specification, and a
  person must enter inputs and read results;
- an existing interface mixes calculation with display code.

Do not use:

- before the core and its tests exist;
- when a command line or a file interface is enough;
- for a browser, network or multi-user interface: not covered by this skill;
  it needs a separate decision.

## 3. Required inputs

- The core: its input model, one entry function, its result object, and the
  error it raises for unsupported input.
- The function that renders the calculation report.
- The input fields: key, label with unit, default, allowed values.
- The result quantities: name, unit, clause.
- The verification status to display, taken from the verification record.

## 4. Applicable standards and sources

No engineering standard applies to the interface, and the interface adds no
normative content: no clause text, no partial factor, no formula, no class
limit. Every number shown comes from the core; every clause label comes from
the core's result or from its report definition.

## 5. Toolkit

**Tkinter** (`tkinter` and `tkinter.ttk`), part of the Python standard
library. Chosen on 2026-12-27 because:

- users on Windows and macOS install nothing, so the application keeps a
  requirement of no runtime dependency outside the standard library;
- it runs offline: no server, no port, no telemetry;
- its API is small and stable, which small models reproduce reliably.

Limits: desktop only, one user, plain appearance; on Linux the `python3-tk`
package must be present.

Another toolkit is used only by a recorded decision. The presenter does not
change with the toolkit. Browser interfaces are not covered.

## 6. Workflow

1. **Update the specification first.** Add the interface to the scope, list
   the fields and the acceptance criteria, and record a change note. The
   status stays Draft until the specification is accepted.
2. **Define the form.** One field per input, with the unit in the label, a
   default and the allowed values. Fields hold text; the presenter parses.
3. **Write the presenter.** It imports the core and the report function only.
   - `default_fields()` returns the default strings.
   - `parse_fields(fields)` returns the core's input model and raises
     `InputError(field, message)` for an empty or non-numeric value.
   - `calculate(fields)` calls the core and returns a view model: result
     rows, utilisation rows, drawing primitives, notes and the status. A
     scope error from the core becomes `UnsupportedError(message)`.
   - `export_report(result, path)` writes the core's report as UTF-8.
4. **Parse numbers by one rule.** Trim outer spaces; accept `.` or `,` as the
   decimal separator; no thousands separator and no inner spaces; reject
   empty, non-numeric and non-finite values. Never guess what "1,234" means.
5. **Write the view.** One variable per field, a results table, a drawing
   canvas, a message line, and the buttons Calculate, Reset, Load example
   (when the application ships examples) and Export report. On Calculate:
   read the fields, call the presenter, fill the table and the canvas.
6. **Handle errors in one place.** On any error, clear the results and the
   drawing, then show the message with its kind: "Invalid input: ..." or
   "Outside the supported scope: ...". A stale result must never stay on
   screen.
7. **Show the status permanently.** A banner shows the verification status
   at all times and does not change with the result. The verdict is shown in
   words (PASS or FAIL) next to the utilisation; colour is never the only
   signal.
8. **Draw to scale.** The presenter returns primitives in engineering units
   in a y-up coordinate system: the outline polygon, dimension lines, labels,
   and bars with a limit line. The view only scales and flips y.
9. **Export the same report.** The exported file is the output of the core's
   report function, identical to the command-line report. The save dialog
   confirms overwriting; the message line shows the path written.
10. **Test and record.** Run the tests of section 9. Add the interface to the
    verification record: it adds no calculation, so the engineering evidence
    is unchanged; record the equivalence of interface and command line.

## 7. Expected output structure

```text
src/<package>/
  ui_presenter.py    toolkit-free; imports the core and the report function
  ui_tk.py           the view; imports ui_presenter and tkinter
tests/
  test_ui_presenter.py
  test_ui_tk.py      smoke test; skipped when no display is available
docs/design_specification.md   updated scope, fields, acceptance criteria
```

Run with `python -m <package>.ui_tk`.

Rules:

- The view imports neither the calculation modules nor the report function.
- Neither file contains an engineering formula, a partial factor or a limit.
- The presenter has no global mutable state: the same fields give the same
  view model.
- No network access, no telemetry, no threads.

## 8. Failure modes and unsupported conditions

- The view computes something - a conversion, a rounded ratio, a limit - and
  becomes a second implementation that can disagree with the core.
- A result from an earlier run stays on screen after an error.
- The status banner is missing or hidden, so a draft tool looks approved.
- The verdict is shown by colour only.
- "1,234" is read as 1234 or as 1.234 without a stated rule.
- The drawing is not to scale, or the y axis is flipped, so the picture
  misrepresents the section.
- The exported report differs from the command-line report.
- Interface input bypasses the scope control of the core.
- The view cannot be tested without a display, so its behaviour is never
  checked.

## 9. Tests, benchmarks and acceptance criteria

Presenter tests, without a display:

- defaults produce a valid input;
- parsing accepts `.` and `,` and rejects empty, non-numeric, inner-space and
  non-finite values;
- every unsupported case gives the message of the core with the kind
  "outside the supported scope";
- the result rows equal the command-line result for the same input;
- the outline's bounding box equals the section width and height, and the
  outline is symmetric about both axes;
- the export writes exactly the text of the report function.

View smoke test, skipped when the toolkit cannot start a window, for
example when there is no display: create the window,
enter one example, calculate, read the results table, check the banner,
export to a temporary file, destroy the window.

The core tests still pass with no toolkit installed.

Review criterion: the view contains no arithmetic on engineering quantities.

The skill is validated when an application built from it passes these tests
and its interface and command line give the same result for the same input.

## 10. References and versioning

- SESK decisions D-007 (separate UI layer), D-017 (this skill) and D-018
  (toolkit choice).
- Skills framework: `skills/README.md`.
- Skill version: 1.0.0, 2026-12-27. Change the version when a step, an output
  or an acceptance criterion changes, and record the change in the project
  work log.
