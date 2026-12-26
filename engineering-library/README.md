# Engineering Library

Evaluations of third-party engineering and numerical packages, the package registry, and the benchmark packages that provide independent evidence for calculation implementations.

## Contents

```text
engineering-library/
  registry.json          status of every evaluated or candidate package
  INITIAL_SCREENING.md   first-pass screening of candidate packages
  evaluations/           scoped evaluation records, one per package and release
  benchmarks/            benchmark packages; the package format is described in benchmarks/README.md at the repository root
```

## Rules

- Do not infer correctness from package name, stars, downloads, or documentation claims.
- Pin exact versions in application dependency specifications.
- Check the exact release license before commercial or redistributed use.
- Verify the relevant calculation scope independently.
- Record unsupported editions, National Annexes, and features.
- Keep package-specific code behind adapters.

## Status

No external package is approved. EurocodePy is rejected and its evaluation is kept as a historical record. The other candidates in the registry have not been evaluated.
