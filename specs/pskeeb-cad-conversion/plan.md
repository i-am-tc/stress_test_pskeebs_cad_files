# Implementation Plan: 3MF to OpenSCAD Conversion

## Overview

TDD approach: write failing tests first, implement to pass, then refactor.
Priority: Start with object_15 (simplest) to validate pipeline before complex parts.

---

## Test Strategy

### Unit Tests

#### test_parser.py - MeshParser

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_parse_valid_3mf` | object_15.model | MeshData with vertices, triangles |
| `test_parse_empty_3mf` | object_47.model | MeshData with empty lists |
| `test_vertex_count` | object_15.model | Correct vertex count |
| `test_triangle_indices_valid` | object_15.model | All indices < vertex count |
| `test_unit_is_millimeter` | any .model file | unit == "millimeter" |

#### test_analyzer.py - GeometryAnalyzer

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_bounding_box` | Simple cube mesh | Correct (x, y, z) dimensions |
| `test_detect_planar_faces` | Cube mesh | 6 planar faces |
| `test_detect_holes` | Plate with holes | List of CylinderFeature with correct radii |
| `test_hole_vs_boss` | Mesh with boss and hole | Correct type classification |
| `test_empty_mesh` | Empty MeshData | complexity="empty", empty lists |
| `test_rounded_dimensions` | Mesh with float vertices | Dimensions rounded to 0.01mm |

#### test_generator.py - OpenSCADGenerator

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_generate_syntax_valid` | Simple AnalyzedGeometry | Valid OpenSCAD syntax (parsable) |
| `test_parameters_at_top` | AnalyzedGeometry with params | Params in EDITABLE section |
| `test_module_definition` | AnalyzedGeometry | Module with correct name |
| `test_hole_cylinder_code` | AnalyzedGeometry with holes | cylinder() calls in difference() |
| `test_cube_base` | AnalyzedGeometry | cube() call with dimensions |
| `test_render_call` | AnalyzedGeometry | Module called at file end for preview |

### Integration Tests

#### test_pipeline.py - Full Pipeline

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_full_pipeline_object_15` | object_15.model | .scad file created, renders in OpenSCAD |
| `test_full_pipeline_all_objects` | All 10 valid objects | 10 .scad files created |
| `test_skip_empty_objects` | object_47, object_60 | Skipped with warning logged |
| `test_output_dimensions_match` | Any object | Bounding box matches source mesh |

### E2E Test Scenario (Manual Verification)

**Scenario: Validate object_15 conversion**

1. Run: `python src/main.py --input pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model --output openscad/`
2. Open `openscad/object_15.scad` in OpenSCAD
3. Verify: File renders without errors
4. Verify: Visual similarity to original mesh (same shape, holes in correct positions)
5. Modify `overall_length` parameter by +5mm
6. Re-render and verify: Part is 5mm longer
7. Modify `hole_1_diameter` parameter by +1mm
8. Re-render and verify: First hole is 1mm larger

**Acceptance:**
- All 7 steps complete without errors
- Parameter changes produce expected visual changes

---

## Implementation Steps

### Step 1: Project Setup & Dependencies

**Files:** `requirements.txt`, `src/__init__.py`

**Actions:**
- Create `requirements.txt` with: `trimesh>=4.0`, `numpy>=1.20`
- Create empty `src/__init__.py`
- Create `tests/__init__.py`
- Create output directory `openscad/`

**Tests:** None (infrastructure)

**Demo:** Can import `src` module without errors

---

### Step 2: MeshParser - Parse 3MF Files

**Files:** `src/mesh_parser.py`, `tests/test_parser.py`

**Tests (write first, will fail):**
- `test_parse_valid_3mf` - Load object_15.model
- `test_parse_empty_3mf` - Load object_47.model
- `test_vertex_count` - Verify vertex count
- `test_unit_is_millimeter` - Check unit field

**Implementation:**
```python
# src/mesh_parser.py
from dataclasses import dataclass
from typing import List, Tuple
import trimesh

@dataclass
class MeshData:
    vertices: List[Tuple[float, float, float]]
    triangles: List[Tuple[int, int, int]]
    unit: str = "millimeter"

class MeshParser:
    @staticmethod
    def parse_3mf(filepath: str) -> MeshData:
        mesh = trimesh.load_mesh(filepath)
        return MeshData(
            vertices=[tuple(v) for v in mesh.vertices],
            triangles=[tuple(f) for f in mesh.faces],
            unit="millimeter"
        )
```

**Demo:** Run parser on object_15.model, print vertex count

---

### Step 3: GeometryAnalyzer - Bounding Box & Complexity

**Files:** `src/geometry_analyzer.py`, `tests/test_analyzer.py`

**Tests (write first):**
- `test_bounding_box` - Extract dimensions from cube-like mesh
- `test_empty_mesh` - Handle empty MeshData
- `test_rounded_dimensions` - Round to 0.01mm precision

