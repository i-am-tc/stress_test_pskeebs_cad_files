# Rough Idea: Pskeeb CAD Conversion

## Source Prompt (PROMPT.md)

Convert 3D model files in folder 'pskeeb5-v2.3mf_FILES' into OpenSCAD format for customization.

## Desired Edits
- Change linear dimensions
- Add chamfers or fillets on sharp corners and edges
- Increase and decrease diameter of holes

## Acceptance Criteria
- ONE OpenSCAD file for EACH part (expect 6+)
- Files must have correct syntax and render in OpenSCAD
- Record system changes in 'changes_made_to_system.md'

## Source Analysis (Inquisitor Discovery)

### File Structure
Source is a 3MF file (BambuStudio export) containing **12 mesh objects**:
- object_2.model (1.3 MB)
- object_3.model (401 KB)
- object_4.model (403 KB)
- object_5.model (75 KB)
- object_9.model (5.3 MB)
- object_10.model (48 KB)
- object_12.model (6.7 MB)
- object_15.model (19 KB)
- object_46.model (1.5 MB)
- object_47.model (406 bytes - possibly empty)
- object_56.model (187 KB)
- object_60.model (406 bytes - possibly empty)

### Technical Challenge
3MF files contain **triangulated mesh data** (triangle soups), not parametric geometry.
Converting mesh → parametric OpenSCAD is a **reverse engineering problem**.

## Questions Asked
(To be filled during inquisition)
