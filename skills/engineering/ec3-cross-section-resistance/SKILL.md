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

- Nominal dimensions h, b, tw, tf, r in mm. Take them from
  `references/rolled_sections.json` when the profile is listed there;
  otherwise use the profile name with a recorded source for its dimensions.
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
   four root fillets. Implement the expressions of section 6.2, then compute
   every section of `references/rolled_sections.json` and compare.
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

Units: mm, mm2, mm3 and MPa at the boundary; kN and kNm in the result.
Compression and sagging positive. gamma_M0 = 1.0; eta = 1.2.

The same expressions are stored as data in `references/table_5_2_limits.json`,
and computed section properties are stored in
`references/rolled_sections.json`.

### 6.1 Geometry

| Quantity | Expression | Meaning |
|---|---|---|
| hw | h - 2 tf | depth of the web between the flanges |
| c_web | h - 2 tf - 2 r | clear width of the web between the root fillets |
| c_flange | (b - tw - 2 r) / 2 | clear outstand of one flange beyond the root fillet |

### 6.2 Section properties

The section is two flange rectangles, one web rectangle and four root
fillets. One fillet is a square of side r less a quarter disc of radius r.

| Quantity | Expression |
|---|---|
| a_f | (1 - pi / 4) r^2 - area of one fillet |
| k | 0.22337 r - distance of the fillet centroid from the web/flange junction |
| i_f | 0.0075451 r^4 - second moment of one fillet about its own centroid |
| y_f | hw / 2 - k - fillet centroid, measured from the section centroid |
| z_f | tw / 2 + k - fillet centroid, measured from the web centreline |
| A | 2 b tf + hw tw + 4 a_f |
| Iy | (b h^3 - (b - tw) hw^3) / 12 + 4 (a_f y_f^2 + i_f) |
| Iz | (2 tf b^3 + hw tw^3) / 12 + 4 (a_f z_f^2 + i_f) |
| Wel,y | 2 Iy / h |
| Wel,z | 2 Iz / b |
| Wpl,y | (b h^2 - (b - tw) hw^2) / 4 + 4 a_f y_f |
| Wpl,z | (2 tf b^2 + hw tw^2) / 4 + 4 a_f z_f |
| Av,z | max(A - 2 b tf + (tw + 2 r) tf, eta hw tw) |
| Aw | hw tw |

Keep i_f: without it Wpl,z and Iz are about 0.03 percent too low for IPE300,
which fails the 1e-4 check of section 8.

### 6.3 Classification (Table 5.2)

epsilon = sqrt(235 / fy). The class of a part is the lowest class number whose
limit c/t does not exceed. A c/t above the Class 3 limit is Class 4. The
section class is the highest class of its parts.

Limits, as printed with Table 5.2:

| Part and state | Class 1 | Class 2 | Class 3 |
|---|---|---|---|
| Web, pure bending (NEd = 0) | 72 epsilon | 83 epsilon | 124 epsilon |
| Web, pure compression (My,Ed = 0, NEd > 0) | 33 epsilon | 38 epsilon | 42 epsilon |
| Flange outstand, compression (always) | 9 epsilon | 10 epsilon | 14 epsilon |
| Web, bending and compression, alpha >= 0.5 | 36 epsilon / alpha | 41.5 epsilon / alpha | see below |
| Web, bending and compression, alpha < 0.5 | 396 epsilon / (13 alpha - 1) | 456 epsilon / (13 alpha - 1) | see below |

- alpha = (1 + NEd / (fy c_web tw)) / 2
- psi = 2 NEd / (A fy) - 1
- Class 3 limit: 42 epsilon / (0.67 + 0.33 psi) for psi > -1;
  62 epsilon (1 - psi) sqrt(-psi) for psi <= -1.
- The combined formulas apply for 1/13 < alpha < 1.

### 6.4 Resistances (gamma_M0 = 1.0)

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
- M_res and N_res are the values before the axial force is considered:
  Mc,y,Rd and Npl,Rd, or My,V,Rd and NV,Rd when rho is not zero.
- The reduction for axial force is not applied where NEd <= 0.25 N_res and
  NEd <= 0.5 Aw (1 - rho) fy / gamma_M0.
- For Class 3: check NEd / A + My,Ed / Wel,y against fy / gamma_M0.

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

## 8. Reference data and worked example

The folder `references/` next to this file holds three data files and
`references/README.md`. Use them instead of recalling values.

- `rolled_sections.json`: nominal dimensions and section properties of 18
  IPE sections and HEM 500, with the S235 classes for pure bending and pure
  compression. The properties were computed with the expressions of section
  6.2; they are not copied from a catalogue.
