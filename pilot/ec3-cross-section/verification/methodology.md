# Methodology: EC3 cross-section resistance pilot

Basis: EN 1993-1-1:2005, first generation, CEN recommended values, no National
Annex. Units: mm, mm2, mm3 and MPa at the boundary; kN and kNm in the result.
Compression and sagging moment are positive.

The source of every transcribed value is recorded in `metadata.json`.

## 1. Geometry

The section is two flange rectangles, one web rectangle and four root
fillets, built from the nominal dimensions h, b, tw, tf and r.

- Web depth between flanges: hw = h - 2 tf
- Clear web width between fillets: c_web = h - 2 tf - 2 r
- Clear flange outstand: c_flange = (b - tw - 2 r) / 2
- One fillet: area a_f = (1 - pi/4) r^2; its centroid lies k r from the web
  face and k r below the flange underside, with k = (10 - 3 pi) / (3 (4 - pi));
  its second moment about its own centroid is j r^4, with
  j = 1/12 + (1/2 - k)^2 - (pi/16 - 4/(9 pi)) - (pi/4) (1 - 4/(3 pi) - k)^2.
- y_f = hw/2 - k r; z_f = tw/2 + k r

| Quantity | Expression |
|---|---|
| A | 2 b tf + hw tw + 4 a_f |
| Iy | (b h^3 - (b - tw) hw^3) / 12 + 4 (a_f y_f^2 + j r^4) |
| Iz | (2 tf b^3 + hw tw^3) / 12 + 4 (a_f z_f^2 + j r^4) |
| Wel,y | 2 Iy / h |
| Wel,z | 2 Iz / b |
| Wpl,y | (b h^2 - (b - tw) hw^2) / 4 + 4 a_f y_f |
| Wpl,z | (2 tf b^2 + hw tw^2) / 4 + 4 a_f z_f |
| Aw | hw tw |
| Av,z | max(A - 2 b tf + (tw + 2 r) tf, eta hw tw), eta = 1.2 |

The expressions are checked against numerical integration of the same shape
in `tests/test_section.py` and against a published profile table.

## 2. Classification (5.5, Table 5.2)

epsilon = sqrt(235 / fy). The section class is the highest class of the web
and the compression flange.

Flange (uniform compression across the width):

| Class | c/t limit |
|---|---|
| 1 | 9 epsilon |
| 2 | 10 epsilon |
| 3 | 14 epsilon |

Web:

| Class | Pure bending | Pure compression |
|---|---|---|
| 1 | 72 epsilon | 33 epsilon |
| 2 | 83 epsilon | 38 epsilon |
| 3 | 124 epsilon | 42 epsilon |

Web in bending with axial compression (NEd > 0 and My,Ed > 0):

- alpha = (1 + NEd / (fy c_web tw)) / 2
- psi = 2 NEd / (A fy) - 1

| Class | alpha >= 0.5 | alpha < 0.5 |
|---|---|---|
| 1 | 36 epsilon / alpha | 396 epsilon / (13 alpha - 1) |
| 2 | 41.5 epsilon / alpha | 456 epsilon / (13 alpha - 1) |

| Class | psi > -1 | psi <= -1 |
|---|---|---|
| 3 | 42 epsilon / (0.67 + 0.33 psi) | 62 epsilon (1 - psi) sqrt(-psi) |

Route decisions:

1. The pure-bending and pure-compression columns are used when only one
   action is present.
2. For alpha = 0.5 the expressions for alpha >= 0.5 are used, so that a zero
   axial force gives exactly the pure-bending limits. The expression for
   alpha < 0.5 gives 82.91 epsilon for Class 2 at alpha = 0.5.
3. Where NEd >= fy c_web tw the web is compressed over its full depth in the
   plastic state and the pure-compression limits are used. The alpha
   expression would give alpha >= 1 and limits below the pure-compression
   values for a section carrying a small moment.
4. The standard does not prescribe a single route for alpha and psi; national
   approaches differ (SCI Advisory Desk AD 407). Results near a class limit
   under combined actions are therefore indicative.

## 3. Resistances

gamma_M0 = 1.0.

| Quantity | Expression | Clause |
|---|---|---|
| Npl,Rd | A fy / gamma_M0 | 6.2.4(2) |
| Mc,y,Rd | Wpl,y fy / gamma_M0 (Class 1 and 2); Wel,y fy / gamma_M0 (Class 3) | 6.2.5(2) |
| Vpl,z,Rd | Av,z fy / (sqrt(3) gamma_M0) | 6.2.6(2) |
| rho | 0 for VEd <= 0.5 Vpl,Rd; (2 VEd / Vpl,Rd - 1)^2 otherwise | 6.2.8(3) |
| My,V,Rd | (Wpl,y - rho Aw^2 / (4 tw)) fy / gamma_M0, not exceeding Mc,y,Rd | 6.2.8(5) |
| NV,Rd | Npl,Rd (1 - (Av,z / A) rho) | 6.2.10(3) |
| MN,y,Rd | M_res (1 - n) / (1 - 0.5 a), not exceeding M_res | 6.2.9.1(5) |

with n = NEd / N_res, a = min((A - 2 b tf) / A, 0.5), and M_res, N_res the
resistances before the axial force is considered (My,V,Rd and NV,Rd when
rho > 0, otherwise Mc,y,Rd and Npl,Rd).

The reduction for axial force is not applied where both conditions of
6.2.9.1(4) hold:

- NEd <= 0.25 N_res
- NEd <= 0.5 Aw (1 - rho) fy / gamma_M0

The standard gives no explicit expression for the axial resistance reduced
for shear. The form above follows from reducing the yield strength of the
shear area to (1 - rho) fy, and is the form used in the published reference
example in `metadata.json`, which also applies the reduced strength in the
second condition of 6.2.9.1(4).

## 4. Checks

- Shear: VEd / Vpl,z,Rd <= 1
- Axial force: NEd / N_res <= 1
- Bending, Class 1 and 2: My,Ed / MN,y,Rd <= 1
- Bending with axial force, Class 3: (NEd / A + My,Ed / Wel,y) <= fy / gamma_M0

For a Class 3 section with rho > 0 the reduced strength is applied to the
whole stress check, which is conservative; 6.2.10(3) reduces the strength of
the shear area only.

The result reports each utilisation separately and the governing one. The
standard gives no single combined utilisation factor for bending, shear and
axial force.

## 5. Scope limits

- Shear buckling is not checked; the package rejects a web with
  hw / tw > 72 epsilon / eta.
- Class 4 sections are rejected (EN 1993-1-5 effective widths).
- Tension, negative actions, minor-axis and biaxial bending, and steel grades
  other than S235, S275 and S355 are rejected.
