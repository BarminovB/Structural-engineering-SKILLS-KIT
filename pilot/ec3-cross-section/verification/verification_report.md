# Verification report: EC3 cross-section resistance pilot

**Benchmark:** SESK-PILOT-EC3-XS-001  
**Status:** Draft - Engineering Verification Pending  
**Status date:** 2026-12-27

## 1. What was verified

| Item | Evidence | Result |
|---|---|---|
| Section property expressions | Numerical integration of the same shape, IPE300, IPE450, IPE500, HEM500 | Agreement within 0.01 % |
| Section properties | Published profile table for IPE300, IPE450, IPE500 | Largest deviation 0.015 % (Wpl,z of IPE300) |
| HEM 500 properties | Published benchmark values A, Wpl,y, Av,z | Agreement within 0.01 % |
| Classification | Published classes for IPE300 S235, IPE500 S235, IPE500 S355, IPE450 S355 under the published actions | Reproduced |
| Resistance formulas | Published values for Npl,Rd, Mc,y,Rd and Vpl,z,Rd from six worked examples | Agreement within 0.2 % |
| Bending, shear and axial force | Published benchmark HEM500 S235, N = 5000 kN, My = 450 kNm, Vz = 1400 kN | Reproduced, see section 3 |
| Scope limits | Rejected input for Class 4, unsupported grade, tension, negative actions | All rejected |

## 2. Test execution

Local run on 2026-12-27: 203 passed, Python 3.12.10, pytest 9.2.0, from the
repository root with `python -m pytest -q pilot/ec3-cross-section`. The run
used no third-party engineering package. Of these, 106 test the application
and 97 the reference data; 198 need no display and 5 are the smoke test of
the desktop view (section 8).

Continuous integration, workflow "Independent reference tests", run 52084438909
on commit 9c9cb9a, 2026-12-27 08:56 UTC: the job "Python 3.12 - independent
reference calculations" completed with success, including the step "Run the
pilot test suite" (covering the core, the reference data generator checks and
the presenter tests; the Tkinter window smoke test skips cleanly on the
headless runner). Acceptance criterion AC-1 (all tests pass on Python 3.12 in
continuous integration) is met by this run. (Earlier CI passes: run 52018593294
on 07e6622 and run 52018882871 on 2affa09.)

A passing run is evidence that the tests pass; it is not engineering
verification. Acceptance criterion AC-8 remains open, see section 5.

## 3. Published benchmark for bending, shear and axial force

| Quantity | Published | Pilot | Deviation |
|---|---:|---:|---:|
| Npl,Rd (kN) | 8091 | 8091.0 | 0.00 % |
| Mc,y,Rd (kNm) | 1667 | 1667.2 | +0.01 % |
| Vpl,z,Rd (kN) | 1757 | 1757.0 | 0.00 % |
| rho | 0.352 | 0.352 | < 0.1 % |
| My,V,Rd (kNm) | 1581 | 1581.4 | +0.03 % |
| NV,Rd (kN) | 7018.6 | 7018.6 | 0.00 % |
| MN,y,Rd (kNm) | 531 | 531.7 | +0.13 % |
| NEd / NV,Rd | 0.712 | 0.712 | 0.00 % |
| Vz,Ed / Vpl,Rd | 0.797 | 0.797 | 0.00 % |
| My,Ed / MN,y,Rd | 0.846 | 0.846 | 0.00 % |

