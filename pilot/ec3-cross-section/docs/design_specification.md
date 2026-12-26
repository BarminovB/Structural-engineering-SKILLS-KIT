# Design Specification: EC3 cross-section resistance pilot

**Version:** 0.1.0  
**Date:** 2026-12-27  
**Status:** Draft

## 1. Purpose

Provide a small, fully traceable calculation package for the cross-section
resistance of rolled I and H sections to EN 1993-1-1:2005, and a verification
package that makes every step checkable. The pilot exists to test whether the
Skills Kit method produces maintainable and independently verifiable
engineering software; it is not a design tool.

## 2. Users and use

A structural engineer or an AI coding agent uses the package to check one
cross-section for a given set of design actions and to obtain a calculation
report. The report states the section properties, the classification, each
resistance, each utilisation and the governing check.

## 3. Functional requirements

| ID | Requirement |
|---|---|
| FR-1 | Compute section properties (A, Iy, Iz, Wel,y, Wpl,y, Wel,z, Wpl,z, Av,z, Aw) from nominal dimensions h, b, tw, tf, r. |
| FR-2 | Classify the web, the compression flange and the section to clause 5.5 and Table 5.2 for pure bending, pure compression, and bending with axial compression. |
| FR-3 | Compute Npl,Rd, Mc,y,Rd and Vpl,z,Rd for the classified section. |
| FR-4 | Where VEd exceeds 0.5 Vpl,Rd, reduce the moment resistance (6.2.8(5)) and the axial resistance (6.2.10(3)). |
| FR-5 | For Class 1 and 2 sections, reduce the moment resistance for the axial force where 6.2.9.1(4) does not permit it to be neglected, using 6.2.9.1(5). |
| FR-6 | For Class 3 sections, check the combined stress NEd/A + My,Ed/Wel,y against fy/gamma_M0 (6.2.9.2). |
| FR-7 | Report the utilisation of each check, the governing check and pass or fail. |
| FR-8 | Reject input outside the scope with a clear error and a non-zero exit code. |
| FR-9 | Produce a calculation report in Markdown that lists inputs, properties, classification, resistances, utilisations, notes and limitations. |

## 4. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 | No runtime dependency outside the Python standard library. |
| NFR-2 | Deterministic results; no network access; no global state. |
| NFR-3 | Units are fixed and stated in every function: mm, mm2, mm3, MPa at the boundary, kN and kNm in the result. |
| NFR-4 | Each formula carries its clause reference; the methodology document states the source of every transcribed value. |
| NFR-5 | Invalid or out-of-scope input raises `ValueError`; the CLI does not print a traceback. |
| NFR-6 | Python 3.10 or later. |

## 5. Inputs and outputs

Input (JSON file):

```json
{
  "section": {"name": "IPE300", "h": 300.0, "b": 150.0, "tw": 7.1, "tf": 10.7, "r": 15.0},
  "fy": 235.0,
  "actions": {"N_Ed_kN": 0.0, "M_y_Ed_kNm": 100.0, "V_z_Ed_kN": 0.0}
}
```

`actions` may be omitted; each action defaults to zero. Compression and
sagging moment are positive.

Output: a `CheckResult` with the properties, classification, resistances,
utilisations, governing check, status and notes; a Markdown report; or the
same result as JSON.

## 6. Architecture

| Module | Responsibility |
|---|---|
| `section.py` | nominal dimensions, clear widths, section properties |
| `classification.py` | Table 5.2 limits and classification |
| `resistance.py` | resistance formulas of clauses 6.2.4 to 6.2.10 |
| `check.py` | scope control, sequence of checks, utilisation, status |
| `report.py` | Markdown report |
| `cli.py` | input parsing, output, exit codes |

Dependencies run in one direction: `cli` and `report` depend on `check`,
`check` on `classification` and `resistance`, and those on `section`. No
module imports a candidate third-party package.

## 7. Design basis and route decisions

- EN 1993-1-1:2005, first generation, CEN recommended values, no National Annex.
- gamma_M0 = 1.0; eta = 1.2 for the shear area.
- The standard does not prescribe a single route for the web under combined
  bending and compression. The pilot applies the alpha and psi formulas
  printed with Table 5.2 and treats a web with NEd at or above fy c tw as
  fully compressed. See [verification/methodology.md](../verification/methodology.md).
- For bending with shear and axial force the standard gives no explicit
  expression for the axial resistance reduced for shear. The pilot follows the
  published reference example recorded in the verification metadata.

## 8. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-1 | All tests pass on Python 3.12 in continuous integration. |
| AC-2 | Section properties agree with numerical integration within 0.01 % for IPE300, IPE450, IPE500 and HEM500. |
| AC-3 | Section properties agree with the published profile table within 0.1 %. |
| AC-4 | Classification reproduces the published classes for IPE300 S235, IPE500 S235, IPE500 S355 and IPE450 S355 under the published actions. |
| AC-5 | The published bending, shear and axial force benchmark (HEM500 S235) is reproduced within 0.2 % for every resistance and utilisation. |
| AC-6 | Out-of-scope input is rejected in every case listed in the README. |
| AC-7 | The report contains the limitations section and states that the result is not approved for design use. |
| AC-8 | Engineering verification of the transcribed standard values is recorded before the status leaves Draft. |

## 9. Verification plan

1. Independent reference for the geometry by numerical integration.
2. Comparison with published section tables.
3. Comparison with published classification results.
4. Comparison with published resistance values, including a complete
   bending, shear and axial force benchmark.
5. Boundary tests for every class limit.
6. Scope tests for rejected input.
7. Command-line tests for exit codes and output.
8. Engineering review of the transcribed Table 5.2 limits and the route
   decisions against the licensed standard.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Transcribed Table 5.2 values or clause formulas are wrong | Secondary sources recorded; independent published comparisons; engineering review required before approval (AC-8). |
| Route for combined bending and compression differs from the reviewer's practice | Route stated in the methodology and reported in the notes of every affected result. |
| Section property model disagrees with the product standard for unusual sections | Limited to rolled I and H sections; checked against numerical integration and published tables. |
| Scope creep towards member design | Out-of-scope input is rejected; new scope requires a new decision. |
