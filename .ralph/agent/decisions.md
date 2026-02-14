# Decision Journal

Template for consequential decisions with confidence scores.

**Confidence thresholds:**
- **>80%**: Proceed autonomously.
- **50-80%**: Proceed, but document the decision.
- **<50%**: Choose the safest default and document.

---

## DEC-001: Split object_9.model at X=0 to recover two merged PCB parts

**Date:** 2026-02-15T12:00:00Z

**Decision:** Split object_9.model spatially into LEFT (X<0) and RIGHT (X≥0) parts, excluding corrupted holes (diameter > 50mm).

**Chosen Option:** Spatial split at X=0 based on hole X-coordinate clustering analysis.

**Confidence:** 80%

**Alternatives Considered:**
1. Split at different X threshold (X=-10, X=+10) - Less supported by gap analysis
2. Manual recreation from video - Time consuming, less accurate
3. Treat object_9 as single part - Contradicts human QC finding

**Reasoning:**
- Hole X-coordinates cluster into LEFT (-67 to -13) and RIGHT (+26 to +67) with ~39mm gap
- 26 holes have corrupted diameters (>50mm) indicating mesh data issues
- Size matches "slightly larger" description (~68mm each vs 129.4mm for object_3/4)
- Video references confirm two separate PCB parts exist

**Reversibility:** High - can adjust split threshold if output is incorrect.

**Evidence Sources:**
- `openscad/object_9.scad` hole position analysis
- Human QC feedback identifying "2 missing major parts"
- Video references at t=199 (right) and t=321 (left)

---

## Template

```
## DEC-XXX: [Decision Title]

**Date:** YYYY-MM-DDTHH:MM:SSZ

**Decision:** [What was decided]

**Chosen Option:** [The specific choice made]

**Confidence:** [0-100]

**Alternatives Considered:**
1. [Alternative 1] - [Why rejected]
2. [Alternative 2] - [Why rejected]

**Reasoning:**
[Why this decision was made]

**Reversibility:** [High/Medium/Low]

**Evidence Sources:**
- [Source 1]
- [Source 2]
```
