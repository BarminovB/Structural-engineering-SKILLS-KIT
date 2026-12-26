# Licensing, Third-Party Content and External Model Data Policy

**Status: Licence model adopted by the project owner on 2026-12-26 — Apache-2.0 for original code and CC BY 4.0 for original documentation and skills. Root licence files have not been added yet. This document is a project policy, not legal advice.**

This document separates the licence for original SESK work from the licences and rights governing third-party software, standards, publications, datasets and user project information.

## 1. Intended reuse model

The intended project model is:
- free to obtain and use;
- usable in commercial products and engineering workflows;
- modifiable and redistributable under clear conditions;
- attribution-preserving;
- open to contributions without requiring copyright assignment to the project owner.

A licence does not make third-party material available for relicensing. Every file and dataset must retain its actual rights and provenance.

## 2. Licence structure

The recommended baseline is a dual licence for original project material:

| Material | Licence | Intended effect |
|---|---|---|
| Original source code, scripts, schemas, tests and software templates | Apache License 2.0 | Commercial use, modification and redistribution; preserves required notices and provides an express contributor patent licence |
| Original prose, skills, methodologies, diagrams and other documentation | Creative Commons Attribution 4.0 International (CC BY 4.0) | Commercial reuse and adaptation with attribution, licence link and change indication |
| Third-party code, documents, figures, tables and datasets | Their own exact licence or permission | Never automatically relicensed under SESK terms |
| Standards and National Annexes | Publisher's copyright and applicable permissions | Store bibliographic metadata, clause references and independently authored calculations; do not redistribute protected standards text |

The project owner confirmed this model on 2026-12-26. It is not yet an effective licence grant: do not add a root LICENSE file or claim that all repository contents are Apache-2.0 / CC BY 4.0 until the third-party items in the repository have been recorded and checked.

### Why Apache-2.0 for code

Apache-2.0 is permissive and allows commercial use, modification and redistribution. It includes an express patent licence and requires downstream distributors to retain specified copyright, licence, modification and NOTICE information. It does not require downstream users to publish their modifications or open-source their products.

The licence does **not** generally require a prominent marketing mention or backlink in every product. If a carried-forward repository credit is desired, include a project attribution in a `NOTICE` file when the licence is adopted. Under Apache-2.0 §4(d), attribution notices in a distributed NOTICE file must be carried into downstream distributions in one of the permitted locations (for example, NOTICE, documentation or an appropriate About display). This is a notice-preservation mechanism, not a general advertising or endorsement clause.

### Why CC BY 4.0 for original documentation

CC BY 4.0 permits commercial reuse and adaptation when appropriate credit is given, a licence link is provided, and changes are indicated. It does not impose a ShareAlike requirement. It must not be applied to third-party material unless SESK has the rights to do so.

### Suggested attribution

For a downstream product that incorporates SESK code or documentation, the recommended credit is:

> Based on or incorporating the Structural Engineering Skills Kit (SESK), https://github.com/BarminovB/Structural-engineering-SKILLS-KIT. See the included licence and third-party notices for applicable terms.

The exact notice required depends on which files are reused and their licence. Do not imply endorsement by SESK or its contributors.

## 3. Contributor and dependency licence rules

### 3.1 Default-allowed software licences

Subject to exact-version checks and retention of notices, the default allowlist for code dependencies is:
- Apache-2.0
- MIT
- BSD-2-Clause and BSD-3-Clause
- ISC
- Zlib
- Python-2.0 / PSF-2.0
- CC0-1.0 for data or other material where applicable

An allowlist entry is not an automatic approval of a package. Check the actual release archive, repository licence, file headers, transitive dependencies, bundled assets and generated distributions.

### 3.2 Conditional licences

Require a documented compatibility and distribution assessment before use:
- MPL-2.0
- EPL-2.0
- LGPL-2.1 / LGPL-3.0
- GPL-3.0
- other weak- or strong-copyleft licences

