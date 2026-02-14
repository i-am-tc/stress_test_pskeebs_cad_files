---
status: completed
created: 2026-02-15
started: 2026-02-15
completed: 2026-02-15
---
# Task: SCADWriter

## Description
Create the `SCADWriter` class that generates OpenSCAD files from hole data with proper formatting and renumbered holes.

## Background
After splitting, we need to generate two new SCAD files (`object_9_left.scad` and `object_9_right.scad`). The writer must follow the existing template format, re-number holes starting from 1, and round values to 2 decimal places.

## Reference Documentation
**Required:**
- Design: specs/object9-split/design.md

**Additional References:**
- specs/object9-split/context.md (SCAD template format)
- specs/object9-split/plan.md (output requirements)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `SCADWriter` class with `@classmethod write(filepath, name, holes, length, width, height=20.0)`
2. Include header comment with part name and generation source
3. Include dimension variables (overall_length, overall_width, overall_height)
4. Re-number holes starting from 1 (not original IDs)
5. Round all numeric values to 2 decimal places
6. Generate valid OpenSCAD syntax

## Dependencies
- task-01-data-models (requires HoleData dataclass)

## Implementation Approach
1. TDD: Write failing tests for header, dimensions, renumbering, rounding
2. Implement template-based writer to pass tests
3. Verify output renders in OpenSCAD
4. Run `pytest tests/test_scad_writer.py -v`

## Acceptance Criteria

1. **Header Present**
   - Given name="object_9_left"
   - When calling SCADWriter.write()
   - Then output file contains "// Part: object_9_left"

2. **Dimensions Included**
   - Given length=68.0, width=110.0, height=20.0
   - When calling SCADWriter.write()
   - Then output contains "overall_length = 68.00"
   - And output contains "overall_width = 110.00"

3. **Holes Renumbered**
   - Given 10 holes with original IDs [27, 30, 35, ...]
   - When calling SCADWriter.write()
   - Then output has hole_1, hole_2, ... hole_10 (not original IDs)

4. **Rounding to 2 Decimals**
   - Given hole with diameter=3.845678
   - When calling SCADWriter.write()
   - Then output contains "diameter = 3.85"

5. **Valid SCAD Syntax**
   - Given any valid hole data
   - When calling SCADWriter.write()
   - Then output file can be parsed by OpenSCAD without errors

6. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_scad_writer.py`
   - Then all tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: output, formatting
- **Required Skills**: Python string formatting, file I/O
