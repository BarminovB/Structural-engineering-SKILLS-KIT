---
name: calculation-reporting-and-documentation
description: Use when building or reviewing the calculation report and user-facing documentation of an engineering application. Produces a traceable Markdown calculation report with permanent verification status, clauses, units, active route notes and limitations, plus accurate package documentation.
---

# Calculation Reporting and Documentation

## 1. Purpose and scope

Present an engineering calculation so that a reviewing engineer can check the
inputs, intermediate properties, governing clauses, resistances, utilisations,
route decisions, limitations and verification status without reading the Python
source code — and without mistaking an unverified draft for an approved design
tool.

The skill covers two deliverables:

1. **Calculation report** (`report.py`) — a deterministic Markdown document
   rendered from a single `CheckResult` object.
2. **Package documentation** (`README.md`, `docs/`) — how to run the tool,
   exact supported scope, out-of-scope list, example inputs/outputs and current
   verification status.

It does not cover the verification evidence report itself (see the verification
skills) or graphical widgets (see `engineering-user-interface`).

## 2. When to use and when not to use

Use when:

- adding `report.py` and `README.md` to a new engineering calculation package;
- extending an existing calculation with new checks, notes, route decisions or
  a changed verification status;
- auditing whether an application's outputs could mislead a user about its
  scope or approval status.

Do not use:

- to compute or re-derive engineering quantities inside the report formatter;
- to generate marketing prose, unverified claims of "full Eurocode compliance"
  or bloated HTML/PDF pipelines when clean Markdown suffices.

## 3. Required inputs

- The structured `CheckResult` from the calculation core (inputs, derived
  properties, classification or intermediate state, resistances, utilisations,
  governing check, pass/fail verdict, active notes).
- The Design Specification: exact standard and edition, National Annex or CEN
  recommended basis, partial factors, route decisions and out-of-scope list.
- The current verification status from `verification/metadata.json` (for
  example `Draft - Engineering Verification Pending`) and the non-approval
  notice (`Not approved for design use.`).

## 4. Applicable standards and sources

The report cites the exact standard and edition (for example
`EN 1993-1-1:2005, recommended values`) and the specific clause for every
resistance or check line (such as `5.5, Table 5.2`, `6.2.4(2)`, `6.2.9.1`). It
does not reproduce copyrighted text, tables or figures from the standard or
from secondary guides; it prints the project's own short labels, computed
values, units and clause numbers.

## 5. Workflow

1. **Define the verification status once.** Declare `VERIFICATION_STATUS` and
   `STATUS_NOTICE` as constants in `report.py` and import them into any UI
   presenter so that the calculation report and the interface banner can never
   disagree. Keep a test that checks `VERIFICATION_STATUS` against
   `verification/metadata.json`.
2. **Keep `render_report(result)` pure and calculation-free.** `render_report`
   accepts a `CheckResult` and returns a `str`. It performs string formatting
   only — no unit conversions, no recalculation of ratios, no hidden thresholds
   beyond inspecting fields already present on `result`.
3. **Put verdict, basis and verification status at the very top.** Before
   Section 1, print:
   - the document title identifying the checked item and material grade;
   - the overall verdict in words (`**Result: PASS**` or `**Result: FAIL**`)
     with the governing check and its utilisation;
   - the normative basis (standard, edition, recommended values or named
     National Annex, check type);
   - the status line: `Status: **<VERIFICATION_STATUS>**. <STATUS_NOTICE>`.
4. **Structure the body in fixed, numbered sections.** Include every section
   relevant to the check, with units on every numerical row:
   1. *Input* — every geometry, material and design-action parameter with value
      and unit (and sign meaning, such as compression positive).
   2. *Section / member / model properties* — derived geometric or stiffness
      quantities with units (`mm2`, `mm3`, `mm4`).
   3. *Classification or regime* — slenderness ratios `c/t`, applicable limits,
      resulting classes and classification basis (`pure_bending`, `combined`,
      etc.).
   4. *Resistances (or design capacities)* — each active capacity with value,
      unit and standard clause; include reduced capacities (`My,V,Rd`, `NV,Rd`,
      `MN,y,Rd`) whenever the corresponding reduction is active or applicable.
   5. *Utilisation* — each checked ratio formatted consistently (for example 3
      decimal places), clearly distinguishing plastic interaction from Class 3
      combined stress checks.
   6. *Notes* — every note emitted by `result.notes` (active reductions, route
      decisions triggered by the load combination), or an explicit line stating
      that no reduction was required.
   7. *Limitations* — a permanent bullet list stating what is not checked
      (buckling, unsupported classes/grades/actions, National Annex status,
      secondary-source transcription status, and that the result is not
      approved for design use until engineering verification is recorded).
