# Design: Split object_9.model into Two PCB Parts

## 1. Overview

**Problem:** object_9.model contains two distinct PCB parts merged into a single mesh due to export/corruption issues. Human QC identified these as "2 missing major parts" that are "slightly larger" than object_3/4.

**Solution:** Spatially split the mesh at X≈0, filtering out corrupted hole data (diameters > 50mm), and generate two separate OpenSCAD files with corrected coordinate systems.

**Key Insight:** Hole X-coordinates cluster into LEFT (-67 to -13) and RIGHT (+26 to +67) with a ~39mm gap between, proving two separate parts are merged.

---

## 2. Detailed Requirements

### REQ-1: Parse Raw Mesh Data
- Load mesh from `pskeeb5-v2.3mf_FILES/3D/Objects/object_9.model`
- Extract all vertices (x, y, z) and triangle face indices
- Parse hole data from existing `openscad/object_9.scad` as reference

### REQ-2: Spatial Split Algorithm
- Split threshold: X = 0 (center of gap zone)
- LEFT mesh: vertices where x < 0
- RIGHT mesh: vertices where x >= 0
- Handle edge case: triangles crossing split plane

### REQ-3: Corruption Filtering
- Exclude holes with diameter > 50mm (physical impossibility for PCB)
- Log excluded holes with their original values
- Known corrupted holes: 28, 57, 74, 75, 80, 90, 92, 96, 105, 109, 116, 122, 128, 163, 192, 203, 231, 245, 285, 312, 327, 331, 335, 340, 343, 348

### REQ-4: Coordinate Normalization
- Shift X coordinates so each part starts at X=0
- LEFT: newX = oldX - minX (shift positive)
- RIGHT: newX = oldX (already positive)
- Recalculate bounding boxes

### REQ-5: Output Generation
- Generate `openscad/object_9_left.scad` with ~38 valid holes
- Generate `openscad/object_9_right.scad` with ~40 valid holes
- Follow existing template from other object files

---

## 3. Architecture Overview

```mermaid
flowchart TB
    subgraph Input
        A[object_9.model<br/>5.1MB mesh]
        B[object_9.scad<br/>350+ holes ref]
    end
    
    subgraph Parser
        C[MeshParser<br/>Extract vertices/triangles]
        D[HoleParser<br/>Extract from SCAD]
    end
    
    subgraph Analyzer
        E[CoordinateClusterer]
        E1[X-coordinate histogram]
        E2[Gap detection at X≈0]
        E --> E1
        E1 --> E2
    end
    
    subgraph Splitter
        F[SpatialSplitter]
        F1[Filter by X threshold]
        F2[Corruption filter<br/>diameter > 50mm]
        F3[Normalize coordinates]
        F --> F1
        F1 --> F2
        F2 --> F3
    end
    
    subgraph Output
        G[object_9_left.scad<br/>~38 valid holes]
        H[object_9_right.scad<br/>~40 valid holes]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E2 --> F
    F --> G
    F --> H
```

---

## 4. Components and Interfaces

### 4.1 MeshParser

**Responsibility:** Load raw mesh data from 3MF object file.

**Interface:**
```python
class MeshParser:
    def parse_object_model(filepath: str) -> MeshData:
        """Parse .model XML and return structured mesh data."""
        
@dataclass
class MeshData:
    vertices: list[tuple[float, float, float]]
    triangles: list[tuple[int, int, int]]
    bbox: tuple[float, float, float, float, float, float]  # minX, maxX, minY, maxY, minZ, maxZ
```

### 4.2 HoleParser

**Responsibility:** Extract hole parameters from existing SCAD file.

**Interface:**
```python
class HoleParser:
    def parse_scad_holes(filepath: str) -> list[HoleData]:
        """Parse hole_XXX_diameter/x/y from SCAD file."""

@dataclass
class HoleData:
    id: int
    diameter: float
    x: float
    y: float
    is_valid: bool  # True if diameter < 50mm
```

### 4.3 SpatialSplitter

**Responsibility:** Split mesh and holes into LEFT/RIGHT parts.

