# Technologies Available

## Runtime Environment

| Technology | Version | Status | Notes |
|------------|---------|--------|-------|
| Python | 3.13.11 | Available | Via conda (miniconda3) |
| NumPy | 2.4.1 | Installed | For vertex/triangle math |
| trimesh | - | **NOT INSTALLED** | Need `pip install trimesh` |
| xml.etree.ElementTree | Built-in | Available | For 3MF XML parsing (fallback) |

## Required Installation

```bash
source ~/my_sync/Obsidian/OPC/.opencode/scripts/opc-env.sh
pip install trimesh
```

## trimesh Capabilities (for mesh analysis)

### Loading 3MF
```python
import trimesh
mesh = trimesh.load_mesh('path/to/file.3mf')
# OR load individual .model files from 3MF archive
mesh = trimesh.load_mesh('pskeeb5-v2.3mf_FILES/3D/Objects/object_2.model')
```

### Bounding Box
```python
mesh.bounds      # [[min_x, min_y, min_z], [max_x, max_y, max_z]]
mesh.extents     # [length, width, height]
mesh.bounding_box_oriented.primitive.extents  # Minimum volume OBB
```

### Facets (Coplanar Face Groups)
```python
mesh.facets      # List of face indices grouped by coplanar adjacency
# Each facet is a group of faces that share the same plane
# Useful for detecting planar faces in the mesh
```

### Curvature Analysis
```python
from trimesh.curvature import discrete_mean_curvature_measure, discrete_gaussian_curvature_measure
# Can help identify cylindrical regions (high curvature areas)
```

### Convex Decomposition
```python
# Requires: pip install vhacdx
parts = mesh.convex_decomposition()
# Decomposes mesh into convex parts
```

## Key trimesh Properties

| Property | Description | Use Case |
|----------|-------------|----------|
| `mesh.vertices` | Nx3 array of vertex coordinates | Dimension extraction |
| `mesh.faces` | Mx3 array of triangle vertex indices | Geometry structure |
| `mesh.bounds` | Min/max corners of AABB | Overall dimensions |
| `mesh.extents` | XYZ dimensions of AABB | Overall dimensions |
| `mesh.facets` | Groups of coplanar faces | Planar face detection |
| `mesh.face_normals` | Normal vectors per face | Face orientation |
| `mesh.is_watertight` | Boolean - sealed mesh | Quality check |
| `mesh.convex_hull` | Convex hull mesh | Simplification |

## Cylinder/Hole Detection Strategy

trimesh does NOT have built-in cylinder/hole detection. Implement:

1. **Facet-based approach**: Identify planar faces via `mesh.facets`, find faces with high vertex density around circular patterns
2. **Curvature-based approach**: Use `discrete_mean_curvature_measure` to find high-curvature regions (cylindrical walls)
3. **Bounding cylinder**: `mesh.bounding_cylinder` gives minimum volume cylinder - not directly useful for holes

### Suggested Implementation
```python
# Approach 1: Look for axis-aligned cylindrical patterns
# Group vertices by Z-coordinate, check for circular patterns in XY plane

# Approach 2: Analyze face normals
# Cylindrical faces have normals perpendicular to cylinder axis

# Approach 3: Section analysis
# Slice mesh at Z heights, find circular patterns in cross-section
```

## OpenSCAD Generation

No libraries needed - generate text output directly:

```python
def generate_openscad(name, params, body):
    return f'''
// Part: {name}
// Generated from 3MF mesh

// ========== EDITABLE PARAMETERS ==========
{params}

// ========== MODULE ==========
module {name}(...) {{
    {body}
}}

{name}();
'''
```

## Optional Enhancements

| Library | Purpose | Install |
|---------|---------|---------|
| vhacdx | Convex decomposition | `pip install vhacdx` |
| scipy | Advanced math (clustering) | `pip install scipy` |
| rtree | Spatial indexing | `pip install rtree` |
