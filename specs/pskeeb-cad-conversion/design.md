# Design: 3MF to OpenSCAD Conversion

## 1. Overview

**Problem:** Convert 10 triangulated mesh objects (3MF format) to parametric OpenSCAD files that allow dimension editing, hole resizing, and adding chamfers/fillets.

**Solution:** Reverse-engineer mesh geometry to reconstruct parametric primitives, then generate OpenSCAD modules with editable parameters.

**Key Challenge:** Mesh data is lossy - original parametric features (chamfers, fillets, hole definitions) are baked into triangle vertices. We must infer primitive shapes and reconstruct editable parameters.

---

## 2. Detailed Requirements

### REQ-1: Parse 3MF Mesh Data
- Extract vertex coordinates (x, y, z) from XML
- Extract triangle face indices
- Handle unit conversion (already in mm)

### REQ-2: Identify Geometric Primitives
- Detect planar faces (groups of co-planar triangles)
- Detect cylindrical surfaces (hole walls, bosses)
- Detect bounding boxes for overall dimensions
- Identify axis-aligned vs. arbitrary orientations

### REQ-3: Extract Editable Parameters
- Overall dimensions (length, width, height)
- Hole positions (center x, y)
- Hole diameters/radii
- Fillet/chamfer edge locations (for adding new ones)
- Wall thicknesses

### REQ-4: Generate OpenSCAD Code
- One `.scad` file per valid mesh object
- Named parameters at file top (editable section)
- Module that constructs shape using parameters
- Clear parameter documentation (comments)

### REQ-5: Handle Edge Cases
- Skip empty mesh files (object_47, object_60)
- Handle complex curved surfaces (approximate or skip with warning)
- Handle non-manifold geometry (log warning)

### REQ-6: Documentation
- Record conversion methodology in `changes_made_to_system.md`
- Document any manual intervention required
- Note approximation decisions

---

## 3. Architecture Overview

```mermaid
flowchart TB
    subgraph Input
        A[3MF Files<br/>10 mesh objects]
    end
    
    subgraph Parser
        B[XML Parser<br/>Extract vertices/triangles]
    end
    
    subgraph Analyzer
        C[Geometry Analyzer]
        C1[Face Detection]
        C2[Primitive Recognition]
        C3[Dimension Extraction]
        C --> C1
        C --> C2
        C --> C3
    end
    
    subgraph Generator
        D[OpenSCAD Generator]
        D1[Parameter Extraction]
        D2[Code Templates]
        D3[File Writer]
        D --> D1
        D --> D2
        D --> D3
    end
    
    subgraph Output
        E[.scad Files<br/>10 parametric modules]
        F[changes_made_to_system.md]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

---

## 4. Components and Interfaces

### 4.1 MeshParser

**Responsibility:** Parse 3MF XML and extract raw geometry data.

**Interface:**
```python
class MeshParser:
    def parse_3mf(filepath: str) -> MeshData:
        """Parse 3MF file and return structured mesh data."""
        
@dataclass
class MeshData:
    vertices: list[tuple[float, float, float]]  # (x, y, z) coordinates
    triangles: list[tuple[int, int, int]]       # vertex indices
    unit: str = "millimeter"
```

### 4.2 GeometryAnalyzer

**Responsibility:** Analyze mesh to identify primitives and extract dimensions.

**Interface:**
```python
class GeometryAnalyzer:
    def analyze(mesh: MeshData) -> AnalyzedGeometry:
        """Identify primitives and extract parametric dimensions."""

@dataclass
class AnalyzedGeometry:
    bounding_box: tuple[float, float, float]  # (x, y, z) dimensions
    planar_faces: list[PlanarFace]
    cylinders: list[CylinderFeature]  # holes, bosses
    complexity: str  # "simple", "moderate", "complex"

@dataclass  
class PlanarFace:
    normal: tuple[float, float, float]
    vertices: list[tuple[float, float, float]]
    area: float

@dataclass
class CylinderFeature:
    axis: str  # "x", "y", "z"
    center: tuple[float, float]  # position on face
    radius: float
    height: float
    type: str  # "hole" or "boss"
```

### 4.3 OpenSCADGenerator

**Responsibility:** Generate parametric OpenSCAD code from analyzed geometry.

**Interface:**
```python
class OpenSCADGenerator:
    def generate(geometry: AnalyzedGeometry, name: str) -> str:
        """Generate OpenSCAD module code."""
```

**Output Template:**
```openscad
// Part: object_2
// Generated from 3MF mesh
// Dimensions rounded to 0.01mm precision

// ========== EDITABLE PARAMETERS ==========
overall_length = 140.0;    // X dimension
overall_width = 70.0;      // Y dimension  
overall_height = 5.0;      // Z dimension

hole_1_diameter = 5.0;
hole_1_x = 10.0;
hole_1_y = 35.0;
// ... more parameters

// ========== DERIVED (edit with caution) ==========
$fn = 32;  // circle resolution

// ========== MODULE ==========
module object_2(
    length=overall_length,
    width=overall_width,
    height=overall_height,
    // ... more params
) {
    difference() {
        cube([length, width, height]);
        translate([hole_1_x, hole_1_y, -1])
            cylinder(d=hole_1_diameter, h=height+2);
        // ... more features
    }
}

