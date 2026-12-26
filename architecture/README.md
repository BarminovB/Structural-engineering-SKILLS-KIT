# Architecture Overview

## Product definition

SESK is a **Skills Kit**: portable instructions, workflows, templates and engineering resources that help AI coding agents develop structural engineering applications.

It is not a runtime platform, central calculation API, RAG service or mandatory multi-agent framework. Applications created with SESK may have their own architecture; SESK provides the repeatable development method.

## Four-part structure

```text
AI Coding Agents
(Codex / Claude Code / Gemini CLI / Qwen / others)
                     |
                     v
       Structural Engineering Skills Kit
                     |
      +--------------+---------------+
      |              |               |
      v              v               v
 Core Development  Engineering    Verification
 Skills            Skills         Skills
      |              |               |
      +--------------+---------------+
                     |
                     v
             Supporting Resources
       Knowledge / Examples / Templates /
          Dependency and source records
                     |
                     v
        Project-specific engineering app
```

### 1. Core Development Skills

Guide project initialization, requirements, Design Specification, software architecture, Python implementation, GUI, reporting, documentation, tests and packaging.

### 2. Engineering Skills

Describe engineering methods and calculation workflows. Each skill must identify the applicable standard and edition, National Annex basis, clauses, equations, assumptions, units, limitations, algorithms, examples and acceptance criteria.

### 3. Verification Skills

Guide independent reference calculations, benchmark design, unit and regression testing, boundary checks, numerical stability checks, comparison against published worked examples or other tools, and evidence reporting.

### 4. Supporting Resources

Provide concise knowledge references, source metadata, examples, templates and a minimal dependency record. Supporting resources must not grow into a separate platform unless a real application task demonstrates the need.

## Project workflow

A typical application developed with SESK follows this sequence:

1. Project Initialization.
2. Requirements and Design Specification.
3. Standards, National Annexes and design-basis definition.
4. Engineering methodology and algorithm design.
5. Software architecture and implementation.
6. User interface, reporting and packaging.
7. Automated testing and independent engineering verification.
8. Documentation and release evidence.

Do not start by generating code before the scope, design basis, assumptions and acceptance criteria are clear.

## Model independence

Canonical skills use portable Markdown and ordinary supporting files. Provider-specific adapters may be added only when they solve a demonstrated compatibility problem. Task profiles (Small, General, Advanced) describe complexity and do not prescribe a particular model.

## Calculation and dependency boundary

SESK does not depend on one central calculation engine. Each application owns its calculation architecture and must preserve separation between engineering methods, calculation code, data models, UI, reporting and tests.

Engineering calculation methods are independently specified and implemented for the required scope. General-purpose third-party packages may support numerical operations, geometry, visualisation, GUI or other infrastructure after proportionate checks. External engineering packages are optional candidates, never normative authorities; critical results require independent verification.

## Scope-control rule

Add a capability only when it directly improves the creation, verification or documentation of engineering applications. RAG, document ingestion pipelines, visual digitisation platforms, automated SBOM systems and complex agent orchestration are optional future enhancements, not core architecture requirements.
