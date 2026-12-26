# Skills Framework

## Purpose

Skills encode reusable instructions, workflows, engineering methods, templates and acceptance criteria for AI coding agents. Canonical skills are model-independent Markdown with supporting files where needed.

The primary product of SESK is this Skills Kit.

## Skill format

Each skill is one folder with one `SKILL.md` file. Supporting files (templates, worked examples) may be placed in the same folder.

```text
skills/
  core-development/<skill-name>/SKILL.md
  engineering/<skill-name>/SKILL.md
  verification/<skill-name>/SKILL.md
```

`SKILL.md` starts with a YAML front matter block that holds two keys:

```markdown
---
name: <skill-name>
description: <one sentence: what the skill does and when to use it>
---

# <Title>

## 1. Purpose and scope
## 2. When to use and when not to use
## 3. Required inputs
## 4. Applicable standards and sources
## 5. Workflow
## 6. Equations, units and assumptions        (engineering skills)
## 7. Expected output structure
## 8. Failure modes and unsupported conditions
## 9. Tests, benchmarks and acceptance criteria
## 10. References and versioning
```

Rules for the format:

- The folder name and the `name` key are identical, in lower case with hyphens.
- The front matter carries no vendor-specific keys. Adapters for a particular agent are optional files and are not the canonical source.
- Section numbers may be adapted to the skill; every section listed above must be present. An engineering skill adds the equations section.
- A skill states what it does not cover and how unsupported cases are handled.
- A skill that depends on a standard names the exact edition and the source of every transcribed value.
- The last section gives the skill version and its date.

## Quality checklist

A skill is ready for use when:

- [ ] its purpose and its limits are stated in the first two sections;
- [ ] every step of the workflow produces something that can be checked;
- [ ] every route decision the standard leaves open is named;
- [ ] failure modes are specific to the skill, not generic advice;
- [ ] acceptance criteria can be judged by a test, a review or a document;
- [ ] no protected text, table or figure is reproduced;
- [ ] the version and date are present.

## Skill groups

### A. Core Development Skills

- [Project Initialization and Design Specification](core-development/project-initialization-and-design-specification/SKILL.md)
- [Engineering User Interface](core-development/engineering-user-interface/SKILL.md)

Planned: Engineering Software Architecture, Python Engineering Development, Reporting and Documentation, Testing, Packaging and Release.

### B. Engineering Skills

- [EC3 Cross-Section Resistance](engineering/ec3-cross-section-resistance/SKILL.md)

Planned: Eurocode 2 and Eurocode 1 skills, added when the first skills and the pilot establish a reusable pattern.

### C. Verification Skills

- [Independent Calculation and Benchmark](verification/independent-calculation-and-benchmark/SKILL.md)

Planned: Benchmark Development, Unit and Regression Testing, Boundary and Numerical Checks, Engineering Verification and Evidence Reporting.

### D. Supporting Resources

Knowledge references, source records, examples, templates and concise dependency guidance support the skills. They are not a separate platform or a reason to introduce unnecessary infrastructure.

## Skill authoring requirements

Each implementation-ready skill should define:
1. Purpose and scope.
2. When to use / when not to use.
3. Required inputs and prerequisites.
4. Applicable standards, editions, National Annexes and sources.
5. Step-by-step workflow.
6. Equations, algorithms, units, assumptions and limitations where relevant.
7. Expected output structure.
8. Failure modes and unsupported conditions.
9. Tests, benchmarks and acceptance criteria.
10. References and versioning.

A skill must distinguish verified requirements from hypotheses and must not fabricate standard clauses, equations, source citations or verification results.

## Model compatibility

Skills must remain portable across Codex, Gemini CLI, Qwen and other compatible agents. Provider-specific files are optional adapters, not the canonical source of the skill.

Task profiles (Small, General, Advanced) describe task complexity and expected decomposition; they do not bind tasks to particular models.