The published source notes that different software reports different combined
utilisation factors for this case (0.846 for the reference calculation, 0.952
for the software's own interaction, 1.04 for the simplified criterion). The
pilot reports the individual ratios and does not compute a combined factor.

## 4. Discrepancies and observations

1. **Section properties in the published worked examples.** Two worked
   examples use A = 11600 mm2 and Av = 6035 mm2 for IPE 500, against 11552
   and 5987 mm2 from the nominal dimensions (-0.41 % and -0.80 %). The
   resistance formulas were checked with the examples' own values; the pilot
   uses its own geometry model. With the pilot's Av,z the shear resistance of
   IPE 500 S355 is 1227 kN against 1237 kN in the example.
2. **Web classification route.** One published example classifies a web with
   alpha = 0.55 using the expression 396 epsilon / (13 alpha - 1), which
   Table 5.2 prints for alpha <= 0.5. The expression for alpha > 0.5 gives
   53.2 against 52.1. Both give Class 1.
3. **Discontinuity at alpha = 0.5.** The Class 2 limit is 82.91 epsilon from
   the alpha <= 0.5 expression and 83 epsilon from the other one. The pilot
   uses the alpha >= 0.5 expression at alpha = 0.5.
4. **Web fully compressed.** For NEd >= fy c tw the pilot uses the
   pure-compression limits. The standard does not define this case.
5. **Bending with shear and axial force.** The forms for NV,Rd and for the
   threshold of 6.2.9.1(4) under shear follow the published reference
   example, not an explicit standard expression.
6. **Class 3 with shear.** The shear reduction is applied to the whole stress
   check, which is conservative.

## 5. Engineering decision

No approval is granted. The pilot reproduces the published evidence it was
tested against, but:

- the Table 5.2 limits and the clause formulas were transcribed from
  secondary sources and have not been confirmed against the licensed standard;
- the route for combined bending and compression is a documented choice, not
  a standard requirement;
- independent elastoplastic FEM analysis / 2D stress-field integration of the
  combined `N + My + Vz` yield interaction has not yet been executed.

The status remains **Draft - Engineering Verification Pending** until the
transcribed values, the combined-loading route decisions and independent
analytical / FEM verification evidence are confirmed and recorded.

## 6. Limitations

The scope limitations are listed in `metadata.json` and repeated in every
calculation report.

## 7. Reference files

The PDF files consulted are kept outside the repository on the
author's workstation and are not part of the project. They are recorded
in `metadata.json`.

## 8. Desktop interface

The interface was added on 2026-12-27 (design specification version 0.2.0). It
adds no calculation: the presenter calls the same `check_section` function as
the command line, and the view imports the presenter only.

| Item | Evidence | Result |
|---|---|---|
| Interface equals command line | Same result and same exit status for the three example inputs | Equal |
| Exported report | Interface export and command-line `--report` for the HEM 500 example | Identical files |
| Parsing rule | Accepts `.` and `,`; rejects empty, non-numeric, inner-space and non-finite values | As specified |
| Unsupported cases | Four cases; each carries the message of the core | As specified |
| Drawing | Bounding box equals b and h; symmetric about both axes | As specified |
| Status banner | Text compared with `status` in `metadata.json` by a test | Equal |
| View | Five smoke tests: start, calculate and export, invalid input, unsupported case, reset | Pass on the development workstation |

Acceptance criteria AC-9 and AC-10 are met by these tests.

Two observations, neither affecting the calculation:

1. On the development workstation, creating the window failed intermittently
   while pytest captured output (Tcl library files reported as unreadable).
   With capture suspended while the window is created, the view tests passed
   in 12 of 12 runs. The cause was not established; the fixture suspends
   capture for window creation only.
2. The window was inspected once with the HEM 500 example and once in each
   error state, to check the layout. This was a visual check by the author,
   not a test.

## 9. Reference data and extended cross-check

The reference data of the EC3 skill are generated by
`verification/build_references.py` (design specification version 0.3.0,
FR-12, AC-11). `tests/test_references.py` regenerates the three files and
fails when they differ from the files in the skill, when a section differs
from the model or from numerical integration, when an expression of
`table_5_2_limits.json` differs from the model's limits, or when a value of
`worked_examples.json` is not reproduced.

An extended cross-check against the published IPE table was run once on
2026-12-27, outside the test suite. The page was read by a script that keeps
only numbers; the page and the script are kept outside the repository.

| Item | Result |
|---|---|
| Sections | IPE80 to IPE600, 18 sections, S235 |
| Nominal dimensions | 18 of 18 identical to the generator's |
| Values compared | 8 properties and 6 resistances per section, 252 in total |
| Values within the published rounding interval | 252 of 252 |
| Largest deviation | 0.097 %, Av,z of IPE100 |
| Classes compared | Web in pure bending, web in pure compression, flange: 54 values, all identical |
| Numerical integration | Largest deviation 0.0071 %, Iz of IPE550 |

The largest deviation of a resistance is 0.30 % (Mel,Rd,z of IPE80); it
follows from the four-digit rounding of the published modulus and lies inside
the rounding interval.

This cross-check widens the evidence for the geometry model and the
classification of rolled IPE sections. It does not change the status: the
Table 5.2 values and the clause formulas are still transcribed from secondary
sources and unconfirmed against the licensed standard, and independent
elastoplastic FEM verification of combined `N + My + Vz` interaction remains
pending.
