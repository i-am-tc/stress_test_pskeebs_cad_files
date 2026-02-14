# Implementation Context: object_9 Split

## Summary

This document provides context for the Builder to implement the split of `object_9.model` into two separate PCB parts (`object_9_left.scad` and `object_9_right.scad`).

## Design Decision

**APPROVED**: Use hole-based split (design.md appendix 9.3) as primary approach. Defer full mesh splitting.

## Key Data Points

### Hole Distribution in object_9.scad
- **Total holes**: 353
- **LEFT cluster (X < 0)**: X range [-69.86, -0.03], ~150+ holes
- **RIGHT cluster (X >= 0)**: X range [+0.15, +114.78], ~200+ holes
- **Corrupted holes** (diameter > 50mm): 26 holes (IDs: 28, 57, 74, 75, 80, 90, 92, 96, 105, 109, 116, 122, 128, 163, 192, 203, 231, 245, 285, 312, 327, 331, 335, 340, 343, 348)

### Split Threshold
- **X = 0** (center of gap zone between -13 and +26)

### Expected Output
| File | Valid Holes | X Range (normalized) |
|------|-------------|---------------------|
| object_9_left.scad | ~38-50 | 0 to ~68 |
| object_9_right.scad | ~40-50 | 0 to ~68 |

## Integration Points

### Existing Code to Reuse
1. **MeshParser** (`src/mesh_parser.py:13-43`) - Can parse object_9.model if mesh data needed
2. **OpenSCADGenerator** (`src/openscad_generator.py`) - Template for SCAD output format

### New Code Required
1. **HoleParser** - Parse hole data from existing `openscad/object_9.scad`
2. **SpatialSplitter** - Split holes by X-coordinate threshold
3. **Main script** - Orchestrate split and generate output files

### SCAD Format Template
From `openscad/object_3.scad`:
```openscad
// Part: {name}
// Generated from 3MF mesh
// Dimensions rounded to 0.01mm precision

// ========== EDITABLE PARAMETERS ==========
overall_length = {length};    // X dimension
overall_width = {width};      // Y dimension
overall_height = {height};    // Z dimension
hole_1_diameter = {d};    // Hole 1 diameter
hole_1_x = {x};      // Hole 1 X position
hole_1_y = {y};      // Hole 1 Y position
...

// ========== DERIVED (edit with caution) ==========
$fn = 32;  // circle resolution

// Mesh geometry: {n} vertices, {m} faces
module {name}() { ... }

// Render for preview
{name}();
```

## Constraints

1. **No trimesh dependency for hole split**: Hole-based split only needs regex and basic Python
2. **Preserve coordinate precision**: Round to 2 decimal places
3. **Re-number holes**: Output files should renumber holes starting from 1
4. **Filter corrupted**: Exclude holes with diameter > 50mm

## Verification Steps

1. Run `pytest tests/` to ensure no regressions
2. Open generated SCAD files in OpenSCAD to verify they render
3. Compare hole counts against expected values (~38-50 each)
4. Visual comparison against video references:
   - Right: https://youtu.be/UxQ_yc_v1pM?t=199
   - Left: https://youtu.be/UxQ_yc_v1pM?t=321

## File Paths

| Type | Path |
|------|------|
| Source mesh | `pskeeb5-v2.3mf_FILES/3D/Objects/object_9.model` |
| Source holes | `openscad/object_9.scad` |
| Output left | `openscad/object_9_left.scad` |
| Output right | `openscad/object_9_right.scad` |
| New script | `split_object_9.py` (project root) |

## Next Steps for Builder

1. Create `split_object_9.py` with:
   - `HoleParser` class to parse SCAD hole parameters
   - `SpatialSplitter` class to split and filter holes
   - `SCADWriter` class to generate output files
2. Run script to generate `object_9_left.scad` and `object_9_right.scad`
3. Verify output files render in OpenSCAD
4. Run `pytest tests/` to ensure no regressions
