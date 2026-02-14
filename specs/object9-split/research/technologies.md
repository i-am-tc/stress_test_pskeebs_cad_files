# Technologies and Dependencies

## Available Dependencies

From `requirements.txt`:
- `trimesh>=4.0` - 3D mesh processing (already used in geometry_analyzer.py)
- `numpy>=1.20` - Numerical operations (already used)
- `pytest>=7.0` - Testing framework
- `networkx>=3.0` - Graph algorithms
- `manifold3d>=3.0` - Manifold geometry
- `scipy>=1.0` - Scientific computing

## Python Version
Using Python 3.x with type hints (e.g., `list[tuple[float, float, float]]`).

## Testing

### Test Location
`tests/` directory with pytest.

### Test File Patterns
```python
# tests/test_parser.py
class TestMeshParser:
    VALID_3MF = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model")
    
    def test_parse_valid_3mf_returns_non_empty_vertices(self):
        mesh = MeshParser.parse_3mf(self.VALID_3MF)
        assert len(mesh.vertices) > 0
```

### Running Tests
```bash
pytest tests/
```

## External Tools

### OpenSCAD
Used for visual verification:
```bash
openscad -o /dev/null openscad/object_9_left.scad
```

## For object_9 Split Implementation

### No New Dependencies Needed
All required capabilities exist:
- XML parsing: `xml.etree.ElementTree` (stdlib)
- Regex for SCAD parsing: `re` (stdlib)
- Data structures: `dataclasses` (stdlib)
- File I/O: `pathlib.Path` (stdlib)

### Recommended Libraries (Already Available)
- `numpy` - For coordinate calculations and clustering
- `trimesh` - If mesh splitting is needed later

### Integration Points

1. **Input**: `pskeeb5-v2.3mf_FILES/3D/Objects/object_9.model` (5.3MB)
2. **Input**: `openscad/object_9.scad` (existing hole data)
3. **Output**: `openscad/object_9_left.scad`
4. **Output**: `openscad/object_9_right.scad`

### Script Location
New script should be standalone in project root:
```
/home/tc/git_repo/pskeebs_cad_files/split_object_9.py
```

Or as a module:
```
/home/tc/git_repo/pskeebs_cad_files/src/object9_splitter.py
```
