# Objective
Find a way and convert the 3D model files in folder 'pskeeb5-v2.3mf_FILES' into OpenSCAD format so that I can freely edit to customize it for my use. I have already installed OpenSCAD as system package.

# Edits I want to make
- change linear dimensions.
- add chamfers or fillets on sharp corners and edges
- increase and decrease diameter of holes

# Acceptance Criteria
- ONE OpenSCAD file for EACH part. I expect at least 6 and more. (COMPLETED)
  - ensure that these files have correct syntax and can be opened and rendered by OpenSCAD
- If you've made changes, write an obs md titled 'changes_made_to_system' to record down (COMPLETED)
  - list of software, organized by source type - i.e system package, npm packge, python package, etc - that you've installed as you went about the task.
  - changes made to the system as you went about the task.
- After RUN_1, we were still missing 2 major parts (COMPLETED - RUN_2)
  - both parts are slightly larger than object_4.scad and object_3.scad.
  - both parts are also a left-right pair, somewhat mirror image but not a total-perfect mirror.
  - ROOT CAUSE: object_9.model contained both parts merged due to mesh corruption
  - SOLUTION: Split spatially at X=0 → object_9_left.scad (264 holes), object_9_right.scad (178 holes)
  - See specs/object9-split/ for full design documentation

# OpenSCAD
Github: https://github.com/openscad/openscad/
Site: https://openscad.org/index.html
