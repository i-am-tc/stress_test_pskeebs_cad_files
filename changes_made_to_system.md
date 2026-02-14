# 3MF to OpenSCAD Conversion System

## Overview

This document describes the conversion pipeline that transforms triangulated mesh files (3MF format) into parametric OpenSCAD files with editable dimensions.

## Conversion Methodology

### Pipeline Flow

```
Parse → Analyze → Generate
  │        │         │
  ▼        ▼         ▼
3MF XML  Geometry  OpenSCAD
         Analysis   Module
```

### Component Roles

1. **MeshParser** (`src/mesh_parser.py`)
   - Parses 3MF `.model` XML files directly using `xml.etree.ElementTree`
   - Extracts vertex coordinates (x, y, z) and triangle face indices
   - Returns `MeshData` dataclass with vertices, triangles, and unit

2. **GeometryAnalyzer** (`src/geometry_analyzer.py`)
   - Computes bounding box dimensions using NumPy
   - Detects cylindrical features (holes/bosses) via radial face analysis
   - Classifies mesh complexity: "empty", "simple" (<1000 vertices), "moderate" (>=1000)
   - Returns `AnalyzedGeometry` dataclass

3. **OpenSCADGenerator** (`src/openscad_generator.py`)
   - Generates parametric OpenSCAD code from analyzed geometry
   - Creates three-section output: EDITABLE PARAMETERS, DERIVED, MODULE
   - Subtracts hole cylinders from base cube shape

## Approximation Decisions

### 1. Precision Rounding
- **Decision**: Round all dimensions to 0.01mm (2 decimal places)
- **Rationale**: Mesh vertices have floating-point rounding from export; 0.01mm provides sensible precision without noise
- **Impact**: Generated dimensions may differ slightly from mesh (e.g., 19.9987 → 20.00)

### 2. Base Shape Simplification
- **Decision**: All parts are approximated as axis-aligned rectangular prisms (cube)
- **Rationale**: Complex geometry reconstruction requires surface analysis beyond current scope
- **Impact**: Non-rectangular base shapes will not match original mesh exactly

### 3. Hole Detection
- **Decision**: Detect axis-aligned cylindrical holes via radial face normal analysis
- **Rationale**: Most mechanical parts have axis-aligned holes; arbitrary orientation detection adds complexity
- **Impact**: Non-axis-aligned holes may not be detected

### 4. Chamfers/Fillets
- **Decision**: Not reconstructed from mesh (baked into vertices)
- **Rationale**: Original parametric edge definitions are unrecoverable from triangulated data
- **Impact**: Users must manually add chamfers/fillets in generated OpenSCAD files

### 5. Hole vs Boss Classification
- **Decision**: Distinguished by face normal direction relative to cylinder center
- **Rationale**: Hole faces point inward (toward axis), boss faces point outward
- **Impact**: Classification depends on mesh quality and face orientation consistency

## Precision Limitations

| Limitation | Description |
|------------|-------------|
| Vertex precision | Mesh vertices rounded during export from original CAD |
| 0.01mm rounding | All dimensions rounded to 2 decimal places |
| No edit history | Original parametric operations unrecoverable |
| Complex curves | Approximated as simplified primitives |

## Known Edge Cases

1. **Empty mesh files**: object_47, object_60 contain no geometry → skipped automatically
2. **Non-manifold geometry**: Proceeds with warning logged
3. **High vertex count**: Large meshes (>1M vertices) may have slower analysis

## Usage Examples

### Single File Conversion

```bash
source ~/my_sync/Obsidian/OPC/.opencode/scripts/opc-env.sh
python -m src.main --input pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model --output openscad/
```

### Batch Conversion

```bash
source ~/my_sync/Obsidian/OPC/.opencode/scripts/opc-env.sh
python -m src.main --batch --input pskeeb5-v2.3mf_FILES/3D/Objects/ --output openscad/
```

### Testing

```bash
source ~/my_sync/Obsidian/OPC/.opencode/scripts/opc-env.sh
pytest tests/ -v
```

## Dependencies

- Python 3.10+
- trimesh >= 4.0 (mesh analysis utilities)
- NumPy >= 1.20 (vertex/triangle math)
- pytest >= 7.0 (testing)

Install with:
```bash
pip install -r requirements.txt
```

## Output Structure

Each generated `.scad` file contains:

```openscad
// Part: object_15
// Generated from 3MF mesh
// Dimensions rounded to 0.01mm precision

// ========== EDITABLE PARAMETERS ==========
overall_length = 20.0;    // X dimension
overall_width = 20.0;     // Y dimension
overall_height = 5.0;     // Z dimension

// ========== DERIVED (edit with caution) ==========
$fn = 32;  // circle resolution

// ========== MODULE ==========
module object_15(
    length=overall_length,
    width=overall_width,
    height=overall_height
) {
    difference() {
        cube([length, width, height]);
        // Hole subtractions here
    }
}

// Render for preview
object_15();
```

## Manual Intervention Required

1. **Visual verification**: Open each `.scad` file in OpenSCAD and compare to original mesh
2. **Chamfers/fillets**: Add manually using OpenSCAD `chamfer` or `minkowski` operations
3. **Complex geometry**: Parts with non-rectangular bases may need manual reconstruction
4. **Hole validation**: Verify detected holes match original part; adjust parameters if needed

## File Summary

| Source File | Output | Notes |
|-------------|--------|-------|
| object_2.model | object_2.scad | |
| object_3.model | object_3.scad | |
| object_4.model | object_4.scad | |
| object_5.model | object_5.scad | |
| object_9.model | object_9.scad | Complex (5.3 MB) |
| object_10.model | object_10.scad | |
| object_12.model | object_12.scad | Very complex (6.7 MB) |
| object_15.model | object_15.scad | Simplest (19 KB) |
| object_46.model | object_46.scad | |
| object_47.model | — | Empty (skipped) |
| object_56.model | object_56.scad | |
| object_60.model | — | Empty (skipped) |

**Total**: 10 valid meshes → 10 parametric OpenSCAD files
