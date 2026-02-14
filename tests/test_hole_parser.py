import tempfile
from pathlib import Path

from src.splitter.models import HoleData
from src.splitter.parser import HoleParser


class TestHoleParserCount:
    def test_parse_returns_correct_hole_count(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        assert len(result) == 453

    def test_parse_returns_list_of_hole_data(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        assert all(isinstance(h, HoleData) for h in result)


class TestHoleParserDiameter:
    def test_parse_first_hole_diameter(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        assert result[0].diameter == 3.84

    def test_parse_diameter_from_line(self):
        scad_content = (
            "hole_1_diameter = 3.84;    // Hole 1 diameter\n"
            "hole_1_x = -48.87;      // Hole 1 X position\n"
            "hole_1_y = -6.03;      // Hole 1 Y position\n"
        )
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            f.write(scad_content)
            f.flush()
            result = HoleParser.parse_scad(Path(f.name))
        assert len(result) == 1
        assert result[0].diameter == 3.84


class TestHoleParserXPosition:
    def test_parse_first_hole_x(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        assert result[0].x == -48.87

    def test_parse_x_from_line(self):
        scad_content = (
            "hole_1_diameter = 3.84;    // Hole 1 diameter\n"
            "hole_1_x = -48.87;      // Hole 1 X position\n"
            "hole_1_y = -6.03;      // Hole 1 Y position\n"
        )
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            f.write(scad_content)
            f.flush()
            result = HoleParser.parse_scad(Path(f.name))
        assert len(result) == 1
        assert result[0].x == -48.87


class TestHoleParserYPosition:
    def test_parse_first_hole_y(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        assert result[0].y == -6.03

    def test_parse_y_from_line(self):
        scad_content = (
            "hole_1_diameter = 3.84;    // Hole 1 diameter\n"
            "hole_1_x = -48.87;      // Hole 1 X position\n"
            "hole_1_y = -6.03;      // Hole 1 Y position\n"
        )
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            f.write(scad_content)
            f.flush()
            result = HoleParser.parse_scad(Path(f.name))
        assert len(result) == 1
        assert result[0].y == -6.03


class TestHoleParserCorruptedData:
    def test_parse_corrupted_diameter_preserved(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        hole_28 = next((h for h in result if h.id == 28), None)
        assert hole_28 is not None
        assert hole_28.diameter == 12083572.34
        assert hole_28.is_valid is False


class TestHoleParserSorting:
    def test_holes_sorted_by_id(self):
        result = HoleParser.parse_scad(Path("openscad/object_9.scad"))
        ids = [h.id for h in result]
        assert ids == sorted(ids)
