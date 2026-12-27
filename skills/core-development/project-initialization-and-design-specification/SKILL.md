---
name: project-initialization-and-design-specification
description: Use when starting an engineering application, or when its scope, basis or acceptance criteria change. Produces the project initialization record and the Design Specification that must be accepted before code is written.
---

# Project Initialization and Design Specification

## 1. Purpose and scope

Define what an engineering application must do, on what basis, within what
limits, and how it will be judged, before any code is written. The skill covers
the first two steps of the SESK workflow: Project Initialization and
Requirements and Design Specification. It does not cover implementation,
verification or release.

## 2. When to use and when not to use

Use when:

- a new engineering application or calculation package is started;
- the scope, the design basis, the supported cases or the acceptance criteria
  of an existing application change;
- an existing application has no written specification.

Do not use to document code that already exists without first deciding its
scope. Do not use for pure formatting, refactoring or packaging work.

## 3. Required inputs

- The purpose of the application and who will use it.
- The engineering scope: structure type, limit states, standard and edition.
- The design basis: National Annex or recommended values, partial factors,
  units.
- Known constraints: language, dependencies, environment, delivery form.

Where an input is unknown, record it as an open question with an owner and a
date. Do not invent a standard clause, a National Annex value or a
requirement.

## 4. Applicable standards and sources

- The standards that define the engineering scope, by exact edition.
- Reference sources used to define requirements, each with owner, URL and
  rights status, as described in the verification skill.
- No National Annex value is assumed unless the project has stated which one
  applies.

## 5. Workflow

1. **Project initialization.** Record purpose, users, scope, out-of-scope
   items, design basis, constraints, repository location and the status of
   open questions. Keep it to one page.
2. **Requirements.** Write functional requirements as testable statements,
   each with an identifier. Write non-functional requirements (dependencies,
   determinism, units, traceability, error handling, platform) the same way.
3. **Scope boundary.** List every case that is out of scope and state how the
   application will respond to it: rejected with an error, or reported as not
   covered. An unstated boundary is a defect.
4. **Inputs and outputs.** Define every input field with its unit and sign
   convention, every output, and the failure behaviour.
5. **Architecture.** Assign one responsibility to each module and state the
   allowed direction of dependencies. Keep engineering methods, calculation
   code, data models, user interface, reporting and tests separate.
6. **Design basis and route decisions.** State the standard edition, the
   partial factors and every place where the standard permits more than one
   route. For each such place, record the chosen route and why.
7. **Acceptance criteria.** Write one criterion per requirement, each
   verifiable by a test, a review or a document. Include the criterion that
   engineering verification must be recorded before the status leaves Draft.
8. **Verification plan.** State what will be checked independently, against
   which published evidence, and with which tolerances.
9. **Risks.** List the ways the result could be wrong and the mitigation for
   each.
10. **Verification readiness.** Open questions on normative scope, route
    decisions and acceptance tolerances are resolved and recorded against the
    design basis. Until then the status is Draft.
11. **Change control.** When scope changes, update the specification in place
    and append a dated change note. Do not create a second version file. Any
    change to the design basis resets the verification status.

## 6. Expected output structure

```text
docs/
  project_initialization.md   purpose, users, scope, basis, constraints, open questions
  design_specification.md     sections 1 to 10 below
```

Design Specification sections: purpose; users and use; functional
requirements; non-functional requirements; inputs and outputs; architecture;
design basis and route decisions; acceptance criteria; verification plan;
risks.

Each document starts with version, date and status (Draft, Accepted,
Superseded).

## 7. Failure modes and unsupported conditions

- Code is written before the specification is accepted.
- Requirements cannot be tested, or acceptance criteria repeat the requirement
  without saying how it is judged.
- The scope boundary is missing, so unsupported cases produce silent results.
- A route decision is left implicit, so two people read the same clause
  differently.
- A National Annex, a partial factor or a clause is assumed without being
  stated.
- The specification is copied from another project without rechecking the
  basis.

## 8. Tests, benchmarks and acceptance criteria

The specification is accepted when:

- every requirement has an identifier and an acceptance criterion;
- every out-of-scope case has a stated response;
- every route decision names its source or states that the standard does not
  prescribe one;
- every open question is answered or explicitly deferred;
- acceptance against the design basis and verification criteria is recorded.

The skill itself is validated by whether an application built from the
accepted specification passes its verification package without a change of
scope.

## 9. References and versioning

- SESK decisions register and skills framework (kept with the project
  documents).
- Skill version: 1.0.0, 2026-12-27. Change the version when a step, an output
  or an acceptance criterion changes, and record the change in the project
  work log.
