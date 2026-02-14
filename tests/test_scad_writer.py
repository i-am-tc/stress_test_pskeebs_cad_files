import tempfile
from pathlib import Path

from src.splitter.models import HoleData
from src.splitter.writer import SCADWriter


class TestSCADWriterHeader:
    def test_header_contains_part_name(self):
        holes = [
            HoleData(id=1, diameter=2.0, x=5.0, y=3.0),
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "object_9_left", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "// Part: object_9_left" in content
        finally:
            filepath.unlink()

    def test_header_contains_generation_source(self):
        holes = [HoleData(id=1, diameter=2.0, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "object_9_left", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "Generated" in content
        finally:
            filepath.unlink()


class TestSCADWriterDimensions:
    def test_dimensions_included(self):
        holes = [HoleData(id=1, diameter=2.0, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0, 20.0)
            content = filepath.read_text()
            assert "overall_length = 68.00" in content
            assert "overall_width = 110.00" in content
            assert "overall_height = 20.00" in content
        finally:
            filepath.unlink()

    def test_default_height(self):
        holes = [HoleData(id=1, diameter=2.0, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "overall_height = 20.00" in content
        finally:
            filepath.unlink()


class TestSCADWriterHoleRenumbering:
    def test_holes_renumbered_from_one(self):
        holes = [
            HoleData(id=27, diameter=2.0, x=5.0, y=3.0),
            HoleData(id=30, diameter=3.0, x=10.0, y=5.0),
            HoleData(id=35, diameter=4.0, x=15.0, y=7.0),
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "hole_1_diameter = 2.00" in content
            assert "hole_2_diameter = 3.00" in content
            assert "hole_3_diameter = 4.00" in content
            assert "hole_27_diameter" not in content
        finally:
            filepath.unlink()

    def test_hole_count_matches_input(self):
        holes = [
            HoleData(id=i, diameter=float(i), x=float(i * 2), y=float(i * 3))
            for i in range(1, 11)
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            for i in range(1, 11):
                assert f"hole_{i}_diameter" in content
        finally:
            filepath.unlink()


class TestSCADWriterRounding:
    def test_diameter_rounded_to_two_decimals(self):
        holes = [HoleData(id=1, diameter=3.845678, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "hole_1_diameter = 3.85" in content
        finally:
            filepath.unlink()

    def test_x_y_rounded_to_two_decimals(self):
        holes = [HoleData(id=1, diameter=2.0, x=12.3456, y=78.9012)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "hole_1_x = 12.35" in content
            assert "hole_1_y = 78.90" in content
        finally:
            filepath.unlink()


class TestSCADWriterFormat:
    def test_editable_parameters_section(self):
        holes = [HoleData(id=1, diameter=2.0, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "EDITABLE PARAMETERS" in content
        finally:
            filepath.unlink()

    def test_dimension_comments(self):
        holes = [HoleData(id=1, diameter=2.0, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "// X dimension" in content
            assert "// Y dimension" in content
            assert "// Z dimension" in content
        finally:
            filepath.unlink()

    def test_hole_comments(self):
        holes = [HoleData(id=1, diameter=2.0, x=5.0, y=3.0)]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "// Hole 1 diameter" in content
            assert "// Hole 1 X position" in content
            assert "// Hole 1 Y position" in content
        finally:
            filepath.unlink()

    def test_empty_holes_produces_valid_file(self):
        holes = []
        with tempfile.NamedTemporaryFile(mode="w", suffix=".scad", delete=False) as f:
            filepath = Path(f.name)
        try:
            SCADWriter.write(filepath, "test_part", holes, 68.0, 110.0)
            content = filepath.read_text()
            assert "overall_length" in content
            assert "hole_1" not in content
        finally:
            filepath.unlink()
