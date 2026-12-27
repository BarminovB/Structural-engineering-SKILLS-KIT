---
name: ec3-member-stability
description: Use when implementing or reviewing member buckling resistance of uniform rolled I or H sections to EN 1993-1-1:2005 (flexural and torsional buckling of clause 6.3.1, lateral-torsional buckling of clause 6.3.2, and combined axial compression and major-axis bending of clause 6.3.3 with Annex B).
---

# EC3 Member Design and Stability

## 1. Purpose and scope

Implement or review the member stability checks of uniform, doubly symmetric
rolled I and H sections with equal flanges to EN 1993-1-1:2005, first
generation, using CEN recommended values and no National Annex.

In scope:

- radii of gyration (`iy`, `iz`), St. Venant torsion constant (`It`) and
  warping constant (`Iw`) from nominal dimensions;
- flexural buckling resistance about the major and minor axes (`Nb,y,Rd`,
  `Nb,z,Rd`, clause 6.3.1.1 to 6.3.1.3) and pure torsional buckling resistance
  (`Nb,T,Rd`, clause 6.3.1.4) for Class 1, 2 and 3 cross-sections;
- elastic critical moment (`Mcr`) for doubly symmetric sections under linear
  end-moment diagrams (non-destabilising loads) and lateral-torsional buckling
  resistance (`Mb,Rd`) by both the rolled-section method (clause 6.3.2.3,
  including the moment-distribution modification factor `f`) and the general
  method (clause 6.3.2.2);
- combined axial compression and major-axis bending (`NEd + My,Ed`) by clause
  6.3.3(4), equations (6.61) and (6.62), with interaction factors `kyy` and
  `kzy` to Annex B (Method 2).

Out of scope:

- cross-section classification and local cross-section resistance checks on
  their own (use `ec3-cross-section-resistance` first and reject Class 4);
- tapered, curved, castellated, welded or monosymmetric members;
- biaxial bending (`Mz,Ed != 0`), applied torsional moments (`TEd != 0`),
  destabilising transverse loads applied above the shear centre without an
  explicit `Mcr` solver, and sway-frame global second-order (`P-Delta`)
  analysis;
- Class 4 effective cross-sections (EN 1993-1-5), steel grades outside
  `S235 / S275 / S355`, and country-specific National Annex parameters.

## 2. When to use and when not to use

Use when checking a steel column, beam or beam-column of rolled I/H profile
between defined restraint spacings (`Lcr,y`, `Lcr,z`, `Lcr,T`, `LLT`), after or
together with the cross-section resistance check of `ec3-cross-section-resistance`.

Do not use:

- without also checking cross-section resistance at the critical sections;
- for hollow sections, angles, channels, T-sections or built-up welded girders;
- for cantilevers or transverse loads on the top flange unless an independent,
  verified `Mcr` value (including load-height `C2 * zg`) is supplied;
- for a specific country's National Annex without recording a new basis
  decision and re-verifying (for example the UK National Annex changes the LTB
  buckling curves of clause 6.3.2.3 and sets restrictions that differ from CEN
  recommended defaults).

## 3. Required inputs

- Section nominal dimensions `h, b, tw, tf, r` in `mm` (from
  `ec3-cross-section-resistance/references/rolled_sections.json` or
  `references/torsional_and_warping_properties.json`), plus cross-section class
  (`1`, `2` or `3`) under the governing stress state.
- Steel yield strength `fy` in `MPa` (`235`, `275` or `355`), elastic modulus
  `E = 210000 MPa`, shear modulus `G = 81000 MPa`, partial factor
  `gamma_M1 = 1.0` (CEN recommended).
- Buckling lengths in `mm`:
  - `Lcr,y` — flexural buckling length about major axis `y-y` (in-plane);
  - `Lcr,z` — flexural buckling length about minor axis `z-z` (out-of-plane);
  - `Lcr,T` — torsional buckling length (defaults to `Lcr,z` when end warping
    and twist restraints coincide with lateral restraints);
  - `LLT` — spacing between lateral-torsional restraints of the compression
    flange (`0` when the compression flange is continuously restrained laterally).
