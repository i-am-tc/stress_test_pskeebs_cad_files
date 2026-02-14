from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET


@dataclass
class MeshData:
    vertices: list[tuple[float, float, float]]
    triangles: list[tuple[int, int, int]]
    unit: str = "millimeter"


class MeshParser:
    NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}

    @classmethod
    def parse_3mf(cls, filepath: Path | str) -> MeshData:
        tree = ET.parse(str(filepath))
        root = tree.getroot()
        unit = root.get("unit", "millimeter")
        vertices = cls._parse_vertices(root)
        triangles = cls._parse_triangles(root)
        return MeshData(vertices=vertices, triangles=triangles, unit=unit)

    @classmethod
    def _parse_vertices(cls, root: ET.Element) -> list[tuple[float, float, float]]:
        vertices = []
        for v in root.findall(".//m:vertex", cls.NS):
            x = float(v.get("x", "0"))
            y = float(v.get("y", "0"))
            z = float(v.get("z", "0"))
            vertices.append((x, y, z))
        return vertices

    @classmethod
    def _parse_triangles(cls, root: ET.Element) -> list[tuple[int, int, int]]:
        triangles = []
        for t in root.findall(".//m:triangle", cls.NS):
            v1 = int(t.get("v1", "0"))
            v2 = int(t.get("v2", "0"))
            v3 = int(t.get("v3", "0"))
            triangles.append((v1, v2, v3))
        return triangles