For LGPL libraries, record the exact version, linking or process boundary, replacement/relinking rights where applicable, notices and source-offer obligations. A Python import does not by itself settle the legal analysis. Keep conditional dependencies out of the core distribution until the assessment is complete.

GPL-family dependencies may impose broader obligations on combined or derivative distributions. AGPL, SSPL, non-commercial and custom source-available licences are not permitted in the core by default; an exception requires a separate legal and architecture assessment.

### 3.3 Not allowed by default

Do not add to the core or redistribute:
- code or content with no identifiable licence or permission;
- proprietary dependencies without an explicit distribution right;
- CC BY-NC, CC BY-NC-SA or other non-commercial-only material;
- CC BY-ND or other no-derivatives material as a basis for modified documentation;
- copied standards text, figures or tables without a documented permission or applicable exception;
- material whose terms conflict with the intended commercial reuse model.

### 3.4 Contribution requirements

A contribution must:
1. be original work by the contributor, or identify every incorporated third-party component and its exact licence;
2. be compatible with the licence proposed for the target file;
3. include source URLs, authorship, version/date and modification details for reused material;
4. avoid submitting standards extracts, paid publications, proprietary client information or unlicensed diagrams;
5. identify AI-assisted material where it materially affects provenance, and independently check factual and technical claims;
6. include a clear statement that the contributor has the right to submit the contribution.

A Developer Certificate of Origin (DCO 1.1) sign-off is recommended instead of copyright assignment or a broad copyright-transfer CLA. The project must adopt the DCO procedure explicitly before requiring signed commits.

## 4. Third-party engineering references and content

A source being publicly accessible, free to read or linked from another website does not mean that it is public domain or freely redistributable.

For each source item, record:
- exact title, author or issuing organisation;
- canonical URL and access date;
- publication date, revision and standard edition;
- source class (normative, official explanatory, technical guide, worked example, manufacturer data, software documentation, etc.);
- copyright owner and exact licence/permission, if known;
- whether local storage, quotation, adaptation, digitisation and redistribution are permitted;
- intended use in the knowledge base and any restrictions.

Prefer:
- links and bibliographic references;
- independently written explanations;
- independently derived equations and calculation examples;
- small factual records with traceable provenance;
- original benchmark inputs and expected results.

Do not mirror entire publications or transform protected figures/tables unless the rights clearly permit that use. A citation is not a substitute for permission where permission is required.

## 5. External LLM and data-transfer policy

**Default: local-first; external model transfer is disabled unless explicitly configured for a particular workflow.**

Before sending data to an external model:
- identify the provider, model endpoint, region and account/service terms;
- check retention, training use, subprocessors, access controls and applicable data-processing terms;
- send the minimum information required;
- redact client names, personal data, project identifiers, credentials, coordinates and commercially sensitive details where possible;
- keep a local record of what category of data was sent, to which provider and for what task.

Do not send without explicit project/data-owner authorization:
- confidential client or employer documents;
- non-public structural drawings, BIM models, calculations or reports;
- proprietary design data, tender information or security-sensitive infrastructure details;
- personal data or credentials;
- copyrighted standards or third-party publications beyond the permissions applicable to that material.

Local models may process local project information subject to the user's own security and access controls. Local execution does not remove copyright or confidentiality restrictions.

An external-model adapter must expose a clear data-transfer boundary. It must not silently upload files, source documents, benchmark packages or prompts containing project data. Users must be able to run the core workflow without an external model.

## 6. Required repository records

Before a release:
- add the confirmed root licence(s) and required licence texts;
- add a THIRD_PARTY_NOTICES file or directory;
- generate a software bill of materials (SBOM) for distributed software;
- record dependency licence findings by exact version;
- identify documentation and data licences separately;
- check that no third-party content is accidentally covered by the root licence;
- document external-model data-transfer behaviour and defaults.

## 7. Legal scope

This is an engineering project policy proposal, not legal advice. Licence compatibility, copyright exceptions, database rights, patents, privacy and cross-border data processing can depend on facts and jurisdiction. Obtain legal advice before commercial redistribution where rights are uncertain.
