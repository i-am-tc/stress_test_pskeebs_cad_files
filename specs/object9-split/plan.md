# Implementation Plan: Split object_9 into Two PCB Parts

## Overview

This plan follows TDD: tests first, then implementation. Each step produces demoable functionality.

## Test Strategy

### Unit Tests

#### HoleParser (`tests/test_hole_parser.py`)

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_parse_extracts_hole_count` | `openscad/object_9.scad` | 353 holes |
| `test_parse_extracts_diameter` | Lines with `hole_1_diameter = 3.84` | diameter=3.84 |
| `test_parse_extracts_x_position` | Lines with `hole_1_x = -48.87` | x=-48.87 |
| `test_parse_extracts_y_position` | Lines with `hole_1_y = -6.03` | y=-6.03 |
| `test_parse_handles_corrupted_diameter` | `hole_28_diameter = 12083572.34` | diameter=12083572.34 (raw) |
| `test_hole_data_has_is_valid_flag` | Hole with diameter=3.0 | is_valid=True |
| `test_hole_data_marks_invalid_diameter` | Hole with diameter=100.0 | is_valid=False |

#### SpatialSplitter (`tests/test_spatial_splitter.py`)

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_split_at_x_threshold_left` | hole.x=-50.0 | classified as LEFT |
| `test_split_at_x_threshold_right` | hole.x=50.0 | classified as RIGHT |
| `test_split_at_x_zero_goes_right` | hole.x=0.0 | classified as RIGHT |
| `test_filter_corrupted_holes` | Mix of valid/invalid diameters | Only valid returned |
| `test_normalize_coordinates_shifts_to_origin` | holes at x=[-50, -30] | x=[0, 20] |
| `test_returns_left_right_counts` | 100 holes, 50 each side | left=50, right=50 |
| `test_excluded_count_matches_corrupted` | 5 corrupted holes | excluded=5 |

#### SCADWriter (`tests/test_scad_writer.py`)

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| `test_generate_includes_header` | name="object_9_left" | Header comment present |
| `test_generate_includes_dimensions` | length=68.0, width=110.0 | Variables present |
| `test_generate_renumbers_holes_from_one` | 10 holes with original IDs 27, 30, etc. | Output IDs 1-10 |
| `test_generate_rounds_to_two_decimals` | diameter=3.845678 | diameter=3.85 |
| `test_generate_produces_valid_scad_syntax` | Any valid input | OpenSCAD can parse |

### Integration Tests

#### End-to-End Split (`tests/test_object9_split.py`)

| Test Case | Description | Expected |
|-----------|-------------|----------|
| `test_split_produces_two_files` | Run split script | `object_9_left.scad` and `object_9_right.scad` exist |
| `test_left_file_has_expected_hole_range` | Parse left output | ~100-150 valid holes |
| `test_right_file_has_expected_hole_range` | Parse right output | ~100-150 valid holes |
| `test_all_valid_holes_accounted` | left + right + excluded = total valid | True |
| `test_no_corrupted_holes_in_output` | Check for diameter > 50mm | None found |
| `test_left_coordinates_normalized` | Check min X in left | X >= 0 |

### E2E Test Scenario (Manual Verification)

**Scenario**: Generate and visually verify split PCB parts

**Steps**:
1. Run: `source ~/my_sync/Obsidian/OPC/.opencode/scripts/opc-env.sh`
2. Run: `python split_object_9.py`
3. Open `openscad/object_9_left.scad` in OpenSCAD
4. Verify it renders without errors
5. Compare to video reference: https://youtu.be/UxQ_yc_v1pM?t=321
6. Open `openscad/object_9_right.scad` in OpenSCAD
7. Verify it renders without errors
8. Compare to video reference: https://youtu.be/UxQ_yc_v1pM?t=199

**Expected Outcomes**:
- Both files render successfully in OpenSCAD
- Hole distributions look reasonable (no obvious gaps or clusters)
- Part shapes roughly match video references

---

## Implementation Steps

### Step 1: Data Models

**Files**:
- `src/hole_data.py` (new)

