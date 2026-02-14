import subprocess
import sys
from pathlib import Path

from src.splitter.parser import HoleParser

PROJECT_ROOT = Path(__file__).parent.parent
SOURCE_FILE = PROJECT_ROOT / "openscad" / "object_9.scad"
LEFT_FILE = PROJECT_ROOT / "openscad" / "object_9_left.scad"
RIGHT_FILE = PROJECT_ROOT / "openscad" / "object_9_right.scad"
SCRIPT_FILE = PROJECT_ROOT / "split_object_9.py"


class TestMainScript:
    def test_script_exists(self):
        assert SCRIPT_FILE.exists(), "split_object_9.py must exist in project root"

    def test_source_file_exists(self):
        assert SOURCE_FILE.exists(), "Source file object_9.scad must exist"

    def test_script_runs_successfully(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            text=True,
            cwd=str(PROJECT_ROOT),
        )
        assert result.returncode == 0, f"Script failed: {result.stderr}"

    def test_left_file_created(self):
        if LEFT_FILE.exists():
            LEFT_FILE.unlink()
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        assert LEFT_FILE.exists(), "object_9_left.scad must be created"

    def test_right_file_created(self):
        if RIGHT_FILE.exists():
            RIGHT_FILE.unlink()
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        assert RIGHT_FILE.exists(), "object_9_right.scad must be created"

    def test_left_has_reasonable_hole_count(self):
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        holes = HoleParser.parse_scad(LEFT_FILE)
        assert len(holes) >= 50, f"Left file should have >=50 holes, got {len(holes)}"
        assert len(holes) <= 300, f"Left file should have <=300 holes, got {len(holes)}"

    def test_right_has_reasonable_hole_count(self):
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        holes = HoleParser.parse_scad(RIGHT_FILE)
        assert len(holes) >= 50, f"Right file should have >=50 holes, got {len(holes)}"
        assert len(holes) <= 300, (
            f"Right file should have <=300 holes, got {len(holes)}"
        )

    def test_no_corrupted_holes_in_left(self):
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        holes = HoleParser.parse_scad(LEFT_FILE)
        for hole in holes:
            assert hole.diameter < 50.0, (
                f"Corrupted hole found: {hole.id} with diameter {hole.diameter}"
            )

    def test_no_corrupted_holes_in_right(self):
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        holes = HoleParser.parse_scad(RIGHT_FILE)
        for hole in holes:
            assert hole.diameter < 50.0, (
                f"Corrupted hole found: {hole.id} with diameter {hole.diameter}"
            )

    def test_coordinates_normalized_in_left(self):
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        holes = HoleParser.parse_scad(LEFT_FILE)
        for hole in holes:
            assert hole.x >= 0, f"X coordinate not normalized: {hole.x}"

    def test_coordinates_normalized_in_right(self):
        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        holes = HoleParser.parse_scad(RIGHT_FILE)
        for hole in holes:
            assert hole.x >= 0, f"X coordinate not normalized: {hole.x}"

    def test_all_holes_accounted(self):
        source_holes = HoleParser.parse_scad(SOURCE_FILE)
        valid_source = [h for h in source_holes if h.diameter < 50.0]
        x_negative = len([h for h in valid_source if h.x < 0])
        x_positive = len([h for h in valid_source if h.x >= 0])

        subprocess.run(
            [sys.executable, str(SCRIPT_FILE)],
            capture_output=True,
            cwd=str(PROJECT_ROOT),
        )
        left_holes = HoleParser.parse_scad(LEFT_FILE)
        right_holes = HoleParser.parse_scad(RIGHT_FILE)

        assert len(left_holes) == x_negative, (
            f"Left: expected {x_negative}, got {len(left_holes)}"
        )
        assert len(right_holes) == x_positive, (
            f"Right: expected {x_positive}, got {len(right_holes)}"
        )
