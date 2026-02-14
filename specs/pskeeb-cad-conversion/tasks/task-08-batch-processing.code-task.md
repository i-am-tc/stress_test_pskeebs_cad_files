---
status: completed
created: 2026-02-14
started: 2026-02-14
completed: 2026-02-14
---
# Task: Batch Processing

## Description
Extend the CLI to process all 3MF files in a directory, skipping empty/invalid files with logged warnings.

## Background
The repository contains 10 valid mesh objects and 2 empty ones. Batch processing allows converting all files in one command while gracefully handling edge cases.

## Reference Documentation
**Required:**
- Design: specs/pskeeb-cad-conversion/design.md (Section 6.1 Failure Modes)

**Additional References:**
- specs/pskeeb-cad-conversion/plan.md (Step 8)

**Note:** You MUST read the design document before beginning implementation.

## Technical Requirements
1. Add --batch flag to CLI for directory processing
2. Process all .model files in input directory
3. Skip files with 0 vertices (empty meshes)
4. Log warnings for skipped files
5. Continue processing remaining files on individual failures

## Dependencies
- Task 07: CLI Entry Point

## Implementation Approach
1. Add --batch argument to argparse
2. Implement directory scanning for .model files
3. Add vertex count check before processing
4. Add warning logging for skipped files
5. Test with all 12 objects (10 valid, 2 empty)

## Acceptance Criteria

1. **Batch Flag Works**
   - Given --batch flag with input directory
   - When running CLI
   - Then all .model files in directory are processed

2. **All Valid Objects Processed**
   - Given input directory with 10 valid objects
   - When running with --batch
   - Then 10 .scad files are created

3. **Empty Objects Skipped**
   - Given object_47.model and object_60.model (empty)
   - When running batch processing
   - Then these files are skipped with warning logged

4. **Continue On Failure**
   - Given one invalid file among valid files
   - When running batch
   - Then valid files are still processed despite failure

5. **Integration Tests Pass**
   - Given the implementation is complete
   - When running `pytest tests/test_pipeline.py::test_full_pipeline_all_objects`
   - Then test passes

6. **Skip Test Passes**
   - Given the implementation is complete
   - When running `pytest tests/test_pipeline.py::test_skip_empty_objects`
   - Then test passes

## Metadata
- **Complexity**: Low
- **Labels**: cli, batch, error-handling
- **Required Skills**: Python, logging
