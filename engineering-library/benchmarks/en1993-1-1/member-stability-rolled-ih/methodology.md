# Methodology — EN 1993-1-1:2005 member stability of rolled I/H sections

## 1. Design basis

- Standard: `EN 1993-1-1:2005` (first generation), CEN recommended parameters:
  `gamma_M1 = 1.0`, `E = 210000 MPa`, `G = 81000 MPa`.
- Scope: uniform doubly symmetric rolled I and H sections (`tf <= 100 mm`),
  steel grades `S235 / S275 / S355`, Cross-section Classes `1, 2, 3`.
- Clauses: `6.3.1.1–6.3.1.4` (flexural and torsional buckling), `6.3.2.1–6.3.2.3`
  (lateral-torsional buckling), `6.3.3(4)` equations `(6.61)` and `(6.62)` with
  `Annex B` (Method 2) interaction factors.

## 2. Geometric, torsional and warping properties

Cross-section properties `A, Iy, Iz, Wel,y, Wpl,y` include the four root fillets
of radius `r` by exact analytical integration. Additional member properties:

- `iy = sqrt(Iy / A)`, `iz = sqrt(Iz / A)`, `i0^2 = iy^2 + iz^2`.
- St. Venant torsion constant `It` with web-flange fillet junction contribution
  (SCI P363 / Kindmann & Kraus):
  - `D_j = ((tf + r)^2 + (r + 0.25 tw) tw) / (2 r + tf)`
  - `alpha_t = -0.042 + 0.2204 (tw/tf) + 0.1355 (r/tf) - 0.0865 (r tw / tf^2) - 0.0725 (tw/tf)^2`
  - `It = (2/3) b tf^3 + (1/3) (h - 2 tf) tw^3 + 2 alpha_t D_j^4 - 0.420 tf^4`
- Warping constant of doubly symmetric I/H section:
  - `Iw = Iz (h - tf)^2 / 4`.

## 3. Member resistance equations and route decisions

1. **Flexural and torsional compression (`6.3.1`):**
   - `lambda_1 = pi * sqrt(E / fy)`
   - `lambda_bar_y = (Lcr,y / iy) / lambda_1`, `lambda_bar_z = (Lcr,z / iz) / lambda_1`
   - `Ncr,T = (1 / i0^2) * (G * It + pi^2 * E * Iw / Lcr,T^2)`,
     `lambda_bar_T = sqrt(A * fy / Ncr,T)` (curve = `z-z` curve).
   - `Phi = 0.5 * [1 + alpha * (lambda_bar - 0.2) + lambda_bar^2]`,
     `chi = 1.0` for `lambda_bar <= 0.2` else `min(1.0, 1 / (Phi + sqrt(Phi^2 - lambda_bar^2)))`.
   - `Nb,Rd = chi * A * fy / gamma_M1`.
2. **Elastic critical moment `Mcr` and LTB (`6.3.2`):**
   - Route decision 1: for linear end-moment ratio `-1 <= psi <= 1` with fork
     supports and non-destabilising load, `C1` is interpolated from the standard
     end-moment table (`SCI P362 Table 6.4` / `SN003a-EN-EU`), or an explicit
     `C1` override is used.
   - `Mcr = C1 * (pi^2 * E * Iz / LLT^2) * sqrt(Iw / Iz + (LLT^2 * G * It) / (pi^2 * E * Iz))`.
   - `Wy = Wpl,y` (Class 1/2) or `Wel,y` (Class 3); `lambda_bar_LT = sqrt(Wy * fy / Mcr)`.
   - Route decision 2 (default `6.3.2.3` CEN recommended): `lambda_LT,0 = 0.4`,
     `beta = 0.75`, curve `b` (`h/b <= 2`) or `c` (`h/b > 2`), with
     `kc = 1 / (1.33 - 0.33 * psi)` and
     `f = min(1.0, 1 - 0.5 * (1 - kc) * [1 - 2.0 * (lambda_bar_LT - 0.8)^2])`,
     `chi_LT,mod = min(1.0, chi_LT / f, 1 / lambda_bar_LT^2)`.
3. **Combined `N + My` (`6.3.3` + `Annex B` / Method 2):**
   - Route decision 3: Annex B (Method 2). For linear non-sway end moments,
     `Cmy = CmLT = max(0.4, 0.6 + 0.4 * psi)`.
   - Interaction factors `kyy` and `kzy` follow Annex B Tables B.1 and B.2 for
     torsionally susceptible I-sections.
   - Both `(6.61)` `NEd / Nb,y,Rd + kyy * My,Ed / Mb,Rd <= 1.0` and `(6.62)`
     `NEd / Nb,z,Rd + kzy * My,Ed / Mb,Rd <= 1.0` must be satisfied.
