---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: CLI Entry Point

## Description
Create the command-line interface entry point that wires together the parser, analyzer, and generator into a complete conversion pipeline.

## Background
The CLI is the user-facing component that orchestrates the conversion. It takes input/output paths as arguments and runs the full pipeline.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Architecture Overview)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 7)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Create `src/main.py` with argparse CLI
2. Required arguments: --input (3MF file path), --output (output directory)
3. Pipeline: parse -> analyze -> generate -> write file
4. Output filename derived from input filename with .scad extension
5. Exit code 0 on success, non-zero on failure

## Dependencies
- Task 02: MeshParser - Parse 3MF Files
- Task 03: GeometryAnalyzer - Bounding Box & Complexity
- Task 04: GeometryAnalyzer - Hole Detection
- Task 05: OpenSCADGenerator - Basic Output
- Task 06: OpenSCADGenerator - Holes

## Implementation Approach
1. Create main.py with argparse setup
2. Import and wire together all pipeline components
3. Implement single-file conversion flow
4. Add error handling with appropriate exit codes
5. Test manually with object_15.model

## Acceptance Criteria

1. **CLI Arguments Accepted**
   - Given valid --input and --output arguments
   - When running main.py
   - Then program accepts arguments without error

2. **Pipeline Executes**
   - Given object_15.model as input
   - When running the CLI
   - Then parsing, analysis, and generation all execute

3. **Output File Created**
   - Given valid input
   - When CLI completes
   - Then {output_dir}/object_15.scad exists

4. **Output Renders**
   - Given generated .scad file
   - When opening in OpenSCAD
   - Then file renders without errors

5. **Integration Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_pipeline.py::test_full_pipeline_object_15`
   - Then test passes

## Metadata
- **Complexity**: Low
- **Labels**: cli, pipeline, integration
- **Required Skills**: Python, argparse
