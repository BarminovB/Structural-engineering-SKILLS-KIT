# Methodology — peak velocity pressure, terrain category III

## 1. Design basis

- Standard: EN 1991-1-4:2005+A1:2010 (first-generation Eurocode 1, wind actions).
- Procedure: CEN recommended procedure, not a country-specific National Annex implementation.
- References: §4.3.2 (terrain roughness), §4.4 (turbulence intensity), §4.5 (peak velocity pressure).
- Equation references: (4.4), (4.5), (4.7), (4.8), and (4.10).
- Terrain category III: z0 = 0.3 m, zmin = 5 m.
- Reference terrain II roughness length: z0,II = 0.05 m.
- Recommended values used here: kI = 1.0, rho = 1.25 kg/m3, co = 1.0.

The JRC-hosted worked example SX016a-EN-EU corroborates the first-generation calculation sequence and equations. It is guidance, not a replacement for the licensed standard.

## 2. Input case

z = 15 m; vb = 26 m/s; z0 = 0.3 m; zmin = 5 m;
z0,II = 0.05 m; co = 1.0; kI = 1.0; rho = 1.25 kg/m3.

Since zmin < z < zmax = 200 m, logarithmic expressions are evaluated at z = 15 m.

## 3. Independent calculation

Terrain factor:

kr = 0.19 (z0/z0,II)^0.07
   = 0.19 (0.3/0.05)^0.07
   = 0.21538933156341294

Roughness factor:

cr(z) = kr ln(z/z0) = 0.8426080201998621

Mean wind velocity:

vm(z) = cr(z) co vb = 21.907808525196415 m/s

Turbulence intensity:

Iv(z) = kI / [co ln(z/z0)] = 0.25562221863533147

Basic velocity pressure:

qb = 0.5 rho vb^2 = 422.5 N/m2

Peak velocity pressure:

qp(z) = [1 + 7 Iv(z)] 0.5 rho vm(z)^2
      = 836.7231081326404 N/m2
      = 0.8367231081326404 kN/m2

Equivalent peak velocity:

vp(z) = sqrt[1 + 7 Iv(z)] vm(z)
      = 36.58902804137088 m/s

Cross-check: qp = 0.5 rho vp^2.

## 4. Applicability and boundaries

- This case avoids z < zmin. Separate boundary tests check clamping to zmin.
- These equations/defaults belong to the first-generation standard. Do not silently reuse this benchmark for second-generation EN 1991-1-4.
- National Annex provisions may replace recommended values or the recommended procedure. A country-specific benchmark is required before claiming NA coverage.
- The supplied vb = 26 m/s is a test input only; it is not asserted to be the basic wind velocity of any specific country.
