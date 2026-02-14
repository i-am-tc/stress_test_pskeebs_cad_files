from src.geometry_analyzer import AnalyzedGeometry, CylinderFeature
from src.mesh_parser import MeshData


class OpenSCADGenerator:
    @classmethod
    def generate(cls, geometry: AnalyzedGeometry, name: str) -> str:
        length, width, height = cls._round_bounding_box(geometry.bounding_box)
        holes = cls._filter_holes(geometry.cylinders)

        lines = [
            f"// Part: {name}",
            "// Generated from 3MF mesh",
            "// Dimensions rounded to 0.01mm precision",
            "",
            "// ========== EDITABLE PARAMETERS ==========",
            f"overall_length = {length};    // X dimension",
            f"overall_width = {width};      // Y dimension",
            f"overall_height = {height};      // Z dimension",
        ]

        for i, hole in enumerate(holes, 1):
            diameter = round(hole.radius * 2, 2)
            cx, cy = hole.center
            lines.extend(
                [
                    f"hole_{i}_diameter = {diameter};    // Hole {i} diameter",
                    f"hole_{i}_x = {cx};      // Hole {i} X position",
                    f"hole_{i}_y = {cy};      // Hole {i} Y position",
                ]
            )

        height_param = (
            "    height=overall_height," if holes else "    height=overall_height"
        )
        lines.extend(
            [
                "",
                "// ========== DERIVED (edit with caution) ==========",
                "$fn = 32;  // circle resolution",
            ]
        )

        if geometry.mesh:
            lines.extend(cls._generate_polyhedron(geometry.mesh, name))
        else:
            lines.extend(
                cls._generate_cube_module(name, length, width, height_param, holes)
            )

        return "\n".join(lines)

    @classmethod
    def _generate_polyhedron(cls, mesh: MeshData, name: str) -> list[str]:
        points_str = ",\n        ".join(
            f"[{round(v[0], 2)}, {round(v[1], 2)}, {round(v[2], 2)}]"
            for v in mesh.vertices
        )
        faces_str = ",\n        ".join(
            f"[{t[0]}, {t[1]}, {t[2]}]" for t in mesh.triangles
        )

        return [
            "",
            f"// Mesh geometry: {len(mesh.vertices)} vertices, {len(mesh.triangles)} faces",
            f"module {name}() {{",
            "    polyhedron(",
            "        points = [",
            f"        {points_str}",
            "        ],",
            "        faces = [",
            f"        {faces_str}",
            "        ]",
            "    );",
            "}",
            "",
            "// Render for preview",
            f"{name}();",
        ]

    @classmethod
    def _generate_cube_module(
        cls,
        name: str,
        length: float,
        width: float,
        height_param: str,
        holes: list[CylinderFeature],
    ) -> list[str]:
        lines = [
            "",
            "// ========== MODULE ==========",
            f"module {name}(",
            "    length=overall_length,",
            "    width=overall_width,",
            height_param,
        ]

        for i in range(1, len(holes) + 1):
            lines.extend(
                [
                    f"    hole_{i}_d=hole_{i}_diameter,",
                    f"    hole_{i}_x=hole_{i}_x,",
                    f"    hole_{i}_y=hole_{i}_y,",
                ]
            )

        lines.extend(
            [
                ") {",
                "    difference() {",
                "        cube([length, width, height]);",
            ]
        )

        height = 5.0
        for i in range(1, len(holes) + 1):
            cylinder_height = height + 2
            lines.extend(
                [
                    f"        translate([hole_{i}_x, hole_{i}_y, -1])",
                    f"            cylinder(h={cylinder_height}, d=hole_{i}_d);",
                ]
            )

        lines.extend(
            [
                "    }",
                "}",
                "",
                "// Render for preview",
                f"{name}();",
            ]
        )

        return lines

    @classmethod
    def _filter_holes(cls, cylinders: list[CylinderFeature]) -> list[CylinderFeature]:
        return [c for c in cylinders if c.type == "hole"]

    @classmethod
    def _round_bounding_box(
        cls, bbox: tuple[float, float, float]
    ) -> tuple[float, float, float]:
        return (
            round(bbox[0], 2),
            round(bbox[1], 2),
            round(bbox[2], 2),
        )
