---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: OpenSCADGenerator - Basic Output

## Description
Implement the OpenSCADGenerator class to generate valid OpenSCAD code from AnalyzedGeometry with editable parameters.

## Background
The generator transforms analyzed geometry into parametric OpenSCAD code. This task focuses on the basic structure: parameters section, module definition, and cube base shape.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Section 4.3 OpenSCADGenerator)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 5)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `src/openscad_generator.py` with OpenSCADGenerator class
2. OpenSCADGenerator.generate(geometry, name) must return valid OpenSCAD code string
3. Output must have three sections: EDITABLE PARAMETERS, DERIVED, MODULE
4. Module must use parameters with defaults
5. Render call at file end for preview
6. All numeric values rounded to 2 decimal places

## Dependencies
- Task 01: Project Setup & Dependencies
- Task 03: GeometryAnalyzer - Bounding Box & Complexity

## Implementation Approach
1. TDD: Write failing tests in `tests/test_generator.py` first
2. Define OpenSCAD template with f-strings
3. Generate parameter section from bounding box
4. Generate module definition with cube() base
5. Add render call at file end
6. Run tests until passing

## Acceptance Criteria

1. **Valid Syntax**
   - Given simple AnalyzedGeometry
   - When calling OpenSCADGenerator.generate()
   - Then output is valid OpenSCAD syntax (parsable by OpenSCAD)

2. **Parameters At Top**
   - Given AnalyzedGeometry with bounding box
   - When generating
   - Then parameters appear in EDITABLE PARAMETERS section at file top

3. **Module Definition**
   - Given geometry with name "object_15"
   - When generating
   - Then module is named "object_15" with correct signature

4. **Cube Base**
   - Given AnalyzedGeometry with bounding_box (10, 20, 5)
   - When generating
   - Then cube([length, width, height]) appears in module body

5. **Render Call**
   - Given any AnalyzedGeometry
   - When generating
   - Then module is called at file end for preview rendering

6. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_generator.py`
   - Then all basic generator tests pass

## Metadata
- **Complexity**: Low
- **Labels**: generation, openscad, templates
- **Required Skills**: Python, OpenSCAD syntax
