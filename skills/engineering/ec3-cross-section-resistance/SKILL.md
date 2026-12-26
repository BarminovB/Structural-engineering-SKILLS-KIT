---
name: ec3-cross-section-resistance
description: Use when implementing or reviewing the cross-section resistance of rolled I or H sections to EN 1993-1-1:2005 (classification to Table 5.2 and resistances of clauses 6.2.4 to 6.2.10). Covers geometry, classification, resistances, interaction, scope limits and reporting.
---

# EC3 Cross-Section Resistance

## 1. Purpose and scope

Implement or review the cross-section resistance of rolled doubly symmetric
I and H sections with equal flanges to EN 1993-1-1:2005, first generation,
using CEN recommended values.

In scope: section properties from nominal dimensions; classification to
clause 5.5 and Table 5.2; resistances of clauses 6.2.4, 6.2.5 and 6.2.6;
bending with shear (6.2.8); bending with axial force (6.2.9); bending with
shear and axial force (6.2.10).

Out of scope: member buckling, lateral-torsional buckling, shear buckling,
Class 4 effective widths, tension, minor-axis and biaxial bending, steel
grades above S355, National Annex values.

## 2. When to use and when not to use

Use when the task is a cross-section check or a library for cross-section
checks of the sections named above. Do not use it for member design, for
welded or monosymmetric sections, or for a National Annex other than the
recommended values without first extending the basis and re-verifying.

## 3. Required inputs

- Nominal dimensions h, b, tw, tf, r in mm, or the profile name with a
  recorded source for its dimensions.
- Yield strength fy in MPa (S235, S275 or S355).
- Design actions: NEd (compression positive), My,Ed (sagging positive),
  Vz,Ed, in kN and kNm.
- Design basis: recommended values, gamma_M0 = 1.0, eta = 1.2.

## 4. Applicable standards and sources

- EN 1993-1-1:2005, clauses 5.5, Table 5.2, 6.2.4 to 6.2.10. The licensed
  standard is the authority; it must be consulted before any result is
  marked Verified or Approved.
- Secondary sources used to transcribe limit values and formulas: record
  title, owner, URL, access date and rights status for each. Link and cite;
  do not reproduce protected text, tables or figures.
- SCI Advisory Desk AD 407 records that the standard does not prescribe one
  route for alpha and psi in webs under combined bending and compression.

## 5. Workflow

1. **Fix units and sign conventions.** mm, mm2, mm3 and MPa at the boundary;
   kN and kNm in the result. Compression and sagging positive.
2. **Build the geometry model.** Two flange rectangles, one web rectangle,
   four root fillets. State the expressions for A, Iy, Iz, Wel,y, Wpl,y,
   Wel,z, Wpl,z, Av,z and Aw, and check them against an independent method.
3. **Classify.** Compute epsilon, c_web/tw and c_flange/tf. Select the
   Table 5.2 column for the stress state present: pure bending, pure
   compression, or bending with compression. Record alpha and psi where they
   apply.
4. **Compute the resistances.** Npl,Rd, Mc,y,Rd (plastic for Class 1 and 2,
   elastic for Class 3) and Vpl,z,Rd.
5. **Apply shear.** Where VEd exceeds 0.5 Vpl,Rd, compute rho and reduce the
   moment resistance and the axial resistance.
6. **Apply axial force.** For Class 1 and 2, test the two conditions of
   6.2.9.1(4); where they are not met, reduce the moment resistance by
   6.2.9.1(5). For Class 3, check the combined stress against fy/gamma_M0.
7. **Enforce the scope.** Reject, with a clear error, Class 4 sections, a web
   susceptible to shear buckling, tension, negative actions and unsupported
   grades.
8. **Report.** Inputs, properties, classification with limits, each
   resistance with its clause, each utilisation, the governing check, the
   route decisions that applied, and the limitations.
9. **Verify.** Build the verification package with the verification skill
   before the status leaves Draft.

## 6. Equations, units and assumptions

Classification limits, as printed with Table 5.2 (epsilon = sqrt(235/fy)):

| Part and state | Class 1 | Class 2 | Class 3 |
|---|---|---|---|
| Web, pure bending | 72 epsilon | 83 epsilon | 124 epsilon |
| Web, pure compression | 33 epsilon | 38 epsilon | 42 epsilon |
| Flange outstand, compression | 9 epsilon | 10 epsilon | 14 epsilon |
| Web, bending and compression, alpha >= 0.5 | 36 epsilon / alpha | 41.5 epsilon / alpha | see below |
| Web, bending and compression, alpha < 0.5 | 396 epsilon / (13 alpha - 1) | 456 epsilon / (13 alpha - 1) | see below |

