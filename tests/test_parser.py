from pathlib import Path

from src.mesh_parser import MeshData, MeshParser


class TestMeshParser:
    VALID_3MF = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model")
    EMPTY_3MF = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_47.model")

    def test_parse_valid_3mf_returns_non_empty_vertices(self):
        mesh = MeshParser.parse_3mf(self.VALID_3MF)
        assert len(mesh.vertices) > 0

    def test_parse_valid_3mf_returns_non_empty_triangles(self):
        mesh = MeshParser.parse_3mf(self.VALID_3MF)
        assert len(mesh.triangles) > 0

    def test_parse_empty_3mf_returns_empty_lists(self):
        mesh = MeshParser.parse_3mf(self.EMPTY_3MF)
        assert len(mesh.vertices) == 0
        assert len(mesh.triangles) == 0

    def test_vertex_count_matches_xml_vertex_elements(self):
        import xml.etree.ElementTree as ET

        tree = ET.parse(str(self.VALID_3MF))
        root = tree.getroot()
        ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
        xml_vertex_count = len(root.findall(".//m:vertex", ns))
        mesh = MeshParser.parse_3mf(self.VALID_3MF)
        assert len(mesh.vertices) == xml_vertex_count

    def test_triangle_indices_valid(self):
        mesh = MeshParser.parse_3mf(self.VALID_3MF)
        vertex_count = len(mesh.vertices)
        for tri in mesh.triangles:
            assert all(idx < vertex_count for idx in tri), (
                f"Invalid triangle index in {tri}"
            )

    def test_unit_is_millimeter(self):
        mesh = MeshParser.parse_3mf(self.VALID_3MF)
        assert mesh.unit == "millimeter"

    def test_empty_mesh_unit_is_millimeter(self):
        mesh = MeshParser.parse_3mf(self.EMPTY_3MF)
        assert mesh.unit == "millimeter"


class TestMeshData:
    def test_meshdata_has_vertices_field(self):
        mesh = MeshData(vertices=[], triangles=[], unit="millimeter")
        assert hasattr(mesh, "vertices")
        assert mesh.vertices == []

    def test_meshdata_has_triangles_field(self):
        mesh = MeshData(vertices=[(0, 0, 0)], triangles=[(0, 0, 0)], unit="millimeter")
        assert hasattr(mesh, "triangles")
        assert mesh.triangles == [(0, 0, 0)]

    def test_meshdata_default_unit(self):
        mesh = MeshData(vertices=[], triangles=[])
        assert mesh.unit == "millimeter"
