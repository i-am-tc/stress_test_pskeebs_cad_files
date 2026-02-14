---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: GeometryAnalyzer - Bounding Box & Complexity

## Description
Implement the GeometryAnalyzer class to compute bounding box dimensions and assess mesh complexity from MeshData.

## Background
The GeometryAnalyzer extracts parametric information from raw mesh data. This task focuses on bounding box calculation and complexity assessment, which are foundational for all other analysis.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Section 4.2 GeometryAnalyzer)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 3)
- specs/pskeeb-cad-conversion/research/technologies.md

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `src/geometry_analyzer.py` with AnalyzedGeometry dataclass and GeometryAnalyzer class
2. AnalyzedGeometry must contain: bounding_box (x,y,z tuple), planar_faces, cylinders, complexity (string)
3. GeometryAnalyzer.analyze(mesh) must compute bounding box from vertices
4. Dimensions must be rounded to 0.01mm precision
5. Complexity classification: "empty" for 0 vertices, "simple" for <1000 vertices, "moderate" otherwise

## Dependencies
- Task 01: Project Setup & Dependencies
- Task 02: MeshParser - Parse 3MF Files

## Implementation Approach
1. TDD: Write failing tests in `tests/test_analyzer.py` first
2. Implement AnalyzedGeometry dataclass with required fields
3. Implement bounding box calculation using NumPy (max - min per axis)
4. Round dimensions to 2 decimal places
5. Add complexity classification logic
6. Run tests until passing

## Acceptance Criteria

1. **Bounding Box Calculation**
   - Given a cube-like mesh
   - When calling GeometryAnalyzer.analyze()
   - Then bounding_box contains correct (x, y, z) dimensions

2. **Empty Mesh Handling**
   - Given MeshData with empty vertices
   - When calling GeometryAnalyzer.analyze()
   - Then complexity is "empty" and bounding_box is (0, 0, 0)

3. **Rounded Dimensions**
   - Given a mesh with floating-point vertices
   - When analyzing
   - Then dimensions are rounded to 0.01mm precision (2 decimal places)

4. **Complexity Classification**
   - Given a mesh with <1000 vertices
   - When analyzing
   - Then complexity is "simple"

5. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_analyzer.py`
   - Then all tests pass

## Metadata
- **Complexity**: Low
- **Labels**: analysis, geometry, numpy
- **Required Skills**: Python, NumPy, dataclasses
