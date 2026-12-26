# Engineering Library Registry

This directory contains evaluations, adapter specifications, and approved integration records for third-party engineering and numerical packages.

## Rules

- Do not infer correctness from package name, stars, downloads, or documentation claims.
- Pin exact versions in application dependency specifications.
- Check the exact release license before commercial or redistributed use.
- Verify the relevant calculation scope independently.
- Record unsupported editions, National Annexes, and features.
- Keep package-specific code behind adapters.

## Suggested layout

```text
engineering-library/
  evaluations/
    <package>/<version>/LIBRARY_EVALUATION.md
  adapters/
    <package>/
      README.md
      interface.py
      tests/
  materials/
  sections/
  connections/
  design-data/
```

No external package is approved by this initial bootstrap.
