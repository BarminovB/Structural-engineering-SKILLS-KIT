# Methodology — IPE300 cross-section classification

## 1. Design basis

- Standard: EN 1993-1-1:2005+A1:2014, first generation.
- Classification: §5.5 and Table 5.2.
- Section: hot-rolled IPE300, steel grade S235, fy = 235 MPa.
- No country-specific National Annex parameter is used for the basic Table 5.2 limits in this benchmark.
- The benchmark is limited to pure major-axis bending and pure uniform axial compression.

The licensed standard remains the normative authority. Manufacturer catalogues are used only to establish nominal IPE300 dimensions.

### Secondary corroboration and edition comparison

EurocodeApplied's IPE profile table states that its design aid is based on EN 1993-1-1:2005+AC2:2009. Its IPE300 / S235 row reports web Class 1 in pure bending, web Class 2 in pure uniform compression, and flange Class 1. Its explanatory notes reproduce the Table 5.2 limits used here (33/38/42ε for an internal part in uniform compression; 72/83/124ε in pure bending; 9/10/14ε for an outstand flange).

The benchmark basis remains EN 1993-1-1:2005+A1:2014. The comparison is deliberately limited to the Table 5.2 classification limits and the stated IPE300 classifications; it does not assert that the two consolidated editions are identical in all clauses. The 2009 corrigendum's listed change to §5.5.2(2) updates a cross-reference from EN 1993-1-5 §5.2.2 to §4.4, while the reproduced Table 5.2 limits in the 2005+A1:2014 text match the values above. EurocodeApplied is therefore treated as an independent secondary corroboration, not as the normative source or a substitute for the licensed standard.

Source: https://eurocodeapplied.com/design/en1993/ipe-hea-heb-hem-design-properties
Corrigendum reference: https://cdn.standards.iteh.ai/samples/32647/038c28ee04cf4901ac26c7b02c557f72/SIST-EN-1993-1-1-2005-AC-2009.pdf

## 2. Section geometry

Independent manufacturer catalogues give:

h = 300 mm; b = 150 mm; tw = 7.1 mm; tf = 10.7 mm; r = 15 mm.

For a rolled I-section:

c_web = h - 2 tf - 2 r
      = 300 - 2(10.7) - 2(15)
      = 248.6 mm

c_flange = (b - tw - 2 r)/2
         = (150 - 7.1 - 30)/2
         = 56.45 mm

Ratios:

c_web/tw = 248.6/7.1 = 35.014084507042256

c_flange/tf = 56.45/10.7 = 5.27570093457944

Material factor:

epsilon = sqrt(235/fy) = sqrt(235/235) = 1.0

## 3. Pure major-axis bending

For a doubly symmetric I-section under pure major-axis bending:
- web stress ratio psi = -1;
- compressed fraction alpha = 0.5;
- web is an internal compression part;
- compressed flange outstand is uniformly compressed.

From Table 5.2, the internal web limits for pure bending are:

Class 1: c/t <= 72 epsilon
Class 2: c/t <= 83 epsilon
Class 3: c/t <= 124 epsilon

Since 35.0141 <= 72, the web is Class 1.

For the uniformly compressed flange outstand:

Class 1: c/t <= 9 epsilon
Class 2: c/t <= 10 epsilon
Class 3: c/t <= 14 epsilon

Since 5.27570 <= 9, the flange is Class 1.

The governing section class is the highest (least favourable) class of its compression parts: Class 1.

## 4. Pure uniform axial compression

For pure axial compression, the elastic stress is uniform over the cross-section. The web and flange are both under uniform compression:
- web: psi = 1, alpha = 1;
- flange outstand: uniform compression.

For an internal part under uniform compression, Table 5.2 limits are:

Class 1: c/t <= 33 epsilon
Class 2: c/t <= 38 epsilon
Class 3: c/t <= 42 epsilon

The web ratio is 35.0141, therefore:

33 < 35.0141 <= 38

The web is Class 2.

The flange ratio 5.27570 <= 9, so the flange is Class 1.

The governing section class is Class 2.

This classification does not depend on whether the applied compressive force is 100 kN or 800 kN, provided the section is subject only to uniform axial compression and the same material/geometry apply. The two force levels are included as a diagnostic invariance check.

## 5. Pure-compression invariance diagnostic

