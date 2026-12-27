# Reference data for the EC1 wind actions skill

Generated reference files for `skills/engineering/ec1-wind-actions/SKILL.md`.
Use these files instead of recalling terrain parameters or pressure tables from memory.

| File | Contents | Status |
|---|---|---|
| `terrain_and_wall_tables.json` | Table 4.1 terrain categories (`0..IV`) with computed `kr` values, Table 7.1 wall `cpe,10`/`cpe,1` rows and interpolation rules | Transcribed from secondary sources; pending confirmation against the licensed standard |
| `qp_profiles.json` | Computed `cr, vm, Iv, ce, qp(z)` profiles (`z = 1..200 m`, `vb = 26 m/s`) across all five terrain categories | Computed values; pending engineering verification |
| `worked_examples.json` | Published JRC `SX016a-EN-EU` building envelope case (`z = 7.3 m`, Zones `D` & `E`), SESK `z = 15 m` Category `III` case, and 11-height `qp(z)` profile (`0.01..50 m`) | Published comparison targets |

Status of all three: **Draft - Engineering Verification Pending. Not for design use.**

## Editing

Do not edit the JSON files by hand. Regenerate them with:

```bash
python engineering-library/benchmarks/en1991-1-4/wind-actions-building-walls/build_skill_references.py
```

`test_reference.py` in that benchmark folder asserts exact equality between the
committed JSON files and fresh generator output.
