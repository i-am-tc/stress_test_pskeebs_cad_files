# Requirements: Pskeeb CAD Conversion

## Q&A from Inquisition

### Q1: Do you have original CAD source files (Fusion 360, SolidWorks, STEP), or only these 3MF exports?

**Answer: No source CAD files found in repository**

**Architect Analysis:**
- Repository search found NO `.step`, `.stp`, `.f3d`, `.sldprt`, or `.stl` files
- Only 3MF mesh data is present (12 triangulated mesh objects)
- 3MF format contains baked mesh geometry, not parametric features

**Implication:**
- Direct STEP → OpenSCAD conversion path is NOT available
- Must reverse-engineer dimensions from mesh data
- Approach will be lossy (chamfers/fillets baked into mesh, no edit history)

**Confidence: 95%** (Repository thoroughly searched)

---

### Q2: Do you have reference measurements, dimensioned drawings, or product specifications?

**Answer: No - proceed with mesh data as ground truth (default)**

**Context:**
- User asked via RObot, no response received within timeout
- Default fallback applied: trust mesh vertex data as authoritative

**Implication:**
- Mesh vertices accepted as accurate dimensions (with rounding to sensible precision)
- Floating-point rounding from export (e.g., 19.9987 vs 20.0) will be handled by rounding
- No external validation possible

**Confidence: 70%** (Default assumption, reasonable given 3MF is typically exported from accurate CAD)

---

## Consolidated Requirements

### Source Data
- **10 valid mesh objects** from `pskeeb5-v2.3mf_FILES/3D/Objects/` (2 are empty shells: object_47, object_60)
- Format: 3MF (XML-based, triangulated mesh, units: millimeters)
- No parametric/source CAD available
- Mesh data trusted as ground truth (no reference drawings available)

### Desired Capabilities
1. Change linear dimensions
2. Add chamfers or fillets on sharp corners and edges
3. Increase and decrease diameter of holes

### Deliverables
- One OpenSCAD file per part (expect 6+ valid parts)
- Files must render correctly in OpenSCAD
- Document system changes in `changes_made_to_system.md`

### Technical Constraints
- Mesh-to-parametric conversion is lossy
- Original chamfer/fillet parameters are baked into mesh
- Hole positions/sizes must be reverse-engineered from vertex data
