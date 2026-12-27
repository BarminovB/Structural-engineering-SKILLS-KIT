---
name: independent-calculation-and-benchmark
description: Use when an engineering calculation needs independent evidence, and again whenever it changes or a discrepancy appears. Builds and maintains the verification package, assigns the verification status and handles discrepancies during the whole life of the project.
---

# Independent Calculation and Benchmark

## 1. Purpose and scope

Give an engineering calculation independent evidence, keep that evidence valid
for as long as the calculation exists, and handle every discrepancy that
appears. Verification is a permanent part of the project, not a final stage:
it is repeated after every change and whenever a new case, source or benchmark
comparison exposes a question.

The skill covers the verification package, the status of the calculation, and
the discrepancy procedure. It does not define the calculation itself.

## 2. When to use and when not to use

Use when:

- a new calculation or a changed calculation is to be given a status;
- a result disagrees with a published example, another implementation or a
  hand calculation;
- an independent analytical, numerical or FEM check questions a value, a
  formula or a route decision;
- a new standard edition, source or scope is added;
- a release is prepared and the evidence must be complete.

Do not use to confirm a result that has no independent basis, and do not use
it to widen a tolerance until a test passes.

## 3. Required inputs

- The claim to verify: scope, inputs, units, expected results, tolerance.
- The code under test and its specification.
- At least one independent basis: a published worked example with its
  results, a published table, an analytical or numerical method that does not
  reuse the code under test, or a hand calculation.

## 4. Applicable standards and sources

- Every source is recorded with title, owner, publisher, URL, date, access
  date, what is used from it, and its rights status.
- Rights status is one of: `link_and_cite`, `unresolved_link_and_cite`,
  `permission_required_for_reproduction`, `licensed_standard_not_accessed`,
  or a specific verified licence.
- The default is to link and cite. Protected text, tables, figures and code
  are not reproduced. Factual values used for comparison are kept to the
  minimum, with attribution.
- Reference files consulted are stored outside the repository and are not
  committed.

## 5. Workflow

1. **State the claim.** Scope, inputs, units, expected results and tolerance,
   each with its source. An expected value without a source is not evidence.
2. **Build an independent reference.** It must not import the code under
   test. Where practicable, use a different method: numerical integration or
   FEM analysis against closed-form expressions, a hand calculation against a
   library.
3. **Compare with published evidence.** Use published section tables,
   published classes and published worked examples. Record the published
   value, the computed value and the deviation.
4. **Test the boundaries.** At, immediately below and immediately above each
   limit; for the smallest and largest supported input; for every rejected
   case.
5. **Separate the tests.** Tests of the independent reference must run
   without any candidate package; tests that compare with a package are
   skipped when it is absent. Where the code under test has no candidate
   package, all tests are reference tests and are named by topic.
6. **Run and record.** Record the command, the environment and the result.
   Keep continuous integration results separate from engineering
   verification: a passing test run is not verification.
7. **Assign the status.**
   Draft → Evidence Checked → CI Passed - Engineering Verification Pending →
   Verified for Specific Scope → Approved for Specific Scope.
   The status names the scope; it never covers a version or a case that was
   not checked.
8. **Handle discrepancies.** For each one:
   - record it with the expected value, the observed value and the source;
   - add a test that states the expected value and fails while the
     discrepancy exists;
   - return the status to pending;
   - find the cause: code under test, reference, transcription, source, or
     an unstated route decision;
   - correct the cause, never the tolerance, unless the tolerance itself is
     shown to be wrong and that is recorded;
   - re-run everything and update the report.
9. **Control change.** Any change to the method, the inputs, the basis or a
   route decision resets the status to pending and requires the affected
   evidence to be rebuilt. Keep the regression tests so that an old result
   cannot return unnoticed.
10. **Re-verify on a schedule.** At every release, after every change to a
    source, and whenever the verification scope or benchmark suite expands.
    Record the date and the outcome each time.

## 6. Expected output structure

```text
verification/
  metadata.json            scope, basis, expected results, tolerances, sources, limitations, status
  methodology.md           formulas, assumptions, units, route decisions
  reference_<topic>.py     independent reference; no import of the code under test
  verification_report.md   what was verified, evidence, discrepancies, status, decision
tests/
  test_reference.py        tests of the independent reference
  test_benchmark.py        comparison with a candidate package; skipped when absent
```

The verification report contains: what was verified; test execution with
environment; the comparison table with deviations; discrepancies and
observations; the engineering decision; limitations; where reference files
are stored.

## 7. Failure modes and unsupported conditions

- The expected values come from the code under test, or from an AI model
  without a source.
- Agreement between two models is presented as verification.
- The reference imports the code under test.
- A tolerance is widened, or a test is marked as an expected failure, to
  make a run pass without a recorded cause.
- A passing test run is recorded as Verified or Approved.
- A status is carried over to a new version, a new standard edition or a
  wider scope.
- A discrepancy is closed because the published source looks wrong, without
  independent confirmation.
- Protected material is copied into the package or the repository.

## 8. Tests, benchmarks and acceptance criteria

The verification package is accepted when:

- every expected value has a recorded source and tolerance;
- the independent reference runs without the code under test;
- at least one published benchmark is reproduced, and every deviation
  outside tolerance is recorded as a discrepancy;
- every boundary and every rejected case has a test;
- the report separates test execution from engineering verification;
- the status names its scope and date;
- all defined verification criteria (confirmation against the licensed standard
  and independent analytical, numerical or FEM benchmark evidence) are recorded
  for any status above pending.

The skill itself is validated by whether a discrepancy found late in a
project can be reproduced, diagnosed and closed with the package alone.

## 9. References and versioning

- SESK decisions register: traceability, independent verification, status
  terminology, source rights (kept with the project documents).
- Worked examples: the benchmark packages under `engineering-library` and
  the pilot package under `pilot/ec3-cross-section`.
- Skill version: 1.0.0, 2026-12-27.