- Design actions: `NEd` in `kN` (`>= 0`, compression positive) and maximum
  design major-axis moment `My,Ed` in `kNm` (`>= 0`) within the segment.
- Moment diagram shape descriptor along the relevant unbraced segment:
  - linear end-moment ratio `psi` in `[-1.0, +1.0]` (`psi = M_min / M_max`,
    `+1.0` uniform single-curvature moment, `0.0` one end zero, `-1.0`
    symmetric double curvature), or an explicitly supplied `(C1, kc, Cmy, CmLT)`
    tuple with its documented basis;
  - sway flag (`non_sway` supported; `sway` sets `Cmy = 0.9` only if global
    second-order effects are already included in `My,Ed`).

## 4. Applicable standards and sources

- `EN 1993-1-1:2005` (+AC2:2009), first generation: clauses `3.2.6` (`E`, `G`),
  `6.1` (`gamma_M1 = 1.0`), `6.3.1.1` to `6.3.1.4`, `6.3.2.1` to `6.3.2.3`,
  `6.3.3` and `Annex B` (Tables B.1, B.2, B.3). The licensed standard is the
  normative authority and must be consulted before any result leaves `Draft`.
- Secondary sources used to cross-check equations, CEN recommended parameters
  and worked benchmark values (all link-and-cite, recorded with rights status,
  no protected text/tables/figures reproduced):
  - Steel Alliance (CTICM & SCI), *Steel Buildings in Europe — Multi-Storey
    Steel Buildings, Part 8: Design software – Section Capacity* (2010), Worked
    Examples 1, 2 and 4 (CEN recommended values);
  - SCI Publication P362, *Steel Building Design: Concise Eurocodes* (2009),
    clause 6.3 and Appendix D (noting where P362 prints UK NA overrides so only
    CEN recommended rules are used here);
  - `eurocodeapplied.com` ULS member design NDP reference table and verification
    manual (2026), including comparisons against the *Designers' Guide to
    EN 1993-1-1* (Gardner & Nethercot) and the Brussels 2014 Eurocode workshop
    worked examples ("Design of Members", R. Simões).

## 5. Workflow

1. **Enforce scope and cross-section prerequisite.** Reject unsupported steel
   grades, `tf > 100 mm`, negative actions (`NEd < 0` or `My,Ed < 0`),
   non-positive lengths (`Lcr,y <= 0`, `Lcr,z <= 0`, `LLT < 0`), `psi` outside
   `[-1, 1]`, and `Class 4` cross-sections. Run the cross-section check of
   `ec3-cross-section-resistance` as well; a member never passes if its
   cross-section fails.
2. **Compute geometric, torsional and warping properties.** Compute `A, Iy, Iz,
   Wel,y, Wpl,y` as in `ec3-cross-section-resistance`, then compute `iy, iz, It,
   Iw` by Section 6.1. Verify against `references/torsional_and_warping_properties.json`.
3. **Flexural (and torsional) buckling in compression (`NEd > 0` or needed for
   `N + My`).**
   - Select buckling curves for `y-y` and `z-z` from `h/b` and `tf` (Table 6.2,
     Section 6.2) and look up `alpha` (Table 6.1).
   - Compute `lambda_1`, `lambda_bar_y`, `lambda_bar_z`, reduction factors
     `chi_y`, `chi_z` and resistances `Nb,y,Rd`, `Nb,z,Rd`.
   - When torsional buckling is requested (`check_torsional=True`), compute
     `Ncr,T`, `lambda_bar_T` and `Nb,T,Rd` using the `z-z` buckling curve.
4. **Lateral-torsional buckling in bending (`My,Ed > 0`).**
   - If `LLT == 0`, set `chi_LT = 1.0` and `Mb,Rd = Wy * fy / gamma_M1` (where
     `Wy = Wpl,y` for Class 1 and 2, `Wel,y` for Class 3).
   - Otherwise determine `C1` for the linear end-moment ratio `psi` (or accept
     a validated `Mcr` input), compute `Mcr` (Section 6.3) and
     `lambda_bar_LT = sqrt(Wy * fy / Mcr)`.
   - Select the LTB method stated in the route decision (default: CEN rolled
     section method, clause 6.3.2.3, `lambda_LT,0 = 0.4`, `beta = 0.75`, curve
     `b` for `h/b <= 2` and `c` for `h/b > 2`; optional: general method 6.3.2.2)
     and compute `chi_LT`, `f` (when enabled), `chi_LT,mod` and `Mb,Rd`.