**Interface:**
```python
class SpatialSplitter:
    def __init__(self, split_x: float = 0.0, max_valid_diameter: float = 50.0):
        self.split_x = split_x
        self.max_valid_diameter = max_valid_diameter
    
    def split_holes(holes: list[HoleData]) -> tuple[list[HoleData], list[HoleData]]:
        """Return (left_holes, right_holes) filtered and normalized."""
    
    def split_mesh(mesh: MeshData) -> tuple[MeshData, MeshData]:
        """Return (left_mesh, right_mesh) split by X threshold."""

@dataclass
class SplitResult:
    left_mesh: MeshData
    right_mesh: MeshData
    left_holes: list[HoleData]
    right_holes: list[HoleData]
    excluded_holes: list[HoleData]  # Corrupted holes
```

### 4.4 OpenSCADGenerator

**Responsibility:** Generate SCAD file from split data.

**Interface:**
```python
class OpenSCADGenerator:
    def generate(
        name: str, 
        mesh: MeshData, 
        holes: list[HoleData],
        source_object: str = "object_9"
    ) -> str:
        """Generate OpenSCAD module code."""
```

---

## 5. Data Models

```mermaid
classDiagram
    class MeshData {
        +vertices: List~Tuple~float,float,float~~
        +triangles: List~Tuple~int,int,int~~
        +bbox: Tuple~float,float,float,float,float,float~
    }
    
    class HoleData {
        +id: int
        +diameter: float
        +x: float
        +y: float
        +is_valid: bool
    }
    
    class SplitResult {
        +left_mesh: MeshData
        +right_mesh: MeshData
        +left_holes: List~HoleData~
        +right_holes: List~HoleData~
        +excluded_holes: List~HoleData~
    }
    
    class GeneratedSCAD {
        +filename: str
        +content: str
        +hole_count: int
        +bbox: Tuple~float,float,float~
    }
    
    MeshData --> SplitResult : split into
    HoleData --> SplitResult : categorized in
    SplitResult --> GeneratedSCAD : generates
```

---

## 6. Split Algorithm Detail

### 6.1 Hole Classification

```python
def classify_hole(hole: HoleData, split_x: float = 0.0, max_diameter: float = 50.0) -> str:
    """Classify hole as LEFT, RIGHT, or CORRUPTED."""
    if hole.diameter > max_diameter:
        return "CORRUPTED"
    if hole.x < split_x:
        return "LEFT"
    return "RIGHT"
```

### 6.2 Coordinate Normalization

```python
def normalize_holes(holes: list[HoleData], x_offset: float) -> list[HoleData]:
    """Shift X coordinates so minimum is at origin."""
    min_x = min(h.x for h in holes)
    for h in holes:
        h.x = h.x - min_x + x_offset
    return holes
```

### 6.3 Expected Results

| Metric | LEFT | RIGHT |
|--------|------|-------|
| X range (original) | -67 to 0 | 0 to +68 |
| X range (normalized) | 0 to 67 | 0 to 68 |
| Valid holes | ~38 | ~40 |
| Corrupted excluded | ~2 | ~2 |

---

## 7. Error Handling

### 7.1 Failure Modes

| Error | Detection | Recovery |
|-------|-----------|----------|
| No holes in LEFT cluster | Count == 0 after split | Warning - may indicate wrong split point |
| No holes in RIGHT cluster | Count == 0 after split | Warning - may indicate wrong split point |
| All holes corrupted | All fail diameter check | Error - source data unusable |
| Triangle crossing split plane | Vertices span X=0 | Clip or duplicate triangle |

### 7.2 Logging

```
INFO: Parsing object_9.model - 12345 vertices, 24680 triangles
INFO: Parsing object_9.scad - 353 holes found
INFO: Split threshold: X=0.0
INFO: LEFT cluster: 42 holes, X range [-67.89, -0.03]
INFO: RIGHT cluster: 45 holes, X range [+0.15, +67.89]
WARN: Excluded 26 corrupted holes (diameter > 50mm)
WARN: Corrupted holes: 28, 57, 74, 75, 80, 90...
INFO: Generated object_9_left.scad - 38 valid holes
INFO: Generated object_9_right.scad - 40 valid holes
```

---

## 8. Testing Strategy

### 8.1 Unit Tests

