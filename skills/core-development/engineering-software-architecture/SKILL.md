---
name: engineering-software-architecture
description: Use when defining or reviewing the module structure, layer boundaries and dependency rules of an engineering application. Produces a clear architecture where calculation logic, data models, reporting, command line, user interface, external adapters and verification stay separate.
---

# Engineering Software Architecture

## 1. Purpose and scope

Give an engineering application a small, strict module structure before code is
written, and keep that structure intact when features are added. Each module
has one responsibility, dependencies point in one direction, and the
calculation core never depends on presentation, file formats, user interfaces
or unverified third-party packages.

The skill covers module layout, layer boundaries, dependency direction,
isolation of external libraries and import checks. It does not define the
engineering formulas, the Python coding rules, the user interface widgets or
the release archive.

## 2. When to use and when not to use

Use when:

- an accepted or draft Design Specification needs a concrete module and
  dependency layout before implementation begins;
- a new delivery channel (command line, desktop view, batch runner, report
  exporter) or an external supporting library is added to an existing package;
- an existing codebase mixes engineering formulas with file parsing, user
  interface callbacks or formatting code.

Do not use:

- before the engineering scope and inputs/outputs are stated in the Design
  Specification;
- to introduce frameworks, plugin registries, service buses or abstract
  factories into a small calculation package that does not need them.

## 3. Required inputs

- The Design Specification: functional and non-functional requirements, inputs,
  outputs, out-of-scope list and delivery channels (library, command line,
  desktop interface, report).
- The engineering steps of the calculation (for example geometry,
  classification, resistance, combined check).
- Any candidate supporting dependency (solver, numerical library, plotting or
  interface toolkit) and its intended role.

## 4. Applicable standards and sources

No structural design standard defines software architecture. The governing
rules are the project's traceability and independence requirements:

- every normative equation lives in the calculation core and nowhere else;
- no third-party package acts as an implicit normative authority;
- software layers must allow the core to be tested and verified without a
  display, network connection, database or file system layout.

## 5. Workflow

1. **List the responsibilities.** Separate what computes engineering quantities
   from what parses files, formats text, draws shapes or talks to the operating
   system. Give each responsibility one module name.
2. **Place modules into layers.** Use at most four application layers plus the
   verification and test packages:
   - *Data and geometry* — immutable value objects, dimensions, section or
     member properties.
   - *Engineering core* — normative limits, resistance or action formulas,
     scope checks, check orchestration and structured result objects.
   - *Adapters and presentation* — Markdown/text report renderer, command-line
     parser, toolkit-free UI presenter, optional external-library adapter.
   - *Outer shell* — toolkit view (such as Tkinter) and entry scripts.
3. **Fix the dependency direction.** Outer layers call inner layers; inner
   layers never import outer layers:
   - `section` / data models import only the standard library;
   - `classification`, `resistance` (or domain method modules) import data
     models;
   - `check` orchestrates the domain modules, enforces scope boundaries and
     returns an immutable result object;
   - `report`, `cli` and `ui_presenter` import `check` and data models;
   - `ui_<toolkit>` imports `ui_presenter` and the toolkit only — never the
     calculation modules or `report`.
4. **Keep the core pure.** Functions in the engineering core take typed values
   in stated units and return typed results. They do not read files, parse
   user strings, print to standard output, hold global mutable state or open
   windows.
5. **Centralise scope control.** Validate grades, geometric limits, load signs
   and unsupported regimes at the entry to `check` (and invariants on value
   objects) so that the library, the CLI and the desktop interface cannot
   bypass scope rejection.
6. **Isolate external supporting libraries.** When a general-purpose library
   (for example linear algebra or an approved finite-element solver) is
   permitted by a recorded project decision, wrap it behind a narrow adapter
   module with explicit unit conventions and independent benchmark tests. Do
   not scatter third-party types across the calculation core.
7. **Separate verification from the runtime package.** Put independent
   reference implementations, benchmark metadata and methodology documents in
   `verification/`, outside `src/<package>/`. Nothing in `src/` imports from
   `verification/` or `tests/`.
8. **Write an import boundary test.** Inspect module abstract syntax trees
   (`ast`) in the test suite to assert that core modules do not import CLI, UI
   or verification modules, and that the toolkit view imports only the
   presenter and the toolkit.
9. **Record the table and rule in Section 6 of the Design Specification.**
   Keep the table updated whenever a module is added or split.

## 6. Expected output structure

```text
<project>/
  pyproject.toml
  docs/
    project_initialization.md
    design_specification.md       Section 6 holds the module table and dependency rule
  src/<package>/
    __init__.py                   public API only; no heavy imports
    <geometry_or_model>.py        value objects and geometric properties
    <method_1>.py                 clause formulas for one bounded step
    <method_2>.py                 clause formulas for the next bounded step
    check.py                      scope guard, orchestration, CheckResult
    report.py                     verification status constants and Markdown report
    cli.py                        argument parsing, JSON/report output, exit codes
    ui_presenter.py               optional: toolkit-free form/result/drawing logic
    ui_tk.py                      optional: thin Tkinter view
  verification/
    metadata.json
    methodology.md
    reference_<topic>.py          independent calculation; never imports src/<package>
    verification_report.md
  tests/
    test_<module>.py
```

Small packages keep flat modules inside `src/<package>/`. Add subpackages only
when there are enough modules that a flat folder becomes genuinely hard to
read.

## 7. Failure modes and unsupported conditions

- Engineering formulas, unit conversions, partial factors or rounding rules are
  duplicated in `report.py`, `cli.py` or the user interface.
- Cyclic imports appear between `check`, `report` and data models.
- The core reads JSON files, environment variables or command-line flags
  directly, making unit and boundary testing awkward.
- Scope validation lives only in `cli.py` or in form widgets, so callers of the
  Python API get silent numbers for unsupported cases.
- `verification/reference_*.py` imports helpers from `src/<package>/`, turning
  an independent check into a self-comparison.
- Speculative abstractions (plugin loaders, base classes with one subclass,
  configuration engines) obscure a 500-line engineering calculation.
- An unapproved third-party engineering package is imported directly into core
  modules.

## 8. Tests, benchmarks and acceptance criteria

The architecture is accepted when:

- Section 6 of `docs/design_specification.md` lists every module with a single
  responsibility and states the allowed dependency direction;
- an automated test parses the `.py` files with `ast` and verifies that:
  - core calculation modules do not import `cli`, `report`, `ui_*`, `tkinter`,
    `tests` or `verification`;
  - `ui_<toolkit>.py` (when present) imports no calculation module and no
    report module;
  - `verification/reference_*.py` imports nothing from `src/<package>/`;
- every delivery channel (`cli`, `ui_presenter`, direct Python call) goes
  through the same `check` entry function and rejects the same out-of-scope
  cases;
- the core test suite runs with no display and no network access.

## 9. References and versioning

- SESK decisions D-007 (application architecture), D-012 (Skills-first scope
  and calculation ownership) and D-018 (toolkit isolation).
- Companion documents: `architecture/README.md`,
  `architecture/LIBRARY_INTEGRATION.md`, `skills/README.md`.
- Skill version: 1.0.0, 2026-12-27. Change the version when a layer rule, an
  output convention or an acceptance criterion changes, and record the change
  in the project work log.
