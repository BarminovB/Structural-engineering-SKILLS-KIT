---
name: unit-regression-and-boundary-testing
description: Use when writing or auditing automated pytest suites for engineering calculations, interfaces and bug fixes. Produces targeted unit tests per clause, three-point boundary tests at every limit and threshold, out-of-scope rejection tests, physical invariant checks and permanent discrepancy regressions.
---

# Unit, Regression and Boundary Testing

## 1. Purpose and scope

Build an automated test suite that catches formula errors, off-by-one or
strict-vs-non-strict inequality bugs at normative thresholds, unit conversion
slips, silent acceptance of out-of-scope inputs and regressions in fixed
defects.

Engineering standards contain sharp discontinuities and piece-wise branches:
cross-section class limits (`c/t <= 33 * epsilon`), shear reduction thresholds
(`V_Ed > 0.5 * V_pl,Rd`), axial interaction thresholds (`N_Ed > 0.25 * N_pl,Rd`
or `0.5 * h_w * t_w * f_y / gamma_M0`), regime switches (`alpha = 0.5`) and
scope cut-offs (`h_w / t_w > 72 * epsilon / eta`). Testing one comfortable
interior point per function leaves boundary defects invisible.

The skill covers unit tests, three-point boundary tests, physical monotonicity
and invariant checks, scope and invalid-input rejection tests, cross-channel
equivalence tests (library vs CLI vs UI presenter) and permanent regression
tests. It does not replace independent published benchmarks or engineering
review.

## 2. When to use and when not to use

Use when:

- implementing tests for a new engineering module, check orchestrator, CLI or
  UI presenter;
- auditing an existing test suite to see whether class limits, reduction
  triggers and scope cut-offs are genuinely pinned;
- fixing a bug or resolving a calculation discrepancy so it can never recur.

Do not use:

- to chase line-coverage percentages with tautological tests that copy-paste
  the production formula into the test assertion;
- to claim that a large number of passing unit tests constitutes engineering
  verification.

## 3. Required inputs

- The Design Specification: functional requirements, input/output contracts,
  supported scope, out-of-scope list and acceptance criteria.
- The engineering methodology / skill: every formula, branch condition,
  inequality sign (`<` vs `<=`), clamping cap and route switch.
- Independent target values (hand calculations, numerical integration,
  published worked examples) for numerical assertions.

## 4. Applicable standards and sources

Tests verify adherence to the exact clauses and route decisions named in the
Design Specification and engineering skill. Where a standard boundary has an
explicit inequality (for example `c / t <= 9 * epsilon` for a Class 1
outstand flange in compression to `EN 1993-1-1:2005, Table 5.2`), the test
states the clause and checks the exact inequality direction.

## 5. Workflow

1. **Test one module and one clause at a time (unit tests).**
   - For geometry modules: test each property (`A`, `Iy`, `Iz`, `Wel`, `Wpl`,
     `Av`, `Aw`) against independent numerical integration and published tables,
     plus geometric validation failures (`tw <= 0`, `r < 0`, overlapping
     flanges/fillets, `NaN`, `inf`, `bool`).
   - For classification / regime modules: test pure regimes (`pure_bending`,
     `pure_compression`) and combined regimes across every steel/material grade
     (`epsilon` scaling).
   - For resistance modules: test each capacity formula independently, including
     clamping caps (such as `a <= 0.5` or `M_N,y,Rd <= M_c,y,Rd`).
2. **Apply three-point boundary testing to every threshold.** For every limit
   `L` in the calculation (class limits 1/2/3, `V_Ed / V_pl,Rd = 0.5`, axial
   neglect thresholds, `alpha = 0.5`, `psi = -1`, fully compressed web
   cut-off, shear buckling slenderness limit):
   - test **at** `L` (or within machine precision `L * (1 - 1e-12)` where exact
     binary float representation requires care) to pin `<` vs `<=`;
   - test **just below** `L * (1 - delta)` (for example `delta = 1e-4`);
   - test **just above** `L * (1 + delta)`.
   Assert both the resulting discrete class / boolean flag (`rho == 0.0` vs
   `rho > 0.0`, `axial_reduction_applied`) and continuity or expected jump of
   the numerical resistance.
3. **Check physical invariants and monotonicity.** Add property-style checks
   over representative inputs:
   - plastic section modulus exceeds elastic modulus (`Wpl > Wel > 0`);
   - increasing compressive axial force `N_Ed` or shear `V_Ed` never increases
     the reduced moment resistance `M_N,y,Rd`;
   - zero design actions (`N = 0, M = 0, V = 0`) give zero utilisations and
     `PASS`;
   - utilisation at an action equal to the governing resistance equals `1.0`
     (`PASS`), and at `1.0 + 1e-4` times the resistance gives `FAIL`.