```python
def test_hole_classification_left():
    hole = HoleData(id=1, diameter=3.0, x=-10.0, y=5.0)
    assert classify_hole(hole) == "LEFT"

def test_hole_classification_right():
    hole = HoleData(id=1, diameter=3.0, x=10.0, y=5.0)
    assert classify_hole(hole) == "RIGHT"

def test_hole_classification_corrupted():
    hole = HoleData(id=1, diameter=100.0, x=10.0, y=5.0)
    assert classify_hole(hole) == "CORRUPTED"

def test_coordinate_normalization():
    holes = [HoleData(id=1, diameter=2.0, x=-50.0, y=0), 
             HoleData(id=2, diameter=2.0, x=-30.0, y=0)]
    normalized = normalize_holes(holes, x_offset=0)
    assert normalized[0].x == 0.0
    assert normalized[1].x == 20.0
```

### 8.2 Integration Tests

```bash
# Run split
python split_object_9.py

# Verify output files exist
test -f openscad/object_9_left.scad
test -f openscad/object_9_right.scad

# Verify files render in OpenSCAD
openscad -o /dev/null openscad/object_9_left.scad
openscad -o /dev/null openscad/object_9_right.scad

# Verify hole counts
grep -c "hole_.*_diameter" openscad/object_9_left.scad
grep -c "hole_.*_diameter" openscad/object_9_right.scad
```

### 8.3 Visual Verification

1. Open `object_9_left.scad` in OpenSCAD
2. Compare to video at t=321 (left side)
3. Open `object_9_right.scad` in OpenSCAD
4. Compare to video at t=199 (right side)
5. Verify approximate visual match

---

## 9. Appendices

### 9.1 Known Corrupted Holes

From analysis of object_9.scad, these holes have diameter > 50mm and should be excluded:

| Hole ID | Diameter | X | Y | Notes |
|---------|----------|---|---|-------|
| 28 | 12,083,572 | 43.41 | -6,041,795 | Extreme corruption |
| 57 | 61.06 | 39.26 | 40.08 | |
| 74 | 32.76 | 32.07 | 6.29 | |
| 75 | 45.92 | 26.28 | 10.74 | |
| 80 | 121.22 | -12.55 | 24.05 | |
| 90 | 59.30 | 17.72 | -27.23 | |
| 92 | 21.54 | 33.26 | -15.32 | |
| 96 | 45.34 | 37.96 | 10.49 | |
| 105 | 21.84 | 31.21 | -15.46 | |
| 109 | 18.90 | -22.29 | -0.57 | |
| 116 | 21.52 | -22.74 | -15.31 | |
| 122 | 295.02 | 114.78 | 17.20 | Extreme |
| 128 | 21.52 | -24.85 | -15.31 | |
| 163 | 10.56 | -5.77 | -1.46 | |
| 192 | 15.12 | -17.80 | 10.25 | |
| 203 | 136.72 | -37.27 | 56.09 | Extreme |
| 231 | 306.22 | -69.86 | 142.93 | Extreme |
| 245 | 224.52 | -13.51 | -110.67 | Extreme |
| 285 | 13.26 | -45.60 | -53.57 | |
| 312 | 36.30 | -46.73 | -25.61 | |
| 327 | 43.78 | 20.13 | 55.84 | |
| 331 | 51.70 | -11.61 | 52.14 | |
| 335 | 69.74 | -34.84 | 48.43 | |
| 340 | 31.70 | -39.53 | 42.61 | |
| 343 | 28.92 | -10.56 | 53.39 | |
| 348 | 25.38 | -27.05 | 49.37 | |

### 9.2 Video Reference URLs

- **Right side PCB**: https://youtu.be/UxQ_yc_v1pM?t=199
- **Left side PCB**: https://youtu.be/UxQ_yc_v1pM?t=321

### 9.3 Implementation Notes

1. **Simplify first**: Start with hole-based split (from SCAD file), defer full mesh splitting if complex
2. **Mesh split optional**: If triangle clipping is complex, generate SCAD with just hole positions and use bounding box for outline
3. **Re-number holes**: Output files should renumber holes starting from 1 for clarity

### 9.4 Confidence Assessment

| Decision | Confidence | Rationale |
|----------|------------|-----------|
| Split at X=0 | 85% | Gap zone -13 to +26 clearly visible in hole distribution |
| Exclude holes > 50mm | 95% | Physical impossibility for PCB holes |
| Two parts are LEFT/RIGHT PCB | 80% | Matches video reference and human QC description |

**Overall confidence: 80%** - Proceed with implementation, document in decisions.md
