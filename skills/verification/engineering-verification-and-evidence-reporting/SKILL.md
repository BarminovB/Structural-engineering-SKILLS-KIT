---
name: engineering-verification-and-evidence-reporting
description: Use when compiling verification evidence, auditing verification readiness, recording discrepancies or assigning an objective verification status to an engineering calculation. Produces a complete verification_report.md that separates software test execution from engineering verification and prevents self-approval.
---

# Engineering Verification and Evidence Reporting

## 1. Purpose and scope

Assemble a clear, honest record of what has and has not been verified for an
engineering calculation, assign the objective status that the evidence actually
supports, and state the explicit engineering decision and open items required
before any design reliance.

An AI coding agent, a green `pytest` run, a passing GitHub Actions workflow or
agreement between two language models **cannot** grant engineering verification
or approval. This skill governs how evidence, deviations, discrepancies, route
decisions, unconfirmed secondary transcriptions and independent analytical or
FEM verification benchmarks are documented in
`verification/verification_report.md` and synchronised with
`verification/metadata.json`, `report.py`, the UI banner and `README.md`.

## 2. When to use and when not to use

Use when:

- writing `verification/verification_report.md` for a newly implemented
  engineering package or benchmark;
- updating the evidence record after adding features (such as a user interface
  or generated reference data), running CI, discovering a discrepancy or
  changing a calculation module;
- compiling comparison tables against analytical derivations, numerical
  integration, FEM analysis benchmarks or published worked examples together
  with all route choices and open verification risks;
- recording completed verification against the licensed normative standard and
  defined acceptance criteria.

Do not use:

- to promote a calculation to `Verified` or `Approved` without documented
  clause-by-clause confirmation against the licensed standard and independent
  analytical, numerical or FEM benchmark evidence;
- to summarise marketing highlights while omitting discrepancies, secondary-source
  caveats or unverified branches.

## 3. Required inputs

- `docs/design_specification.md` (exact version, scope, route decisions and
  acceptance criteria `AC-1 ... AC-n`).
- `verification/metadata.json` and `verification/methodology.md`.
- Exact local and CI test execution records (command, Python and pytest
  versions, commit hash, CI workflow run ID and timestamp, pass/skip counts).
- Numerical comparison results against independent calculations and published
  sources, plus all observed discrepancies or rounding differences.
- Normative clause confirmation and independent analytical, numerical or FEM
  benchmark records, if and only if those criteria have actually been completed
  and documented.

## 4. Applicable standards and sources

Follows the status lifecycle and governance rules of
`architecture/ENGINEERING_GOVERNANCE.md` and project decisions D-006, D-009,
D-011, D-014 and D-016:

| Status label | When it may be assigned |
|---|---|
| `Draft - <Scope> Verification Pending` (or `Draft - Engineering Verification Pending`) | Calculation, tests and benchmarks exist, or standard values were transcribed from secondary sources / route choices await confirmation against the licensed standard or independent analytical / FEM benchmarks. Default state for all AI-authored work. |
| `Evidence Checked - <Scope> Verification Pending` | Sources, rights statuses, independent reference scripts and internal consistency have been audited; licensed-standard confirmation or independent analytical / FEM verification is still open. |
| `CI Passed - <Scope> Verification Pending` | Automated reference and package suites pass in CI on the recorded commit; scope-specific verification (for example `Wind Pressure Verification Pending`, `Cross-Section Classification Verification Pending`, `FEM Analysis Verification Pending`) is still pending. |
| `Verified for Specific Scope` | Every transcribed standard value, formula, route decision and independent analytical, numerical or FEM benchmark comparison has been confirmed against the licensed standard and acceptance criteria for the stated version and scope, with dated evidence recorded. |
| `Approved for Specific Scope` | Explicitly authorised for a stated design use, exact version, standard edition, National Annex basis and documented scope exclusions. |

An AI agent **never** assigns `Verified for Specific Scope` or
`Approved for Specific Scope` on its own initiative.

## 5. Workflow

1. **Header and scope identity.** Open `verification_report.md` with:
   - benchmark / package ID matching `metadata.json`;
   - exact current **Status** and **Status date**;
   - the Design Specification version and package commit / version covered.
2. **Summarise what was verified (Section 1).** Provide a concise table mapping
   each claim (geometry, classification, individual resistances, combined
   interaction benchmark, scope rejection, UI equivalence, reference data) to
   the independent evidence used and the maximum observed deviation.
3. **Record software test execution separately (Section 2).**
   - State the local command, Python version, pytest version, total passed /
     skipped counts, breakdown between display-free tests and GUI smoke tests,
     and confirmation that no third-party engineering package was used.
   - State the CI workflow name, run ID, commit SHA, UTC date/time and outcome
     (noting explicitly if a newer local commit has not yet run in CI).
   - Follow immediately with the mandatory statement: *A passing test run is
     evidence that the software tests pass; it is not engineering verification.*
