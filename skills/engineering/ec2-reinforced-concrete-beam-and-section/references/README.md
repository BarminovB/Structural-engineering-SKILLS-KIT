# Reference data for the EC2 reinforced concrete beam and section skill

Generated reference files for
`skills/engineering/ec2-reinforced-concrete-beam-and-section/SKILL.md`.
Use these files instead of recalling concrete tables or benchmark values from memory.

| File | Contents | Status |
|---|---|---|
| `concrete_classes_table_3_1.json` | Analytical Table 3.1 concrete strength and deformation properties for all 14 classes `C12/15` to `C90/105` | Computed values; pending engineering verification |
| `design_parameters_cen.json` | CEN recommended partial factors (`gamma_c = 1.5, gamma_s = 1.15, alpha_cc = 1.0`), shear truss limits, crack-control factors (`k3 = 3.4, k4 = 0.425`) and detailing constants | Transcribed from secondary sources; pending confirmation against the licensed standard |
| `worked_examples.json` | Published ULS `M-N` (European Concrete Platform Ex 6.1), ULS flexural reinforcement (`SOFiSTiK DCE-EN2`), ULS shear (`SOFiSTiK DCE-EN6` EN 1992-1-1) and SLS crack-width (`7.3.4`) benchmarks | Published comparison targets |

Status of all three: **Draft - Engineering Verification Pending. Not for design use.**

## Editing

Do not edit the JSON files by hand. Regenerate them with:

```bash
python engineering-library/benchmarks/en1992-1-1/rc-rectangular-section-uls-sls/build_skill_references.py
```

`test_reference.py` in that benchmark folder asserts exact equality between the
committed JSON files and fresh generator output.
