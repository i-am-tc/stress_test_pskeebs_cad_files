---
status: completed
created: 2026-02-15
started: 2026-02-15
completed: 2026-02-15
---
# Task: SpatialSplitter

## Description
Create the `SpatialSplitter` class that divides holes into LEFT and RIGHT parts based on X-coordinate threshold, filters corrupted holes, and normalizes coordinates.

## Background
Hole X-coordinates in object_9 cluster into two groups: LEFT (-67 to 0) and RIGHT (0 to +68) with a gap zone around X=0. The splitter must classify holes, filter out corrupted ones (diameter > 50mm), and normalize X coordinates so each part starts at X=0.

## Reference Documentation
**Required:**
- Design: specs/object9-split/design.md

**Additional References:**
- specs/object9-split/context.md (split threshold, corrupted hole list)
- specs/object9-split/plan.md (split algorithm)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `SpatialSplitter` class with configurable `split_x` (default 0.0) and `max_diameter` (default 50.0)
2. Create `SplitResult` dataclass with `left: list[HoleData]`, `right: list[HoleData]`, `excluded: list[HoleData]`
3. Implement `split(holes: list[HoleData]) -> SplitResult` method
4. Normalize X coordinates: shift so minimum X becomes 0 for each part
5. X < split_x goes LEFT, X >= split_x goes RIGHT

## Dependencies
- task-01-data-models (requires HoleData dataclass)

## Implementation Approach
1. TDD: Write failing tests for classification, filtering, normalization
2. Implement split logic to pass tests
3. Verify with edge cases (holes at X=0, all corrupted, etc.)
4. Run `pytest tests/test_spatial_splitter.py -v`

## Acceptance Criteria

1. **Classify Left**
   - Given hole with x=-50.0, diameter=3.0
   - When calling splitter.split()
   - Then hole appears in result.left

2. **Classify Right**
   - Given hole with x=50.0, diameter=3.0
   - When calling splitter.split()
   - Then hole appears in result.right

3. **Boundary at X=0**
   - Given hole with x=0.0, diameter=3.0
   - When calling splitter.split()
   - Then hole appears in result.right (X >= 0 goes right)

4. **Filter Corrupted**
   - Given mix of valid (diameter=3.0) and invalid (diameter=100.0) holes
   - When calling splitter.split()
   - Then result.left and result.right contain only valid holes
   - And result.excluded contains corrupted holes

5. **Normalize Coordinates**
   - Given holes at x=[-50.0, -30.0]
   - When calling splitter.split()
   - Then result.left has x=[0.0, 20.0]

6. **Return Counts**
   - Given 100 holes: 50 left, 45 right, 5 corrupted
   - When calling splitter.split()
   - Then len(result.left)=50, len(result.right)=45, len(result.excluded)=5

7. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_spatial_splitter.py`
   - Then all tests pass

## Metadata
- **Complexity**: Medium
- **Labels**: spatial, algorithm
- **Required Skills**: Python dataclasses, coordinate math
