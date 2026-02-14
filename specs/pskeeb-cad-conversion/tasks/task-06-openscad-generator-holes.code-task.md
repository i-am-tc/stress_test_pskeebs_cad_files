---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: OpenSCADGenerator - Holes

## Description
Extend the OpenSCADGenerator to include hole features in the generated OpenSCAD code using difference() and cylinder().

## Background
Holes are subtractive features that require OpenSCAD's difference() operation. Each hole needs a translated cylinder to be subtracted from the base shape.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Section 4.3 Output Template)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 6)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Add hole parameters to editable section (hole_N_diameter, hole_N_x, hole_N_y)
2. Generate difference() block wrapping base shape and holes
3. Each hole becomes translate() + cylinder() pair
4. Cylinder height must extend beyond part (height + 2) to ensure clean subtraction
5. Use $fn for circle resolution control

## Dependencies
- Task 01: Project Setup & Dependencies
- Task 04: GeometryAnalyzer - Hole Detection
- Task 05: OpenSCADGenerator - Basic Output

## Implementation Approach
1. TDD: Write failing tests in `tests/test_generator.py` for holes
2. Extend parameter generation for each CylinderFeature
3. Modify module body to use difference() block
4. Generate translate/cylinder pairs for each hole
5. Run tests until passing

## Acceptance Criteria

1. **Hole Cylinder Code**
   - Given AnalyzedGeometry with holes
   - When generating
   - Then cylinder() calls appear inside difference() block

2. **Multiple Holes**
   - Given AnalyzedGeometry with 3 holes
   - When generating
   - Then 3 translate/cylinder pairs are generated

3. **Hole Diameter Parameter**
   - Given a hole with radius 2.5mm
   - When generating
   - Then parameter hole_1_diameter = 5.0 appears in editable section

4. **Hole Position Parameters**
   - Given a hole at center (10, 35)
   - When generating
   - Then parameters hole_1_x = 10.0 and hole_1_y = 35.0 appear

5. **Clean Subtraction**
   - Given any hole
   - When generating cylinder code
   - Then cylinder height is base_height + 2 to ensure clean subtraction

6. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_generator.py`
   - Then all hole-related tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: generation, openscad, holes
- **Required Skills**: Python, OpenSCAD syntax
