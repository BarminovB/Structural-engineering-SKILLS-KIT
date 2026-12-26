# Verification report — EN 1991-1-4 peak velocity pressure

**Benchmark:** EN1991-1-4-QP-TERRAIN-III-001  
**Status:** CI Passed — Wind Pressure Verification Pending  
**Library:** EurocodePy 2027.1.0, tag v2027.1.0, commit 4c71b52b78f148bd110cd98d281c27e23c35e826

## 1. Scope

Narrow comparison of the first-generation CEN-recommended calculation of qp(z) for flat terrain, category III, at z = 15 m. It does not validate wind actions generally, National Annexes, pressure coefficients, or structural response.

## 2. Independent reference

The reference implementation is reference_calculation.py and does not import EurocodePy. Equations and assumptions are documented in methodology.md.

| Quantity | Expected |
|---|---:|
| kr | 0.21538933156341294 |
| cr(15) | 0.8426080201998621 |
| vm(15) | 21.907808525196415 m/s |
| Iv(15) | 0.25562221863533147 |
| qb | 422.5 N/m2 |
| vp(15) | 36.58902804137088 m/s |
| qp(15) | 836.7231081326404 N/m2 |
| qp(15) | 0.8367231081326404 kN/m2 |

## 3. Comparison protocol

CI:
1. calculates values using the independent implementation;
2. checks them against fixed expected results;
3. calls EurocodePy c_r, I_v, v_m, and q_p from the pinned release;
4. compares outputs at relative tolerance 1e-9;
5. checks minimum-height clamping at z = 1.0, 4.999, and 5.0 m.

The fixed expected values and independent implementation are separate from the library's own tests.

## 4. Execution outcome

Executed successfully on 2026-12-26. GitHub Actions run: https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51984969679. Environment: Ubuntu 24.04, Python 3.12.16; EurocodePy tag v2027.1.0 pinned and exact source commit verified. Result: 6 passed in 0.25 s. This supports only the narrow function scope and stated domain; wind pressure verification remains pending.

The test suite was later split into `test_reference.py` (independent reference) and `test_benchmark.py` (package comparison). The result above is from the run recorded here.

## 5. Engineering decision

The pinned workflow passed. The narrow function scope is **CI-verified against the independent reference, pending wind pressure verification**; it is not yet approved for engineering design use. A pass does not imply National Annex coverage or general library approval. EurocodePy is rejected for SESK; this comparison is retained as historical evidence.
