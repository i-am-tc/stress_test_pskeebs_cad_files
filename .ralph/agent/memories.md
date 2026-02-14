# Memories

## HUMAN GUIDANCE - QC Check of openscad output from RUN_1
Human watched this video in order to do QC check. This is a video of the assembly of the 36-key trackpoint keyboard 'pskeeb5': ASSEMBLY_VIDEO during QC check: https://youtu.be/UxQ_yc_v1pM

Overall, we are missing 2 major parts
- a left-right pair, somewhat mirror image but not total mirror image

### GOOD, CONFIDENT AND CAN RECOGNIZE PART FROM ASSEMBLY_VIDEO WITH HUMAN EYE
object_4.scad
- PAIR1 - oled side of a left-right pair, somewhat mirror image but not total mirror image
object_3.scad
- PAIR1 - trackpoint side of a left-right pair, somewhat mirror image but not total mirror image
object_2.scad
- PAIR2 - oled side of a left-right pair
object_46.scad
- PAIR2 - trackpoint side of a left-right pair
object_12.scad
- keyboard holder + stand
object_10.scad
- to sandwhich trackpoint module
object_56.scad
- know for rotary scroll switch
object_5.scad
- to sandwhich oled display

### MESH LOOKS OK BUT CANNOT RECOGNIZE FROM ASSEMBLY_VIDEO
object_15.scad
- really tiny cuboid, 4mm*4mm*16mm

### NOT GOOD AT ALL
object_9.scad
- mesh is in a mess

## Patterns

### mem-1771090936-d447
> object_9 contains 2 merged PCB parts: hole X-coordinates cluster in LEFT (-55 to -13) and RIGHT (+26 to +52). Mesh corruption evident (hole_28_diameter=12M mm). Split spatially at X≈0 to recover both missing parts.
<!-- tags: 3mf, openscad, mesh, object_9 | created: 2026-02-14 -->

## Decisions

## Fixes

## Context

### mem-1771060927-9d99
> Greenfield project: no existing Python code. trimesh NOT installed in opc env - requires pip install. NumPy 2.4.1 available. 3MF files in pskeeb5-v2.3mf_FILES/3D/Objects/ - 10 valid meshes, 2 empty (object_47, object_60). Priority: start with object_15 (19KB simplest).
<!-- tags: 3mf, openscad, mesh | created: 2026-02-14 -->
