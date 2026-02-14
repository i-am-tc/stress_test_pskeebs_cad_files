---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: MeshParser - Parse 3MF Files

## Description
Implement the MeshParser class to parse 3MF mesh files and extract vertex/triangle data into a structured MeshData object.

## Background
The MeshParser is the first stage of the conversion pipeline. It reads 3MF files (XML-based format) and extracts raw geometry data. The trimesh library handles the low-level parsing.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Section 4.1 MeshParser)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 2)
- specs/pskeeb-cad-conversion/research/technologies.md

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `src/mesh_parser.py` with MeshData dataclass and MeshParser class
2. MeshData must contain: vertices (list of x,y,z tuples), triangles (list of vertex index tuples), unit (default "millimeter")
3. MeshParser.parse_3mf(filepath) must use trimesh.load_mesh() to load the file
4. Handle empty mesh files gracefully (return MeshData with empty lists)

## Dependencies
- Task 01: Project Setup & Dependencies

## Implementation Approach
1. TDD: Write failing tests in `tests/test_parser.py` first
2. Implement MeshData dataclass with vertices, triangles, unit fields
3. Implement MeshParser.parse_3mf() using trimesh.load_mesh()
4. Convert trimesh vertices/faces to tuple format
5. Run tests until passing

## Acceptance Criteria

1. **Parse Valid 3MF**
   - Given a valid 3MF file (object_15.model)
   - When calling MeshParser.parse_3mf()
   - Then MeshData contains non-empty vertices and triangles lists

2. **Parse Empty 3MF**
   - Given an empty 3MF file (object_47.model)
   - When calling MeshParser.parse_3mf()
   - Then MeshData contains empty vertices and triangles lists

3. **Vertex Count Correct**
   - Given object_15.model
   - When parsing
   - Then vertex count matches trimesh's vertex count

4. **Triangle Indices Valid**
   - Given any valid 3MF file
   - When parsing
   - Then all triangle indices are less than vertex count

5. **Unit Is Millimeter**
   - Given any .model file
   - When parsing
   - Then MeshData.unit equals "millimeter"

6. **Unit Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_parser.py`
   - Then all tests pass

## Metadata
- **Complexity**: Low
- **Labels**: parsing, mesh, trimesh
- **Required Skills**: Python, trimesh, dataclasses
