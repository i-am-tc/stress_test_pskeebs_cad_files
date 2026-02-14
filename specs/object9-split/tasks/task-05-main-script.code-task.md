---
status: completed
created: 2026-02-15
started: 2026-02-15
completed: 2026-02-15
---
# Task: Main Script

## Description
Create the `split_object_9.py` main script that orchestrates the entire split process and produces the final output files.

## Background
This is the integration step that combines HoleParser, SpatialSplitter, and SCADWriter to transform `openscad/object_9.scad` into two separate files: `object_9_left.scad` and `object_9_right.scad`.

## Reference Documentation
**Required:**
- Design: specs/object9-split/design.md

**Additional References:**
- specs/object9-split/context.md (file paths, verification steps)
- specs/object9-split/plan.md (integration flow)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `split_object_9.py` in project root
2. Use HoleParser to extract 353 holes from source
3. Use SpatialSplitter with split_x=0.0, max_diameter=50.0
4. Calculate dimensions from hole positions (add margin)
5. Use SCADWriter to generate both output files
6. Print progress and summary to stdout

## Dependencies
- task-02-hole-parser (requires HoleParser)
- task-03-spatial-splitter (requires SpatialSplitter)
- task-04-scad-writer (requires SCADWriter)

## Implementation Approach
1. TDD: Write integration test that runs script and checks output files
2. Implement main() function combining all components
3. Run script and verify output files exist
4. Verify output files render in OpenSCAD
5. Run `pytest tests/test_object9_split.py -v`

## Acceptance Criteria

1. **Output Files Created**
   - When running `python split_object_9.py`
   - Then `openscad/object_9_left.scad` exists
   - And `openscad/object_9_right.scad` exists

2. **Left File Has Reasonable Holes**
   - Given script execution
   - When parsing `object_9_left.scad`
   - Then hole count is ~100-150 valid holes

3. **Right File Has Reasonable Holes**
   - Given script execution
   - When parsing `object_9_right.scad`
   - Then hole count is ~100-150 valid holes

4. **All Valid Holes Accounted**
   - Given left + right + excluded holes
   - When summing counts
   - Then total equals original valid holes (353 - corrupted)

5. **No Corrupted Holes in Output**
   - Given output files
   - When searching for diameter >= 50
   - Then no matches found

6. **Coordinates Normalized**
   - Given output files
   - When checking minimum X position
   - Then X >= 0 in both files

7. **Integration Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_object9_split.py`
   - Then all tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: integration, orchestration
- **Required Skills**: Python, component integration