**Implementation:**
```python
# src/geometry_analyzer.py
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from mesh_parser import MeshData

@dataclass
class AnalyzedGeometry:
    bounding_box: Tuple[float, float, float]
    planar_faces: List
    cylinders: List
    complexity: str

class GeometryAnalyzer:
    @staticmethod
    def analyze(mesh: MeshData) -> AnalyzedGeometry:
        if len(mesh.vertices) == 0:
            return AnalyzedGeometry((0,0,0), [], [], "empty")
        
        vertices = np.array(mesh.vertices)
        extents = vertices.max(axis=0) - vertices.min(axis=0)
        rounded = tuple(round(float(x), 2) for x in extents)
        
        complexity = "simple" if len(mesh.vertices) < 1000 else "moderate"
        
        return AnalyzedGeometry(rounded, [], [], complexity)
```

**Demo:** Analyze object_15, print bounding box dimensions

---

### Step 4: GeometryAnalyzer - Hole Detection

**Files:** `src/geometry_analyzer.py`, `tests/test_analyzer.py`

**Tests (write first):**
- `test_detect_holes` - Find cylinders in mesh with holes
- `test_hole_vs_boss` - Distinguish subtractive vs additive cylinders
- `test_no_holes` - Return empty list for solid block

**Implementation Strategy:**
1. Use trimesh `mesh.facets` to identify smooth surfaces
2. For each facet, check if vertices form circular cross-section
3. Cluster circular facets by axis and radius
4. Determine hole vs boss by surface normal direction

**Demo:** Analyze object_2 (has holes), print hole count and diameters

---

### Step 5: OpenSCADGenerator - Basic Output

**Files:** `src/openscad_generator.py`, `tests/test_generator.py`

**Tests (write first):**
- `test_generate_syntax_valid` - Output is valid OpenSCAD
- `test_parameters_at_top` - Params in EDITABLE section
- `test_module_definition` - Correct module name
- `test_cube_base` - cube() with dimensions
- `test_render_call` - Module called at end

**Implementation:**
- Template-based generation with f-strings
- Parameter section first, then module, then render call
- Round all numeric values to 2 decimal places

**Demo:** Generate .scad for object_15, verify syntax with `openscad -o test.png file.scad`

---

### Step 6: OpenSCADGenerator - Holes

**Files:** `src/openscad_generator.py`, `tests/test_generator.py`

**Tests (write first):**
- `test_hole_cylinder_code` - cylinder() in difference()
- `test_multiple_holes` - Multiple translate/cylinder pairs
- `test_hole_diameter_parameter` - Named parameter for diameter

**Implementation:**
- Add hole parameters to editable section
- Generate difference() block with cylinder() for each hole
- Use translate() for hole positions

**Demo:** Generate .scad for object_2, verify holes render correctly

---

### Step 7: CLI Entry Point

**Files:** `src/main.py`

**Tests:** Integration tests from test_pipeline.py

**Implementation:**
```python
# src/main.py
import argparse
from pathlib import Path
from mesh_parser import MeshParser
from geometry_analyzer import GeometryAnalyzer
from openscad_generator import OpenSCADGenerator

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    
    mesh = MeshParser.parse_3mf(args.input)
    geometry = GeometryAnalyzer.analyze(mesh)
    code = OpenSCADGenerator.generate(geometry, Path(args.input).stem)
    
    output_path = Path(args.output) / f"{Path(args.input).stem}.scad"
    output_path.write_text(code)
```

**Demo:** `python src/main.py --input object_15.model --output openscad/`

---

### Step 8: Batch Processing

**Files:** `src/main.py`

**Tests:**
- `test_full_pipeline_all_objects` - Process all 10 valid objects
- `test_skip_empty_objects` - Skip object_47, object_60

**Implementation:**
- Add `--batch` flag to process all files in directory
- Skip files with 0 vertices
- Log warnings for skipped files

**Demo:** Process all 10 objects, verify 10 .scad files created

---

### Step 9: Documentation

**Files:** `changes_made_to_system.md`

**Implementation:**
- Document conversion methodology
- Note approximation decisions
- List any manual intervention required
- Include precision limitations

**Demo:** Review generated documentation

---

## Success Criteria Summary

| Step | Deliverable | Verification |
|------|-------------|--------------|
| 1 | Project structure | `import src` works |
| 2 | MeshParser | Unit tests pass |
| 3 | GeometryAnalyzer (bbox) | Unit tests pass |
| 4 | GeometryAnalyzer (holes) | Unit tests pass |
| 5 | OpenSCADGenerator (basic) | Unit tests pass |
| 6 | OpenSCADGenerator (holes) | Unit tests pass |
| 7 | CLI entry point | Integration test on object_15 |
| 8 | Batch processing | 10 .scad files generated |
| 9 | Documentation | changes_made_to_system.md complete |

## Final Acceptance

- [ ] 10 .scad files in `openscad/` directory
- [ ] Each file renders in OpenSCAD without errors
- [ ] Parameters are editable at file top
- [ ] E2E manual verification passed
- [ ] Documentation complete
