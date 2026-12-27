# Contributing

## General

Keep changes focused, traceable, and reviewable. Do not mix engineering methodology changes with unrelated GUI or formatting changes.

## Engineering changes

Every change affecting a calculation must identify:
- Intended standard edition and National Annex.
- Clause/equation/table references and source evidence.
- Assumptions, units, sign conventions, and limitations.
- Tests and expected results.
- Verification method and scope.

## Third-party dependencies and content

New engineering dependencies require a library evaluation record, including the exact release, transitive dependencies and licence evidence. Follow the allowlist and conditional-review rules in [LICENSING_AND_DATA_POLICY.md](LICENSING_AND_DATA_POLICY.md). Unknown, non-commercial or proprietary licences are not permitted in the core by default.

For external technical references, record the exact publication, edition, author/owner, URL and reuse permissions. Do not assume that linked or freely accessible content may be copied, modified or redistributed. Prefer references and independently authored calculations over copied text, figures or tables.

## External AI models and project data

The default is local-first. Do not send confidential project files, drawings, calculations, personal data, credentials or restricted third-party content to external models unless the data owner has explicitly authorised that transfer and the provider's data terms have been checked. External-model calls must be visible and configurable, not silent.



## AI-assisted contributions

AI may draft code, tests, documentation, or extracted knowledge. The contributor remains responsible for source verification, independent analytical or FEM benchmarks, tests, and verification evidence records. AI-generated content must not self-assign Verified or Approved status.

## Pull requests

A pull request should state purpose, scope, files affected, standards and editions involved, test evidence, verification evidence, limitations, and any migration impact.