5. **Combined compression and major-axis bending (`NEd > 0` and `My,Ed > 0`).**
   - Compute `Cmy` and `CmLT` from Annex B Table B.3 (Section 6.4).
   - Compute `kyy` and `kzy` from Annex B Tables B.1 / B.2 for the section
     class (`1/2` vs `3`).
   - Evaluate equation (6.61) (in-plane / major-axis check) and equation (6.62)
     (out-of-plane / lateral-torsional interaction check).
6. **Assemble utilisations and verdict.** Record individual utilisations
   (`NEd / Nb,y,Rd`, `NEd / Nb,z,Rd`, `My,Ed / Mb,Rd`, eq. `(6.61)`, eq.
   `(6.62)`), governing check, `PASS` / `FAIL`, active route notes and
   limitations.
7. **Report and verify.** Render the calculation report with the permanent
   verification status at the top and verify against
   `references/worked_examples.json`.

## 6. Equations, units and assumptions

Units at boundaries: lengths in `mm`, areas in `mm2`, `Iy, Iz, It` in `mm4`,
`Iw` in `mm6`, section moduli in `mm3`, moduli and stresses (`E, G, fy`) in
`MPa` (`N/mm2`); forces in `kN` and moments in `kNm` in the output (`1 kN = 10^3 N`,
`1 kNm = 10^6 Nmm`). Material constants: `E = 210000 MPa`, `G = 81000 MPa`,
`gamma_M1 = 1.0`.

Machine-readable curves, constants and expressions are stored in
`references/buckling_curves_and_factors.json`.

### 6.1 Radii of gyration, torsion constant and warping constant

Using `A, Iy, Iz` from `ec3-cross-section-resistance` (including the four root
fillets of radius `r`):

| Quantity | Expression | Unit | Notes |
|---|---|---|---|
| `iy` | `sqrt(Iy / A)` | `mm` | major-axis radius of gyration |
| `iz` | `sqrt(Iz / A)` | `mm` | minor-axis radius of gyration |
| `i0^2` | `iy^2 + iz^2` | `mm2` | polar radius of gyration squared (doubly symmetric: `y0 = z0 = 0`) |
| `D_j` | `((tf + r)^2 + (r + 0.25 tw) tw) / (2 r + tf)` | `mm` | inscribed junction circle diameter (SCI P363 / Kindmann) |
| `alpha_t` | `-0.042 + 0.2204 (tw/tf) + 0.1355 (r/tf) - 0.0865 (r tw / tf^2) - 0.0725 (tw/tf)^2` | `-` | web-flange fillet junction factor for I/H sections |
| `It` | `(2/3) b tf^3 + (1/3) (h - 2 tf) tw^3 + 2 alpha_t D_j^4 - 0.420 tf^4` | `mm4` | St. Venant torsion constant including root fillets |
| `Iw` | `Iz (h - tf)^2 / 4` | `mm6` | warping constant of doubly symmetric I/H section |

Note on `It` and `Iw`: thin-walled `It` without the `2 alpha_t D_j^4` junction
term underestimates `It` of rolled sections by 15 % to 35 %! The junction
formula above agrees with finite-element stock tables within ~1.7 % across
`IPE80..IPE600`, while `Iw = Iz (h - tf)^2 / 4` matches published rolled tables
within ~1.5–3.5 % (and within 0.4 % of the `Iw` values used in `SBE_MS8`).

### 6.2 Flexural and torsional buckling in compression (`6.3.1`, `gamma_M1 = 1.0`)

Imperfection factors `alpha` (`Table 6.1`):

| Curve | `a0` | `a` | `b` | `c` | `d` |
|---|---:|---:|---:|---:|---:|
| `alpha` | `0.13` | `0.21` | `0.34` | `0.49` | `0.76` |

