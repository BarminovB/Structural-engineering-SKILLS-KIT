# Verification report — IPE300 cross-section classification

**Benchmark:** EN1993-1-1-CLASS-IPE300-S235-001  
**Status:** CI Passed — Cross-Section Classification Verification Pending; five strict expected failures  
**Library:** EurocodePy 2027.1.0, tag v2027.1.0, commit 4c71b52b78f148bd110cd98d281c27e23c35e826

## 1. Scope

First-generation EN 1993-1-1:2005+A1:2014, §5.5 and Table 5.2. IPE300, S235. Pure major-axis bending and pure uniform axial compression only.

## 2. Independent reference

The reference implementation does not import EurocodePy. IPE300 dimensions are corroborated by manufacturer catalogues. The expected IPE300 pure-stress-state classifications are additionally corroborated by EurocodeApplied's table row: web Class 1 in pure bending, web Class 2 in pure uniform compression, and flange Class 1. That page states EN 1993-1-1:2005+AC2:2009, whereas this benchmark uses 2005+A1:2014. The comparison is limited to matching Table 5.2 limits and pure-stress-state classifications.

A second independent source, Steel Alliance *Multi-Storey Steel Buildings, Part 8*, Worked Example 4 (hosted by SteelConstruction.info), classifies IPE500 S235 under pure compression as web Class 3, flange Class 1, section Class 3. Our independent recomputation gives c_web/tw = 41.7647 and c_flange/tf = 4.61875, matching the reported rounded ratios 41.8 and 4.6. This is a separate section geometry and a second pure-compression cross-check.
- h = 300 mm
- b = 150 mm
- tw = 7.1 mm
- tf = 10.7 mm
- r = 15 mm

Derived geometry:
- c_web = 248.6 mm; c_web/tw = 35.014084507042256
- c_flange = 56.45 mm; c_flange/tf = 5.27570093457944
- epsilon = 1.0 for S235

Expected:
| Load case | Web | Flange | Section |
|---|---:|---:|---:|
| Pure major-axis bending | 1 | 1 | 1 |
| Pure uniform compression | 2 | 1 | 2 |

## 3. Candidate-library comparison

EurocodePy is compared against independent equations and intermediate geometric ratios. The test suite also checks the uniform compression class limits and flange outstand limits at, immediately below, and immediately above each threshold.

## 4. Diagnostic issue recorded

The source implementation computes web alpha from NEd using a plastic-block expression. For pure axial compression, alpha should represent full uniform compression (alpha = 1) regardless of the magnitude of positive NEd. With IPE300 S235, a low positive NEd may therefore cause the implementation to apply less restrictive limits and return Class 1 instead of the expected Class 2.

A force-invariance sweep now tests NEd = 1, 10, 100, 300, 800 and 1500 kN, always with MEd = 0. The expected alpha is 1.0 and the expected web/section class is 2 at every positive force. The pinned source expression produces alpha values below 1.0 for the four lower force levels and clamps to 1.0 for the two higher controls. The four lower IPE300 cases are strict xfails; the higher controls are expected to pass. A second strict xfail now checks the published IPE500/S235 pure-compression example at NEd=100 kN, MEd=0; the package returns alpha=0.548966 and Class 1 instead of alpha=1 and Class 3. A passing signature test records the actual package output. This is a suspected implementation defect, not an accepted engineering result. Do not approve the function based on the passing controls. EurocodePy is rejected for SESK; the discrepancy is retained as historical evidence and no maintainer clarification is being sought.

## 5. Execution outcome

Original benchmark run: https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51986775435. Environment: Ubuntu 24.04, Python 3.12.16; exact EurocodePy tag and commit verified. Result: 20 passed, 1 xfailed in 0.29 s.

Expanded IPE300 sweep run: https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51988673589. Result: 22 passed, 4 xfailed in 0.24 s.

Added IPE500 secondary worked-example run: https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51989740509. Result: 24 passed, 5 xfailed in 0.25 s on Python 3.12.16. This run includes the four IPE300 low-force strict xfails plus one IPE500 strict xfail; the independent IPE500 reference calculation and package-output signature test pass.

A later run (51988744977) failed during pytest collection because a cleanup edit changed the parametrized test argument count without changing the parameter tuples. This was a test-harness error, not a package or engineering result. The test file was restored to the passing sweep revision before adding the independent IPE500 case.

The test suite was later split into `test_reference.py` (independent reference) and `test_benchmark.py` (package comparison). The results above are from the runs recorded here.

## 6. Methodology boundary

SCI Advisory Desk AD 407 (May 2017) notes that EN 1993-1-1 does not prescribe one calculation route for α and ψ in Table 5.2 for webs under combined bending and compression, and that different national approaches exist. This benchmark does not cover combined N+M. Its pure-compression expectations use the uniform-compression Table 5.2 case (α=1, ψ=1). A future combined-load benchmark must identify one coherent methodology and its jurisdiction/source basis; AD 407 is not used to redefine the pure-uniform-compression case.

## 7. Engineering decision

No approval is granted. The latest CI run passed with five strict xfails preserving the probable pure-compression discrepancy across two section geometries. The diagnostic snapshot records alpha_web = 0.620543, psi = 1.0 and returned Class 1 at NEd = 100 kN, MEd = 0. The expanded source-level sweep predicts the same incorrect alpha trend for NEd = 1, 10 and 300 kN; 800 and 1500 kN are control cases where the formula clamps alpha to 1.0. The independent expected class is 2 for all six IPE300 pure-compression cases. The additional IPE500 pure-compression case independently expects Class 3; at NEd=100 kN, MEd=0 the package returns Class 1 with alpha_web=0.548966 instead of Class 3. EurocodePy is rejected for SESK; the classification discrepancy is retained here as historical evidence, and no maintainer clarification is being sought.
