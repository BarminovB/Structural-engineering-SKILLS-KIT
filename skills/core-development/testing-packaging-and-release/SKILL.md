---
name: testing-packaging-and-release
description: Use when configuring pytest, package metadata, continuous integration and pre-release checks for a Python engineering application. Produces an installable standard-layout package, repeatable local and headless CI test runs, and release gates that keep software green builds separate from engineering approval.
---

# Testing, Packaging and Release

## 1. Purpose and scope

Package a Python engineering application cleanly so it runs from a fresh
checkout and as an installed package, execute its automated test suite
reliably on developer workstations and headless continuous-integration runners,
and enforce strict release gates covering licensing, third-party rights and
verification status.

The skill covers `pyproject.toml`, `src/` layout, `conftest.py`, local and CI
`pytest` execution, headless skipping of GUI smoke tests, dependency and rights
hygiene, and the release readiness checklist. Detailed numerical boundary
design, benchmark curation and engineering verification sign-off belong to the
Verification Skills.

## 2. When to use and when not to use

Use when:

- setting up `pyproject.toml`, `conftest.py`, `tests/` and CI workflows for a
  new engineering package;
- preparing a commit, branch merge or public release of an engineering package
  or skill set;
- diagnosing import-path failures, headless GUI test crashes or platform
  encoding differences between Windows and Linux CI.

Do not use:

- to declare an engineering calculation "Verified" or "Approved" because pytest
  and CI succeeded;
- to build heavy container registries, complex build matrices or automated
  publishing pipelines that a small standard-library package does not need.

## 3. Required inputs

- Package directory following the `src/<package>/` layout, with `tests/`,
  `docs/`, `examples/` (if applicable) and `verification/`.
- Runtime and test dependency requirements from the Design Specification
  (normally zero runtime dependencies and `pytest` for tests).
- Licence model and third-party source/rights audit for every external source,
  dataset or dependency touched by the package.
- Current verification record (`verification/metadata.json` and
  `verification/verification_report.md`).

## 4. Applicable standards and sources

- Python packaging specifications (`pyproject.toml`, PEP 621 project metadata,
  PEP 517 build backend such as `setuptools.build_meta`).
- Project governance and licensing rules (`architecture/ENGINEERING_GOVERNANCE.md`,
  `architecture/LIBRARY_INTEGRATION.md`, `LICENSING_AND_DATA_POLICY.md`).

## 5. Workflow

1. **Write minimal, exact `pyproject.toml`.** Declare:
   - `[project]`: `name`, `version`, `description`, `requires-python = ">=3.10"`,
     `dependencies = []` (or only approved, version-constrained dependencies);
   - `[project.optional-dependencies]`: `test = ["pytest>=8"]`;
   - `[project.scripts]`: CLI entry point (`<command> = "<package>.cli:main"`);
   - `[build-system]` and `[tool.setuptools.packages.find]` pointing `where = ["src"]`.
2. **Support zero-install test runs cleanly.** Add a short `conftest.py` at the
   package root that inserts `src/` and `verification/` onto `sys.path`. This
   lets `python -m pytest -q <package_dir>` work straight from a repository
   checkout while editable installs (`pip install -e .[test]`) also work.
3. **Organise tests by responsibility.** Mirror the architecture:
   - unit tests per core module (`test_section.py`, `test_classification.py`,
     `test_resistance.py`);
   - scope rejection, CLI exit codes, JSON output and report tests
     (`test_check.py`);
   - reference data / independent benchmark comparison tests;
   - presenter tests (`test_ui_presenter.py`, pure Python, never skipped) and
     view smoke tests (`test_ui_tk.py`, guarded with `pytest.importorskip("tkinter")`
     and a clean `pytest.skip(...)` if `Tk()` cannot open a display on a
     headless Linux runner).
4. **Keep test execution deterministic and self-contained.**
   - use `tmp_path` for temporary inputs, exported reports and CLI file checks;
   - never access the network or external absolute paths outside the project;
   - ensure every example file in `examples/` is exercised by automated tests
     through both the CLI and the presenter (if present);
   - suspend output capture around `tk.Tk()` creation if Tcl library startup
     clashes with captured streams on Windows.
