# Engineering Calculation and Dependency Rules

This document is a supporting rule set for applications developed with SESK. It is not a mandate to build a library-integration platform or to search for a third-party engineering package before implementing a method.

## 1. Engineering calculation ownership

- The engineering method, scope, assumptions, equations and acceptance criteria must be specified independently.
- Do not treat a third-party engineering library as a normative source or as proof of correctness.
- Do not automatically adopt an engineering package because it is popular, mature or has passing upstream tests.
- Implement the required engineering logic independently when no suitable, rights-compatible and verifiable implementation is available.
- A third-party calculation package may be considered only for a clearly bounded capability and only after its exact release, source, licence, supported standard edition, units, limitations and relevant tests have been checked.
- Any adopted calculation scope requires independent benchmarks. Approval is limited to the exact method, release, standard edition, inputs and assumptions tested.

## 2. Supporting dependencies

General-purpose dependencies may be used where they materially reduce unnecessary work, for example:
- numerical computation and linear algebra;
- data handling;
- geometry and meshing;
- plotting and visualisation;
- GUI frameworks;
- testing, documentation and packaging.

For each direct dependency, record at minimum:
- package and exact version;
- upstream source and release identity;
- exact applicable licence and required notices;
- purpose and scope of use;
- important limitations and known risks.

Check transitive dependencies and distribution obligations when preparing a distributable application. Avoid unnecessary dependencies and do not vendor third-party source code without a clear reason and permission.

## 3. Simple decision rule

| Decision | Rule |
|---|---|
| Use | Exact release and licence are clear; package is maintained and suitable for the limited role |
| Isolate | Useful for experimentation, but evidence or licence questions remain |
| Reject | Unclear rights, unacceptable restrictions, poor quality, unsuitable scope or unresolved critical defects |
| Implement independently | Required engineering method is not safely covered by an acceptable dependency |

A package can be acceptable for one supporting task and unacceptable for another. Do not grant blanket approval to an entire package based on one successful test.

## 4. Engineering verification

For calculation functionality:
1. State the standard edition and National Annex basis.
2. Document equations, units, assumptions and limits.
3. Create independent reference calculations and expected results.
4. Test boundary cases and unsupported conditions.
5. Compare against authoritative worked examples or independent methods where available.
6. Report software test results separately from engineering verification.

Passing CI or the package's own test suite is not engineering approval.

## 5. Rights and source material

- Keep source URLs, authorship, publication/release identity and access date.
- Prefer links, citations, independently authored explanations and calculations.
- Do not copy source code, standards text, figures, tables or datasets without established reuse rights.
- A public URL or citation does not itself grant permission to reproduce or adapt content.

The detailed third-party content and data-handling rules are in [LICENSING_AND_DATA_POLICY.md](../LICENSING_AND_DATA_POLICY.md).
