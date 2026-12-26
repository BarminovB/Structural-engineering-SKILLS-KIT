# Preliminary Python Engineering Library Screening

**Review date:** 2026-12-26  
**Status:** Preliminary screening only — no package is approved for engineering design use.

This document prioritizes candidates for deeper source-code and benchmark audits. It is not a full technical review.

**Screening outcome (2026-12-26):** EurocodePy was rejected for SESK after the scoped evaluation and the independent benchmarks; it is retained as historical evidence only. The other three packages remain candidates.

## 1. Summary

| Package | Initial role | License / provenance note | Initial assessment | Next action |
|---|---|---|---|---|
| [eurocodepy](https://github.com/pcachim/eurocodepy) | Eurocode-oriented building blocks: materials, actions, spectra, section utilities | Release v2027.1.0 declares LGPL-3.0-or-later. Some source files retain SPDX MIT headers; see scoped evaluation. | Rejected for SESK; not a complete member-design engine and not broad EU National Annex coverage | None — do not use or integrate; see the evaluation record |
| [concreteproperties](https://github.com/robbievanleeuwen/concrete-properties) | Reinforced-concrete cross-section analysis: gross/cracked/ultimate properties, moment-curvature, interaction diagrams | MIT reported by project documentation and PyPI; exact release still to be checked | Candidate for section-analysis backend; not a complete EC2 member design workflow | Audit material models, strain compatibility, solver, tests, and EC2-specific scope |
| [PyNiteFEA](https://github.com/JWock82/Pynite) | 3D structural finite-element analysis | MIT reported by project metadata; exact release still to be checked | Candidate analysis backend; design-code checks are a separate concern | Audit element formulation, stability/P-Delta implementation, releases, tests, load combinations, convergence and limitations |
| [sectionproperties](https://github.com/robbievanleeuwen/sectionproperties) | Cross-section finite-element analysis and section properties | MIT reported by project documentation and PyPI; exact release still to be checked | Candidate for section-property calculations; not a member design code engine | Audit warping/torsion, material assignment, meshing, solver validation and supported section types |

## 2. EurocodePy — rejected after the scoped audit

A scoped source-level review has been performed against the immutable Git tag **v2027.1.0**, commit **4c71b52b78f148bd110cd98d281c27e23c35e826**.

EurocodePy is rejected for SESK and is not a candidate. The observations below record what the review of the pinned release found before the decision; they are kept as the basis of the rejection. The reviewed release contains EC1 actions, selected EC2 material and time-dependent functions, EC3 section classification and connection-related components, EC8 spectra, section data, and reporting utilities. Member design checks were removed in v2027.1.0.

Important constraints identified:
- The bundled National Annex directory contains only PT.json. The ability to register a custom annex is not evidence that the package supplies the EU-27 National Annexes.
- EC2 2004/2023 support is partial and must be mapped function-by-function. The reviewed release does not provide EC2 member ULS/SLS design checks.
- EC3 support includes materials, profiles, section classification and connection-related components, but not a complete member design workflow such as general column buckling, LTB and beam-column interaction checks.
- Unit systems are not automatically enforced or converted by calculation functions; callers must supply consistent units.
- The package declares LGPL-3.0-or-later at release level, while several inspected source files retain SPDX MIT headers. This needs clarification before redistributing or embedding the package.
- A static source review identified defects in the public LoadType string conversion methods; see the detailed evaluation.

Detailed evidence and limitations:
[EurocodePy 2027.1.0 scoped evaluation](evaluations/eurocodepy/2027.1.0/LIBRARY_EVALUATION.md)

## 3. Evidence observed for other candidates

### concreteproperties

The documentation describes arbitrary reinforced-concrete section analysis, including gross, cracked and ultimate properties, moment-curvature analysis, and moment interaction/biaxial bending diagrams. This is a section-analysis capability, not evidence of a complete Eurocode 2 beam design and serviceability workflow.

Sources:
- https://concrete-properties.readthedocs.io/
- https://pypi.org/project/concreteproperties/
- https://github.com/robbievanleeuwen/concrete-properties

### PyNiteFEA

The project describes a 3D structural finite-element analysis library. It is a candidate for structural analysis, not a substitute for code-specific member resistance checks. Its numerical formulation and second-order capabilities must be independently assessed.

Sources:
- https://github.com/JWock82/Pynite

### sectionproperties

The documentation describes finite-element analysis of arbitrary cross-sections to obtain properties used in structural design and visualize stresses. It should be evaluated as a section-property backend, not treated as an EC3 or other member design engine.

Sources:
- https://sectionproperties.readthedocs.io/
- https://pypi.org/project/sectionproperties/
- https://github.com/robbievanleeuwen/sectionproperties

## 4. Important limitations of this screening

The following have **not** yet been established for the candidate libraries as a whole:

- Correctness of all package calculations.
- Complete Eurocode edition coverage, including first- and second-generation Eurocodes.
- National Annex coverage or completeness for any country.
- Correctness of individual clauses, equations, coefficients, or defaults.
- Full test coverage, test independence, or benchmark accuracy.
- License compatibility for SESK distribution or commercial applications.
- Long-term maintenance suitability.

A package's own tests are useful evidence but are not independent verification. Cross-model agreement is not a benchmark.

## 5. Prioritized audit sequence

eurocodepy is not in this sequence: it was rejected after the scoped review and the benchmarks in section 2.

1. **concreteproperties:** establish section-analysis scope and construct independent RC section benchmarks.
2. **sectionproperties:** establish section-property and torsion/warping scope; benchmark standard and non-standard sections.
3. **PyNiteFEA:** audit element formulations and second-order analysis against analytical frame benchmarks.

## 6. Required exit criteria

A package can only move to **Verified for Specific Scope** after:
- exact version and source commit are pinned;
- license is reviewed for the intended use;
- source and numerical methods are inspected;
- supported scope and exclusions are documented;
- independent benchmark results meet pre-defined tolerances;
- review evidence is recorded.

Until then, the packages in the sequence above remain **Candidate / Under Review**; EurocodePy is **Rejected**.
