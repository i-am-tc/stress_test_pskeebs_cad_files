---
status: completed
created: 2026-02-15
started: 2026-02-15
completed: 2026-02-15
---
# Task: Data Models

## Description
Create the `HoleData` dataclass that represents a single hole with its properties and validity check.

## Background
The object_9 split requires a data model to represent holes extracted from the SCAD file. Each hole has an ID, diameter, and X/Y coordinates. Some holes have corrupted diameter values (>50mm) and must be identified via an `is_valid` property.

## Reference Documentation
**Required:**
- Design: specs/object9-split/design.md

**Additional References:**
- specs/object9-split/context.md (codebase patterns)
- specs/object9-split/plan.md (overall strategy)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `HoleData` dataclass with fields: `id: int`, `diameter: float`, `x: float`, `y: float`
2. Add `is_valid` property that returns `True` if diameter < 50.0
3. Follow dataclass pattern used elsewhere in codebase
4. No external dependencies required (stdlib only)

## Dependencies
- None (foundation task)

## Implementation Approach
1. TDD: Write failing tests for HoleData creation and validity check
2. Implement minimal dataclass to pass tests
3. Verify tests pass with `pytest tests/test_hole_data.py -v`

## Acceptance Criteria

1. **HoleData Creation**
   - Given valid parameters (id=1, diameter=3.84, x=-48.87, y=-6.03)
   - When creating HoleData instance
   - Then instance has all properties correctly set

2. **Valid Diameter Check**
   - Given HoleData with diameter=3.0
   - When checking is_valid property
   - Then returns True

3. **Invalid Diameter Check**
   - Given HoleData with diameter=100.0
   - When checking is_valid property
   - Then returns False

4. **Boundary Check**
   - Given HoleData with diameter=49.99
   - When checking is_valid property
   - Then returns True

5. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_hole_data.py`
   - Then all tests pass

## Metadata
- **Complexity**: Low
- **Labels**: data-model, foundation
- **Required Skills**: Python dataclasses
