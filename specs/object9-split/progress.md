# Progress: Split object_9.model into Two PCB Parts

## Task 01: Data Models - COMPLETED (2026-02-15)

### TDD Cycle
- **RED**: Created `tests/test_hole_data.py` with 8 tests covering:
  - HoleData creation with all properties
  - Valid diameter check (< 50mm)
  - Invalid diameter check (>= 50mm)
  - Boundary conditions
  - Corrupted extreme diameters
  
- **GREEN**: Created `src/splitter/__init__.py` and `src/splitter/models.py`:
  - `HoleData` dataclass with `id`, `diameter`, `x`, `y` fields
  - `is_valid` property returns `True` if `diameter < 50.0`

- **REFACTOR**: Code is minimal and follows codebase patterns (dataclass from stdlib)

### Test Results
```
tests/test_hole_data.py::TestHoleDataCreation::test_hole_data_has_all_properties PASSED
tests/test_hole_data.py::TestHoleDataCreation::test_hole_data_with_different_values PASSED
tests/test_hole_data.py::TestHoleDataValidity::test_valid_diameter_returns_true PASSED
tests/test_hole_data.py::TestHoleDataValidity::test_invalid_diameter_returns_false PASSED
tests/test_hole_data.py::TestHoleDataValidity::test_boundary_check_at_49_99_returns_true PASSED
tests/test_hole_data.py::TestHoleDataValidity::test_boundary_check_at_50_0_returns_false PASSED
tests/test_hole_data.py::TestHoleDataValidity::test_validity_independent_of_position PASSED
tests/test_hole_data.py::TestHoleDataValidity::test_corrupted_extreme_diameter PASSED
============================== 8 passed in 0.01s ===============================
```

### Files Created
- `src/splitter/__init__.py` (empty package init)
- `src/splitter/models.py` (HoleData dataclass)
- `tests/test_hole_data.py` (8 unit tests)

### Verification
- All 61 existing tests still pass
- No regressions introduced

---

## Task 02: Hole Parser - COMPLETED (2026-02-15)

### TDD Cycle
- **RED**: Created `tests/test_hole_parser.py` with 10 tests covering:
  - Hole count extraction (actual: 453 holes, not 353 as documented)
  - Diameter parsing
  - X/Y position parsing
  - Corrupted data preservation
  - Sorting by ID

- **GREEN**: Created `src/splitter/parser.py`:
  - `HoleParser` class with `@classmethod parse_scad(filepath: Path) -> list[HoleData]`
  - Regex patterns for diameter, x, y extraction
  - Sorted output by hole ID

- **REFACTOR**: Code follows codebase patterns (dataclass, @classmethod, logging)

### Key Discovery
- **Actual hole count: 453** (not 353 as documented in design.md)
- Corrupted holes preserved as-is; `HoleData.is_valid` handles filtering

### Test Results
```
tests/test_hole_parser.py::TestHoleParserCount::test_parse_returns_correct_hole_count PASSED
tests/test_hole_parser.py::TestHoleParserCount::test_parse_returns_list_of_hole_data PASSED
tests/test_hole_parser.py::TestHoleParserDiameter::test_parse_first_hole_diameter PASSED
tests/test_hole_parser.py::TestHoleParserDiameter::test_parse_diameter_from_line PASSED
tests/test_hole_parser.py::TestHoleParserXPosition::test_parse_first_hole_x PASSED
tests/test_hole_parser.py::TestHoleParserXPosition::test_parse_x_from_line PASSED
tests/test_hole_parser.py::TestHoleParserYPosition::test_parse_first_hole_y PASSED
tests/test_hole_parser.py::TestHoleParserYPosition::test_parse_y_from_line PASSED
tests/test_hole_parser.py::TestHoleParserCorruptedData::test_parse_corrupted_diameter_preserved PASSED
tests/test_hole_parser.py::TestHoleParserSorting::test_holes_sorted_by_id PASSED
============================== 10 passed in 0.07s ==============================
```

### Files Created
- `src/splitter/parser.py` (HoleParser class)
- `tests/test_hole_parser.py` (10 unit tests)

### Verification
- All 86 tests pass (76 existing + 10 new)
- No regressions introduced

---

## Task 03: Spatial Splitter - PENDING

## Task 04: SCAD Writer - PENDING

## Task 05: Main Script - PENDING
