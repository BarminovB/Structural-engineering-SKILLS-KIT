---
name: benchmark-design-and-management
description: Use when creating, structuring or maintaining engineering benchmark cases and reference data sets. Produces self-contained benchmark packages with sourced expected values, justified numerical tolerances, rights-checked provenance and isolated pytest execution.
---

# Benchmark Design and Management

## 1. Purpose and scope

Design, curate and maintain benchmark cases that test engineering calculation
methods against independent, traceable ground truth — without relying on
AI-generated numbers, circular self-comparisons or unverified third-party
software outputs, and without copying copyrighted publications into the
repository.

This skill covers how individual benchmark cases and multi-case reference data
sets are selected, structured (`metadata.json`, `input.json`, `methodology.md`,
`reference_calculation.py`, separated test files), assigned justified
tolerances, rights-checked and run in isolation. For the end-to-end
discrepancy and lifecycle workflow of an application's verification package,
use `independent-calculation-and-benchmark`; for writing the verification
report and assigning status labels, use
`engineering-verification-and-evidence-reporting`.

## 2. When to use and when not to use

Use when:

- adding a new benchmark package under a benchmark library (for example
  `engineering-library/benchmarks/<standard>/<case>/`) or inside a project's
  `verification/` directory;
- building or extending generated reference data (`references/*.json`) for an
  engineering skill;
- evaluating a candidate supporting solver or package against independent
  target cases;
- auditing existing benchmarks for missing source provenance, unjustified
  tolerances or rights risks.

Do not use:

- to record numbers produced by the implementation under test (or by an LLM
  without an independent derivation or published source) as "benchmark ground
  truth";
- to bulk-copy tables, text or figures from standards, textbooks or commercial
  manuals into JSON or Markdown files.

## 3. Required inputs

- The specific engineering scope and claim to benchmark: standard and exact
  edition, National Annex or CEN recommended basis, clauses, physical regime
  and units.
- At least one independent source of target values:
  - a published worked example or verification manual entry;
  - an analytical closed-form derivation or independent numerical method (such
    as fibre/strip numerical integration against closed-form section formulas);
  - a published engineering table (for factual spot comparisons).
- Source provenance and rights information for every external document used.

## 4. Applicable standards and sources

Every source in a benchmark's `metadata.json` carries:

- `id`, `type`, `title`, `authors` (if stated), `publisher`, `date`, `url`,
  `access_date`;
- `use` — the exact numbers or equations checked against it;
- `rights_status` — one of `link_and_cite`, `unresolved_link_and_cite`,
  `permission_required_for_reproduction`, `licensed_standard_not_accessed`, or
  an explicit verified open licence;
- `rights_note` — how the source is handled so no protected expression, layout
  or figure is reproduced.

Local PDFs or downloaded pages consulted during benchmark authoring stay
outside the repository (recorded only as external workstation notes, never
committed).

## 5. Workflow

1. **Select representative and diagnostic cases.** Cover the distinct physical
   regimes of the scope with a small, purposeful set of cases rather than
   redundant permutations:
   - *Baseline case* — single action or elementary geometry with an exact
     closed-form or published result.
   - *Interaction / combined case* — coupled actions (for example bending +
     high shear + axial compression) that exercise reduction thresholds and
     route decisions simultaneously.
   - *Regime-shift case* — a case that lands in a different class or branch
     (such as Class 3 elastic stress vs Class 1 plastic resistance).
   - *Diagnostic / boundary case* — inputs chosen specifically to expose known
     misinterpretations (for example pure compression web slenderness vs
     bending slenderness).
2. **Assign a stable identity and metadata schema.** Give each benchmark a
   unique `benchmark_id` (for example `SESK-EC3-CLS-001`) and record in
   `metadata.json`:
   - `benchmark_id`, `title`, `status`, `status_date`;
   - `scope`, `standard`, `standard_generation`, `national_annex_basis`,
     `partial_factors`, `units`;
   - `files` mapping (`input`, `methodology`, `independent_reference`,
     `tests`, `verification_report`);
   - `expected_results` with explicit tolerances;
   - `sources` and `limitations`.
3. **Justify every numerical tolerance.** Never pick an arbitrary tolerance or
   widen one to make a failing comparison pass. Choose the tolerance from the
   precision of the independent basis:
   - *Analytical / numerical integration vs exact formula* — tight relative
     tolerance (`1e-5` to `1e-4`), governed by mesh refinement.
   - *Published tables rounded to 3–4 significant digits* — relative tolerance
     matching half a unit in the last published digit (typically `1e-3`, or an
     explicit rounding-interval check `[value - 0.5 * ulp, value + 0.5 * ulp]`).
   - *Published worked examples with intermediate rounding* — typically
     `2e-3` (0.2 %); if intermediate rounding in the source causes a larger
     gap, verify with the source's own rounded intermediates and document the
     difference as an observation rather than silently loosening the global
     tolerance.