Selection of flexural buckling curve for rolled I/H sections, `S235 / S275 / S355`
(`Table 6.2`):

| Aspect ratio | Flange thickness | Buckling about `y-y` | Buckling about `z-z` |
|---|---|---|---|
| `h / b > 1.2` | `tf <= 40 mm` | `a` | `b` |
| `h / b > 1.2` | `40 mm < tf <= 100 mm` | `b` | `c` |
| `h / b <= 1.2` | `tf <= 100 mm` | `b` | `c` |

Equations (`6.3.1.1` to `6.3.1.4`, Class 1, 2 and 3):

- `lambda_1 = pi * sqrt(E / fy)` (`93.91` for S235, `86.81` for S275, `76.41` for S355)
- `lambda_bar_y = (Lcr,y / iy) / lambda_1`; `lambda_bar_z = (Lcr,z / iz) / lambda_1`
- For torsional buckling of doubly symmetric I/H (`6.3.1.4`):
  - `Ncr,T = (1 / i0^2) * (G * It + pi^2 * E * Iw / Lcr,T^2)` (in `N`)
  - `lambda_bar_T = sqrt(A * fy / Ncr,T)`, using the `z-z` buckling curve.
- Reduction factor `chi` (`6.3.1.2(1)`, eq. `(6.49)`):
  - if `lambda_bar <= 0.2`: `chi = 1.0`
  - else: `Phi = 0.5 * (1 + alpha * (lambda_bar - 0.2) + lambda_bar^2)` and
    `chi = min(1.0, 1 / (Phi + sqrt(Phi^2 - lambda_bar^2)))`
- `Nb,Rd = chi * A * fy / gamma_M1` (divide `N` by `1000` for `kN`).

### 6.3 Lateral-torsional buckling in major-axis bending (`6.3.2`)

Section modulus `Wy`: `Wpl,y` for Class 1 and Class 2; `Wel,y` for Class 3.

**Elastic critical moment `Mcr` for doubly symmetric section with fork supports
under linear end-moment diagram (`-1 <= psi <= 1`, non-destabilising):**

- `C1` factor for linear end-moment ratio `psi`:
  `C1 = min(2.76, sqrt(35 / (10 + 9 psi + 16 psi^2)) )` or the standard
  polynomial/tabular approximation; specifically, the widely used analytical fit
  `C1 = 1.88 - 1.40 psi + 0.52 psi^2` (clamped to `<= 2.70`) or the NCCI
  `SN003a-EN-EU` / `SCI P362 Table 6.4` table (`psi = +1.0 -> 1.00`,
  `+0.75 -> 1.14..1.17`, `+0.50 -> 1.31..1.36`, `+0.25 -> 1.52..1.56`,
  `0.00 -> 1.77`, `-0.25 -> 2.05..2.00`, `-0.50 -> 2.33..2.24`,
  `-0.75 -> 2.57..2.49`, `-1.00 -> 2.55..2.76`). See Route Decision 1.
- `Mcr = C1 * (pi^2 * E * Iz / LLT^2) * sqrt(Iw / Iz + (LLT^2 * G * It) / (pi^2 * E * Iz))` (in `Nmm`).
- `lambda_bar_LT = sqrt(Wy * fy / Mcr)`.

**Rolled-section LTB curves (`6.3.2.3`, CEN recommended defaults):**

- `lambda_bar_LT,0 = 0.4`, `beta = 0.75`.
- Curve selection (`Table 6.5` CEN recommended): rolled I/H with `h / b <= 2.0`
  -> curve `b` (`alpha_LT = 0.34`); `h / b > 2.0` -> curve `c` (`alpha_LT = 0.49`).
- If `lambda_bar_LT <= lambda_bar_LT,0`: `chi_LT = 1.0`, `chi_LT,mod = 1.0`.
- Else:
  - `Phi_LT = 0.5 * (1 + alpha_LT * (lambda_bar_LT - lambda_bar_LT,0) + beta * lambda_bar_LT^2)`
  - `chi_LT = min(1.0, 1 / (Phi_LT + sqrt(Phi_LT^2 - beta * lambda_bar_LT^2)), 1 / lambda_bar_LT^2)`