**Tests**:
- `test_hole_data_has_id_diameter_x_y`
- `test_hole_data_default_is_valid_true`
- `test_hole_data_is_valid_false_when_diameter_gt_50`

**Implementation**:
```python
from dataclasses import dataclass

@dataclass
class HoleData:
    id: int
    diameter: float
    x: float
    y: float
    
    @property
    def is_valid(self) -> bool:
        return self.diameter < 50.0
```

**Demo**: Can create HoleData instances and check validity

---

### Step 2: HoleParser

**Files**:
- `src/hole_parser.py` (new)
- `tests/test_hole_parser.py` (new)

**Tests**:
- `test_parse_extracts_hole_count`
- `test_parse_extracts_diameter_x_y`
- `test_parse_handles_corrupted_values`

**Implementation**:
```python
import re
from pathlib import Path
from dataclasses import dataclass
from .hole_data import HoleData

@dataclass
class HoleParser:
    @classmethod
    def parse_scad(cls, filepath: Path) -> list[HoleData]:
        content = filepath.read_text()
        holes = []
        
        # Extract all hole parameters using regex
        diameters = dict(re.findall(r'hole_(\d+)_diameter = ([\d.-]+)', content))
        x_positions = dict(re.findall(r'hole_(\d+)_x = ([\d.-]+)', content))
        y_positions = dict(re.findall(r'hole_(\d+)_y = ([\d.-]+)', content))
        
        for hole_id in diameters:
            holes.append(HoleData(
                id=int(hole_id),
                diameter=float(diameters[hole_id]),
                x=float(x_positions.get(hole_id, 0)),
                y=float(y_positions.get(hole_id, 0))
            ))
        
        return sorted(holes, key=lambda h: h.id)
```

**Demo**: Can parse `object_9.scad` and get 353 holes with correct values

---

### Step 3: SpatialSplitter

**Files**:
- `src/spatial_splitter.py` (new)
- `tests/test_spatial_splitter.py` (new)

**Tests**:
- `test_classify_left_right`
- `test_filter_corrupted`
- `test_normalize_coordinates`
- `test_split_returns_counts`

**Implementation**:
```python
from dataclasses import dataclass
from .hole_data import HoleData

@dataclass
class SplitResult:
    left: list[HoleData]
    right: list[HoleData]
    excluded: list[HoleData]

class SpatialSplitter:
    def __init__(self, split_x: float = 0.0, max_diameter: float = 50.0):
        self.split_x = split_x
        self.max_diameter = max_diameter
    
    def split(self, holes: list[HoleData]) -> SplitResult:
        left = []
        right = []
        excluded = []
        
        for hole in holes:
            if hole.diameter >= self.max_diameter:
                excluded.append(hole)
            elif hole.x < self.split_x:
                left.append(hole)
            else:
                right.append(hole)
        
        # Normalize coordinates
        left = self._normalize_x(left)
        right = self._normalize_x(right)
        
        return SplitResult(left=left, right=right, excluded=excluded)
    
    def _normalize_x(self, holes: list[HoleData]) -> list[HoleData]:
        if not holes:
            return holes
        min_x = min(h.x for h in holes)
        return [
            HoleData(id=h.id, diameter=h.diameter, x=h.x - min_x, y=h.y)
            for h in holes
        ]
```

**Demo**: Can split a list of holes into left/right with normalized coordinates

---

### Step 4: SCADWriter

**Files**:
- `src/scad_writer.py` (new)
- `tests/test_scad_writer.py` (new)

**Tests**:
- `test_generate_header`
- `test_generate_dimensions`
- `test_renumber_holes`
- `test_round_coordinates`

