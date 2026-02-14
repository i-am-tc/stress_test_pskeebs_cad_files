# Existing Patterns

## Summary

**No existing Python code in repository.** This is a greenfield project.

## Codebase Structure

```
pskeebs_cad_files/
├── PROMPT.md                    # Task definition
├── ralph.yml                    # Ralph orchestration config
├── pskeeb5-v2.3mf_FILES/        # Source 3MF archive (extracted)
│   ├── [Content_Types].xml      # 3MF content types
│   ├── _rels/.rels              # Package relationships
│   ├── 3D/
│   │   ├── 3dmodel.model        # Main 3D model reference
│   │   ├── _rels/               # 3D relationships
│   │   └── Objects/             # 10 mesh objects
│   │       ├── object_2.model   # 1.3 MB - Moderate
│   │       ├── object_3.model   # 401 KB - Moderate
│   │       ├── object_4.model   # 403 KB - Moderate
│   │       ├── object_5.model   # 75 KB - Simple
│   │       ├── object_9.model   # 5.3 MB - Complex
│   │       ├── object_10.model  # 48 KB - Simple
│   │       ├── object_12.model  # 6.7 MB - Very Complex
│   │       ├── object_15.model  # 19 KB - Simple (start here!)
│   │       ├── object_46.model  # 1.5 MB - Moderate-Complex
│   │       ├── object_47.model  # 406 B - EMPTY (skip)
│   │       ├── object_56.model  # 187 KB - Moderate
│   │       └── object_60.model  # 406 B - EMPTY (skip)
│   └── Metadata/                # Bambu Studio metadata
│       ├── *.png                # Preview images
│       └── *.config             # Slicer settings
└── specs/                       # Design documentation
    └── pskeeb-cad-conversion/
        ├── design.md
        ├── requirements.md
        └── research/            # This directory
```

## 3MF File Format

The source files are `.model` XML files with structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" 
       xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
  <resources>
    <object id="X" type="model">
      <mesh>
        <vertices>
          <vertex x="10.5" y="-3.2" z="1.75"/>
          <!-- more vertices -->
        </vertices>
        <triangles>
          <triangle v1="0" v2="1" v3="2"/>
          <!-- more triangles -->
        </triangles>
      </mesh>
    </object>
  </resources>
  <build/>
</model>
```

### Key Observations

1. **Units**: Millimeters (explicit in `<model unit="millimeter">`)
2. **Precision**: Floating-point with ~7 decimal places (e.g., `10.6645012`)
3. **Empty files**: object_47 and object_60 have no vertices/triangles

### Empty File Pattern (object_47, object_60)
```xml
<model ...>
  <resources>
  </resources>
  <build/>
</model>
```

## Naming Conventions

- Object files: `object_{id}.model` where id is numeric
- Output files should follow: `object_{id}.scad` for traceability

## No Existing Testing Infrastructure

No test framework installed. Consider:
- `pytest` for unit tests
- Manual OpenSCAD rendering verification

## No Existing Dependency Management

No `requirements.txt` or `pyproject.toml`. Should create for reproducibility.
