# Structural Engineering Skills Kit (SESK)

A model-independent collection of AI skills and engineering resources for developing, verifying, and documenting structural engineering software.

## Purpose

SESK helps AI coding agents create practical Python engineering applications through a repeatable workflow:

1. Initialize the project and define its scope.
2. Prepare a complete Design Specification.
3. Establish the applicable standards, National Annexes, assumptions and calculation methods.
4. Implement the engineering algorithms and software.
5. Build the user interface, outputs and reports.
6. Create tests and independent engineering benchmarks.
7. Verify, document and package the application.

The primary deliverable is the **Skills Kit**. SESK is not intended to become a large software platform or a calculation service.

## Skills structure

- **Core Development Skills** — project initialization, specification, architecture, Python development, GUI, reporting and packaging.
- **Engineering Skills** — structural engineering methods, calculations, standards, assumptions and limitations.
- **Verification Skills** — independent calculations, benchmarks, testing and verification evidence.
- **Supporting Resources** — concise knowledge references, examples, templates and a minimal record of permitted dependencies.

## Core principles

1. **Skills first:** every major repository component must directly support creating, verifying or documenting engineering applications.
2. **Model independent:** use the same canonical skills with any compatible coding agent, for example Codex, Gemini CLI or Qwen.
3. **Engineering traceability:** Standard → Clause → Equation → Methodology → Algorithm → Implementation → Verification.
4. **Independent calculation logic:** do not rely on an external engineering package as the authority for a design result.
5. **Evidence-based verification:** passing software tests or agreement between models is not, by itself, engineering verification.
6. **Rights-aware development:** use traceable sources and original explanations/implementations; do not reproduce protected material without permission.
7. **Keep infrastructure proportionate:** RAG, automated ingestion, visual digitisation and complex orchestration are optional, not prerequisites.

## First validation target

Use the Skills Kit to develop a bounded structural engineering application, then assess whether the workflow works consistently across different AI coding agents.

## Start here

- [Skills framework](skills/README.md)
- [Usage and prompt playbook](skills/USAGE_AND_PROMPT_PLAYBOOK.md)
- [Small-model operation guide (Qwen 3.5 4B)](skills/USING_SKILLS_WITH_SMALL_MODELS.md)
- [Architecture overview](architecture/README.md)
- [Engineering calculation and dependency rules](architecture/LIBRARY_INTEGRATION.md)
- [Engineering knowledge references](knowledge-base/README.md)
- [Engineering reference sources](knowledge-base/sources/STEELCONSTRUCTION_INFO.md)
- [Licensing, third-party content and external model data policy](LICENSING_AND_DATA_POLICY.md)
- [Benchmarks and verification](benchmarks/README.md)

## Technology

Python is the primary application language. Select supporting libraries per project and use only after proportionate checks of their exact release, licence, suitability and limitations. No listed package is automatically approved.

## Important scope note

SESK is a development aid, not a substitute for applicable standards, National Annexes, engineering judgement, project-specific requirements or appropriate verification. No generated result should be used for construction or safety-critical decisions solely because an AI model or automated test reports success.
