# Engineering Governance

## 1. Purpose

This document defines the minimum governance required before engineering knowledge, algorithms, libraries, or calculation modules are relied upon.

## 2. Traceability chain

Every implemented engineering check should be traceable through:

`Standard → Edition → National Annex → Clause → Equation/Table/Figure → Interpretation → Methodology → Algorithm → Code → Test → Verification Record`

Where an item is not applicable or unavailable, record that explicitly. Do not invent clause references or silently assume National Annex parameters.

## 3. Source classification

Each knowledge item must identify its source class:

- **Normative:** published standard or National Annex from an authoritative publisher/body.
- **Official explanatory:** official guidance, corrigenda, or explanatory publication.
- **Peer-reviewed:** journal or conference publication.
- **Textbook:** established engineering reference.
- **Independently derived:** derivation documented and checked independently.
- **AI-generated interpretation:** a hypothesis or extraction requiring source validation and engineering verification.

AI-generated interpretation is not normative evidence and must pass the applicable verification criteria before engineering use.

## 4. Status lifecycle

Use these statuses consistently:

| Status | Meaning |
|---|---|
| Draft | Captured but not checked |
| Evidence Checked | Sources, provenance, and internal consistency have been checked; engineering verification may still be pending |
| Verified | Checked against defined evidence and acceptance criteria |
| Approved | Explicitly authorized for a defined use and scope |

A status applies only to the exact version and scope assessed. It does not automatically transfer to later versions or broader applications.

## 5. Calculation verification

A calculation feature should have, as applicable:

- Unit and dimensional checks.
- Analytical or hand-calculation examples.
- Published normative examples where available.
- Independent implementation or alternative formulation.
- Boundary, limiting, and invalid-input tests.
- Regression tests.
- Numerical tolerance and convergence criteria.
- Comparison with established engineering software where a meaningful equivalent exists.
- Documented assumptions, exclusions, and known limitations.

Agreement between two LLMs is not an independent verification method.

## 6. Engineering release authorization

No AI-produced formula, coefficient, National Annex value, interpretation, or benchmark becomes Verified or Approved until the defined verification criteria are satisfied. Record verification date, evidence references, exact version, and scope.

## 7. Engineering use

The approval record must state the intended use and exclusions. Verification of one member type, limit state, standard edition, or National Annex must not be presented as validation of an entire application.