// Render for preview
object_2();
```

---

## 5. Data Models

### 5.1 Processing Pipeline State

```mermaid
classDiagram
    class MeshData {
        +vertices: List~Tuple~float,float,float~~
        +triangles: List~Tuple~int,int,int~~
        +unit: str
    }
    
    class AnalyzedGeometry {
        +bounding_box: Tuple~float,float,float~
        +planar_faces: List~PlanarFace~
        +cylinders: List~CylinderFeature~
        +complexity: str
    }
    
    class PlanarFace {
        +normal: Tuple~float,float,float~
        +vertices: List~Tuple~float,float,float~~
        +area: float
    }
    
    class CylinderFeature {
        +axis: str
        +center: Tuple~float,float~
        +radius: float
        +type: str
    }
    
    class OpenSCADModule {
        +name: str
        +parameters: List~Parameter~
        +body: str
    }
    
    class Parameter {
        +name: str
        +default_value: float
        +description: str
    }
    
    MeshData --> AnalyzedGeometry : analyzed by
    AnalyzedGeometry --> OpenSCADModule : generates
    AnalyzedGeometry --> PlanarFace : contains
    AnalyzedGeometry --> CylinderFeature : contains
    OpenSCADModule --> Parameter : contains
```

---

## 6. Error Handling

### 6.1 Failure Modes

| Error | Detection | Recovery |
|-------|-----------|----------|
| Empty mesh file | Zero vertices | Skip file, log warning |
| Non-manifold geometry | Edge sharing analysis | Proceed with warning |
| Complex curved surfaces | Primitive recognition fails | Generate approximate hull, flag for manual review |
| Floating point precision | Vertex clustering | Round to 0.01mm precision |
| No recognizable primitives | Analysis returns empty | Generate bounding box placeholder |

### 6.2 Logging Strategy

- Log level: INFO for progress, WARNING for approximations, ERROR for failures
- Output to both console and `conversion.log`
- Include source file and line numbers for debugging

---

## 7. Testing Strategy

### 7.1 Unit Tests
- MeshParser: verify vertex/triangle extraction from known 3MF
- GeometryAnalyzer: test primitive detection on synthetic meshes
- OpenSCADGenerator: validate syntax of generated code

### 7.2 Integration Tests
- Run full pipeline on all 10 mesh objects
- Verify generated .scad files render in OpenSCAD without errors
- Compare rendered output bounding boxes to source mesh dimensions

### 7.3 Manual Verification
- Open each .scad file in OpenSCAD
- Verify visual similarity to original mesh
- Test parameter modification (change dimension, re-render)

### 7.4 Acceptance Criteria
```
GIVEN 10 valid 3MF mesh files
WHEN conversion pipeline runs
THEN 10 .scad files are generated
AND each file renders without errors in OpenSCAD
AND parameters are editable at file top
AND changes_made_to_system.md documents methodology
```

---

## 8. Appendices

### 8.1 Technology Choices

| Choice | Rationale | Alternatives Considered |
|--------|-----------|------------------------|
| Python | Rich ecosystem for mesh processing, XML parsing | Node.js (less mesh libs) |
| xml.etree.ElementTree | Built-in, sufficient for 3MF structure | lxml (overkill) |
| NumPy | Efficient vertex/triangle math | Pure Python (too slow) |
| trimesh library | Robust mesh analysis | Open3D (heavier) |

### 8.2 Alternative Approaches Considered

1. **Use existing converter (mesh-to-OpenSCAD)**
   - Rejected: Limited to STL output, no parametric reconstruction
   
2. **Manual recreation**
   - Rejected: Time-consuming, error-prone for 10 parts
   
3. **AI-assisted mesh interpretation**
   - Considered for complex shapes, but adds dependency
   - May use for particularly complex objects as fallback

### 8.3 Key Constraints and Limitations

1. **Precision loss**: Mesh vertices rounded from original CAD precision
2. **No edit history**: Original fillet/chamfer parameters unrecoverable
3. **Approximation**: Complex curves become simplified primitives
4. **Manual review needed**: Some parts may require human adjustment
5. **Axis alignment assumed**: Meshes must be roughly axis-aligned for best results

### 8.4 File Size Analysis

| Object | Size | Complexity Estimate |
|--------|------|---------------------|
| object_2 | 1.3 MB | Moderate (plate with holes) |
| object_3 | 401 KB | Moderate |
| object_4 | 403 KB | Moderate |
| object_5 | 75 KB | Simple |
| object_9 | 5.3 MB | Complex (many features) |
| object_10 | 48 KB | Simple |
| object_12 | 6.7 MB | Very Complex (main body?) |
| object_15 | 19 KB | Simple |
| object_46 | 1.5 MB | Moderate-Complex |
| object_47 | 406 B | **Empty - skip** |
| object_56 | 187 KB | Moderate |
| object_60 | 406 B | **Empty - skip** |

**Priority order for conversion:** Start with smaller/simpler parts to validate pipeline before tackling object_12 (6.7 MB).