The pinned EurocodePy v2027.1.0 implementation derives the web's plastic compressed fraction in `web_alpha_psi` from the applied axial force and web resistance parameters, then bounds the result to the interval from zero to one. See the upstream [`web_alpha_psi` implementation](https://github.com/pcachim/eurocodepy/blob/4c71b52b78f148bd110cd98d281c27e23c35e826/src/eurocodepy/ec3/classification.py) for the exact implementation.

Its own function documentation states that pure compression gives `alpha = 1` and `psi = 1`. For the load case `M_Ed = 0`, the elastic stress ratio is indeed `psi = 1`; however, the implementation makes `alpha` depend on the magnitude of the total axial force. With the IPE300 web dimensions and S235, it gives approximately:

| NEd (kN) | Source-calculated alpha before clamp | Expected alpha for uniform compression |
|---:|---:|---:|
| 1 | 0.501205 | 1.0 |
| 10 | 0.512054 | 1.0 |
| 100 | 0.620543 | 1.0 |
| 300 | 0.861574 | 1.0 |
| 800 | 1.464… (clamped to 1.0) | 1.0 |
| 1500 | 2.308… (clamped to 1.0) | 1.0 |

The test sweep therefore uses NEd = 1, 10, 100, 300, 800 and 1500 kN, always with MEd = 0. The expected web class and section class remain Class 2 for all six positive compression forces. The low-force cases are marked strict xfail against the pinned release; the two high-force controls are expected to pass. A strict xfail will become an XPASS failure if a future package release fixes the behavior, forcing the diagnostic to be re-evaluated.

This is a source-level discrepancy against the documented function contract and the uniform-compression stress state. It is not silently corrected in the reference implementation and is not an accepted design result.

## 6. Independent second-section corroboration — IPE500 S235

Steel Alliance, *Multi-Storey Steel Buildings, Part 8: Design Software — Section Capacity*, Worked Example 4 (hosted by SteelConstruction.info), classifies an IPE500 in pure compression:
- h = 500 mm; b = 200 mm; tw = 10.2 mm; tf = 16 mm; r = 21 mm;
- c_web = 426 mm and c_web/tw = 41.8 (reported);
- c_flange = 73.9 mm and c_flange/tf = 4.6 (reported);
- web Class 3, flange Class 1, section Class 3.

The independently recalculated ratios are 41.7647058824 and 4.61875. For S235, the uniform-compression web limits are 33ε / 38ε / 42ε, so 38 < 41.7647 ≤ 42 gives Class 3. The flange is below 9ε and is Class 1. This second geometry corroborates that pure uniform compression must be classified using the uniform-compression row of Table 5.2, independent of the magnitude of a positive axial force.

A diagnostic package call at NEd = 100 kN and MEd = 0 returns alpha_web = 0.5489657455, psi = 1.0 and Class 1, instead of alpha = 1.0 and Class 3. A strict xfail and an output-signature test have been added. This is a second, independent geometry/source comparison, not a second normative standard interpretation.

Source: https://steelconstruction.info/upload/Wiki-Files/8/8f/SBE_MS8.pdf#page=32

## 7. Methodology caveat for combined N+M

SCI Advisory Desk AD 407 (May 2017) explains that EN 1993-1-1 does not prescribe one calculation route for α and ψ in Table 5.2 for webs under combined bending and compression. It describes different approaches used in Europe and references SCI P362, Gardner & Nethercot, and ECCS guidance. Consequently:
- this benchmark is restricted to pure bending and pure uniform compression; it does not select or validate a combined N+My method;
- future combined-load benchmarks must state the chosen α/ψ methodology, jurisdiction, National Annex or design-guide basis, and exact source edition;
- do not combine α from one method with ψ from another;
- the EurocodePy pure-compression branch is assessed against its own documented contract (pure compression: α=1, ψ=1) and the uniform-compression stress state, not against AD 407's combined-load procedure.

AD 407: https://steelconstruction.info/upload/Wiki-Files/a/ad/AD-407.pdf

## 8. Scope exclusions

- No combined axial compression and bending.
- No minor-axis bending.
- No Class 4 effective properties under EN 1993-1-5.
- No welded sections, RHS/SHS, CHS, angles, or built-up sections.
- No National Annex deviations.
- No second-generation EN 1993-1-1.
