---
status: completed
created: 2026-02-15
started: 2026-02-15
completed: 2026-02-15
---
# Task: HoleParser

## Description
Create the `HoleParser` class that extracts hole data from an existing OpenSCAD file using regex.

## Background
The source file `openscad/object_9.scad` contains 353 holes with their parameters defined as `hole_XXX_diameter`, `hole_XXX_x`, and `hole_XXX_y`. We need to parse these into structured `HoleData` objects for further processing.

## Reference Documentation
**Required:**
- Design: specs/object9-split/design.md

**Additional References:**
- specs/object9-split/context.md (SCAD format details)
- specs/object9-split/plan.md (test cases)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `HoleParser` class with `@classmethod parse_scad(filepath: Path) -> list[HoleData]`
2. Use regex to extract `hole_(\d+)_diameter = ([\d.-]+)` and similar for x/y
3. Handle corrupted values (e.g., diameter=12,083,572.34) - return raw value, HoleData.is_valid will filter
4. Return holes sorted by ID

## Dependencies
- task-01-data-models (requires HoleData dataclass)

## Implementation Approach
1. TDD: Write failing tests for parsing hole count, diameter, x/y extraction
2. Implement regex-based parser to pass tests
3. Test against actual `openscad/object_9.scad` file
4. Run `pytest tests/test_hole_parser.py -v`

## Acceptance Criteria

1. **Extract Hole Count**
   - Given `openscad/object_9.scad`
   - When calling `HoleParser.parse_scad()`
   - Then returns list of 353 holes

2. **Extract Diameter**
   - Given SCAD line `hole_1_diameter = 3.84;`
   - When parsing
   - Then first hole has diameter=3.84

3. **Extract X Position**
   - Given SCAD line `hole_1_x = -48.87;`
   - When parsing
   - Then first hole has x=-48.87

4. **Extract Y Position**
   - Given SCAD line `hole_1_y = -6.03;`
   - When parsing
   - Then first hole has y=-6.03

5. **Handle Corrupted Diameter**
   - Given SCAD line `hole_28_diameter = 12083572.34;`
   - When parsing
   - Then hole_28 has diameter=12083572.34 (raw value preserved, is_valid=False)

6. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_hole_parser.py`
   - Then all tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: parsing, regex
- **Required Skills**: Python regex, file I/O