5. **Format numbers legibly without altering semantics.** Choose sensible fixed
   precision per physical dimension (for example `g` for exact inputs, `.1f`
   for areas in `mm2` and resistances in `kN`/`kNm`, `.0f` for `mm3`/`mm4`,
   `.3f` for utilisations). Plain ASCII unit tokens (`mm2`, `kNm`, `MPa`) or
   consistent UTF-8 symbols are acceptable provided `encoding="utf-8"` is used
   everywhere.
6. **Ensure single-source report export.** Both `cli.py` (stdout and
   `--report <file>`) and `ui_presenter.export_report` call the same
   `render_report(result)` function so all channels produce byte-identical
   Markdown.
7. **Write truthful package documentation (`README.md`).** Cover:
   - purpose and prominent verification status notice at the top;
   - supported scope (exact geometry, grades, actions, standard edition,
     factors);
   - explicit out-of-scope list and expected error behaviour;
   - how to run the CLI, the desktop interface (if any) and the test suite;
   - folder layout pointing to `docs/design_specification.md` and
     `verification/verification_report.md`.

## 6. Expected output structure

Calculation report skeleton:

```markdown
# Calculation report: <item>, fy = <fy> MPa

**Result: PASS** (governing utilisation M = 0.846)

Basis: EN 1993-1-1:2005, recommended values, cross-section check.

Status: **Draft - Engineering Verification Pending**. Not approved for design use.

## 1. Input
...
## 2. Section properties
...
## 3. Classification (5.5, Table 5.2)
...
## 4. Resistances
...
## 5. Utilisation
...
## 6. Notes
...
## 7. Limitations
...
```

Documentation files:

```text
README.md
docs/
  project_initialization.md
  design_specification.md
```

## 7. Failure modes and unsupported conditions

- The report omits the verification status or buries it at the bottom, making a
  draft calculation look ready for structural design sign-off.
- `report.py` recomputes a utilisation or threshold with rounded display
  numbers and prints `1.000` with `FAIL` (or `PASS` when the core failed), or
  disagrees with `--json` and the UI.
- Numbers are printed without units, or `N` / `kN` and `Nmm` / `kNm` labels do
  not match the scaled values.
- Clause references are missing, vague ("per Eurocode 3") or fabricated.
- Active route decisions (for example how web classification under combined
  `N + My` was handled) are silent in the output.
- `README.md` claims broader scope than `check.py` actually supports, or fails
  to state that passing tests are not engineering verification.

## 8. Tests, benchmarks and acceptance criteria

Reporting and documentation are accepted when:

- `render_report(result)` contains no engineering formula or partial factor of
  its own and never mutates `result`;
- automated tests assert that the rendered report:
  - states `PASS` or `FAIL` matching `result.status`;
  - prints `VERIFICATION_STATUS` and `Not approved for design use.` before
    `## 1. Input`;
  - matches the status stored in `verification/metadata.json`;
  - includes every input, property, classification, active resistance with its
    clause, utilisation, active note and the `Limitations` section;
- CLI default output, CLI `--report <path>` and UI report export produce
  identical text for the same input;
- `README.md` lists the exact supported scope, the out-of-scope cases, the
  commands to run the package and tests, and the current verification status.

## 9. References and versioning

- SESK decisions D-002 (traceability), D-006 and D-009 (objective verification
  status labels), D-011 and D-012 (rights and scope discipline).
- Companion skills: `python-engineering-development`,
  `engineering-user-interface`, `independent-calculation-and-benchmark`.
- Skill version: 1.0.0, 2026-12-27. Change the version when required report
  sections, status placement rules or acceptance criteria change, and record
  the change in the project work log.