5. **Configure continuous integration.** Run an automated workflow on pushes to
   active branches (such as `main` and `WIP`) on a clean Linux runner:
   - pin or record the Python version (for example Python 3.12) and `pytest`
     version;
   - install no rejected or unapproved engineering packages in the default CI
     workflow; keep any historical third-party comparison workflows on
     `workflow_dispatch` only;
   - run each independent benchmark suite and the application test suite,
     failing the build on any test error or failure.
6. **Verify clean artifact boundaries.** Confirm `.gitignore` excludes
   `__pycache__/`, `.pytest_cache/`, `*.pyc`, `build/`, `dist/`, `*.egg-info/`
   and virtual environments. Confirm no reference PDFs, scraped pages or
   restricted datasets sit inside the tracked tree.
7. **Apply the pre-release gate before tagging or merging to `main`.** Check
   every item below; if any item is open, keep the work on a development branch
   or mark the package clearly as Draft:
   - Design Specification matches the implemented version and scope;
   - all tests pass locally and in CI, and the exact run is recorded in
     `verification/verification_report.md` separately from engineering status;
   - verification status in `verification/metadata.json`,
     `verification/verification_report.md`, `report.py`, `ui_presenter.py` and
     `README.md` is identical;
   - every third-party source or dependency has a recorded rights/licence status
     and no protected text, table or figure is reproduced;
   - for a public release: root `LICENSE`, `NOTICE` (with engineering
     disclaimer) and `THIRD_PARTY_NOTICES.md` are present and reviewed.

## 6. Expected output structure

```text
<project>/
  pyproject.toml
  conftest.py
  README.md
  examples/
    <case-1>.json
  src/<package>/
    ...
  tests/
    test_*.py
  verification/
    metadata.json
    methodology.md
    reference_*.py
    verification_report.md
```

Repository-level CI workflow:

```text
.github/workflows/
  independent-reference-tests.yml
```

## 7. Failure modes and unsupported conditions

- Tests pass only when `PYTHONPATH` is set manually or only from one working
  directory, failing when pytest is invoked from the repository root or in CI.
- Headless Linux CI crashes instead of skipping the Tkinter view smoke test, or
  conversely skips the presenter tests too so UI logic goes untested in CI.
- A green CI badge or `200 passed` test summary is described in `README.md` or
  release notes as "verified for structural design".
- `verification/metadata.json` says `draft_engineering_verification_pending`
  while `README.md` or `report.py` omits the warning or claims a higher status.
- Cache files (`__pycache__`, `.pyc`), local workstation paths or copyrighted
  reference PDFs are committed to Git.
- A third-party dependency is added to `dependencies = [...]` without a
  licence, version and suitability check.

## 8. Tests, benchmarks and acceptance criteria

Testing, packaging and release setup is accepted when:

- `python -m pytest -q <project_dir>` passes from the repository root in a
  clean Python environment with only `pytest` installed;
- headless execution (no display) runs 100 % of core, CLI, report, reference
  and presenter tests and cleanly skips only the toolkit window smoke test;
- `pyproject.toml` parses cleanly, declares `dependencies = []` (unless an
  approved dependency is documented in the specification), and exposes a
  working CLI entry point;
- `git status` shows no tracked cache files, build artefacts, workstation paths
  or restricted reference documents;
- verification status strings across metadata, verification report, calculation
  report, UI banner and README are consistent, and CI test execution is
  recorded distinctly from engineering verification.

## 9. References and versioning

- SESK decisions D-006 (evidence-based release control), D-009 (objective
  status terminology), D-012 (scope and dependency rules), D-013 (licence
  model) and D-016 (verification over the life cycle).
- Policy documents: `LICENSING_AND_DATA_POLICY.md`,
  `architecture/ENGINEERING_GOVERNANCE.md`, `architecture/LIBRARY_INTEGRATION.md`.
- Skill version: 1.0.0, 2026-12-27. Change the version when packaging layout,
  CI rules or release gates change, and record the change in the project work
  log.