- Moment-distribution modification (`6.3.2.3(2)`):
  - For linear end-moment diagram (`Table 6.6`): `kc = 1 / (1.33 - 0.33 * psi)`
    (`psi = 1 -> 1.0`, `psi = 0 -> 0.752`, `psi = -1 -> 0.602`; note some guides
    print `0.75` at `psi = 0` and `0.60` at `psi = -1`).
  - `f = min(1.0, 1 - 0.5 * (1 - kc) * (1 - 2.0 * (lambda_bar_LT - 0.8)^2))`
  - `chi_LT,mod = min(1.0, chi_LT / f, 1 / lambda_bar_LT^2)`.
- `Mb,Rd = chi_LT,mod * Wy * fy / gamma_M1` (divide `Nmm` by `10^6` for `kNm`).

**General-case LTB curves (`6.3.2.2`, optional alternative route):**

- `lambda_bar_LT,0 = 0.2`, `beta = 1.0`, `f = 1.0` (no `chi_LT,mod`), curve `a`
  (`alpha_LT = 0.21`) for `h / b <= 2.0` and curve `b` (`alpha_LT = 0.34`) for
  `h / b > 2.0` (`Table 6.4` of EN 1993-1-1).

### 6.4 Combined axial compression and major-axis bending (`6.3.3` + `Annex B`)

For `Mz,Ed = 0`, both interaction checks `(6.61)` and `(6.62)` must be `<= 1.0`:

- `(6.61)` in-plane: `U_661 = NEd / Nb,y,Rd + kyy * (My,Ed / Mb,Rd) <= 1.0`
- `(6.62)` out-of-plane / LTB: `U_662 = NEd / Nb,z,Rd + kzy * (My,Ed / Mb,Rd) <= 1.0`

**Equivalent uniform moment factors (`Annex B, Table B.3`):**

- For a non-sway segment with linear end moments `-1 <= psi <= 1`:
  `Cmy = max(0.4, 0.6 + 0.4 * psi)`, and `CmLT = Cmy` (when laterally braced at
  the same ends; otherwise evaluated on the `LLT` segment, always `>= 0.4`).
- For sway buckling mode: `Cmy = 0.9`.

**Interaction factors for members susceptible to torsional deformations (`I/H`
sections, `Annex B, Table B.1 & B.2`):**

Let `n_y = NEd / Nb,y,Rd` and `n_z = NEd / Nb,z,Rd`:

- **Class 1 and Class 2:**
  - `kyy = Cmy * (1 + min(lambda_bar_y - 0.2, 0.8) * n_y)`
    *(Note: when `lambda_bar_y < 0.2`, `(lambda_bar_y - 0.2)` is slightly
    negative in the literal formula of Table B.1, as shown in SBE_MS8 Worked
    Example 2 where `lambda_bar_y = 0.12` gives `kyy = 0.997 * Cmy`.)*
  - If `lambda_bar_z < 0.4`:
    `kzy = min(0.6 + lambda_bar_z, 1 - (0.1 / (CmLT - 0.25)) * n_z)`
  - If `lambda_bar_z >= 0.4`:
    `kzy = max(1 - (0.1 * lambda_bar_z / (CmLT - 0.25)) * n_z, 1 - (0.1 / (CmLT - 0.25)) * n_z)`
- **Class 3:**
  - `kyy = Cmy * (1 + min(0.6 * lambda_bar_y, 0.6) * n_y)`
  - `kzy = max(1 - (0.05 * lambda_bar_z / (CmLT - 0.25)) * n_z, 1 - (0.05 / (CmLT - 0.25)) * n_z)`

## 7. Route decisions to state

1. **Formula / table for `C1` in `Mcr`:** EN 1993-1-1 does not print a formula
   for `Mcr` after removing old ENV Annex F. State the exact `C1(psi)` source
   used (for example piecewise linear interpolation of `SCI P362 Table 6.4` /
   `SN003a-EN-EU` for end moments, or an explicit `Mcr` / `C1` input) and
   report `C1` and `Mcr` in the calculation notes.