4. **Write `methodology.md` and `reference_calculation.py`.**
   - `methodology.md` states the equations, variable symbols, units,
     assumptions, route decisions and step-by-step calculation sequence.
   - `reference_calculation.py` (or `reference_<topic>.py`) computes the
     independent reference values using the standard library only. It **never**
     imports the application package under test or any candidate third-party
     engineering package.
5. **Separate reference tests from candidate-package comparisons.**
   - `test_reference.py` checks `reference_calculation.py` against the sourced
     expected values in `metadata.json`. It requires only `pytest` and runs on
     every push in CI.
   - `test_benchmark.py` (only when evaluating an external package) compares
     the pinned package version against the benchmark and uses
     `pytest.importorskip(...)` so default runs never require the external
     package.
6. **Generate skill reference data by script, never by hand.** When an
   engineering skill ships `references/*.json` (such as section properties from
   nominal dimensions, standard limit expressions as data, or curated worked
   example targets):
   - generate the JSON files deterministically from a checked script (such as
     `verification/build_references.py`);
   - include a `README.md` in `references/` stating what each file contains,
     its generation script and its verification status;
   - add a test that re-runs the generator in memory and fails if any committed
     JSON file differs from the generator output.
7. **Isolate pytest collection across standalone benchmark folders.** Because
   standalone benchmark folders share module names (`reference_calculation.py`,
   `test_reference.py`), invoke `pytest` in a separate process per benchmark
   folder in CI and local scripts.
8. **Freeze inputs and version changes.** Once a benchmark is published, do not
   silently alter `input.json` or `expected_results`. If an error is found in a
   benchmark transcription, record the correction with date and reason, reset
   status to pending until re-checked, and keep full traceability.

## 6. Expected output structure

Standalone benchmark package:

```text
<benchmark-folder>/
  metadata.json              identity, basis, expected_results, tolerances, sources, status
  input.json                 exact benchmark inputs with units
  methodology.md             equations, units, assumptions, route decisions
  reference_calculation.py   independent Python calculation; zero package imports
  test_reference.py          runs anywhere with pytest alone
  test_benchmark.py          optional external-package comparison; skipped when absent
  verification_report.md     test evidence, deviations, observations, status decision
```

Generated skill reference data (when applicable):

```text
skills/engineering/<skill-name>/references/
  README.md
  <topic>.json               generated by script, verified against regeneration in tests
```

## 7. Failure modes and unsupported conditions

- "Golden master" snapshots captured from the code under test are labelled as
  independent benchmarks.
- Expected numbers lack a specific source ID, page/example reference or
  derivation.
- Tolerances are set to `5 %` or `10 %`, hiding missing reduction factors,
  wrong shear areas or wrong section classes.
- Two standalone benchmark directories with `test_reference.py` are collected
  in a single `pytest` invocation, causing Python module-name collisions.
- `references/*.json` is edited manually, drifting away from the generator and
  the methodology.
- Full standard tables or commercial catalogue data are copied verbatim without
  established redistribution rights.

## 8. Tests, benchmarks and acceptance criteria

A benchmark package or reference data set is accepted when:

- `metadata.json` parses as valid JSON and lists standard edition, National
  Annex basis, units, expected values, justified tolerances, sources (with
  `rights_status`) and limitations;
- `reference_calculation.py` imports neither the package under test nor any
  third-party engineering library;
- `python -m pytest -q <benchmark-folder>/test_reference.py` passes in a clean
  environment with only `pytest` installed;
- every expected value is traced to a named source in `sources` or an
  independent derivation in `methodology.md`;
- any generated `references/*.json` files match fresh generator output byte-for-byte
  (or structure-for-structure) in an automated test;
- no tracked file contains local workstation absolute paths or reproduced
  copyrighted text/tables/figures.

## 9. References and versioning

- SESK decisions D-004 (independent verification), D-009 (objective status
  terminology), D-011 (source and content rights), D-014 (pilot comparison
  sources) and D-016 (verification over the life cycle).
- Existing examples: `benchmarks/README.md`,
  `engineering-library/benchmarks/`, `pilot/ec3-cross-section/verification/`.
- Skill version: 1.0.0, 2026-12-27. Change the version when metadata fields,
  tolerance rules or isolation rules change, and record the change in the
  project work log.
