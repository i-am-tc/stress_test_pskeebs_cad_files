# Existing Patterns Research

## Source Files Analyzed

| File | Purpose | Lines |
|------|---------|-------|
| `src/mesh_parser.py` | Parse 3MF XML to extract vertices/triangles | 44 |
| `src/geometry_analyzer.py` | Analyze mesh, detect cylinder holes | 277 |
| `src/openscad_generator.py` | Generate SCAD code from geometry | 151 |
| `src/main.py` | CLI entry point with argparse | 106 |

## Coding Conventions

### Dataclasses for Data Models
All data structures use `@dataclass`:
```python
# src/mesh_parser.py:6-10
@dataclass
class MeshData:
    vertices: list[tuple[float, float, float]]
    triangles: list[tuple[int, int, int]]
    unit: str = "millimeter"
```

### Class Methods for Operations
Use `@classmethod` pattern for class-level operations:
```python
# src/mesh_parser.py:16-23
@classmethod
def parse_3mf(cls, filepath: Path | str) -> MeshData:
    tree = ET.parse(str(filepath))
    root = tree.getroot()
    ...
    return MeshData(vertices=vertices, triangles=triangles, unit=unit)
```

### XML Namespace Handling
3MF files use XML namespace `http://schemas.microsoft.com/3dmanufacturing/core/2015/02`:
```python
# src/mesh_parser.py:14
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}

# Usage in findall:
root.findall(".//m:vertex", cls.NS)
root.findall(".//m:triangle", cls.NS)
```

### Coordinate Rounding
Round to 2 decimal places using `round(value, 2)`:
```python
# src/openscad_generator.py:56-57
f"[{round(v[0], 2)}, {round(v[1], 2)}, {round(v[2], 2)}]"
```

### Logging Pattern
Use Python logging module with INFO level:
```python
# src/main.py:10-11
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)
```

### Exception Handling
Use broad try/except for processing multiple files:
```python
# src/main.py:42-48
try:
    result = convert(model_file, output_dir)
    if result is None:
        logger.warning("Skipped empty/invalid mesh: %s", model_file.name)
except Exception as e:
    logger.warning("Failed to process %s: %s", model_file.name, e)
```

## SCAD Output Format

### File Structure
```openscad
// Part: {name}
// Generated from 3MF mesh
// Dimensions rounded to 0.01mm precision

// ========== EDITABLE PARAMETERS ==========
overall_length = {length};    // X dimension
overall_width = {width};      // Y dimension
overall_height = {height};    // Z dimension
hole_1_diameter = {d};    // Hole 1 diameter
hole_1_x = {x};      // Hole 1 X position
hole_1_y = {y};      // Hole 1 Y position
...

// ========== DERIVED (edit with caution) ==========
$fn = 32;  // circle resolution

// Mesh geometry: {n} vertices, {m} faces
module {name}() {
    polyhedron(
        points = [...],
        faces = [...]
    );
}

// Render for preview
{name}();
```

### Hole Parameter Format
Each hole has 3 lines (diameter, x, y):
```openscad
hole_{i}_diameter = {value};    // Hole {i} diameter
hole_{i}_x = {value};      // Hole {i} X position
hole_{i}_y = {value};      // Hole {i} Y position
```

## Key Observations for object_9 Split

1. **Hole-only approach is valid**: The design suggests hole-based split only (appendix 9.3). The existing `openscad_generator.py` already generates hole parameters separately from mesh geometry.

2. **Parser already exists**: `MeshParser.parse_3mf()` can parse object_9.model directly.

3. **No existing hole parser**: Need to create new `HoleParser` to extract holes from existing `object_9.scad` file.

4. **Coordinate system**: Holes in object_9.scad use X range [-69.86, +67.89] with split point at X=0.

5. **Corrupted hole IDs in source**: object_9.scad has holes with diameter > 50mm at IDs: 28, 57, 74, 75, 80, 90, 92, 96, 105, 109, 116, 122, 128, 163, 192, 203, 231, 245, 285, 312, 327, 331, 335, 340, 343, 348.