- alpha = (1 + NEd / (fy c_web tw)) / 2
- psi = 2 NEd / (A fy) - 1
- Class 3 limit: 42 epsilon / (0.67 + 0.33 psi) for psi > -1;
  62 epsilon (1 - psi) sqrt(-psi) for psi <= -1.

Resistances (gamma_M0 = 1.0):

| Quantity | Expression | Clause |
|---|---|---|
| Npl,Rd | A fy / gamma_M0 | 6.2.4(2) |
| Mc,y,Rd | Wpl,y fy / gamma_M0, or Wel,y fy / gamma_M0 for Class 3 | 6.2.5(2) |
| Vpl,z,Rd | Av,z fy / (sqrt(3) gamma_M0) | 6.2.6(2) |
| rho | (2 VEd / Vpl,Rd - 1)^2, zero at or below 0.5 Vpl,Rd | 6.2.8(3) |
| My,V,Rd | (Wpl,y - rho Aw^2 / (4 tw)) fy / gamma_M0, limited to Mc,y,Rd | 6.2.8(5) |
| NV,Rd | Npl,Rd (1 - (Av,z / A) rho) | 6.2.10(3) |
| MN,y,Rd | M_res (1 - n) / (1 - 0.5 a), limited to M_res | 6.2.9.1(5) |

- n = NEd / N_res; a = min((A - 2 b tf) / A, 0.5).
- M_res and N_res are the values before the axial force is considered.
- The reduction for axial force is not applied where NEd <= 0.25 N_res and
  NEd <= 0.5 Aw (1 - rho) fy / gamma_M0.
- Av,z = max(A - 2 b tf + (tw + 2 r) tf, eta hw tw).

## 7. Route decisions to state

1. Web with NEd >= fy c_web tw: treat as fully compressed and use the
   pure-compression limits. The standard does not define this case.
2. alpha = 0.5: use the alpha >= 0.5 expressions so that a zero axial force
   gives exactly the pure-bending limits.
3. Bending with shear and axial force: the standard gives no explicit
   expression for the axial resistance reduced for shear. State the form
   used and its source.
4. Class 3 with VEd above 0.5 Vpl,Rd: state whether the reduced strength is
   applied to the shear area only or to the whole section.

Record each route decision in the methodology and repeat the applicable ones
in the notes of every affected result.

## 8. Expected output structure

```text
src/<package>/
  section.py          geometry and section properties
  classification.py   Table 5.2 limits and classification
  resistance.py       resistance formulas with clause references
  check.py            scope control, sequence of checks, utilisations
  report.py           calculation report
  cli.py              input parsing, output and exit codes
verification/         built with the verification skill
```

The calculation report contains: result; input; section properties;
classification with limits; resistances with clauses; utilisations; notes;
limitations.

## 9. Failure modes and unsupported conditions

- Class 1 or 2 assumed for a section that is Class 3 or 4.
- c_web or c_flange measured from the wrong points (root fillets).
- eta omitted in the shear area, or eta applied to the wrong limit state.
- rho applied when VEd is at or below 0.5 Vpl,Rd, or to the wrong area.
- Shear reduction and axial reduction applied in the wrong order, or the
  axial threshold tested against the unreduced resistance.
- A combined utilisation factor invented for bending, shear and axial force.
- A National Annex or a partial factor applied silently.
- A result reported without the limitations.

## 10. Tests, benchmarks and acceptance criteria

- Section properties agree with an independent method and with a published
  profile table.
- Classification reproduces published classes, including a case with axial
  force and bending.
- Every class limit is tested at, just below and just above the boundary.
- Every resistance formula is compared with a published value.
- One complete published benchmark for bending with shear and axial force is
  reproduced within 0.2 %.
- Every out-of-scope case is rejected.
- Engineering verification of the transcribed Table 5.2 values and the route
  decisions is recorded before the status leaves Draft.

## 11. References and versioning

- EN 1993-1-1:2005; SCI P362 (reproduction of Table 5.2 and clauses 6.2.8 to
  6.2.10); SCI Advisory Desk AD 407.
- A worked reference implementation with its verification package is the
  SESK pilot `pilot/ec3-cross-section`.
- Skill version: 1.0.0, 2026-12-27.
