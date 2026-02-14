# Missing Parts Investigation

## Context
- RUN_1 completed: 10 valid .scad files generated from 3MF meshes
- Human QC check against assembly video identified 2 missing "major parts"
- These are described as: "slightly larger than object_4.scad and object_3.scad"
- They form a left-right pair (mirror-like but not perfect mirror)
- YouTube references: right side at t=199, left side at t=321

## Observation
All 10 valid 3MF meshes have been converted:
- object_2, 3, 4, 5, 9, 10, 12, 15, 46, 56 → .scad files exist
- object_47, object_60 → empty (correctly skipped)

File sizes larger than object_3 (392K) and object_4 (394K):
- object_2: 1.3M (converted, recognized as "PAIR2 oled side")
- object_46: 1.5M (converted, recognized as "PAIR2 trackpoint side")
- object_9: 5.1M (converted, but "mesh is in a mess")
- object_12: 6.5M (converted, recognized as "keyboard holder + stand")

## Question Asked
See Q1 in qa.md