4. **Present quantitative benchmark comparison tables (Section 3).** For every
   primary benchmark, tabulate:
   - quantity and unit;
   - published / independent reference value;
   - package computed value;
   - signed relative (or absolute) deviation.
   Note any differences in how external software or FEM benchmarks define
   combined utilisation ratios so comparisons remain unambiguous.
5. **List every discrepancy and technical observation candidly (Section 4).**
   Do not hide small anomalies. Document:
   - differences between nominal-dimension properties and rounded catalogue
     numbers used in published examples;
   - ambiguities, discontinuities or unstated branches in the standard (for
     example `alpha = 0.5` jump in Table 5.2, fully compressed web cut-off, or
     shear-reduced axial resistance under combined `N + M + V`);
   - conservative simplifications adopted (such as applying `(1 - rho)` to the
     full Class 3 stress check).
6. **State the explicit Engineering Decision (Section 5).**
   - State clearly whether approval is granted (`No approval is granted.` while
     pending).
   - Bullet every open prerequisite before the status can advance (for example
     clause confirmation of secondary-source transcriptions against the licensed
     standard, validation of documented route choices, or independent nonlinear
     fibre / FEM analysis benchmarks).
   - Map each acceptance criterion (`AC-1 ... AC-n`) of the Design
     Specification to `met` or `open`.
7. **Record limitations, external reference files and non-calculation extensions
   (Sections 6–9).**
   - Point to the scope limitations in `metadata.json` and confirm they appear
     in every calculation report.
   - Note that consulted PDFs reside outside the repository (no local
     workstation user paths in tracked files).
   - When non-calculation layers (desktop UI, reference generators) are added,
     record the evidence that they introduce no new calculation and match the
     CLI/core, while noting that the underlying engineering status is unchanged.
8. **Synchronise status everywhere and enforce reset on change.**
   - Check that `verification/metadata.json`, `verification_report.md`,
     `report.py`, `ui_presenter.py` and `README.md` carry matching status text.
   - Whenever any calculation formula, limit, input interpretation or route
     decision changes, reset a previously higher status back to pending and
     rebuild the affected sections of the report.

## 6. Expected output structure

`verification/verification_report.md`:

```markdown
# Verification report: <package or benchmark title>

**Benchmark:** <ID>
**Status:** Draft - Engineering Verification Pending
**Status date:** YYYY-MM-DD

## 1. What was verified
## 2. Test execution
## 3. Published benchmark comparisons
## 4. Discrepancies and observations
## 5. Engineering decision
## 6. Limitations
## 7. Reference files
## 8. Additional layers / extensions (optional: UI, reference data)
```

Synchronised files:

- `verification/metadata.json` (`"status": "draft_engineering_verification_pending"`)
- `src/<package>/report.py` (`VERIFICATION_STATUS`)
- `README.md` (status line)

## 7. Failure modes and unsupported conditions

- **Self-approval by an AI agent:** marking a package `Verified` or `Approved`
  because all unit tests and published comparisons passed.
- **Conflating CI with verification:** reporting "Verified by GitHub Actions
  run ..." without separating software regression execution from engineering
  review.
- **Silent discrepancies:** omitting a `0.8 %` property difference or a branch
  ambiguity in a worked example instead of explaining its physical/rounding
  origin.
- **Stale CI or test counts:** editing code or adding tests while leaving an
  older commit's test count in `verification_report.md` without noting which
  commit CI actually ran.
- **Leaked local paths:** committing `C:\Users\<name>\...` paths to external
  reference PDFs inside `metadata.json` or `verification_report.md`.
- **Status drift:** `README.md` or `report.py` shows a different status from
  `verification/metadata.json`.

## 8. Tests, benchmarks and acceptance criteria

The verification evidence report is accepted when:

- `verification_report.md` contains all required sections (what was verified,
  test execution, quantitative benchmark table, discrepancies/observations,
  explicit engineering decision, limitations and external reference note);
- Section 2 states exact test counts and environment and explicitly distinguishes
  passing tests/CI from engineering verification;
- Section 5 explicitly states whether approval is granted and lists every open
  item blocking promotion from `Draft` / `Pending`;
- every discrepancy or standard ambiguity encountered during development is
  documented with numbers and explanation;
- an automated test confirms that `VERIFICATION_STATUS` in code matches
  `status` in `verification/metadata.json`, and no tracked file contains local
  workstation paths;
- status is `Draft` or `... - <Scope> Verification Pending` unless dated
  confirmation against the licensed standard and the defined independent
  analytical, numerical or FEM verification benchmarks is recorded.

## 9. References and versioning

- SESK decisions D-004 (independent verification), D-006 (evidence-based
  release control), D-009 (objective status terminology), D-014 (secondary
  source confirmation requirement) and D-016 (lifecycle reset rules).
- Governance reference: `architecture/ENGINEERING_GOVERNANCE.md`.
- Companion skills: `independent-calculation-and-benchmark`,
  `benchmark-design-and-management`, `unit-regression-and-boundary-testing`,
  `calculation-reporting-and-documentation`.
- Skill version: 1.0.1, 2026-12-27. Change the version when status definitions,
  report sections or verification criteria change, and record the change in the
  project work log.
