import trimesh
from src.mesh_parser import MeshData
from src.geometry_analyzer import GeometryAnalyzer, AnalyzedGeometry, CylinderFeature


class TestGeometryAnalyzer:
    def test_analyze_returns_analyzed_geometry(self):
        mesh = MeshData(
            vertices=[(0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0)],
            triangles=[(0, 1, 2), (0, 2, 3)],
        )
        result = GeometryAnalyzer.analyze(mesh)
        assert isinstance(result, AnalyzedGeometry)

    def test_bounding_box_cube_dimensions(self):
        mesh = MeshData(
            vertices=[
                (0, 0, 0),
                (10, 0, 0),
                (10, 20, 0),
                (0, 20, 0),
                (0, 0, 5),
                (10, 0, 5),
                (10, 20, 5),
                (0, 20, 5),
            ],
            triangles=[],
        )
        result = GeometryAnalyzer.analyze(mesh)
        assert result.bounding_box == (10.0, 20.0, 5.0)

    def test_bounding_box_with_offset_vertices(self):
        mesh = MeshData(
            vertices=[
                (5, 5, 5),
                (15, 5, 5),
                (15, 25, 5),
                (5, 25, 5),
                (5, 5, 10),
                (15, 5, 10),
                (15, 25, 10),
                (5, 25, 10),
            ],
            triangles=[],
        )
        result = GeometryAnalyzer.analyze(mesh)
        assert result.bounding_box == (10.0, 20.0, 5.0)

    def test_empty_mesh_returns_zero_bbox_and_empty_complexity(self):
        mesh = MeshData(vertices=[], triangles=[])
        result = GeometryAnalyzer.analyze(mesh)
        assert result.bounding_box == (0.0, 0.0, 0.0)
        assert result.complexity == "empty"

    def test_dimensions_rounded_to_two_decimal_places(self):
        mesh = MeshData(
            vertices=[
                (0, 0, 0),
                (10.123, 0, 0),
                (10.123, 20.456, 0),
                (0, 20.456, 0),
                (0, 0, 5.789),
                (10.123, 0, 5.789),
            ],
            triangles=[],
        )
        result = GeometryAnalyzer.analyze(mesh)
        assert result.bounding_box == (10.12, 20.46, 5.79)

    def test_complexity_simple_for_few_vertices(self):
        mesh = MeshData(vertices=[(i, i, i) for i in range(100)], triangles=[])
        result = GeometryAnalyzer.analyze(mesh)
        assert result.complexity == "simple"

    def test_complexity_moderate_for_many_vertices(self):
        mesh = MeshData(vertices=[(i, i, i) for i in range(1500)], triangles=[])
        result = GeometryAnalyzer.analyze(mesh)
        assert result.complexity == "moderate"

    def test_complexity_boundary_at_999_is_simple(self):
        mesh = MeshData(vertices=[(i, i, i) for i in range(999)], triangles=[])
        result = GeometryAnalyzer.analyze(mesh)
        assert result.complexity == "simple"

    def test_analyzed_geometry_has_required_fields(self):
        mesh = MeshData(vertices=[(0, 0, 0), (1, 1, 1)], triangles=[])
        result = GeometryAnalyzer.analyze(mesh)
        assert hasattr(result, "bounding_box")
        assert hasattr(result, "cylinders")
        assert hasattr(result, "complexity")

    def test_single_vertex_returns_zero_bbox(self):
        mesh = MeshData(vertices=[(5, 10, 15)], triangles=[])
        result = GeometryAnalyzer.analyze(mesh)
        assert result.bounding_box == (0.0, 0.0, 0.0)


class TestHoleDetection:
    def test_detect_cylinders_in_mesh_with_hole(self):
        box = trimesh.creation.box(extents=[20, 20, 5])
        cylinder = trimesh.creation.cylinder(radius=2.5, height=10, sections=64)
        cylinder.apply_translation([10, 10, -2.5])
        plate_with_hole = box.difference(cylinder)

        mesh = MeshData(
            vertices=[tuple(v) for v in plate_with_hole.vertices],
            triangles=[tuple(t) for t in plate_with_hole.faces],
        )
        result = GeometryAnalyzer.analyze(mesh)

        assert len(result.cylinders) >= 1
        cyl = result.cylinders[0]
        assert isinstance(cyl, CylinderFeature)
        assert cyl.radius > 0
        assert cyl.axis in ["x", "y", "z"]

    def test_detect_cylinders_in_mesh_with_boss(self):
        box = trimesh.creation.box(extents=[20, 20, 5])
        cylinder = trimesh.creation.cylinder(radius=3.0, height=10, sections=64)
        cylinder.apply_translation([10, 10, 2.5])
        plate_with_boss = box.union(cylinder)

        mesh = MeshData(
            vertices=[tuple(v) for v in plate_with_boss.vertices],
            triangles=[tuple(t) for t in plate_with_boss.faces],
        )
        result = GeometryAnalyzer.analyze(mesh)

        assert len(result.cylinders) >= 1

    def test_no_cylinders_in_solid_block(self):
        box = trimesh.creation.box(extents=[10, 10, 10])
        mesh = MeshData(
            vertices=[tuple(v) for v in box.vertices],
            triangles=[tuple(t) for t in box.faces],
        )
        result = GeometryAnalyzer.analyze(mesh)
        assert result.cylinders == []

    def test_cylinder_radius_positive(self):
        box = trimesh.creation.box(extents=[30, 30, 5])
        cylinder = trimesh.creation.cylinder(radius=5.0, height=10, sections=64)
        cylinder.apply_translation([15, 15, -2.5])
        plate_with_hole = box.difference(cylinder)

        mesh = MeshData(
            vertices=[tuple(v) for v in plate_with_hole.vertices],
            triangles=[tuple(t) for t in plate_with_hole.faces],
        )
        result = GeometryAnalyzer.analyze(mesh)

        assert len(result.cylinders) >= 1
        for cyl in result.cylinders:
            assert cyl.radius > 0

    def test_cylinder_feature_has_required_fields(self):
        box = trimesh.creation.box(extents=[20, 20, 5])
        cylinder = trimesh.creation.cylinder(radius=2.5, height=10, sections=64)
        cylinder.apply_translation([10, 10, -2.5])
        plate_with_hole = box.difference(cylinder)

        mesh = MeshData(
            vertices=[tuple(v) for v in plate_with_hole.vertices],
            triangles=[tuple(t) for t in plate_with_hole.faces],
        )
        result = GeometryAnalyzer.analyze(mesh)

        if result.cylinders:
            hole = result.cylinders[0]
            assert hasattr(hole, "axis")
            assert hasattr(hole, "center")
            assert hasattr(hole, "radius")
            assert hasattr(hole, "height")
            assert hasattr(hole, "type")
