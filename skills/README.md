# Skills Framework

## Purpose

Skills encode reusable instructions, workflows, engineering methods, templates and acceptance criteria for AI coding agents. Canonical skills are model-independent Markdown with supporting files where needed.

The primary product of SESK is this Skills Kit.

## Skill groups

### A. Core Development Skills

- Project Initialization
- Requirements and Design Specification
- Engineering Software Architecture
- Python Engineering Development
- GUI Development
- Reporting and Documentation
- Testing, Packaging and Release

### B. Engineering Skills

Domain-specific calculation methods and workflows, initially:
- Eurocode 2 — reinforced concrete;
- Eurocode 3 — structural steel;
- Eurocode 1 — actions and wind loading.

Additional standards and disciplines are added when there is a concrete use case.

### C. Verification Skills

- Independent Calculation and Reference Solutions
- Benchmark Development
- Unit and Regression Testing
- Boundary and Numerical Checks
- Engineering Verification and Evidence Reporting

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

Skills must remain portable across Codex, Claude Code, Gemini CLI, Qwen and other compatible agents. Provider-specific files are optional adapters, not the canonical source of the skill.

Task profiles (Small, General, Advanced) describe task complexity and expected decomposition; they do not bind tasks to particular models.
