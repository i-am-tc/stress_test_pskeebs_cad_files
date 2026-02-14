from src.geometry_analyzer import AnalyzedGeometry
from src.mesh_parser import MeshData
from src.openscad_generator import OpenSCADGenerator


class TestOpenSCADGeneratorBasic:
    def test_generate_returns_string(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert isinstance(result, str)

    def test_output_has_editable_parameters_section(self):
        geometry = AnalyzedGeometry(bounding_box=(140.0, 70.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "object_2")
        assert "// ========== EDITABLE PARAMETERS ==========" in result

    def test_parameters_at_file_top(self):
        geometry = AnalyzedGeometry(bounding_box=(140.0, 70.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "object_2")
        lines = result.split("\n")
        editable_idx = None
        module_idx = None
        for i, line in enumerate(lines):
            if "EDITABLE PARAMETERS" in line:
                editable_idx = i
            if "module object_2" in line:
                module_idx = i
        assert editable_idx is not None
        assert module_idx is not None
        assert editable_idx < module_idx

    def test_bounding_box_parameters_present(self):
        geometry = AnalyzedGeometry(bounding_box=(140.0, 70.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "object_2")
        assert "overall_length = 140.0" in result
        assert "overall_width = 70.0" in result
        assert "overall_height = 5.0" in result

    def test_module_named_correctly(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "object_15")
        assert "module object_15(" in result

    def test_module_has_parameters_with_defaults(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "length=overall_length" in result
        assert "width=overall_width" in result
        assert "height=overall_height" in result

    def test_cube_in_module_body(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "cube([length, width, height])" in result

    def test_render_call_at_file_end(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        lines = [line.strip() for line in result.strip().split("\n") if line.strip()]
        last_line = lines[-1]
        assert "test_part();" in last_line

    def test_has_derived_section(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "// ========== DERIVED" in result

    def test_values_rounded_to_2_decimal_places(self):
        geometry = AnalyzedGeometry(bounding_box=(10.123456, 20.987654, 5.555555))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "10.12" in result
        assert "20.99" in result
        assert "5.56" in result

    def test_has_part_header_comment(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "object_15")
        assert "// Part: object_15" in result
        assert "// Generated from 3MF mesh" in result


class TestOpenSCADGeneratorHoles:
    def test_hole_diameter_parameter_in_editable_section(self):
        from src.geometry_analyzer import CylinderFeature

        hole = CylinderFeature(
            axis="z", center=(10.0, 35.0), radius=2.5, height=5.0, type="hole"
        )
        geometry = AnalyzedGeometry(bounding_box=(20.0, 50.0, 5.0), cylinders=[hole])
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "hole_1_diameter = 5.0" in result
        editable_idx = result.index("EDITABLE PARAMETERS")
        derived_idx = result.index("DERIVED")
        hole_param_idx = result.index("hole_1_diameter")
        assert editable_idx < hole_param_idx < derived_idx

    def test_hole_position_parameters(self):
        from src.geometry_analyzer import CylinderFeature

        hole = CylinderFeature(
            axis="z", center=(10.0, 35.0), radius=2.5, height=5.0, type="hole"
        )
        geometry = AnalyzedGeometry(bounding_box=(20.0, 50.0, 5.0), cylinders=[hole])
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "hole_1_x = 10.0" in result
        assert "hole_1_y = 35.0" in result

    def test_cylinder_code_in_difference_block(self):
        from src.geometry_analyzer import CylinderFeature

        hole = CylinderFeature(
            axis="z", center=(5.0, 10.0), radius=2.0, height=5.0, type="hole"
        )
        geometry = AnalyzedGeometry(bounding_box=(20.0, 30.0, 5.0), cylinders=[hole])
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "cylinder(" in result
        assert "translate([" in result

    def test_cylinder_height_extends_beyond_part(self):
        from src.geometry_analyzer import CylinderFeature

        hole = CylinderFeature(
            axis="z", center=(5.0, 10.0), radius=2.0, height=5.0, type="hole"
        )
        geometry = AnalyzedGeometry(bounding_box=(20.0, 30.0, 5.0), cylinders=[hole])
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "7.0" in result or "7" in result

    def test_multiple_holes_generate_multiple_cylinders(self):
        from src.geometry_analyzer import CylinderFeature

        holes = [
            CylinderFeature(
                axis="z", center=(5.0, 5.0), radius=1.0, height=5.0, type="hole"
            ),
            CylinderFeature(
                axis="z", center=(15.0, 5.0), radius=1.0, height=5.0, type="hole"
            ),
            CylinderFeature(
                axis="z", center=(10.0, 20.0), radius=1.5, height=5.0, type="hole"
            ),
        ]
        geometry = AnalyzedGeometry(bounding_box=(20.0, 25.0, 5.0), cylinders=holes)
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "hole_1_diameter" in result
        assert "hole_2_diameter" in result
        assert "hole_3_diameter" in result
        cylinder_count = result.count("cylinder(")
        assert cylinder_count == 3

    def test_boss_not_subtracted(self):
        from src.geometry_analyzer import CylinderFeature

        boss = CylinderFeature(
            axis="z", center=(10.0, 15.0), radius=3.0, height=5.0, type="boss"
        )
        geometry = AnalyzedGeometry(bounding_box=(30.0, 40.0, 5.0), cylinders=[boss])
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "hole_1" not in result


class TestOpenSCADGeneratorPolyhedron:
    def test_polyhedron_points_generated_from_mesh_vertices(self):
        mesh = MeshData(
            vertices=[(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 0.0)],
            triangles=[(0, 1, 2)],
        )
        geometry = AnalyzedGeometry(bounding_box=(10.0, 10.0, 0.0), mesh=mesh)
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "polyhedron(" in result
        assert "points" in result
        assert "[0.0, 0.0, 0.0]" in result
        assert "[10.0, 0.0, 0.0]" in result
        assert "[0.0, 10.0, 0.0]" in result

    def test_polyhedron_faces_generated_from_mesh_triangles(self):
        mesh = MeshData(
            vertices=[(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 0.0)],
            triangles=[(0, 1, 2)],
        )
        geometry = AnalyzedGeometry(bounding_box=(10.0, 10.0, 0.0), mesh=mesh)
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "faces" in result
        assert "[0, 1, 2]" in result

    def test_polyhedron_in_derived_section(self):
        mesh = MeshData(
            vertices=[(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 0.0)],
            triangles=[(0, 1, 2)],
        )
        geometry = AnalyzedGeometry(bounding_box=(10.0, 10.0, 0.0), mesh=mesh)
        result = OpenSCADGenerator.generate(geometry, "test_part")
        derived_idx = result.index("DERIVED")
        polyhedron_idx = result.index("polyhedron(")
        assert derived_idx < polyhedron_idx

    def test_cube_used_when_no_mesh(self):
        geometry = AnalyzedGeometry(bounding_box=(10.0, 20.0, 5.0))
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "cube([length, width, height])" in result
        assert "polyhedron(" not in result

    def test_vertices_rounded_to_2_decimal_places(self):
        mesh = MeshData(
            vertices=[
                (1.234567, 2.345678, 3.456789),
                (4.567890, 5.678901, 6.789012),
                (7.890123, 8.901234, 9.012345),
            ],
            triangles=[(0, 1, 2)],
        )
        geometry = AnalyzedGeometry(bounding_box=(10.0, 10.0, 10.0), mesh=mesh)
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "1.23" in result
        assert "2.35" in result
        assert "3.46" in result

    def test_multiple_triangles_in_faces(self):
        mesh = MeshData(
            vertices=[
                (0.0, 0.0, 0.0),
                (10.0, 0.0, 0.0),
                (0.0, 10.0, 0.0),
                (10.0, 10.0, 0.0),
            ],
            triangles=[(0, 1, 2), (1, 3, 2)],
        )
        geometry = AnalyzedGeometry(bounding_box=(10.0, 10.0, 0.0), mesh=mesh)
        result = OpenSCADGenerator.generate(geometry, "test_part")
        assert "[0, 1, 2]" in result
        assert "[1, 3, 2]" in result
