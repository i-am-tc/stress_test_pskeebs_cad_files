# Implementation Context

## Summary for Builder

This is a **greenfield project** - no existing code to integrate with. Build from scratch.

## Source Data

- **10 valid mesh objects** in `pskeeb5-v2.3mf_FILES/3D/Objects/`
- **2 empty files**: object_47.model, object_60.model (skip these)
- **Format**: 3MF XML with vertices/triangles, units in millimeters
- **Precision**: Floating-point with ~7 decimal places

## Priority Order (Simple to Complex)

1. **object_15** (19 KB) - START HERE - Simplest part
2. **object_10** (48 KB) - Simple
3. **object_5** (75 KB) - Simple
4. **object_56** (187 KB) - Moderate
5. **object_3** (401 KB) - Moderate
6. **object_4** (403 KB) - Moderate
7. **object_2** (1.3 MB) - Moderate
8. **object_46** (1.5 MB) - Moderate-Complex
9. **object_9** (5.3 MB) - Complex
10. **object_12** (6.7 MB) - Very Complex (tackle last)

## Technology Stack

| Component | Technology | Notes |
|-----------|------------|-------|
| Language | Python 3.13 | Via conda |
| Mesh Loading | trimesh | **NOT INSTALLED** - `pip install trimesh` |
| Math | NumPy 2.4.1 | Already installed |
| Output | Plain text | Generate .scad files directly |

## Key Implementation Decisions

### 1. Cylinder/Hole Detection

trimesh does NOT have built-in cylinder detection. Design specifies `GeometryAnalyzer.detect_cylinders()` - must implement:

**Recommended approach:**
1. Use `mesh.facets` to identify planar faces
2. Slice mesh at regular Z intervals
3. Analyze cross-section contours for circular patterns
4. Cluster circular cross-sections to identify full cylinders

**Tolerance thresholds** (tune during implementation):
- Planarity tolerance: 0.01mm (vertices within plane)
- Circularity tolerance: radius variance < 0.1mm
- Cylinder alignment: axis deviation < 5 degrees from X/Y/Z

### 2. Hole vs Boss Distinction

Design specifies `CylinderFeature.type` as "hole" or "boss":

**Detection logic:**
- If cylinder surface normals point INWARD → hole
- If cylinder surface normals point OUTWARD → boss
- Check by computing dot product of face normal with vector from cylinder center

### 3. Parameter Naming Scale

Design notes: 50 holes = 150 params. This is acceptable for parametric control.

**Naming convention:**
```openscad
hole_1_x = 10.0;
hole_1_y = 35.0;
hole_1_diameter = 5.0;
```

## Integration Points

None - this is standalone. Output files go to a new `openscad/` directory.

## Suggested File Structure

```
pskeebs_cad_files/
├── src/
│   ├── __init__.py
│   ├── mesh_parser.py       # Load 3MF files
│   ├── geometry_analyzer.py # Detect primitives
│   ├── openscad_generator.py # Generate .scad files
│   └── main.py              # CLI entry point
├── tests/
│   ├── test_parser.py
│   ├── test_analyzer.py
│   └── test_generator.py
├── openscad/                 # OUTPUT DIRECTORY
│   ├── object_2.scad
│   ├── object_3.scad
│   └── ...
├── requirements.txt
└── conversion.log
```

## Error Handling Requirements

From design.md:

| Error | Detection | Recovery |
|-------|-----------|----------|
| Empty mesh file | Zero vertices | Skip file, log warning |
| Non-manifold geometry | Edge sharing analysis | Proceed with warning |
| Complex curved surfaces | Primitive recognition fails | Generate approximate hull |
| Floating point precision | Vertex clustering | Round to 0.01mm |
| No recognizable primitives | Analysis returns empty | Generate bounding box |

## Testing Requirements

1. **Unit tests**: Parser, analyzer, generator
2. **Integration tests**: Full pipeline on all 10 objects
3. **Manual verification**: Open each .scad in OpenSCAD, verify renders

## Acceptance Criteria

- [ ] 10 .scad files generated (skip 2 empty objects)
- [ ] Each file renders in OpenSCAD without errors
- [ ] Parameters editable at file top
- [ ] `changes_made_to_system.md` documents methodology

## Commands to Get Started

```bash
# Activate conda environment
source ~/my_sync/Obsidian/OPC/.opencode/scripts/opc-env.sh

# Install trimesh
pip install trimesh

# Test loading a mesh
python3 -c "
import trimesh
mesh = trimesh.load_mesh('pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model')
print(f'Vertices: {len(mesh.vertices)}')
print(f'Faces: {len(mesh.faces)}')
print(f'Bounds: {mesh.bounds}')
print(f'Extents: {mesh.extents}')
print(f'Facets: {len(mesh.facets)}')
"
```
