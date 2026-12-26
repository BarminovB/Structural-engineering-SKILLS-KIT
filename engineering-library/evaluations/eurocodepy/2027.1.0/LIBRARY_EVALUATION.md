> **Decision:** EurocodePy v2027.1.0 is rejected for SESK. Do not use it as a dependency, import its calculation functions, adapt its source code, or rely on its outputs in SESK applications. The test and benchmark evidence below is retained solely for traceability. The rejection does not imply that every function in every release is defective; it is a project-level decision not to take this dependency.

# EurocodePy 2027.1.0 — Historical Rejection Record

**Evaluation date:** 2026-12-26  
**Status: REJECTED — not to be used or integrated in SESK**  
**Review type:** Public source, release metadata, documentation and test-structure inspection  
**Execution status:** Upstream test suite executed on Python 3.12.16; two SESK defect probes reproduced as expected failures; no independent engineering benchmarks have been run.  
**SESK decision date:** 2026-12-26  
**Engineering approval:** None  
**Record purpose:** Preserve the evidence behind the rejection; this is not an active evaluation or a request for further qualification.

## 1. Exact artifact reviewed

| Field | Value |
|---|---|
| Project | [pcachim/eurocodepy](https://github.com/pcachim/eurocodepy) |
| Release | [v2027.1.0](https://github.com/pcachim/eurocodepy/releases/tag/v2027.1.0) |
| Release date | 2026-12-07 |
| Tag commit | `4c71b52b78f148bd110cd98d281c27e23c35e826` |
| PyPI | [eurocodepy 2027.1.0](https://pypi.org/project/eurocodepy/2027.1.0/) |
| Python requirement | `>=3.12` |
| Reproducibility | Audit is pinned to the release tag, not the moving default branch |

The current default branch's `pyproject.toml` reports a development version different from the latest published release. Do not mix branch-head findings with this release evaluation. Re-audit when selecting another release.

## 2. License and provenance

### 2.1 Release-level declaration

For tag `v2027.1.0`:
- `pyproject.toml` declares `LGPL-3.0-or-later`.
- `LICENSE.md` identifies the library license as LGPLv3.
- The changelog states that versions through 2026.7.28 were MIT-licensed and that the package moved to LGPL-3.0-or-later from 2027.0.0.

The GitHub repository page's automated license presentation identifies GPL-3.0 material. The repository also contains `COPYING`, which includes the GPLv3 text incorporated by the LGPLv3 license. This alone does not establish that the package is GPL-only.

### 2.2 File-level notice inconsistency

Several inspected source files still carry `SPDX-License-Identifier: MIT`, including:
- `src/eurocodepy/ec1/__init__.py`
- `src/eurocodepy/ec1/combos.py`
- `src/eurocodepy/ec1/wind/coefficients.py`
- `src/eurocodepy/ec2/__init__.py`
- `src/eurocodepy/ec3/__init__.py`

This creates a package-level versus file-level licensing question. It may reflect legacy file headers, but that cannot be assumed. The exact rights and obligations should be clarified with the maintainer or qualified legal review before copying source, redistributing binaries, modifying the package, or embedding it in a commercial deliverable.

**License conclusion:** release-level license declaration is identifiable as LGPL-3.0-or-later; file-level notices remain unresolved. No commercial-use approval is granted by this engineering evaluation.

Sources:
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/pyproject.toml
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/LICENSE.md
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/CHANGELOG.md

## 3. Functional scope found in v2027.1.0

| Area | Observed capability | Important boundary |
|---|---|---|
| EN 1990 / EC1 | Load types and combinations; selected action factors; wind pressure and rectangular-building pressure coefficients; snow shape coefficients and roof arrangements | Combination logic and National Annex factors still require separate verification. Wind pressure coefficients are not a general wind model for all structural forms. |
| EN 1992-1-1:2004 | Concrete, reinforcement and prestressing materials; selected creep and shrinkage functions | No member ULS/SLS checks in this release. |
| EN 1992-1-1:2023 | Selected material properties, partial factors and time-dependent functions | Partial coverage only; no complete beam/column design workflow. |
| EN 1993-1-1 | Steel materials, profile catalogue, section classification and Class 4 effective properties for supported cases | Not a complete member design engine. Do not infer buckling, LTB or beam-column interaction coverage. |
| EN 1993-1-8 | Bolted/pinned connection-related components and resistance functions | Each connection failure mode and detail needs its own audit and benchmarks. |
| EN 1995 | Timber material data and design values | No complete timber member design workflow in this release. |
| EN 1997 | Soil material/parameter building blocks | Not a complete geotechnical design package. |
| EN 1998-1 | Elastic and design response spectra | Spectrum parameter and National Annex coverage must be verified for each intended country. |
| Utilities | Section data, section properties, stress utilities, units and calculation reports | Unit abstractions do not automatically enforce conversion at every calculation boundary. |

### 3.1 Explicit removal of member design

The v2027.1.0 changelog states that member design checks were removed. The removed scope includes EC2 ULS/SLS checks, crack-width and deflection checks, EC3 member checks, EC5 member checks, and selected EC7 checks.

Therefore, the package must **not** be selected as the principal calculation engine for:
- RC beam/column ULS and SLS design;
- EC2 crack width and deflection design;
- EC3 member buckling, LTB and general beam-column interaction;
- a complete EC5 timber member design workflow.

This is a release-specific scope statement, not a judgement about older releases or future versions.

Source:
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/CHANGELOG.md

## 4. Standards editions and National Annex coverage

### 4.1 Editions

The documentation identifies:
- EC2 material functionality for EN 1992-1-1:2004 and selected EN 1992-1-1:2023 functionality;
- EC3 section classification against EN 1993-1-1:2005 and connection-related functionality against EN 1993-1-8;
- EC5 material functionality for EN 1995-1-1:2004 and 2025.

This is not equivalent to full first- and second-generation Eurocode coverage. Every function must be mapped to its actual edition and clause before use.

### 4.2 National Annexes

The v2027.1.0 source tree contains one bundled country file under `data/national_annexes`: `PT.json`.

The package supports registering custom annex data and uses recommended Eurocode values where an annex does not provide an override. This is an extensibility mechanism, not evidence that the package includes or validates the EU-27 National Annexes.

Additional limitations observed in documentation:
- Thermal parameters are available only for Portugal.
- Documentation notes that Portuguese EN 1992-1-1:2023 National Annex parameters are not yet included.

**SESK implication:** do not use the package's generic annex interface as a substitute for a country-by-country NDP database. SESK must maintain its own explicit coverage matrix and reject unsupported country/edition combinations.

Sources:
- https://github.com/pcachim/eurocodepy/tree/v2027.1.0/src/eurocodepy/data/national_annexes
- https://pcachim.github.io/eurocodepy/reference/eurocodepy/annex/
- https://pcachim.github.io/eurocodepy/

## 5. Units and API integration risks

The documentation states that calculation functions accept numeric values and that the caller is responsible for supplying consistent units. The `UnitSystem` objects are described as references and are not yet used to automatically convert inputs.

The documented conventions also vary by module. For example, EC2 strengths are in MPa, EC2 time-dependent calculations use notional size in mm and ages in days, while EC3 profile catalogue dimensions and properties use cm-based units and some connection inputs use mm, kN and kNm.

**SESK requirement:** any adapter must define explicit typed input/output units, convert at the boundary, reject ambiguous inputs, and record normalized units in calculation provenance. Do not pass bare numbers through the adapter without a documented unit contract.

Source:
- https://pcachim.github.io/eurocodepy/explanation/
- https://pcachim.github.io/eurocodepy/modules/ec2/
- https://pcachim.github.io/eurocodepy/modules/ec3/

## 6. Tests and validation evidence

### 6.1 Executed test run — 2026-12-26

The exact release tag was cloned in GitHub Actions and the checkout was checked against commit `4c71b52b78f148bd110cd98d281c27e23c35e826`.

Environment:
- Runner: Ubuntu 24.04
- Python: 3.12.16
- Installation: editable install from the pinned source with the declared `[test]` extra
- Test command: `python -m pytest -q tests`

**Result: 349 passed in 3.16 seconds.**

The SESK diagnostic probes were then run against the installed package:
- `LoadType.__str__` symbolic-string probe: XFAIL as expected.
- `LoadType.from_string("PERMANENT")` probe: XFAIL as expected.
- Result: **2 xfailed in 0.19 seconds**. Both tests use `xfail(strict=True)`, so a future fix will produce XPASS and fail the audit until the finding is reviewed.

GitHub Actions run:
https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51984124912

The run logs and dependency snapshot are retained in the workflow artifact:
`eurocodepy-2027.1.0-python312-audit` (artifact ID `17926013378`, 30-day retention).

The initial workflow attempt failed before package installation because the pip cache setting expected a dependency file in the SESK repository. That workflow configuration was removed; the corrected run completed successfully. No upstream source files were changed.

**Interpretation:** all 349 tests in the package's own suite pass in this environment. This is useful regression evidence, but it does not establish that the package's engineering calculations are correct. The two known API defects remain reproducible. At the time of this initial upstream test run, no SESK independent engineering benchmark had yet been executed; see §§6.4–6.5 for subsequent benchmark work.

### 6.2 Repository test structure

The v2027.1.0 tag contains 27 pytest test modules. The inspected tests include:
- EC1 load combination evaluation;
- wind pressure coefficients and zone geometry;
- snow and thermal functions;
- EC2 2023 material factors and properties;
- EC3 section classification and Class 4 effective properties;
- National Annex registration and database patching;
- unit handling, reports, imports and documentation examples.

This is evidence that tests exist, not evidence that the test suite passes or that the calculations are correct. The suite has not been executed as part of this review.

### 6.3 Validation scripts

The release contains separate validation scripts and Markdown reports for selected actions and seismic-spectrum calculations. The validation index describes 22 comparisons: 11 action-related and 11 seismic-related.

However, the validation report claims that `ec1.snow` is empty. This conflicts with the same release's source tree, which contains snow calculation functions, and with `tests/test_snow_thermal.py`. The report is therefore stale or internally inconsistent and must not be relied on as a complete description of the release.

The validation scripts also do not establish validation of the removed member-design modules.

Sources:
- https://github.com/pcachim/eurocodepy/tree/v2027.1.0/tests
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/validation/eurocodepy_validation.md
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/validation/validation_actions.md

### 6.4 Independent benchmark — EN 1991-1-4 peak velocity pressure

A separate SESK benchmark was added at `engineering-library/benchmarks/en1991-1-4/peak-velocity-pressure-terrain-iii/`.

- Basis: EN 1991-1-4:2005+A1:2010, first generation, CEN recommended procedure; no National Annex override.
- Case: terrain category III, z = 15 m, vb = 26 m/s, flat terrain, recommended kI = 1.0 and rho = 1.25 kg/m³.
- Independent result: qp = 836.7231081326404 N/m².
- Comparison: EurocodePy c_r, I_v, v_m and q_p functions compared against a separate SESK implementation.
- Boundary tests: z = 1.0 m, 4.999 m and 5.0 m verify the z_min branch.
- CI: 6 passed in 0.25 s on Python 3.12.16, exact source commit pinned.
- Run: https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51984969679.

**Interpretation:** this is evidence for one narrow first-generation function scope only. It does not validate any National Annex, the second-generation standard, or wind actions generally. Independent engineering verification is still required before marking the benchmark Verified or approving the package function.


### 6.5 Independent benchmark — EN 1993-1-1 IPE300 classification

A separate SESK benchmark was added at `engineering-library/benchmarks/en1993-1-1/cross-section-classification-ipe300-s235/`.

- Basis: EN 1993-1-1:2005+A1:2014, first generation, §5.5 and Table 5.2.
- Section: IPE300, S235. Nominal dimensions are corroborated by British Steel and ArcelorMittal product catalogues.
- Independent geometry: c_web = 248.6 mm; c_flange = 56.45 mm; c_web/tw = 35.0141; c_flange/tf = 5.27570.
- Expected pure major-axis bending: web Class 1, flange Class 1, section Class 1. EurocodePy agrees.
- Expected pure uniform compression: web Class 2, flange Class 1, section Class 2.
- Initial CI: 20 passed, 1 strict xfailed in 0.29 s on Python 3.12.16; exact EurocodePy source commit pinned.
- Expanded IPE300 pure-compression sweep: 22 passed, 4 strict xfailed on Python 3.12.16; exact EurocodePy source commit pinned.
- IPE500 secondary worked-example comparison added: latest suite 24 passed, 5 strict xfailed.
- Latest run: https://github.com/BarminovB/Structural-engineering-SKILLS-KIT/actions/runs/51989740509.
- IPE500 S235 source example expects web Class 3, flange Class 1, section Class 3 in pure compression. At NEd=100 kN, MEd=0 the pinned package returns web/section Class 1 with alpha=0.548966; the independent expectation is alpha=1 and Class 3.
- A later test-signature cleanup caused pytest collection failure in run 51988744977 (parameter-name/tuple-arity mismatch); the test file was restored to the exact passing sweep revision. This was a test-harness configuration error, not a package calculation result.

**Probable defect identified and expanded:** the pinned source derives the web's plastic compressed fraction in `web_alpha_psi` from the applied axial force and the web resistance parameters and bounds the result to the interval from zero to one, while the same function's docstring states that pure compression gives `alpha = 1` and `psi = 1`. With MEd = 0, the expanded sweep tests NEd = 1, 10, 100, 300, 800 and 1500 kN. The four lower values produce alpha below 1.0 and fail the independent expectation (strict xfail); the 800 and 1500 kN controls clamp alpha to 1.0 and pass. The independent Table 5.2 class remains Class 2 throughout because 33 < c/t = 35.014 < 38.

EurocodeApplied's IPE300/S235 table independently reports web Class 1 in pure bending, web Class 2 in pure uniform compression, and flange Class 1. Its stated basis is EN 1993-1-1:2005+AC2:2009, while this benchmark uses 2005+A1:2014; it is used only as secondary corroboration of the matching Table 5.2 limits and pure-stress-state classes, not as the normative basis.

This is a probable source-level defect against the pure-compression contract, pending independent engineering verification and maintainer clarification. Do not approve the classification function.

## 7. Static API issue identified

In `src/eurocodepy/ec1/combos.py`, the `LoadType` enum has integer values (0 through 8), but:
- `__str__` returns `self.value`, which is an integer rather than a string;
- `from_string(value: str)` calls `cls(value)`, which will not resolve symbolic names such as `"PERMANENT"` against integer enum values.

The issue was reproduced against the pinned package in the Python 3.12 CI environment. Two SESK diagnostic probes use strict xfail so a future fix triggers review. Treat this as a reproduced API defect, not merely a source-level suspicion.

Required regression cases:
- `str(LoadType.PERMANENT)` returns a valid string;
- `LoadType.from_string("PERMANENT")` resolves correctly, or the method is renamed/documented to accept numeric values;
- invalid values raise a deliberate, documented exception.

Source:
- https://github.com/pcachim/eurocodepy/blob/v2027.1.0/src/eurocodepy/ec1/combos.py

## 8. Packaging and maintenance observations

The release requires Python `>=3.12`. Its `pyproject.toml` lists plotting, documentation and notebook-related packages among mandatory project dependencies, including MkDocs-related packages, Plotly, Seaborn, Marimo and PyZMQ.

This may make a minimal calculation-only installation heavier than necessary. It is not a correctness defect, but it is relevant to deployment, reproducibility and dependency management. Verify the actual resolved environment before adopting the package.

## 9. SESK integration decision

**Decision: rejected for SESK — not to be used or integrated.** The decision is recorded at the top of this file and in `engineering-library/registry.json`.

The source review found the package unsuitable as a general calculation backend and identified the following narrow components as the only ones that could have been considered further, each subject to independent benchmarks:
1. EC1 wind pressure and rectangular-building wall/flat-roof coefficients.
2. EC1 snow shape coefficients and selected roof arrangements.
3. EC1 load-combination building blocks.
4. EC2 material properties and selected creep/shrinkage functions.
5. EC3 section classification for supported section types.
6. EC8 response-spectrum functions.
7. Selected material and section catalogue data.

None of these components was benchmarked to a verified state, and none is adopted. The package is not relied on for the excluded member-design workflows or for broad National Annex coverage.

For any future candidate package, integration would have to go through a SESK adapter, not direct application imports. The adapter must pin the exact package version, normalize units, expose only reviewed functions, preserve provenance, and fail closed for unsupported scope.

## 10. Verification work status

The package is rejected, so no further qualification work is planned. The status of each item that was on the list before the decision:

1. **Resolve license notices:** not pursued. The package-level LGPL declaration and the retained per-file MIT SPDX headers remain unresolved.
2. **Reproduce the LoadType API issue:** completed; see §7. Both probes reproduce as strict xfails.
3. **Completed — narrow EC1 wind-pressure benchmark:** see §6.4. CI passed; engineering verification remains pending and is not being pursued for this package.
4. **Completed — EC3 IPE300 classification benchmark:** see §6.5. CI passed with strict xfails that record the probable low-force pure-compression defect; no maintainer clarification is being sought.
5. **Choose one EC2 time-dependent benchmark:** not pursued.
6. **Run the package test suite in a clean Python 3.12 environment:** completed; see §6.1 (349 passed, with a dependency snapshot in the run artifact).
7. **Decide separately for each function whether to integrate, wrap, extend, or reject:** superseded by the project-level rejection.

Two narrow engineering benchmarks have passed CI, both pending engineering verification; the EC3 classification benchmark also exposes a probable pure-compression defect. No package scope is Verified or Approved, and none will be: the package is rejected for SESK.
