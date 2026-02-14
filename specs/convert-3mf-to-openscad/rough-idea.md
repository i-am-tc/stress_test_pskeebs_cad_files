# Rough Idea: Convert 3MF to OpenSCAD

## Initial Prompt (from PROMPT.md)

Find a way and convert the 3D model files in folder 'pskeeb5-v2.3mf_FILES' into OpenSCAD format so that I can freely edit to customize it for my use.

## Edits Desired
- Change linear dimensions
- Add chamfers or fillets on sharp corners and edges
- Increase and decrease diameter of holes

## Acceptance Criteria
- ONE OpenSCAD file for EACH part (at least 6 expected)
- Files must have correct syntax and render in OpenSCAD
- Document any system changes in 'changes_made_to_system.md'

## Source Analysis
- Source folder: `pskeeb5-v2.3mf_FILES/`
- Contains: 3MF archive structure (extracted from .3mf file)
- 3D model files: 12 `.model` files in `3D/Objects/`
- Format: 3MF uses mesh data (triangular faces) - NOT parametric

## Key Constraint
3MF files contain mesh data (triangulated surfaces), while OpenSCAD works with constructive solid geometry (CSG). Direct mesh-to-OpenSCAD conversion produces non-editable polyhedron definitions, making the desired edits (dimensions, chamfers, hole sizes) impractical.

## Q&A Log

### Q1: Source File Availability (CRITICAL)
**Asked (Iteration 1):** Do you have access to the original CAD source files (Fusion 360, SolidWorks, STEP, etc.), or are you limited to only these exported 3MF/mesh files?

**Reasoning:** 3MF files contain mesh data (triangular faces), not parametric definitions. Converting mesh → parametric OpenSCAD produces non-editable polyhedron definitions, making the desired edits (dimensions, chamfers, hole sizes) impractical or impossible.

**Status:** Awaiting response

---
*Inquisitor iteration 2 (design.start)*