4. **Test every out-of-scope and invalid input explicitly.** Parametrise
   `pytest.mark.parametrize` over every item in the Design Specification's
   out-of-scope list:
   - unsupported material grades (for example `fy = 240`, `fy = 460`);
   - excluded load signs (tension / negative actions where compression-only);
   - excluded slenderness regimes (Class 4 cross-sections, shear-buckling webs);
   - malformed inputs (negative dimensions, missing JSON keys, non-numeric text,
     thousands separators `"1,234"` in UI strings).
   Assert `pytest.raises(ValueError)` in the core, exit code `2` with no
   traceback in the CLI, and `InputError` / `UnsupportedError` with cleared
   results in the UI presenter.
5. **Verify cross-channel equivalence and status consistency.**
   - Run every file in `examples/` through `check_section`, `cli.main(["--json"])`
     and `ui_presenter.calculate`, asserting identical numerical results and
     byte-identical exported Markdown reports.
   - Assert that `VERIFICATION_STATUS` in `report.py` / `ui_presenter.py`
     matches `status` in `verification/metadata.json`.
   - Assert AST import boundaries between core, CLI, report, presenter, view
     and `verification/`.
6. **Turn every bug or discrepancy into a permanent regression test.**
   - Before fixing a defect, write a named test reproducing the exact failing
     input and citing the issue or discrepancy number.
   - Never delete or weaken existing regression tests when refactoring; never
     use `@pytest.mark.xfail` to hide an unresolved calculation error on a
     supported scope.

## 6. Expected output structure

```text
tests/
  test_<geometry>.py         invariants, numerical integration, invalid dimensions
  test_<classification>.py   three-point class boundaries, grade scaling, regime branches
  test_<resistance>.py       clause formulas, threshold triggers (0.5 Vpl, axial caps), monotonicity
  test_check.py              end-to-end cases, scope rejections, CLI exit codes, report status, AST boundaries
  test_references.py         optional: skill reference data regeneration & worked examples
  test_ui_presenter.py       optional: number parsing rules, error clearing, CLI equivalence, drawing bounds
  test_ui_tk.py              optional: headless-skippable window smoke test
```

## 7. Failure modes and unsupported conditions

- **Tautological assertions:** a test computes `expected = A * fy / 1000.0` by
  copying the implementation line instead of checking an independent value or
  hand-calculated constant, so a wrong formula passes both places.
- **Interior-only testing:** testing `c/t = 20` and `c/t = 50` while missing
  that `<` was written instead of `<=` at `c/t = 33 * epsilon` or that
  `alpha = 0.5` uses the wrong branch.
- **Loose `pytest.approx` defaults:** using `rel=1e-2` everywhere, masking a
  missing fillet area or wrong `eta` factor. State `rel=` (or `abs=`)
  explicitly on every floating-point assertion.
- **Unchecked error message context:** `with pytest.raises(ValueError):` passes
  for the wrong reason (for example invalid test setup dimensions rather than
  the intended Class 4 or shear-buckling guard). Match the message (`match=...`)
  where multiple `ValueError` guards exist.
- **Order-dependent or stateful tests:** tests sharing mutable dicts or working
  directories instead of frozen objects and `tmp_path`.

## 8. Tests, benchmarks and acceptance criteria

A test suite built with this skill is accepted when:

- every normative threshold and class limit in the specification has a
  three-point boundary test (below, at, above);
- every out-of-scope condition listed in the Design Specification and README
  has an automated rejection test matching the expected error reason;
- floating-point assertions use explicit tolerances (`math.isclose` or
  `pytest.approx(..., rel=...)`) justified by the comparison source;
- no test re-implements the code under test by copy-paste;
- all tests run deterministically in any execution order with no network access
  and `python -m pytest -q -p no:cacheprovider <project>`.

## 9. References and versioning

- SESK decisions D-002 (traceability), D-004 (independent verification) and
  D-016 (discrepancy regression tests and verification lifecycle).
- Companion skills: `python-engineering-development`,
  `benchmark-design-and-management`, `independent-calculation-and-benchmark`,
  `testing-packaging-and-release`.
- Skill version: 1.0.0, 2026-12-27. Change the version when boundary-testing
  rules or required test categories change, and record the change in the
  project work log.
