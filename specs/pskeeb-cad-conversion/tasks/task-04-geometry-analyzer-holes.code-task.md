---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: GeometryAnalyzer - Hole Detection

## Description
Extend the GeometryAnalyzer to detect cylindrical holes and bosses in mesh geometry using trimesh facet analysis.

## Background
Hole detection is critical for parametric reconstruction. Cylindrical surfaces in the mesh represent holes (subtractive) or bosses (additive). This task identifies these features and classifies them.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Section 4.2 CylinderFeature)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 4)
- specs/pskeeb-cad-conversion/research/technologies.md

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Add CylinderFeature dataclass with: axis, center, radius, height, type ("hole" or "boss")
2. Implement hole detection using trimesh mesh.facets for smooth surfaces
3. Identify circular cross-sections from facet vertices
4. Cluster circular facets by axis and radius to identify complete holes
5. Determine hole vs boss by surface normal direction (inward = hole)

## Dependencies
- Task 01: Project Setup & Dependencies
- Task 02: MeshParser - Parse 3MF Files
- Task 03: GeometryAnalyzer - Bounding Box & Complexity

## Implementation Approach
1. TDD: Write failing tests in `tests/test_analyzer.py` for hole detection
2. Add CylinderFeature dataclass
3. Implement circular cross-section detection from facets
4. Implement axis/radius clustering
5. Implement hole vs boss classification via normal direction
6. Run tests until passing

## Acceptance Criteria

1. **Detect Holes**
   - Given a plate mesh with holes
   - When calling GeometryAnalyzer.analyze()
   - Then cylinders list contains CylinderFeature with correct radii

2. **Hole vs Boss Classification**
   - Given a mesh with both holes and bosses
   - When analyzing
   - Then CylinderFeature.type correctly distinguishes "hole" from "boss"

3. **No Holes Case**
   - Given a solid block mesh
   - When analyzing
   - Then cylinders list is empty

4. **Hole Parameters Extracted**
   - Given a mesh with a 5mm diameter hole
   - When analyzing
   - Then detected hole radius is approximately 2.5mm

5. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_analyzer.py`
   - Then all hole detection tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: analysis, geometry, holes, trimesh
- **Required Skills**: Python, trimesh, NumPy, computational geometry