2. **LTB curve method (`6.3.2.3` vs `6.3.2.2`) and factor `f`:** CEN permits
   either the general method (`6.3.2.2`) or the rolled-section method
   (`6.3.2.3`) with `f` (`6.3.2.3(2)`). Default to `6.3.2.3` with `f` enabled
   for rolled I/H sections, allow `use_f=False` or `method="general_6_3_2_2"`
   by explicit option, and state which was applied.
3. **Interaction factor method (`Annex B` vs `Annex A`):** EN 1993-1-1 `6.3.3(5)`
   allows Method 1 (Annex A) or Method 2 (Annex B). This skill specifies Method
   2 (Annex B) and states it in every report.
4. **Cross-section classification under `N + My` for member checks:** classify
   under the actual design `(NEd, My,Ed)` combination for `(6.61)/(6.62)` as in
   `SBE_MS8` Worked Example 2, while pure compression resistance on its own uses
   pure-compression classification. State the class and basis used.

## 8. Reference data and worked example

The folder `references/` next to this file holds generated reference data (built
and verified by
`engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/build_skill_references.py`):

- `buckling_curves_and_factors.json`: Table 6.1 `alpha` factors, Table 6.2
  curve rules, LTB parameters (`6.3.2.2` and `6.3.2.3`), `C1` end-moment table
  and Annex B expressions.
- `torsional_and_warping_properties.json`: computed `iy, iz, It, Iw` and CEN
  buckling curves for the 18 IPE profiles (`IPE80..IPE600`), `HEM500` and
  `HEB320`.
- `worked_examples.json`: four published member benchmarks with intermediate
  and final target values and tolerances.

**Worked example (SBE_MS8 Worked Example 2 — beam-column `N + My`):**
`IPE 450`, `S355` (`fy = 355 MPa`), `Lcr,y = Lcr,z = LLT = 1700 mm`,
`NEd = 127 kN`, `My,Ed = 356 kNm`, uniform moment `psi = 1.0` (`C1 = 1.0`),
Class 1 under combined `N + My`, CEN rolled-section LTB (`6.3.2.3`), Annex B.

| Step | Quantity | Value (SESK nominal geometry) | Published (`SBE_MS8`) |
|---|---|---:|---:|
| 1 | `A`, `Wpl,y` | `9882.1 mm2`, `1701980 mm3` | `9880 mm2`, `1702e3 mm3` |
| 1 | `iy`, `iz` | `184.8 mm`, `41.18 mm` | `185 mm`, `41.2 mm` |
| 1 | `It`, `Iw` | `667.5e3 mm4`, `794.2e9 mm6` | `669e3 mm4`, `791e9 mm6` |
| 2 | `y-y` curve (`h/b = 2.37 > 1.2, tf = 14.6 <= 40`) | curve `a` (`alpha = 0.21`) | curve `a` (`0.21`) |
| 2 | `lambda_bar_y`, `chi_y`, `Nb,y,Rd` | `0.120`, `1.000`, `3508.1 kN` | `0.12`, `1.0`, `3507 kN` |
| 3 | `z-z` curve | curve `b` (`alpha = 0.34`) | curve `b` (`0.34`) |
| 3 | `lambda_bar_z`, `chi_z`, `Nb,z,Rd` | `0.540`, `0.866`, `3037.7 kN` | `0.540`, `0.865`, `3034 kN` |
| 4 | `Mcr` (`C1 = 1.0`), `lambda_bar_LT` | `2736.8 kNm`, `0.470` | `2733 kNm`, `0.470` |
| 4 | LTB curve (`h/b = 2.37 > 2.0`), `chi_LT`, `Mb,Rd` | curve `c` (`0.49`), `0.961`, `580.6 kNm` | curve `c`, `0.961`, `581 kNm` |
| 5 | `Cmy = CmLT`, `kyy`, `kzy` | `1.000`, `0.997`, `0.997` | `1.0`, `0.997`, `0.997` |
| 6 | Eq. `(6.61)` / Eq. `(6.62)` | `0.648` / `0.653` (**PASS**) | `0.647` / `0.653` (**OK**) |