**Implementation**:
```python
from pathlib import Path
from .hole_data import HoleData

class SCADWriter:
    TEMPLATE = '''// Part: {name}
// Generated from object_9.model split
// Dimensions rounded to 0.01mm precision

// ========== EDITABLE PARAMETERS ==========
overall_length = {length:.2f};    // X dimension
overall_width = {width:.2f};      // Y dimension
overall_height = {height:.2f};    // Z dimension
{holes}

// ========== DERIVED (edit with caution) ==========
$fn = 32;  // circle resolution
'''
    
    @classmethod
    def write(cls, filepath: Path, name: str, holes: list[HoleData], 
              length: float, width: float, height: float = 20.0) -> None:
        hole_lines = []
        for new_id, hole in enumerate(holes, start=1):
            hole_lines.append(f'hole_{new_id}_diameter = {hole.diameter:.2f};')
            hole_lines.append(f'hole_{new_id}_x = {hole.x:.2f};')
            hole_lines.append(f'hole_{new_id}_y = {hole.y:.2f};')
        
        content = cls.TEMPLATE.format(
            name=name,
            length=length,
            width=width,
            height=height,
            holes='\n'.join(hole_lines)
        )
        
        filepath.write_text(content)
```

**Demo**: Can generate a valid .scad file from hole data

---

### Step 5: Main Script

**Files**:
- `split_object_9.py` (new, in project root)
- `tests/test_object9_split.py` (new)

**Tests**:
- `test_main_produces_output_files`
- `test_hole_counts_reasonable`

**Implementation**:
```python
#!/usr/bin/env python3
from pathlib import Path
from src.hole_parser import HoleParser
from src.spatial_splitter import SpatialSplitter
from src.scad_writer import SCADWriter

def main():
    source = Path('openscad/object_9.scad')
    output_dir = Path('openscad')
    
    # Parse
    holes = HoleParser.parse_scad(source)
    print(f'Parsed {len(holes)} holes from {source}')
    
    # Split
    splitter = SpatialSplitter(split_x=0.0, max_diameter=50.0)
    result = splitter.split(holes)
    
    print(f'LEFT: {len(result.left)} valid holes')
    print(f'RIGHT: {len(result.right)} valid holes')
    print(f'EXCLUDED: {len(result.excluded)} corrupted holes')
    print(f'Excluded IDs: {[h.id for h in result.excluded]}')
    
    # Calculate dimensions
    left_x_max = max(h.x for h in result.left) if result.left else 0
    right_x_max = max(h.x for h in result.right) if result.right else 0
    left_y_min = min(h.y for h in result.left) if result.left else 0
    left_y_max = max(h.y for h in result.left) if result.left else 0
    right_y_min = min(h.y for h in result.right) if result.right else 0
    right_y_max = max(h.y for h in result.right) if result.right else 0
    
    # Write
    SCADWriter.write(
        output_dir / 'object_9_left.scad',
        'object_9_left',
        result.left,
        length=left_x_max + 5,  # Add margin
        width=left_y_max - left_y_min + 5
    )
    
    SCADWriter.write(
        output_dir / 'object_9_right.scad',
        'object_9_right',
        result.right,
        length=right_x_max + 5,
        width=right_y_max - right_y_min + 5
    )
    
    print(f'Generated {output_dir}/object_9_left.scad')
    print(f'Generated {output_dir}/object_9_right.scad')

if __name__ == '__main__':
    main()
```

**Demo**: Running `python split_object_9.py` produces two .scad files

---

## Success Criteria

| Criterion | How to Verify |
|-----------|---------------|
| All unit tests pass | `pytest tests/` exits 0 |
| Output files exist | `test -f openscad/object_9_left.scad` |
| Output renders in OpenSCAD | `openscad -o /dev/null openscad/object_9_left.scad` |
| Hole counts reasonable | Left: ~100-150, Right: ~100-150 |
| No corrupted holes | `grep -E "diameter = [5-9][0-9]\." openscad/object_9_*.scad` returns nothing |
| Coordinates normalized | All X positions >= 0 in both files |

---

## Dependencies

- **No new dependencies** - uses only Python stdlib (re, pathlib, dataclasses)
- pytest for testing (already available)

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Split threshold wrong | X=0 is well-established from gap analysis; can adjust if needed |
| Corrupted hole count differs | Filter is conservative (50mm); adjust if too aggressive |
| Output doesn't match video | Manual visual verification in E2E test |
