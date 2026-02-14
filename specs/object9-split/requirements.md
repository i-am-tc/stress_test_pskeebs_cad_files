# Requirements: Split object_9.model into Two PCB Parts

## Problem Statement

object_9.model (5.1MB, 135.78mm X) contains **two PCB parts merged into one mesh** due to mesh corruption. Human QC identified these as "2 missing major parts" that are "slightly larger than object_3.scad and object_4.scad."

## Evidence

### Hole Position Clustering Analysis

From `openscad/object_9.scad`, hole X-coordinates cluster into two distinct groups:

| Cluster | X Range | Hole Count | Notes |
|---------|---------|------------|-------|
| LEFT | -67.89 to ~0 | ~38 valid holes | PCB left side |
| RIGHT | +26 to +67.89 | ~40 valid holes | PCB right side |
| GAP | -13 to +26 | ~39mm gap | Almost no holes - separation zone |

### Mesh Corruption Evidence

Several holes have impossible dimensions:
- `hole_28_diameter = 12,083,572mm` (12 million mm!)
- `hole_28_y = -6,041,795mm`
- `hole_80_diameter = 121.22mm`
- `hole_122_diameter = 295mm`
- `hole_231_diameter = 306mm`
- `hole_245_diameter = 224mm`

### Size Comparison

| Part | X Dimension | Notes |
|------|-------------|-------|
| object_3 | 129.4mm | PAIR1 trackpoint side |
| object_4 | 129.4mm | PAIR1 oled side |
| object_9 (merged) | 135.78mm | Contains BOTH parts |
| object_9_left (est.) | ~68mm | "Slightly larger" per side |
| object_9_right (est.) | ~68mm | "Slightly larger" per side |

### Video Reference

- **Right side**: https://youtu.be/UxQ_yc_v1pM?t=199
- **Left side**: https://youtu.be/UxQ_yc_v1pM?t=321

## Human Guidance

> "note that there are absolutely no parts in this that is 20mm thick!"
> "20mm thick in the sense of full solid. 20mm height yes - maybe."

This confirms object_9 (listed as 20mm height) is NOT a single solid block - it's two separate thin PCB parts.

## Consolidated Requirements

### REQ-1: Parse object_9.model Mesh
- Load raw mesh vertices from `pskeeb5-v2.3mf_FILES/3D/Objects/object_9.model`
- Preserve all vertex and triangle data

### REQ-2: Identify Split Plane
- Use X-coordinate clustering to find natural separation
- Expected split at X ≈ 0 (center of gap zone -13 to +26)
- Left mesh: X < 0
- Right mesh: X ≥ 0

### REQ-3: Filter Corrupted Data
- Holes with diameter > 50mm should be flagged as corrupted
- Corrupted holes should NOT be included in output files
- Log all corrupted holes for review

### REQ-4: Generate Separate SCAD Files
- Output: `openscad/object_9_left.scad`
- Output: `openscad/object_9_right.scad`
- Each file must have corrected coordinate system (shifted to start at origin)

### REQ-5: Verify Against Video
- Compare left part to video at t=321
- Compare right part to video at t=199
- Flag any visual discrepancies

## Acceptance Criteria

```
GIVEN object_9.model contains 2 merged PCB parts
WHEN spatial split is performed at X≈0
THEN object_9_left.scad contains holes with X in range -67 to 0
AND object_9_right.scad contains holes with X in range 0 to +67
AND corrupted holes (diameter > 50mm) are excluded
AND both files render without errors in OpenSCAD
AND visual similarity matches video reference
```