## 9. Expected output structure

```text
src/<package>/
  section.py             cross-section + iy, iz, It, Iw
  classification.py      Table 5.2 classification
  buckling.py            6.3.1 flexural/torsional and 6.3.2 Mcr / LTB resistances
  interaction.py         6.3.3 equations (6.61)/(6.62) and Annex B factors
  member_check.py        scope guard, cross-section + member check orchestration
  report.py              status constants and Markdown calculation report
  cli.py                 CLI (--json, --report, exit codes 0 / 1 / 2)
verification/            independent reference, metadata.json, methodology.md, report
```

## 10. Failure modes and unsupported conditions

- **Omitting root-fillet junction stiffness in `It`:** using `(2 b tf^3 + hw tw^3)/3`
  underpredicts `It` by ~25 %, artificially lowering `Mcr` and failing published
  LTB benchmarks.
- **Mixing UK NA and CEN recommended LTB curves:** applying UK NA curves or
  `lambda_LT,0 = 0.2 / beta = 1.0` while claiming CEN `6.3.2.3` (`0.4 / 0.75`).
- **Forgetting the `Cmy >= 0.4` floor in Annex B Table B.3:** for double-curvature
  bending (`psi < -0.5`), `0.6 + 0.4 * psi` drops below `0.4` unless clamped,
  producing unconservative `kyy` and `CmLT` values (a known defect in commercial
  software documented in `eurocodeapplied` verification notes!).
- **Swapping `Nb,y,Rd` and `Nb,z,Rd` in `n_y` / `n_z`:** `kyy` uses
  `NEd / Nb,y,Rd`, whereas `kzy` uses `NEd / Nb,z,Rd`.
- **Checking member buckling while skipping cross-section resistance:** at short
  unbraced lengths (`chi = 1, chi_LT = 1`), high shear (`VEd > 0.5 Vpl,Rd`) or
  plastic `M-N` reduction (`6.2.9.1`) can fail the cross-section even when
  `(6.61)` is `< 1.0`.
- **Using `Wpl,y` for a Class 3 section in `lambda_bar_LT` and `Mb,Rd`:** Class
  3 must use `Wel,y`.

## 11. Tests, benchmarks and acceptance criteria

- `iy, iz, It, Iw` and curve selections match
  `references/torsional_and_warping_properties.json` within `1e-4`.
- Three-point boundary tests verify:
  - `lambda_bar = 0.2` plateau (`6.3.1.2`);
  - `lambda_bar_LT = 0.4` (`6.3.2.3`) and `0.2` (`6.3.2.2`) plateaus;
  - curve switches at `h / b = 1.2`, `h / b = 2.0` and `tf = 40 mm`;
  - `Cmy` / `CmLT` clamping at `psi = -0.5` (`0.4` floor);
  - `kzy` branch switch at `lambda_bar_z = 0.4` for Class 1/2 sections.
- All four benchmarks in `references/worked_examples.json` (`SBE_MS8` Examples
  1, 2, 4 and `HEB 320` beam-column Example 3) are reproduced within their
  stated tolerances.
- Out-of-scope cases (Class 4, `Mz,Ed != 0`, `TEd != 0`, tension, unsupported
  grades, `psi` outside `[-1, 1]`) raise `ValueError`.
- Engineering verification against the licensed `EN 1993-1-1:2005` text and
  independent 3D eigenvalue / nonlinear FEM buckling benchmarks is recorded
  before the status leaves `Draft`.

## 12. References and versioning

- `EN 1993-1-1:2005` (+AC2:2009), clauses `6.3.1`, `6.3.2`, `6.3.3`, `Annex B`.
- Steel Alliance `SBE_MS8` (2010); SCI `P362` (2009); `eurocodeapplied.com`
  member ULS verification record (2026).
- Benchmark and reference generator:
  `engineering-library/benchmarks/en1993-1-1/member-stability-rolled-ih/`.
- Companion skill: `ec3-cross-section-resistance`.
- Skill version: 1.0.0, 2026-12-27.