- `table_5_2_limits.json`: the limits of section 6.3 as expressions, with
  the geometry formulas and the route decisions.
- `worked_examples.json`: published values with their sources, for checking
  an implementation.

How to use them:

1. Take the dimensions of a profile from `rolled_sections.json`.
2. After writing the property functions, compute every section and compare:
   relative difference 1e-4 or less.
3. After writing the classification, evaluate the expressions of
   `table_5_2_limits.json`, compare your limits, then compare your classes
   with `class_S235`.
4. After writing the resistances, reproduce every value of
   `worked_examples.json` within the tolerance stated for it.

Worked example: HEM 500, S235, NEd = 5000 kN, My,Ed = 450 kNm, Vz,Ed = 1400
kN. Steps: 1 properties; 2 classification; 3 resistances; 4 shear; 5 axial
force; 6 utilisations; 7 route decisions.

| Step | Quantity | Value |
|---|---|---:|
| 1 | A | 34429.8 mm2 |
| 1 | Av,z | 12949.8 mm2 |
| 1 | Wpl,y | 7094273 mm3 |
| 1 | Aw | 9324 mm2 |
| 2 | c_web / tw | 18.57 |
| 2 | c_flange / tf | 2.89 |
| 2 | epsilon | 1.0000 |
| 2 | Web class | 1 |
| 2 | Flange class | 1 |
| 2 | Section class | 1 |
| 3 | Npl,Rd | 8091.0 kN |
| 3 | Mc,y,Rd | 1667.2 kNm |
| 3 | Vpl,z,Rd | 1757.0 kN |
| 4 | rho | 0.352 |
| 4 | My,V,Rd | 1581.4 kNm |
| 4 | NV,Rd | 7018.6 kN |
| 5 | MN,y,Rd | 531.7 kNm |
| 6 | NEd / NV,Rd | 0.712 |
| 6 | Vz,Ed / Vpl,z,Rd | 0.797 |
| 6 | My,Ed / MN,y,Rd | 0.846 |
| 7 | fy c_web tw | 1924.65 kN |
| 7 | Axial threshold | 709.5 kN |
| 7 | n | 0.712 |
| 7 | a | 0.289 |

Route decisions that applied:

- NEd = 5000 kN is greater than fy c_web tw = 1924.65 kN: route decision 1,
  the web is classified with the pure-compression limits.
- Vz,Ed / Vpl,z,Rd = 0.797 is greater than 0.5: rho applies.
- NEd exceeds the axial threshold: the moment resistance is reduced for
  axial force.
- The result is PASS, governing check My,Ed / MN,y,Rd = 0.846.

## 9. Expected output structure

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

## 10. Failure modes and unsupported conditions

- Class 1 or 2 assumed for a section that is Class 3 or 4.
- c_web or c_flange measured from the wrong points (root fillets).
- The fillet's own inertia i_f omitted, or the fillets omitted altogether
  (A about 3.6 percent too low for IPE300).
- Dimensions or expected values typed from memory instead of taken from
  the reference data.
- eta omitted in the shear area, or eta applied to the wrong limit state.
- rho applied when VEd is at or below 0.5 Vpl,Rd, or to the wrong area.
- Shear reduction and axial reduction applied in the wrong order, or the
  axial threshold tested against the unreduced resistance.
- A combined utilisation factor invented for bending, shear and axial force.
- A National Annex or a partial factor applied silently.
- A result reported without the limitations.

## 11. Tests, benchmarks and acceptance criteria

- Section properties agree with an independent method and with a published
  profile table, and every section of `references/rolled_sections.json` is
  reproduced within 1e-4.
- Classification reproduces published classes, including a case with axial
  force and bending.
- Every class limit is tested at, just below and just above the boundary.
- Every resistance formula is compared with a published value.
- One complete published benchmark for bending with shear and axial force is
  reproduced within 0.2 %.
- Every out-of-scope case is rejected.
- The worked example of section 8 is reproduced by the implementation.
- Engineering verification of the transcribed Table 5.2 values and the route
  decisions is recorded before the status leaves Draft.

## 12. References and versioning

- EN 1993-1-1:2005; SCI P362 (reproduction of Table 5.2 and clauses 6.2.8 to
  6.2.10); SCI Advisory Desk AD 407.
- A worked reference implementation with its verification package is the
  SESK pilot `pilot/ec3-cross-section`. Its
  `verification/build_references.py` generates the files in `references/`.
- Skill version: 1.1.0, 2026-12-27. Added the section property expressions
  (6.2) and the reference data with a worked example (section 8).
